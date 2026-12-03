"""Complete coordinator, real disposable PG17/TLS/CMS, controlled GCS CLI.

No live endpoint/account/credential, genuine key, cloud or network download.
Only ::1:65437 and task-created Unix sockets. Temporary fictional material only.
"""
from pathlib import Path
from copy import deepcopy
import json
import os
import pty
import select
import signal
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
from deployment import b1_gcs as g
from deployment import b1_gcs_writer as writer
from deployment import b1_coordinator as c
from deployment.b1_coordinator_io import PostgreSQL, GCS, Restore, PG, SSL, command, Refused


def fixture_command(argv, data=None):
    r = subprocess.run(argv, input=data, capture_output=True, timeout=30, env={'LC_ALL': 'C'})
    if r.returncode:
        raise RuntimeError('fictional fixture setup: '+r.stderr.decode(errors='replace')[-1200:])
    return r.stdout


class FakeGcloud:
    """SDK-shaped fixture executes no gcloud command; tests the real GCS adapter."""
    def __init__(self, operator, reader):
        self.operator, self.reader = operator, reader
        self.calls = []
        self.objects = {}
        self.uploads = 0
        self.downloads = 0
        self.fault = None

    def __call__(self, argv, **kwargs):
        self.calls.append(argv)
        assert argv[0] == '/opt/homebrew/bin/gcloud'
        assert kwargs['env']['CLOUDSDK_STORAGE_MAX_RETRIES'] == '0'
        a = argv[1:]
        encode = lambda x: json.dumps(x).encode()
        if a[:4] == ['iam', 'service-accounts', 'keys', 'list']:
            return encode([])
        if a[:3] == ['iam', 'service-accounts', 'describe']:
            return encode({'uniqueId': '117686501656341931271', 'disabled': False})
        if a[:3] == ['iam', 'roles', 'describe']:
            if a[3] == writer.ROLE:
                return encode({'name': writer.ROLE, 'includedPermissions': ['iam.serviceAccounts.getAccessToken'], 'stage': 'GA'})
            return encode({'includedPermissions': ['storage.buckets.get', 'storage.objects.get', 'storage.objects.list'], 'stage': 'GA'})
        if a[:3] == ['iam', 'service-accounts', 'get-iam-policy']:
            return encode({'bindings': [{'role': writer.ROLE, 'members': ['user:'+self.operator]}]})
        if a[:2] == ['projects', 'get-iam-policy']:
            return encode({'bindings': []})
        if a[:3] == ['storage', 'buckets', 'describe']:
            return encode(g.bucket_spec())
        if a[:3] == ['storage', 'buckets', 'get-iam-policy']:
            policy = writer.expected_bucket()
            policy['bindings'].append({'role': 'projects/'+g.PROJECT+'/roles/wheretoBackupRecovery', 'members': ['user:'+self.reader]})
            if self.fault == 'IAM':
                policy['bindings'].append({'role': 'roles/storage.admin', 'members': ['allUsers']})
            return encode(policy)
        if a[:2] == ['storage', 'ls']:
            objects = [{'bucket': g.BUCKET, 'name': n, 'generation': str(v), 'size': str(len(b))}
                       for n, (v, b) in self.objects.items()] if '--all-versions' in a else []
            return encode([{'url': 'gs://'+g.BUCKET+'/', 'type': 'unknown'}, *objects])
        if a[:3] == ['storage', 'objects', 'describe']:
            name = a[3].split('gs://'+g.BUCKET+'/')[1]
            generation, raw = self.objects[name]
            return encode({'bucket': g.BUCKET, 'name': name, 'generation': str(generation),
                           'size': str(len(raw)+(1 if self.fault == 'metadata' else 0))})
        if a[:2] == ['storage', 'cp'] and '--if-generation-match=0' in a:
            assert '--account='+self.operator in a and '--impersonate-service-account='+g.WRITER in a
            self.uploads += 1
            path, uri = Path(a[2]), a[3]
            name = uri.split('gs://'+g.BUCKET+'/')[1]
            assert name not in self.objects
            self.objects[name] = (100+self.uploads, path.read_bytes())
            if self.fault == 'upload_uncertain':
                raise Refused('FICTIONAL lost response after durable object creation')
            return b''
        if a[:2] == ['storage', 'cp'] and '--no-clobber' in a:
            assert '--account='+self.reader in a and not any('impersonate' in arg for arg in a)
            self.downloads += 1
            name, version = a[2].split('gs://'+g.BUCKET+'/')[1].rsplit('#', 1)
            generation, raw = self.objects[name]
            assert version == str(generation)
            if self.fault == 'download_corrupt':
                raw = raw[:-1]+bytes([raw[-1]^1])
            c.save(Path(a[3]), raw)
            return b''
        raise AssertionError('unreviewed fake SDK command: '+repr(a[:4]))


