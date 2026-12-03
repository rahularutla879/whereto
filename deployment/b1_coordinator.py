"""Once-only B1 orchestration. Import is inert; no CLI or private-key reader.

Export and recovery are distinct consumed phases. The later real operator must
explicitly approve a complete source-bound manifest. Fixtures use real PG/CMS
with explicitly fictional principals; they never fill the genuine enrollment.
"""
from pathlib import Path
import hashlib
import json
import os
import re
import shlex
import stat
import sys
import time
from deployment import b1_gcs as g
from deployment.b1_pipeline import stream
from deployment.b1_coordinator_io import ROOT, PG, SSL, Refused, command, encrypt_argv, PostgreSQL, GCS, Restore

TABLES = ('generated_itineraries', 'itinerary_stops', 'plan_constraints', 'plans', 'schema_migrations', 'source_metadata')
FILES = g.FILES
SOURCE_FILES = ('deployment/b1_coordinator.py', 'deployment/b1_coordinator_io.py',
                'deployment/b1_encrypt_capped.py', 'deployment/b1_pipeline.py', 'deployment/b1_gcs.py',
                'deployment/b1_gcs_writer.py', 'deployment/sql/b1-application-baseline-readonly-v2.sql',
                'deployment/sql/b1-fixture-roles-v1.sql', 'backend/migrations/0001_initial_planning.sql',
                'backend/migrations/0002_private_saved_plans.sql',
                'deployment/cloud-run/b1-gcs-G1-verification-complete-v1.json',
                'deployment/cloud-run/b1-G2-writer-enrollment-complete-v1.json',
                'deployment/cloud-run/b1-owner-key-fictional-test-complete-v1.json',
                'deployment/cloud-run/b1-final-nonproduction-verification-v1.json', 'backend/dev_start.py')
ROLE_FLAGS = {'postgres': (False, True, True, True, True, True, True),
              'whereto_plan_runtime': (False, False, False, False, True, False, False)}
FLAG_NAMES = ('rolsuper', 'rolinherit', 'rolcreaterole', 'rolcreatedb', 'rolcanlogin', 'rolreplication', 'rolbypassrls')


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def require(condition, label):
    if not condition:
        raise Refused(label)


def private_dir(path):
    path = Path(path)
    require(path.is_absolute() and path.resolve() == path, 'canonical_absolute_directory')
    s = path.lstat()
    require(stat.S_ISDIR(s.st_mode) and s.st_uid == os.getuid() and stat.S_IMODE(s.st_mode) == 0o700,
            'private_directory')
    acl = command(['/bin/ls', '-lde', str(path)])
    require(len(acl.splitlines()) == 1 and b'+' not in acl.split()[0], 'directory_ACL')
    return path


def private_bytes(path, limit=g.MAX_GENERATION):
    path = Path(path)
    try:
        s = path.lstat()
    except OSError:
        raise Refused('private_file_unavailable') from None
    require(stat.S_ISREG(s.st_mode) and s.st_uid == os.getuid() and stat.S_IMODE(s.st_mode) == 0o600
            and s.st_nlink == 1 and 0 < s.st_size <= limit, 'private_file')
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, 'rb') as f:
        current = os.fstat(f.fileno())
        require((s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns) ==
                (current.st_dev, current.st_ino, current.st_size, current.st_mtime_ns), 'file_changed')
        raw = f.read(limit+1)
    require(len(raw) == s.st_size, 'file_size_changed')
    return raw


def save(path, raw):
    path = Path(path)
    private_dir(path.parent)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'wb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    fd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def strict_json(raw):
    def pairs(items):
        value = {}
        for key, item in items:
            require(key not in value, 'duplicate_JSON_key')
            value[key] = item
        return value
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=lambda _: (_ for _ in ()).throw(Refused('nonfinite_JSON')))


def baseline(raw, *, source, expected_schema):
    rows = [strict_json(line) for line in raw.splitlines() if line.strip()]
    facts = {}
    tables = {}
    for row in rows:
        require(type(row) is dict and 'fact' in row, 'baseline_shape')
        if row['fact'] == 'table':
            name = row.get('name')
            require(name in TABLES and name not in tables, 'table_scope')
            require(type(row.get('count')) is int and row['count'] >= 0 and re.fullmatch('[0-9a-f]{64}', row.get('sha256', '')), 'table_digest')
            tables[name] = row
        else:
            require(row['fact'] not in facts, 'duplicate_baseline_fact')
            facts[row['fact']] = row
    expected = {'database', 'application_roles', 'role_membership_metadata', 'coverage', 'external_dependencies', 'schema_fingerprint'}
    require(set(facts) == expected | ({'transport'} if source else set()) and set(tables) == set(TABLES), 'baseline_facts')
    coverage = facts['coverage']
    require(coverage.get('schema') == 'whereto' and coverage.get('owner') == 'postgres'
            and coverage.get('application_routine_count') == 0 and coverage.get('custom_nonrow_types') == 0
            and coverage.get('additional_financial_schemas') == 0, 'schema_scope')
    relations = coverage.get('relations', [])
    require(len(relations) == 19 and len({r[0] for r in relations}) == 19, 'relation_count')
    require(sorted(r[0] for r in relations if r[1] == 'r') == sorted(TABLES), 'relation_scope')
    require(sum(r[1] == 'i' for r in relations) == 13 and all(r[1] in ('r', 'i') for r in relations), 'unexpected_relation')
    require(all(r[2:] == [True, True] for r in relations if r[1] == 'r'), 'forced_RLS')
    require(facts['external_dependencies'].get('dependencies') == [], 'external_dependency')
    require(facts['schema_fingerprint'].get('sha256') == expected_schema, 'schema_identity')
    roles = facts['application_roles'].get('roles', [])
    require({r['rolname'] for r in roles} == set(ROLE_FLAGS) and len(roles) == 2, 'role_scope')
    for role in roles:
        require(tuple(role[k] for k in FLAG_NAMES) == ROLE_FLAGS[role['rolname']]
                and role['rolconnlimit'] == -1 and role['rolvaliduntil'] is None, 'role_attributes')
    db = facts['database']
    require(db.get('encoding') == 'UTF8' and db.get('locale_provider') == 'c'
            and db.get('collate') == db.get('ctype'), 'source_locale')
    return {'facts': facts, 'tables': tables}


def comparable(value):
    return canonical({'facts': {k: v for k, v in value['facts'].items()
                               if k not in ('database', 'transport', 'role_membership_metadata')},
                      'tables': value['tables']})