class NativeCoordinatorTests(unittest.TestCase):
    fixture_password = b'FICTIONAL-COORDINATOR-NOT-OWNER-SECRET\n'
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix='b1c-', dir='/private/tmp')
        cls.base = Path(cls.temp.name)
        cls.data = cls.base/'source'
        cls.sock = cls.base/'s'
        cls.sock.mkdir(mode=0o700)
        cls.started = False
        try:
            probe = socket.socket(socket.AF_INET6)
            probe.bind(('::1', 65437))
            probe.close()
            for name, cn, extension in [('server', 'localhost', ['-addext', 'subjectAltName=DNS:localhost']),
                                         ('recipient', 'FICTIONAL-B1-RECIPIENT', [])]:
                encryption = ['-noenc'] if name == 'server' else ['-cipher', 'aes-256-cbc', '-passout', 'stdin']
                fixture_command([SSL, 'req', '-new', '-x509', '-newkey', 'rsa:3072', *encryption, '-sha256', '-days', '1',
                                 '-subj', '/CN='+cn, *extension, '-keyout', str(cls.base/(name+'.key')),
                                 '-out', str(cls.base/(name+'.crt'))], cls.fixture_password if name == 'recipient' else None)
                (cls.base/(name+'.key')).chmod(0o600)
            fixture_command([str(PG/'initdb'), '-D', str(cls.data), '-U', 'fixture_admin',
                             '--auth-local=trust', '--auth-host=trust', '--encoding=UTF8', '--locale=C'])
            args = "-c listen_addresses='::1' -c port=65437 -c unix_socket_directories='"+str(cls.sock)+"' -c ssl=on -c ssl_cert_file='"+str(cls.base/'server.crt')+"' -c ssl_key_file='"+str(cls.base/'server.key')+"' -c log_min_error_statement=panic"
            fixture_command([str(PG/'pg_ctl'), '-D', str(cls.data), '-l', str(cls.base/'source.log'), '-w', '-t', '10', '-o', args, 'start'])
            cls.started = True
            cls.passfile = cls.base/'empty.pgpass'
            cls.passfile.write_bytes(b'')
            cls.passfile.chmod(0o600)
            initial = "CREATE ROLE postgres LOGIN INHERIT NOSUPERUSER CREATEDB CREATEROLE REPLICATION BYPASSRLS; CREATE ROLE anon NOLOGIN; CREATE ROLE authenticated NOLOGIN; CREATE ROLE service_role NOLOGIN; GRANT CREATE ON DATABASE postgres TO postgres; SET ROLE postgres;\n"
            initial += '\n'.join((c.ROOT/'backend/migrations'/f).read_text() for f in ('0001_initial_planning.sql', '0002_private_saved_plans.sql'))
            initial += """
INSERT INTO whereto.plans(id,original_request,data_mode,access_hash) VALUES('00000000-0000-4000-8000-000000000001','FICTIONAL ONLY','mock',repeat('a',64));
INSERT INTO whereto.plan_constraints(plan_id,outing_date,location_text,activities) VALUES('00000000-0000-4000-8000-000000000001','2030-01-01','FICTIONAL',ARRAY['coffee']);
INSERT INTO whereto.generated_itineraries(id,plan_id,option_position,candidate_id,feasibility) VALUES('00000000-0000-4000-8000-000000000002','00000000-0000-4000-8000-000000000001',0,'FICTIONAL','provisional');
INSERT INTO whereto.itinerary_stops(id,itinerary_id,position,activity) VALUES('00000000-0000-4000-8000-000000000003','00000000-0000-4000-8000-000000000002',0,'coffee');
INSERT INTO whereto.source_metadata(id,stop_id,reference_kind,provider,external_id,evidence_status) VALUES('00000000-0000-4000-8000-000000000004','00000000-0000-4000-8000-000000000003','venue','mock','FICTIONAL','fictional');
INSERT INTO whereto.schema_migrations(version,checksum) VALUES('FICTIONAL',repeat('f',64));
"""
            cls.admin(initial)
            cls.env = {'PGHOST': 'localhost', 'PGHOSTADDR': '::1', 'PGPORT': '65437', 'PGDATABASE': 'postgres',
                       'PGUSER': 'postgres', 'PGSSLMODE': 'verify-full', 'PGSSLROOTCERT': str(cls.base/'server.crt'),
                       'PGCONNECT_TIMEOUT': '2', 'PGOPTIONS': '-c default_transaction_read_only=on -c statement_timeout=1500 -c lock_timeout=250',
                       'PGPASSFILE': str(cls.passfile)}
            setup = subprocess.run([str(PG/'psql'), '-X', '-qAt', '--no-password', '-v', 'ON_ERROR_STOP=1', '-f', '-'],
                                   input=(c.ROOT/'deployment/sql/b1-application-baseline-readonly-v2.sql').read_bytes(),
                                   env=cls.env, capture_output=True, timeout=20)
            if setup.returncode:
                raise RuntimeError('FICTIONAL setup baseline: '+setup.stderr.decode(errors='replace'))
            raw = setup.stdout
            rows = [json.loads(line) for line in raw.splitlines()]
            cls.schema = next(r['sha256'] for r in rows if r['fact'] == 'schema_fingerprint')
            cls.server_version = next(r['source_version'] for r in rows if r['fact'] == 'database')
            cls.raw_baseline = raw
        except BaseException:
            if cls.started:
                fixture_command([str(PG/'pg_ctl'), '-D', str(cls.data), '-m', 'immediate', '-w', 'stop'])
            cls.temp.cleanup()
            raise

    @classmethod
    def admin(cls, sql):
        r = subprocess.run([str(PG/'psql'), '-X', '-qAt', '-v', 'ON_ERROR_STOP=1', '-h', str(cls.sock),
                            '-p', '65437', '-U', 'fixture_admin', '-d', 'postgres', '-f', '-'], input=sql.encode(),
                           env={'LC_ALL': 'C', 'PGPASSFILE': str(cls.passfile)}, capture_output=True, timeout=20)
        if r.returncode:
            raise RuntimeError('FICTIONAL fixture SQL failed: '+r.stderr.decode(errors='replace')[:1200])
        return r.stdout

    @classmethod
    def tearDownClass(cls):
        if cls.started:
            fixture_command([str(PG/'pg_ctl'), '-D', str(cls.data), '-m', 'immediate', '-w', '-t', '10', 'stop'])
            cls.started = False
        cls.temp.cleanup()

    def setUp(self):
        self.case = tempfile.TemporaryDirectory(prefix='case-', dir=self.base)
        root = Path(self.case.name)
        for name in ('l', 'w', 'o', 'r'):
            (root/name).mkdir(mode=0o700)
        pub = fixture_command([SSL, 'x509', '-in', str(self.base/'recipient.crt'), '-pubkey', '-noout'])
        spki = fixture_command([SSL, 'pkey', '-pubin', '-outform', 'DER'], pub)
        self.m = {'version': 'B1-once-v1', 'authorization': 'ONE_B1', 'environment': 'FICTIONAL_NATIVE_PG17',
                  'runId': 'fictional-b1-once', 'ledger': str(root/'l'), 'workParent': str(root/'w'),
                  'offProjectParent': str(root/'o'), 'receiptParent': str(root/'r'),
                  'certificate': str(self.base/'recipient.crt'), 'certificateSHA256': c.digest((self.base/'recipient.crt').read_bytes()),
                  'publicSPKISHA256': c.digest(spki), 'ownerPrivateKeyPath': str(self.base/'recipient.key'),
                  'tables': list(c.TABLES), 'maxBytes': g.MAX_GENERATION, 'maxSessions': 3, 'sourceSeconds': 60,
                  'writer': g.WRITER, 'writerUniqueId': '117686501656341931271',
                  'source': {'hostSHA256': c.digest(b'localhost'), 'hostname': 'localhost', 'selectedIPv6': '::1',
                             'emptyPassfile': str(self.passfile), 'caSHA256': c.digest((self.base/'server.crt').read_bytes()),
                             'serverVersion': self.server_version, 'schemaSHA256': self.schema},
                  'sources': {f: c.digest((c.ROOT/f).read_bytes()) for f in c.SOURCE_FILES},
                  'tools': {str(p): c.digest(Path(p).read_bytes()) for p in [*(PG/t for t in ('psql', 'pg_dump', 'pg_restore', 'initdb', 'pg_ctl', 'postgres')), SSL, sys.executable]},
                  'enrollment': {key: 'FICTIONAL-'+key for key in ('custodianRef', 'passphraseRecoveryRef', 'offProjectRef', 'trustedReceiptRef', 'quietWindowRef', 'budgetRef', 'operatorApprovalRef')}}
        self.m['enrollment'].update(reader='FICTIONAL-reader@fictional.invalid', writerOperator='FICTIONAL-writer@fictional.invalid',
                                     keyRecoveryCopyConfirmed=True, readerAccessVerified=True, offProjectIndependentConfirmed=True, fileVaultConfirmed=True)
        self.fake = FakeGcloud(self.m['enrollment']['writerOperator'], self.m['enrollment']['reader'])
        self.addCleanup(self.case.cleanup)

    def coordinator(self, **kwargs):
        source = PostgreSQL(self.env, self.m)
        return c.Coordinator(self.m, c.digest(c.canonical(self.m)), source,
                             GCS(self.fake.operator, self.fake.reader, runner=self.fake), **kwargs)

    def decrypt_owner_fixture(self, co):
        # Real handoff script, encrypted FICTIONAL key and synthetic password, fixture PTY only.
        master, slave = pty.openpty()
        p = None
        try:
            p = subprocess.Popen(['/bin/bash', str(co.work/'OWNER-DECRYPT-ONLY.sh'), '--owner-decrypt-approved'],
                                 stdin=slave, stdout=slave, stderr=slave, env={'LC_ALL': 'C'}, start_new_session=True)
            output = b''
            prompts = 0
            end = time.monotonic()+20
            while p.poll() is None:
                self.assertLess(time.monotonic(), end, 'fictional owner handshake timeout')
                if select.select([master], [], [], .05)[0]:
                    output += os.read(master, 8192)
                    self.assertLess(len(output), 32768)
                    count = len(__import__('re').findall(rb'Enter pass ?phrase for [^\r\n]*:', output))
                    while prompts < count:
                        self.assertLess(prompts, 4, 'no fictional private-key retry')
                        os.write(master, self.fixture_password)
                        prompts += 1
            while select.select([master], [], [], 0)[0]:
                chunk = os.read(master, 8192)
                if not chunk:
                    break
                output += chunk
            self.assertEqual(p.wait(), 0, 'fictional owner script failed')
            self.assertEqual(prompts, 4)
            self.assertNotIn(self.fixture_password.strip(), output, 'fictional password echo detected')
            self.assertIn(b'PASS:', output)
        finally:
            if p is not None and p.poll() is None:
                os.killpg(p.pid, signal.SIGKILL)
                p.wait()
            os.close(master)
            if slave is not None:
                os.close(slave)

    def test_complete_native_TLS_CMS_GCS_owner_restore_offproject(self):
        co = self.coordinator()
        receipt = co.export()
        self.assertEqual(co.sessions, 3)
        self.assertEqual((self.fake.uploads, self.fake.downloads), (4, 4))
        self.assertEqual(set(receipt['artifacts']), set(g.FILES))
        self.decrypt_owner_fixture(co)
        restore = Restore(co.work/'restore')
        fresh = c.Coordinator.recovery_only(self.m, c.digest(c.canonical(self.m)))
        self.assertIsNone(fresh.source)
        result = fresh.recover(restore)
        self.assertEqual(result['status'], 'VERIFIED')
        self.assertEqual(result['environment'], 'FICTIONAL_NATIVE_PG17')
        self.assertFalse(restore.started)
        type(self).acceptance_summary = {'result': result, 'serverVersion': self.server_version,
                                        'schemaSHA256': self.schema, 'hiddenSyntheticPrompts': 4,
                                        'uploads': self.fake.uploads, 'downloads': self.fake.downloads,
                                        'actualCloudOperations': 0, 'genuineKeyAccesses': 0}
        outside = Path(self.m['offProjectParent'])/self.m['runId']
        for name in g.FILES:
            self.assertEqual(c.digest((outside/name).read_bytes()), receipt['artifacts'][name]['ciphertextSHA256'])
        # The owner script itself is consumed; even a legitimate Terminal cannot repeat key loads.
        master, slave = pty.openpty()
        try:
            again = subprocess.run(['/bin/bash', str(co.work/'OWNER-DECRYPT-ONLY.sh'), '--owner-decrypt-approved'],
                                   stdin=slave, stdout=slave, stderr=slave, timeout=10, env={'LC_ALL':'C'})
            self.assertNotEqual(again.returncode, 0)
        finally:
            os.close(master); os.close(slave)
        before_calls = len(self.fake.calls)
        with self.assertRaises(Refused):
            self.coordinator().export()
        with self.assertRaises(Refused):
            co.recover(Restore(co.work/'never-start'))
        self.assertEqual(len(self.fake.calls), before_calls)

    def test_uncertain_upload_is_consumed_and_never_replayed(self):
        self.fake.fault = 'upload_uncertain'
        co = self.coordinator()
        with self.assertRaises(Refused):
            co.export()
        self.assertEqual(self.fake.uploads, 1)
        calls = len(self.fake.calls)
        with self.assertRaises(Refused):
            self.coordinator().export()
        self.assertEqual(len(self.fake.calls), calls)
        self.assertEqual(len(self.fake.objects), 1)

    def test_corrupt_download_stops_and_no_owner_handoff(self):
        self.fake.fault = 'download_corrupt'
        co = self.coordinator()
        with self.assertRaises(Refused):
            co.export()
        self.assertEqual((self.fake.uploads, self.fake.downloads), (4, 1))
        self.assertFalse((co.work/'OWNER-DECRYPT-ONLY.sh').exists())

    def test_wrong_server_metadata_stops_before_download(self):
        self.fake.fault = 'metadata'
        with self.assertRaises(Refused):
            self.coordinator().export()
        self.assertEqual((self.fake.uploads, self.fake.downloads), (1, 0))

    def test_IAM_drift_stops_before_source(self):
        self.fake.fault = 'IAM'
        co = self.coordinator()
        with self.assertRaises(Refused):
            co.export()
        self.assertEqual(co.sessions, 0)

    def test_missing_real_gates_never_default_to_fixture_success(self):
        for key in ('custodianRef', 'readerAccessVerified', 'offProjectIndependentConfirmed', 'passphraseRecoveryRef'):
            m = deepcopy(self.m)
            m['enrollment'][key] = None
            with self.assertRaises(Refused):
                c.validate_manifest(m, c.digest(c.canonical(m)))
        m = deepcopy(self.m)
        m['enrollment']['reader'] = m['enrollment']['writerOperator']
        with self.assertRaises(Refused):
            c.validate_manifest(m, c.digest(c.canonical(m)))
        m = deepcopy(self.m)
        m['environment'] = 'live'
        with self.assertRaises(Refused):
            c.validate_manifest(m, c.digest(c.canonical(m)))

    def test_size_and_manifest_and_source_pin_changes_refused(self):
        for key, value in [('maxBytes', g.MAX_GENERATION+1), ('sourceSeconds', 61), ('maxSessions', 4)]:
            m = deepcopy(self.m); m[key] = value
            with self.assertRaises(Refused):
                c.validate_manifest(m, c.digest(c.canonical(m)))
        with self.assertRaises(Refused):
            c.validate_manifest(self.m, '0'*64)
        m = deepcopy(self.m); m['sources']['deployment/b1_pipeline.py'] = '0'*64
        with self.assertRaises(Refused):
            c.validate_manifest(m, c.digest(c.canonical(m)))

    def test_aggregate_budget_aborts_without_any_upload(self):
        self.m['maxBytes'] = 1500
        co = self.coordinator()
        with self.assertRaises(Refused):
            co.export()
        self.assertEqual(self.fake.uploads, 0)

    def test_shared_deadline_not_reset_between_stages(self):
        now = [100.0]
        co = self.coordinator(clock=lambda: now[0])
        real = co.source.baseline
        def elapsed(remaining):
            raw = real(remaining)
            now[0] += 61
            return raw
        co.source.baseline = elapsed
        with self.assertRaises(Refused):
            co.export()
        self.assertEqual(co.sessions, 1)
        self.assertEqual(self.fake.uploads, 0)

    def test_bad_CA_or_transport_no_fallback(self):
        self.m['source']['caSHA256'] = c.digest((self.base/'recipient.crt').read_bytes())
        env = dict(self.env, PGSSLROOTCERT=str(self.base/'recipient.crt'))
        source = PostgreSQL(env, self.m)
        co = c.Coordinator(self.m, c.digest(c.canonical(self.m)), source,
                           GCS(self.fake.operator, self.fake.reader, runner=self.fake))
        with self.assertRaises(Refused):
            co.export()
        self.assertEqual(co.sessions, 1)
        self.assertEqual(self.fake.uploads, 0)

    def test_owner_authentication_gate_no_automatic_key_loading(self):
        co = self.coordinator(); co.export()
        r = subprocess.run(['/bin/bash', str(co.work/'OWNER-DECRYPT-ONLY.sh'), '--owner-decrypt-approved'],
                           stdin=subprocess.DEVNULL, capture_output=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse((co.work/'owner-decrypt.intent').exists())
        with self.assertRaises(Refused):
            co.recover(Restore(co.work/'must-not-start'))
        self.assertFalse((co.work/'must-not-start').exists())

    def test_recovery_plaintext_corruption_burns_recovery(self):
        co = self.coordinator(); co.export(); self.decrypt_owner_fixture(co)
        p = co.work/'plaintext'/'before.json'
        p.write_bytes(b'corrupt fictional baseline')
        with self.assertRaises(Refused):
            co.recover(Restore(co.work/'must-not-start'))
        self.assertFalse((co.work/'must-not-start').exists())
        with self.assertRaises(Refused):
            co.recover(Restore(co.work/'must-not-start'))

    def test_shared_deadline_accumulates_before_dump(self):
        now = [0.0]
        co = self.coordinator(clock=lambda: now[0])
        real = co.source.baseline
        dump = co.source.dump_argv
        def before(seconds):
            result = real(seconds)
            now[0] += 31
            return result
        def too_late():
            now[0] += 31
            return dump()
        co.source.baseline = before
        co.source.dump_argv = too_late
        with self.assertRaises(Refused):
            co.export()
        self.assertEqual(co.sessions, 2)
        self.assertEqual(self.fake.uploads, 0)

    def test_unsupported_native_locale_stops_before_dump(self):
        co = self.coordinator()
        real = co.source.baseline
        def wrong_locale(seconds):
            rows = [json.loads(line) for line in real(seconds).splitlines()]
            db = next(r for r in rows if r['fact']=='database')
            db['collate'] = db['ctype'] = 'FICTIONAL_UNAVAILABLE_LOCALE'
            return b'\n'.join(c.canonical(r) for r in rows)
        co.source.baseline = wrong_locale
        with self.assertRaises(Refused):
            co.export()
        self.assertEqual(co.sessions, 1)
        self.assertEqual(self.fake.uploads, 0)

    def test_three_ciphertexts_fit_but_receipt_exceeds_aggregate(self):
        source = PostgreSQL(self.env, self.m)
        before = source.baseline(10)
        dump = subprocess.run(source.dump_argv(), env=source.env, capture_output=True, check=True, timeout=10).stdout
        from deployment.b1_coordinator_io import encrypt_argv
        size = lambda raw: len(command(encrypt_argv(self.m['certificate']), data=raw, limit=g.MAX_GENERATION))
        self.m['maxBytes'] = 2*size(before)+size(dump)+100
        co = self.coordinator()
        with self.assertRaises(Refused):
            co.export()
        self.assertEqual(co.sessions, 3)
        self.assertEqual(self.fake.uploads, 0)
        self.assertTrue(all((co.work/name).exists() for name in g.FILES[:3]))
        self.assertFalse((co.work/g.FILES[3]).exists())

    def test_before_baseline_scope_security_and_transport_mutations(self):
        # Each separately consumed fictional scope must stop before dump/upload.
        for index, kind in enumerate(('table', 'RLS', 'dependency', 'grant', 'TLS', 'financial')):
            self.m['runId'] = 'fictional-baseline-'+str(index)
            co = self.coordinator()
            real = co.source.baseline
            def bad(seconds):
                rows = [json.loads(line) for line in real(seconds).splitlines()]
                if kind == 'table':
                    next(r for r in rows if r['fact']=='table')['name'] = 'not_approved'
                elif kind == 'RLS':
                    row = next(r for r in rows if r['fact']=='coverage')
                    next(r for r in row['relations'] if r[1]=='r')[3] = False
                elif kind == 'dependency':
                    next(r for r in rows if r['fact']=='external_dependencies')['dependencies'] = [{'schema':'public','identity':'FICTIONAL'}]
                elif kind == 'grant':
                    next(r for r in rows if r['fact']=='schema_fingerprint')['sha256'] = '0'*64
                elif kind == 'TLS':
                    next(r for r in rows if r['fact']=='transport')['ssl'] = False
                else:
                    next(r for r in rows if r['fact']=='coverage')['additional_financial_schemas'] = 1
                return b'\n'.join(c.canonical(r) for r in rows)
            co.source.baseline = bad
            with self.assertRaises(Refused):
                co.export()
            self.assertEqual(co.sessions, 1)
            self.assertEqual(self.fake.uploads, 0)

    def test_after_baseline_drift_stops_release(self):
        co = self.coordinator()
        real = co.source.baseline
        calls = [0]
        def drift(seconds):
            calls[0] += 1
            raw = real(seconds)
            if calls[0] == 2:
                rows = [json.loads(line) for line in raw.splitlines()]
                next(r for r in rows if r['fact']=='table')['count'] += 1
                return b'\n'.join(c.canonical(r) for r in rows)
            return raw
        co.source.baseline = drift
        with self.assertRaises(Refused):
            co.export()
        self.assertEqual(co.sessions, 3)
        self.assertEqual(self.fake.uploads, 0)

    def test_abrupt_process_exit_leaves_consumed_source_intent(self):
        path = Path(self.m['ledger'])/'FICTIONAL-manifest.json'
        c.save(path, c.canonical(self.m))
        code = """import json,os,sys
from pathlib import Path
from deployment.test_b1_coordinator import FakeGcloud
from deployment.b1_coordinator_io import PostgreSQL,GCS
from deployment import b1_coordinator as c
m=json.loads(Path(sys.argv[1]).read_bytes())
f=FakeGcloud(m['enrollment']['writerOperator'],m['enrollment']['reader'])
s=PostgreSQL(json.loads(sys.argv[2]),m)
s.baseline=lambda seconds: os._exit(73)
co=c.Coordinator(m,c.digest(c.canonical(m)),s,GCS(f.operator,f.reader,runner=f))
co.export()
"""
        # Environment here is fictional TLS/trust configuration and contains no secret.
        child = subprocess.run([sys.executable, '-B', '-c', code, str(path), json.dumps(self.env)], capture_output=True, timeout=20)
        self.assertEqual(child.returncode, 73)
        journal = Path(self.m['ledger'])/(self.m['runId']+'.export')
        events = [json.loads(line) for line in journal.read_bytes().splitlines()]
        self.assertEqual(events[-1]['event'], 'SOURCE_INTENT')
        with self.assertRaises(Refused):
            self.coordinator().export()
        self.assertFalse(self.fake.calls)

    def test_fresh_recovery_process_and_actual_corruption_detection(self):
        for mode in ('data', 'grant', 'RLS', 'dependency'):
            self.m['runId'] = 'fictional-corruption-'+mode.lower()
            co = self.coordinator(); co.export(); self.decrypt_owner_fixture(co)
            fresh = c.Coordinator.recovery_only(self.m, c.digest(c.canonical(self.m)))
            self.assertIsNone(fresh.source)
            class ChangedRestore(Restore):
                def restore(self, archive, database):
                    super().restore(archive, database)
                    sql = {'data': "UPDATE whereto.plans SET original_request='FICTIONAL ALTERED';",
                           'grant': 'GRANT SELECT ON whereto.schema_migrations TO whereto_plan_runtime;',
                           'RLS': 'ALTER TABLE whereto.plans NO FORCE ROW LEVEL SECURITY;',
                           'dependency': 'CREATE TABLE whereto.unapproved_test(id integer);'}[mode]
                    self.sql(sql)
                    return self.sql((c.ROOT/'deployment/sql/b1-application-baseline-readonly-v2.sql').read_text(), user='postgres')
            target = ChangedRestore(co.work/'restore')
            with self.assertRaises(Refused):
                fresh.recover(target)
            self.assertFalse(target.started)
            self.assertFalse((Path(self.m['offProjectParent'])/self.m['runId']).exists())
            with self.assertRaises(Refused):
                fresh.recover(Restore(co.work/'no-retry'))

    def test_explicit_protected_loader_only_fictional_configuration(self):
        path = Path(self.m['ledger'])/'FICTIONAL-operator.env'
        raw = ('WHERETO_DB_HOST=fictional.pooler.supabase.com\nWHERETO_DB_NAME=postgres\n'
               'WHERETO_DB_PORT=5432\nWHERETO_DB_USER=postgres.fictional\n'
               'WHERETO_DB_PASSWORD=FICTIONAL-NOT-OWNER-SECRET\n'
               'WHERETO_DB_SSLROOTCERT='+str(self.base/'server.crt')+'\n').encode()
        c.save(path, raw)
        self.m.update(operatorConfig=str(path), operatorConfigSHA256=c.digest(raw))
        environment = c.load_source_environment(self.m)
        self.assertEqual(environment['PGHOST'], 'localhost')
        self.assertEqual(environment['PGHOSTADDR'], '::1')
        self.assertEqual(environment['PGUSER'], 'postgres')
        self.assertEqual(environment['PGSSLMODE'], 'verify-full')
        self.m['operatorConfigSHA256'] = '0'*64
        with self.assertRaises(Refused):
            c.load_source_environment(self.m)

    def test_changed_source_environment_and_extra_settings_refused(self):
        for key, value in [('PGSSLMODE','prefer'),('PGHOSTADDR','127.0.0.1'),('PGPORT','65438'),
                           ('PGHOST','localhost,elsewhere'),('PGOPTIONS','-c statement_timeout=0'),
                           ('PGPASSFILE','/dev/null'),('PGSERVICE','unexpected')]:
            source = PostgreSQL(self.env, self.m)
            source.env[key] = value
            with self.assertRaises((Refused, ValueError)):
                source.baseline(10)

    def test_cli_rejects_fixture_or_incomplete_manifest_without_operations(self):
        path = Path(self.m['ledger'])/'FICTIONAL-cli.json'
        c.save(path, c.canonical(self.m))
        result = subprocess.run([sys.executable, '-B', '-m', 'deployment.b1_coordinator', 'export',
                                 '--manifest', str(path), '--approved-manifest-sha256', c.digest(c.canonical(self.m))],
                                capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 78)
        self.assertFalse((Path(self.m['ledger'])/(self.m['runId']+'.export')).exists())
        self.assertNotIn(b'FICTIONAL-NOT-OWNER-SECRET', result.stderr)

    def test_archive_rejects_extra_empty_table_duplicate_data_or_external_SQL(self):
        from deployment.b1_coordinator_io import validate_archive_listing
        valid = '1;  1  1 SCHEMA - whereto postgres\n'
        valid += ''.join('2; 2 2 TABLE whereto '+name+' postgres\n3; 3 3 TABLE DATA whereto '+name+' postgres\n' for name in c.TABLES)
        valid += '4; 2606 16485 FK CONSTRAINT whereto generated_itineraries generated_itineraries_plan_id_fkey postgres\n'
        validate_archive_listing(valid)
        for extra in ('4; 4 4 TABLE whereto unapproved_empty postgres\n',
                      '4; 4 4 TABLE DATA whereto plans postgres\n',
                      '4; 4 4 FUNCTION whereto unapproved() postgres\n',
                      '4; 4 4 TABLE DATA public plans postgres\n'):
            with self.assertRaises(Refused):
                validate_archive_listing(valid+extra)

    def test_command_timeout_output_and_stderr_are_fail_closed(self):
        for code, seconds, limit in [("import time;time.sleep(30)",.05,100),
                                      ("print('x'*10000)",2,100),
                                      ("import sys;print('FICTIONAL WARNING',file=sys.stderr)",2,100)]:
            with self.assertRaises(Refused):
                command([sys.executable, '-B', '-c', code], seconds=seconds, limit=limit)

    def test_download_generation_and_capacity_have_no_fallback(self):
        port = GCS(self.fake.operator, self.fake.reader, runner=self.fake)
        with self.assertRaises(Refused):
            port.upload(Path('/not-used'), 'fictional-not-used')
        self.fake.objects['b1/fictional-existing/application.dump.cms'] = (123, b'FICTIONAL')
        port.preflight(self.m)
        identity = g.object_receipt({'bucket':g.BUCKET,'name':'b1/fictional-existing/application.dump.cms',
                                    'generation':'999','size':'9'},'b1/fictional-existing/application.dump.cms',9)
        with self.assertRaises(AssertionError):
            port.download(identity, Path(self.m['workParent'])/'not-created.cms')
        self.assertEqual(self.fake.downloads, 1)
        self.assertFalse((Path(self.m['workParent'])/'not-created.cms').exists())

    def test_handoff_script_and_offproject_receipt_tamper_cannot_resume(self):
        co = self.coordinator(); co.export(); self.decrypt_owner_fixture(co)
        receipt = Path(self.m['receiptParent'])/self.m['runId']/'trusted-receipt.json'
        receipt.write_bytes(b'FICTIONAL altered receipt')
        target = Restore(co.work/'no-restore')
        with self.assertRaises(Refused):
            c.Coordinator.recovery_only(self.m,c.digest(c.canonical(self.m))).recover(target)
        self.assertFalse(target.root.exists())
        with self.assertRaises(Refused):
            co.recover(target)


if __name__ == '__main__':
    unittest.main(verbosity=2)