def validate_manifest(m, approved_hash):
    require(digest(canonical(m)) == approved_hash, 'approved_manifest_hash')
    require(m.get('version') == 'B1-once-v1' and m.get('authorization') == 'ONE_B1', 'explicit_authorization')
    require(m.get('environment') in ('live', 'FICTIONAL_NATIVE_PG17'), 'environment')
    fixture = m['environment'] == 'FICTIONAL_NATIVE_PG17'
    if fixture:
        require(Path(m['certificate']).resolve().is_relative_to('/private/tmp')
                and Path(m['ownerPrivateKeyPath']).resolve().is_relative_to('/private/tmp'), 'fictional_keys_only')
    else:
        require(m['certificate'] == '/Users/rahularutla/.whereto-backup-v1/recipient.pem'
                and m['ownerPrivateKeyPath'] == '/Users/rahularutla/.whereto-backup-v1/recovery.pem', 'enrolled_key_paths')
    require(re.fullmatch('[a-z0-9][a-z0-9-]{7,63}', m.get('runId', '')), 'run_identity')
    enrollment = m['enrollment']
    for key in ('custodianRef', 'passphraseRecoveryRef', 'offProjectRef', 'trustedReceiptRef',
                'reader', 'writerOperator', 'quietWindowRef', 'budgetRef', 'operatorApprovalRef'):
        require(type(enrollment.get(key)) is str and bool(enrollment[key].strip()), 'missing_'+key)
        if fixture:
            require(enrollment[key].startswith('FICTIONAL'), 'unmarked_fixture_identity')
        else:
            require('FICTIONAL' not in enrollment[key] and 'placeholder' not in enrollment[key].lower(), 'unreal_enrollment')
    require(enrollment['reader'] != enrollment['writerOperator'], 'independent_reader')
    for key in ('keyRecoveryCopyConfirmed', 'readerAccessVerified', 'offProjectIndependentConfirmed', 'fileVaultConfirmed'):
        require(enrollment.get(key) is True, 'missing_'+key)
    require(type(m['maxBytes']) is int and 0 < m['maxBytes'] <= g.MAX_GENERATION, 'size_ceiling')
    require(type(m['sourceSeconds']) in (int, float) and 0 < m['sourceSeconds'] <= 60, 'deadline_ceiling')
    require(m['maxSessions'] == 3 and m['tables'] == list(TABLES), 'fixed_source_scope')
    require(sys.version_info[:2] == (3, 12), 'verified_Python312')
    require(m['writer'] == g.WRITER and m['writerUniqueId'] == '117686501656341931271', 'writer_authority')
    require(set(m['sources']) == set(SOURCE_FILES), 'complete_source_identity')
    for file, pin in m['sources'].items():
        path = ROOT/file
        require(not path.is_symlink() and digest(path.read_bytes()) == pin, 'source_changed')
    require(set(m['tools']) == {str(PG/t) for t in ('psql', 'pg_dump', 'pg_restore', 'initdb', 'pg_ctl', 'postgres')} | {SSL, sys.executable}, 'complete_tool_identity')
    for file, pin in m['tools'].items():
        require(digest(Path(file).read_bytes()) == pin, 'tool_changed')
    certificate = Path(m['certificate'])
    require(certificate.is_absolute() and not certificate.is_symlink() and digest(certificate.read_bytes()) == m['certificateSHA256'], 'public_certificate_identity')
    pub = command([SSL, 'x509', '-in', str(certificate), '-pubkey', '-noout'])
    require(digest(command([SSL, 'pkey', '-pubin', '-outform', 'DER'], data=pub)) == m['publicSPKISHA256'], 'public_recipient')
    if not fixture:
        require(m['publicSPKISHA256'] == '41cf0205ea42cbbb4d781245f69dc88eb8e58fd47af2b7da0729c272f67683f1', 'owner_public_recipient')
        require(m['source']['hostSHA256'] == '72a140127a6601b143222466b23e60eaf3d95293a64bb1737e34662536576b51', 'live_host_pin')
        require(digest(('user:'+enrollment['writerOperator']).encode()) == '5fc5a2a624174781620bd545f290c505bbfe68cd955c55646c572672fb714897', 'writer_operator')
        verified = strict_json((ROOT/'deployment/cloud-run/b1-final-nonproduction-verification-v1.json').read_bytes())
        require(all(m['tools'][str(PG/name)] == verified['tools'][name]['sha256'] for name in verified['tools'])
                and m['tools'][SSL] == verified['certificate']['opensslSHA256'], 'previously_verified_tools')
        require(digest(Path('/opt/homebrew/bin/gcloud').read_bytes()) == m['gcloudSHA256'], 'SDK_source_identity')
    roots = [private_dir(m[key]) for key in ('ledger', 'workParent', 'offProjectParent', 'receiptParent')]
    require(len(set(roots)) == 4 and not any(a in b.parents for a in roots for b in roots if a != b), 'separate_custody_paths')


class Journal:
    def __init__(self, path, manifest_hash):
        self.path = Path(path)
        try:
            save(self.path, canonical({'event': 'CONSUMED', 'manifestSHA256': manifest_hash})+b'\n')
        except FileExistsError:
            raise Refused('authorization_consumed') from None

    def event(self, event, **values):
        fd = os.open(self.path, os.O_WRONLY | os.O_APPEND | os.O_NOFOLLOW)
        with os.fdopen(fd, 'ab') as f:
            f.write(canonical({'event': event, **values})+b'\n')
            f.flush()
            os.fsync(f.fileno())


class Coordinator:
    def __init__(self, manifest, approved_hash, source, cloud, *, clock=time.monotonic):
        validate_manifest(manifest, approved_hash)
        if manifest['environment'] == 'live':
            require(type(source) is PostgreSQL and type(cloud) is GCS, 'live_adapters_required')
            require(cloud.runner is command, 'live_command_runner')
            require(cloud.operator == manifest['enrollment']['writerOperator']
                    and cloud.reader == manifest['enrollment']['reader'], 'enrolled_cloud_accounts')
        self.m = strict_json(canonical(manifest))
        self.hash = approved_hash
        self.source = source
        self.cloud = cloud
        self.clock = clock
        self.work = Path(self.m['workParent'])/self.m['runId']
        self.journal = None
        self.sessions = 0
        self.end = None

    @classmethod
    def recovery_only(cls, manifest, approved_hash):
        """Fresh recovery process does not construct a source client or load credentials."""
        validate_manifest(manifest, approved_hash)
        obj = cls.__new__(cls)
        obj.m = strict_json(canonical(manifest))
        obj.hash = approved_hash
        obj.work = Path(obj.m['workParent'])/obj.m['runId']
        obj.source = obj.cloud = None
        return obj

    def remaining(self):
        left = self.end-self.clock()
        require(left > 0, 'shared_deadline')
        return min(left, 60)

    def source_intent(self, stage):
        require(self.sessions < 3, 'source_session_limit')
        self.remaining()
        self.journal.event('SOURCE_INTENT', stage=stage, session=self.sessions+1)
        self.sessions += 1

    def small_cipher(self, name, data, available):
        require(len(data) <= 4*1024**2, 'metadata_size')
        raw = command(encrypt_argv(self.m['certificate']), data=data,
                      seconds=self.remaining() if self.end else 30, limit=available)
        require(0 < len(raw) <= available, 'combined_ciphertext_size')
        save(self.work/name, raw)
        return {'bytes': len(raw), 'ciphertextSHA256': digest(raw)}

    def source_baseline(self, stage):
        self.source_intent(stage)
        raw = self.source.baseline(self.remaining())
        self.remaining()
        result = baseline(raw, source=True, expected_schema=self.m['source']['schemaSHA256'])
        t = result['facts']['transport']
        require(t.get('session_user') == 'postgres' and t.get('current_user') == 'postgres'
                and t.get('database') == 'postgres' and t.get('read_only') == 'on'
                and t.get('client_family') == 6 and t.get('server_family') == 6
                and t.get('ssl') is True and t.get('tls') in ('TLSv1.2', 'TLSv1.3')
                and type(t.get('tls_bits')) is int and t['tls_bits'] >= 128
                and t.get('server_version') == self.m['source']['serverVersion'], 'verified_source_transport')
        # Check native locale availability before releasing a dump, without changing this process
        # or initializing another cluster. Unsupported Supabase locale/provider must stop early.
        command([sys.executable, '-B', '-c', 'import locale,sys;locale.setlocale(locale.LC_ALL,sys.stdin.read())'],
                data=result['facts']['database']['collate'].encode(), seconds=min(self.remaining(), 10), limit=100)
        return raw, result

    def export(self):
        """Once only, including after crash. Never offers resume or retry."""
        self.journal = Journal(Path(self.m['ledger'])/(self.m['runId']+'.export'), self.hash)
        try:
            self.work.mkdir(mode=0o700)
            self.cloud.preflight(self.m)
            self.end = self.clock()+self.m['sourceSeconds']
            receipts = {}
            raw, before = self.source_baseline('before')
            receipts[FILES[0]] = self.small_cipher(FILES[0], raw, self.m['maxBytes'])
            self.source_intent('dump')
            available = self.m['maxBytes']-sum(r['bytes'] for r in receipts.values())
            receipts[FILES[1]] = stream(self.source.dump_argv(),
                [sys.executable, '-B', '-c', 'import sys;sys.path.insert(0,'+repr(str(ROOT))+');from deployment.b1_encrypt_capped import main;main()',
                 self.m['certificate'], str(available)],
                self.work/FILES[1], producer_env=self.source.env, seconds=self.remaining())
            self.remaining()
            raw, after = self.source_baseline('after')
            require(canonical(before) == canonical(after), 'source_before_after_drift')
            receipts[FILES[2]] = self.small_cipher(FILES[2], raw,
                self.m['maxBytes']-sum(r['bytes'] for r in receipts.values()))
            self.remaining()
            self.end = None  # The single source window is finished; no more source operation exists below.
            self.source.env.pop('PGPASSWORD', None)
            inner = canonical({'version': 'B1-private-receipt-v1', 'manifestSHA256': self.hash,
                               'artifacts': receipts})
            receipts[FILES[3]] = self.small_cipher(FILES[3], inner,
                self.m['maxBytes']-sum(r['bytes'] for r in receipts.values()))
            require(set(receipts) == set(FILES) and sum(r['bytes'] for r in receipts.values()) <= self.m['maxBytes'], 'aggregate_size')
            identities = {}
            for name in FILES:
                path = self.work/name
                g.artifact(path, receipts[name]['ciphertextSHA256'])
                self.journal.event('UPLOAD_INTENT', name=name)
                metadata = self.cloud.upload(path, self.m['runId'])
                identities[name] = g.object_receipt(metadata, g.object_name(self.m['runId'], name), receipts[name]['bytes'])
                self.journal.event('UPLOAD_CONFIRMED', name=name, generation=identities[name]['generation'])
            downloaded = self.work/'downloaded'
            downloaded.mkdir(mode=0o700)
            for name in FILES:
                self.journal.event('DOWNLOAD_INTENT', name=name, generation=identities[name]['generation'])
                self.cloud.download(identities[name], downloaded/name)
                g.verify_download(private_bytes(downloaded/name), receipts[name]['ciphertextSHA256'])
            receipt = {'version': 'B1-trusted-receipt-v1', 'manifestSHA256': self.hash,
                       'artifacts': receipts, 'identities': identities}
            save(self.work/'trusted-receipt.json', canonical(receipt))
            # Trusted receipt leaves the project boundary before owner decryption/restore.
            receipt_dir = Path(self.m['receiptParent'])/self.m['runId']
            receipt_dir.mkdir(mode=0o700)
            save(receipt_dir/'trusted-receipt.json', canonical(receipt))
            self.owner_handoff(receipt)
            self.journal.event('AWAITING_OWNER', receiptSHA256=digest(canonical(receipt)), sourceSessions=self.sessions,
                               ownerScriptSHA256=digest(private_bytes(self.work/'OWNER-DECRYPT-ONLY.sh', 65536)))
            return receipt
        except BaseException as error:
            self.journal.event('STOPPED_UNCERTAIN')
            if isinstance(error, Refused):
                raise Refused('B1_export_consumed_incomplete') from error
            raise Refused('B1_export_consumed_incomplete') from None
        finally:
            self.source.env.pop('PGPASSWORD', None)

    def owner_handoff(self, receipt):
        """Generate instructions only. No key read, subprocess or automatic decryption."""
        quote = shlex.quote
        plain = self.work/'plaintext'
        plain.mkdir(mode=0o700)
        # Private-key PATH is an owner enrollment input, never opened by Python.
        key = self.m['ownerPrivateKeyPath']
        def claim(path):
            code = 'import sys;sys.path.insert(0,'+repr(str(ROOT))+');from deployment.b1_coordinator import save;save('+repr(str(path))+','+repr(self.hash.encode())+')'
            return quote(sys.executable)+' -B -c '+quote(code)+' || exit 1'
        lines = ['#!/bin/bash', 'set +x', 'set -euo pipefail', 'umask 077', 'ulimit -c 0',
                 'if [[ "${1:-}" != --owner-decrypt-approved || "$#" != 1 ]]; then echo STOP >&2; exit 78; fi',
                 'if [[ ! -t 0 || ! -t 1 || ! -t 2 ]]; then echo STOP >&2; exit 78; fi']
        pins = {**{str(ROOT/file): pin for file, pin in self.m['sources'].items()},
                **self.m['tools'], self.m['certificate']: self.m['certificateSHA256']}
        for path, pin in pins.items():
            lines.append('if [[ "$(/usr/bin/shasum -a 256 '+quote(path)+" | /usr/bin/awk '{print $1}')\" != "+pin+' ]]; then echo STOP >&2; exit 78; fi')
        lines.append(claim(self.work/'owner-decrypt.intent'))
        if self.m['environment'] == 'live':
            lines.append('if [[ "$(/usr/bin/fdesetup status)" != "FileVault is On." ]]; then echo STOP >&2; exit 78; fi')
        lines += ['if [[ -L '+quote(key)+' || ! -f '+quote(key)+' ]]; then echo STOP >&2; exit 78; fi',
                  'if [[ "$(/usr/bin/stat -f %Lp '+quote(key)+')" != 600 || "$(/usr/bin/stat -f %u '+quote(key)+')" != "$(/usr/bin/id -u)" ]]; then echo STOP >&2; exit 78; fi',
                  'if [[ "$(/bin/ls -lde '+quote(key)+" | /usr/bin/wc -l | /usr/bin/tr -d ' ')\" != 1 ]]; then echo STOP >&2; exit 78; fi",
                  'IFS= read -r KEY_HEADER < '+quote(key)+' || exit 1',
                  'if [[ "$KEY_HEADER" != "-----BEGIN ENCRYPTED PRIVATE KEY-----" ]]; then echo STOP >&2; exit 78; fi',
                  'unset KEY_HEADER']
        for name in FILES:
            cipher = self.work/'downloaded'/name
            output = plain/name.removesuffix('.cms')
            lines += ['if [[ "$(/usr/bin/shasum -a 256 '+quote(str(cipher))+" | /usr/bin/awk '{print $1}')\" != "+receipt['artifacts'][name]['ciphertextSHA256']+' ]]; then echo STOP >&2; exit 1; fi',
                      'if [[ -e '+quote(str(output))+' || -L '+quote(str(output))+' || -e '+quote(str(output)+'.partial')+' || -L '+quote(str(output)+'.partial')+' ]]; then echo STOP >&2; exit 1; fi',
                      quote(SSL)+' cms -decrypt -binary -inform DER -in '+quote(str(cipher))+
                      ' -recip '+quote(self.m['certificate'])+' -inkey '+quote(key)+' -out '+quote(str(output)+'.partial')+' || exit 1',
                      '/bin/mv '+quote(str(output)+'.partial')+' '+quote(str(output))+' || exit 1']
        lines += [claim(self.work/'owner-complete'),
                  "echo 'PASS: four exact downloaded objects authenticated; do not repeat.'"]
        save(self.work/'OWNER-DECRYPT-ONLY.sh', ('\n'.join(lines)+'\n').encode())

    def recover(self, restore):
        """A separately claimed recovery continuation cannot re-export or re-upload."""
        validate_manifest(self.m, self.hash)
        if self.m['environment'] == 'live':
            require(type(restore) is Restore and restore.root == self.work/'restore', 'isolated_restore_adapter')
            require(b'FileVault is On.' in command(['/usr/bin/fdesetup', 'status']), 'FileVault_required')
        path = Path(self.m['ledger'])/(self.m['runId']+'.export')
        events = [strict_json(line) for line in private_bytes(path, 1024*1024).splitlines()]
        require(events[-1]['event'] == 'AWAITING_OWNER' and events[0]['manifestSHA256'] == self.hash, 'no_completed_export_handoff')
        require(digest(private_bytes(self.work/'OWNER-DECRYPT-ONLY.sh', 65536)) == events[-1]['ownerScriptSHA256'], 'owner_script_changed')
        require(private_bytes(self.work/'owner-complete', 128).decode() == self.hash, 'owner_authentication_required')
        # Claim before all restore/copy side effects. Failure/interruption burns recovery too.
        recovery = Journal(Path(self.m['ledger'])/(self.m['runId']+'.recovery'), self.hash)
        try:
            receipt = strict_json(private_bytes(self.work/'trusted-receipt.json', 1024*1024))
            require(digest(canonical(receipt)) == events[-1]['receiptSHA256'], 'trusted_receipt_changed')
            trusted = Path(self.m['receiptParent'])/self.m['runId']/'trusted-receipt.json'
            require(private_bytes(trusted) == canonical(receipt), 'independent_trusted_receipt')
            for name in FILES:
                g.verify_download(private_bytes(self.work/'downloaded'/name), receipt['artifacts'][name]['ciphertextSHA256'])
            plain = self.work/'plaintext'
            before = baseline(private_bytes(plain/'before.json', 4*1024**2), source=True, expected_schema=self.m['source']['schemaSHA256'])
            after = baseline(private_bytes(plain/'after.json', 4*1024**2), source=True, expected_schema=self.m['source']['schemaSHA256'])
            require(canonical(before) == canonical(after), 'recovered_baselines_differ')
            inner = strict_json(private_bytes(plain/'receipt.json', 4*1024**2))
            require(inner == {'version': 'B1-private-receipt-v1', 'manifestSHA256': self.hash,
                              'artifacts': {name: receipt['artifacts'][name] for name in FILES[:3]}}, 'private_receipt_mismatch')
            private_bytes(plain/'application.dump')
            recovery.event('RESTORE_INTENT')
            try:
                raw = restore.restore(plain/'application.dump', before['facts']['database'])
                recovered = baseline(raw, source=False, expected_schema=self.m['source']['schemaSHA256'])
                require(comparable(recovered) == comparable(before), 'recovery_integrity')
                for key in ('encoding', 'collate', 'ctype', 'locale_provider'):
                    require(recovered['facts']['database'][key] == before['facts']['database'][key], 'restore_locale_identity')
            finally:
                restore.stop()
            recovery.event('RESTORE_VERIFIED')
            outside = Path(self.m['offProjectParent'])/self.m['runId']
            outside.mkdir(mode=0o700)
            for name in FILES:
                raw = private_bytes(self.work/'downloaded'/name)
                save(outside/name, raw)
                g.verify_download(private_bytes(outside/name), receipt['artifacts'][name]['ciphertextSHA256'])
            save(outside/'trusted-receipt.json', canonical(receipt))
            require(private_bytes(outside/'trusted-receipt.json') == private_bytes(trusted), 'off_project_receipt')
            recovery.event('VERIFIED', receiptSHA256=digest(canonical(receipt)))
            return {'status': 'VERIFIED', 'manifestSHA256': self.hash, 'fourObjects': 4,
                    'environment': self.m['environment'],
                    'bytes': sum(r['bytes'] for r in receipt['artifacts'].values()), 'sourceSessions': 3}
        except BaseException:
            recovery.event('STOPPED_UNCERTAIN')
            raise Refused('B1_recovery_consumed_incomplete') from None


def load_source_environment(m):
    """Explicit future operator enrollment only. Reuse the protected data-file reader."""
    from backend.dev_start import read_private, DB_KEYS
    path = Path(m['operatorConfig'])
    if m['environment'] == 'live':
        require(path == ROOT/'backend/.env.database', 'existing_operator_config_only')
    else:
        require(path.is_relative_to('/private/tmp'), 'fictional_operator_config_only')
    raw = private_bytes(path, 4096)
    require(digest(raw) == m['operatorConfigSHA256'], 'operator_config_identity')
    acl = command(['/bin/ls', '-lde', str(path)])
    require(len(acl.splitlines()) == 1 and b'+' not in acl.split()[0], 'operator_config_ACL')
    # A fresh read must match the private reader's known file identity and bounds.
    values = read_private(path, DB_KEYS)
    require(private_bytes(path, 4096) == raw, 'operator_config_changed')
    hostname = m['source']['hostname']
    require(values['WHERETO_DB_USER'].split('.')[0] == 'postgres'
            and values['WHERETO_DB_NAME'] == 'postgres'
            and values['WHERETO_DB_PASSWORD'], 'protected_operator_role')
    if m['environment'] == 'live':
        require(values['WHERETO_DB_USER'] == 'postgres.'+hostname.split('.')[1], 'operator_project_identity')
    return {'PGHOST': hostname, 'PGHOSTADDR': m['source']['selectedIPv6'],
            'PGPORT': '65437' if m['environment'] == 'FICTIONAL_NATIVE_PG17' else '5432',
            'PGDATABASE': 'postgres', 'PGUSER': 'postgres', 'PGPASSWORD': values['WHERETO_DB_PASSWORD'],
            'PGSSLMODE': 'verify-full', 'PGSSLROOTCERT': values['WHERETO_DB_SSLROOTCERT'],
            'PGPASSFILE': m['source']['emptyPassfile'], 'PGCONNECT_TIMEOUT': '2',
            'PGOPTIONS': '-c default_transaction_read_only=on -c statement_timeout=1500 -c lock_timeout=250'}


def main():
    import argparse
    parser = argparse.ArgumentParser(description='B1 once-only operator; default closed; no key reader')
    parser.add_argument('phase', choices=('export', 'recover'))
    parser.add_argument('--manifest', required=True)
    parser.add_argument('--approved-manifest-sha256', required=True)
    args = parser.parse_args()
    try:
        m = strict_json(private_bytes(args.manifest, 1024*1024))
        validate_manifest(m, args.approved_manifest_sha256)
        require(m['environment'] == 'live', 'CLI_live_enrollment_only')
        if args.phase == 'export':
            # Claim happens inside export before any cloud/source operation; no auto resume.
            require(not (Path(m['ledger'])/(m['runId']+'.export')).exists(), 'authorization_consumed')
            source = PostgreSQL(load_source_environment(m), m)
            co = Coordinator(m, args.approved_manifest_sha256, source,
                             GCS(m['enrollment']['writerOperator'], m['enrollment']['reader']))
            co.export()
            script = co.work/'OWNER-DECRYPT-ONLY.sh'
            print(json.dumps({'status': 'AWAITING_OWNER', 'ownerScript': str(script),
                              'ownerScriptSHA256': digest(private_bytes(script, 65536)),
                              'manifestSHA256': co.hash, 'privateKeyLoaded': False}, sort_keys=True))
        else:
            co = Coordinator.recovery_only(m, args.approved_manifest_sha256)
            result = co.recover(Restore(co.work/'restore'))
            print(json.dumps(result, sort_keys=True))
        return 0
    except BaseException:
        print('STOP: B1 failed or enrollment is incomplete; no retry or resume.', file=sys.stderr)
        return 78


if __name__ == '__main__':
    raise SystemExit(main())
