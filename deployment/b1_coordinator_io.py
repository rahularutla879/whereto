"""Finite B1 command adapters. No CLI, credential discovery or private-key reader."""
from pathlib import Path
import hashlib
import ipaddress
import json
import os
import selectors
import signal
import stat
import subprocess
import sys
import time
from deployment import b1_gcs as g
from deployment import b1_gcs_writer as writer

ROOT = Path(__file__).resolve().parents[1]
PG = Path('/Applications/Postgres.app/Contents/Versions/17/bin')
SSL = '/opt/homebrew/bin/openssl'


class Refused(RuntimeError):
    pass


def command(argv, *, data=b'', env=None, seconds=30, limit=4*1024**2):
    """Bound both output and time, reject all diagnostics, kill descendants on error."""
    if seconds <= 0:
        raise Refused('deadline')
    selector = selectors.DefaultSelector()
    try:
        p = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, env=env or {'LC_ALL': 'C'}, start_new_session=True)
    except BaseException:
        selector.close()
        raise Refused('command_not_started') from None
    output = bytearray()
    offset = 0
    end = time.monotonic() + seconds
    try:
        for stream in (p.stdout, p.stderr):
            os.set_blocking(stream.fileno(), False)
            selector.register(stream, selectors.EVENT_READ)
        if data:
            os.set_blocking(p.stdin.fileno(), False)
            selector.register(p.stdin, selectors.EVENT_WRITE)
        else:
            p.stdin.close()
        while selector.get_map():
            if time.monotonic() >= end:
                raise Refused('deadline')
            for key, mask in selector.select(min(.05, max(.001, end-time.monotonic()))):
                stream = key.fileobj
                if mask & selectors.EVENT_WRITE:
                    try:
                        offset += os.write(stream.fileno(), data[offset:offset+65536])
                    except BlockingIOError:
                        continue
                    except BrokenPipeError:
                        raise Refused('input_refused') from None
                    if offset == len(data):
                        selector.unregister(stream)
                        stream.close()
                    continue
                chunk = os.read(stream.fileno(), 65536)
                if not chunk:
                    selector.unregister(stream)
                    stream.close()
                elif stream is p.stderr:
                    raise Refused('diagnostic_output')
                else:
                    if len(output) + len(chunk) > limit:
                        raise Refused('output_size')
                    output.extend(chunk)
        p.wait(timeout=max(.001, end-time.monotonic()))
        if p.returncode:
            raise Refused('command_failed')
        return bytes(output)
    except BaseException as error:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        p.wait()
        if isinstance(error, Refused):
            raise error
        raise Refused('command_incomplete_'+type(error).__name__) from None
    finally:
        if p.poll() is None:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            p.wait()
        selector.close()
        for stream in (p.stdin, p.stdout, p.stderr):
            if not stream.closed:
                stream.close()


def encrypt_argv(certificate):
    return [SSL, 'cms', '-encrypt', '-binary', '-stream', '-outform', 'DER',
            '-aes-256-gcm', '-recip', str(certificate), '-keyopt', 'rsa_padding_mode:oaep',
            '-keyopt', 'rsa_oaep_md:sha256', '-keyopt', 'rsa_mgf1_md:sha256']


def validate_archive_listing(listing):
    """Reject extra definitions as well as data before pg_restore executes anything."""
    from deployment.b1_coordinator import TABLES
    definitions, data, schemas = [], [], 0
    allowed = ('SCHEMA - whereto ', 'TABLE whereto ', 'TABLE DATA whereto ', 'INDEX whereto ',
               'CONSTRAINT whereto ', 'FK CONSTRAINT whereto ', 'ROW SECURITY whereto ', 'POLICY whereto ',
               'ACL - SCHEMA whereto ', 'ACL whereto ', 'DEFAULT ACL whereto ')
    for line in listing.splitlines():
        if not line or line.startswith(';'):
            continue
        payload = line.split(None, 3)[-1]
        if not payload.startswith(allowed):
            raise Refused('archive_external_or_unapproved_object')
        if payload.startswith('SCHEMA - whereto '):
            schemas += 1
        elif payload.startswith('TABLE DATA whereto '):
            data.append(payload.split()[3])
        elif payload.startswith('TABLE whereto '):
            definitions.append(payload.split()[2])
    if schemas != 1 or sorted(definitions) != sorted(TABLES) or sorted(data) != sorted(TABLES):
        raise Refused('archive_exact_six_table_scope')


def source_environment(config, fixture=False):
    """Caller supplies the separately enrolled secret in memory; never discover it."""
    required = {'PGHOST', 'PGHOSTADDR', 'PGPORT', 'PGDATABASE', 'PGUSER',
                'PGSSLMODE', 'PGSSLROOTCERT', 'PGCONNECT_TIMEOUT', 'PGOPTIONS', 'PGPASSFILE'}
    if not required <= config.keys() or set(config)-required-{'PGPASSWORD'}:
        raise Refused('source_environment_keys')
    if any(type(v) is not str or '\0' in v for v in config.values()):
        raise Refused('source_environment_values')
    ip = ipaddress.ip_address(config['PGHOSTADDR'])
    if ip.version != 6 or (not fixture and not ip.is_global) or (fixture and ip != ipaddress.ip_address('::1')):
        raise Refused('direct_IPv6_required')
    if (config['PGPORT'] != ('65437' if fixture else '5432') or config['PGDATABASE'] != 'postgres'
        or config['PGUSER'] != 'postgres' or config['PGSSLMODE'] != 'verify-full'
        or config['PGCONNECT_TIMEOUT'] != '2'
        or config['PGOPTIONS'] != '-c default_transaction_read_only=on -c statement_timeout=1500 -c lock_timeout=250'):
        raise Refused('source_connection_contract')
    if not config['PGHOST'] or any(x in config['PGHOST'] for x in (',', '/', ' ', '\n')):
        raise Refused('one_host_only')
    passfile = Path(config['PGPASSFILE'])
    s = passfile.lstat()
    if (not passfile.is_absolute() or not stat.S_ISREG(s.st_mode) or s.st_uid != os.getuid()
        or stat.S_IMODE(s.st_mode) != 0o600 or s.st_size != 0):
        raise Refused('empty_private_passfile_required')
    return {'LC_ALL': 'C', **config}


class PostgreSQL:
    def __init__(self, environment, manifest):
        fixture = manifest['environment'] == 'FICTIONAL_NATIVE_PG17'
        self.fixture = fixture
        self.env = source_environment(environment, fixture)
        source = manifest['source']
        if hashlib.sha256(self.env['PGHOST'].encode()).hexdigest() != source['hostSHA256']:
            raise Refused('source_host_identity')
        if hashlib.sha256(Path(self.env['PGSSLROOTCERT']).read_bytes()).hexdigest() != source['caSHA256']:
            raise Refused('source_CA_identity')
        if self.env['PGHOSTADDR'] != source['selectedIPv6']:
            raise Refused('selected_source_address')
        self.identity = dict(source)
        self.source_version = source['serverVersion']

    def check(self):
        # Recheck before each source operation; no mutation can change TLS or host selection.
        source_environment({k: v for k, v in self.env.items() if k != 'LC_ALL'},
                           self.fixture)
        if (hashlib.sha256(self.env['PGHOST'].encode()).hexdigest() != self.identity['hostSHA256']
            or self.env['PGHOSTADDR'] != self.identity['selectedIPv6']
            or hashlib.sha256(Path(self.env['PGSSLROOTCERT']).read_bytes()).hexdigest() != self.identity['caSHA256']):
            raise Refused('source_identity_changed')

    def baseline(self, remaining):
        self.check()
        sql = (ROOT/'deployment/sql/b1-application-baseline-readonly-v2.sql').read_text()
        transport = """
SELECT jsonb_build_object('fact','transport','session_user',session_user,'current_user',current_user,
 'database',current_database(),'read_only',current_setting('transaction_read_only'),
 'server_version',current_setting('server_version'),'client_family',family(inet_client_addr()),
 'server_family',family(inet_server_addr()),'ssl',s.ssl,'tls',s.version,'tls_bits',s.bits)
 FROM pg_stat_ssl s WHERE s.pid=pg_backend_pid();
"""
        sql = sql.replace('SET LOCAL row_security=off;', 'SET LOCAL row_security=off;'+transport)
        return command([str(PG/'psql'), '-X', '-qAt', '--no-password', '--set=ON_ERROR_STOP=1', '-f', '-'],
                       data=sql.encode(), env=self.env, seconds=remaining)

    def dump_argv(self):
        self.check()
        return [str(PG/'pg_dump'), '--format=custom', '--schema=whereto', '--strict-names',
                '--lock-wait-timeout=250ms', '--no-password']


class GCS:
    """Actual fixed-command adapter; never instantiated with real accounts by tests."""
    def __init__(self, operator, reader, *, runner=command):
        self.operator = operator
        self.reader = reader
        self.runner = runner
        self.env = {'LC_ALL': 'C', **g.TRANSFER_ENV}
        self.preflight_done = False
        self.sdk_pin = None

    def call(self, args, account):
        if self.sdk_pin and hashlib.sha256(Path('/opt/homebrew/bin/gcloud').read_bytes()).hexdigest() != self.sdk_pin:
            raise Refused('SDK_changed')
        # Preserve SDK installation/config; forbid automatic component install/update.
        env = {**self.env, 'HOME': str(Path.home()), 'CLOUDSDK_COMPONENT_MANAGER_DISABLE_UPDATE_CHECK': 'true',
               'CLOUDSDK_CORE_DISABLE_PROMPTS': '1', 'CLOUDSDK_PYTHON': sys.executable,
               'CLOUDSDK_CORE_DISABLE_FILE_LOGGING': 'true'}
        if args[:2] == ['storage', 'cp']:
            env['CLOUDSDK_CORE_USER_OUTPUT_ENABLED'] = 'false'  # Only console progress, not formatted metadata.
        return self.runner(['/opt/homebrew/bin/gcloud', *args, '--project='+g.PROJECT,
                            '--account='+account, '--quiet'], env=env, seconds=30, limit=4*1024**2)

    def describe(self, args, account):
        return json.loads(self.call([*args, '--format=json'], account))

    def preflight(self, manifest):
        # Only read existing resources. No API enablement, create/update or IAM apply.
        self.sdk_pin = manifest.get('gcloudSHA256') if manifest['environment'] == 'live' else None
        sa = self.describe(['iam', 'service-accounts', 'describe', g.WRITER], self.operator)
        if str(sa.get('uniqueId')) != '117686501656341931271' or sa.get('disabled', False):
            raise Refused('writer_identity')
        keys = self.describe(['iam', 'service-accounts', 'keys', 'list', '--iam-account='+g.WRITER,
                              '--managed-by=user'], self.operator)
        if keys:
            raise Refused('writer_static_keys')
        writer.validate_role(self.describe(['iam', 'roles', 'describe', writer.ROLE], self.operator))
        writer.validate_operator_policy(self.describe(['iam', 'service-accounts', 'get-iam-policy', g.WRITER],
                                                     self.operator), 'user:'+self.operator)
        writer.validate_no_project_grants(self.describe(['projects', 'get-iam-policy', g.PROJECT], self.operator))
        g.validate_bucket(self.describe(['storage', 'buckets', 'describe', 'gs://'+g.BUCKET, '--raw'], self.reader))
        role = self.describe(['iam', 'roles', 'describe', 'projects/'+g.PROJECT+'/roles/wheretoBackupRecovery'], self.operator)
        if (set(role.get('includedPermissions', [])) != {'storage.buckets.get', 'storage.objects.get', 'storage.objects.list'}
            or len(role.get('includedPermissions', [])) != 3
            or role.get('stage') != 'GA' or role.get('deleted', False)):
            raise Refused('reader_role')
        policy = self.describe(['storage', 'buckets', 'get-iam-policy', 'gs://'+g.BUCKET], self.operator)
        expected = writer.expected_bucket()
        expected['bindings'].append({'role': 'projects/'+g.PROJECT+'/roles/wheretoBackupRecovery',
                                     'members': ['user:'+self.reader]})
        if writer.bindings(policy) != writer.bindings(expected):
            raise Refused('bucket_reader_writer_policy')
        inventories = []
        for flag in ('--all-versions', '--soft-deleted'):
            raw = self.call(['storage', 'ls', 'gs://'+g.BUCKET, '--json', '--recursive', flag, '--exhaustive'], self.reader)
            data = json.loads(raw) if raw.strip() else []
            if type(data) is not list:
                raise Refused('inventory_shape')
            objects = []
            for obj in data:
                if obj == {'url': 'gs://'+g.BUCKET+'/', 'type': 'unknown'}:
                    continue
                if (type(obj) is not dict or obj.get('bucket') != g.BUCKET or 'size' not in obj
                    or not str(obj.get('generation', '')).isdigit() or not str(obj['size']).isdigit()):
                    raise Refused('inventory_unreviewed_shape')
                objects.append(obj)
            inventories.append(objects)
        live, deleted = inventories
        # Conservative: count every extant generation toward the monthly allowance.
        generations = {o['name'].split('/')[1] for o in live+deleted if o.get('name', '').startswith('b1/')}
        g.capacity(sum(int(o['size']) for o in live), sum(int(o['size']) for o in live+deleted),
                   g.MAX_GENERATION, len(generations), len({o['name'].split('/')[1] for o in live}))
        self.preflight_done = True

    def upload(self, path, generation):
        if not self.preflight_done:
            raise Refused('cloud_preflight_required')
        args = g.upload_command(path, generation)[1:]
        args = [a for a in args if not a.startswith('--project=') and a != '--quiet']
        self.call(args, self.operator)
        name = g.object_name(generation, Path(path).name)
        return self.describe(['storage', 'objects', 'describe', 'gs://'+g.BUCKET+'/'+name, '--raw'], self.reader)

    def download(self, identity, destination):
        if not self.preflight_done:
            raise Refused('cloud_preflight_required')
        args = g.download_command(identity['name'], identity['generation'], destination)[1:]
        args = [a for a in args if not a.startswith('--project=') and a != '--quiet']
        self.call(args, self.reader)


class Restore:
    """Fresh native Unix-socket PG17 only; never inherits a source PG environment."""
    def __init__(self, root):
        self.root = Path(root)
        self.data = self.root/'pgdata'
        self.socket = self.root/'socket'
        self.env = {'LC_ALL': 'C', 'PGPASSFILE': str(self.root/'empty.pgpass'), 'PGCONNECT_TIMEOUT': '2'}
        self.started = False
        self.start_attempted = False

    def sql(self, sql, user='b1_restore_admin', database='whereto_b1_verify'):
        return command([str(PG/'psql'), '-X', '-qAt', '--no-password', '-v', 'ON_ERROR_STOP=1',
                        '-h', str(self.socket), '-U', user, '-d', database, '-f', '-'],
                       data=sql.encode(), env=self.env, seconds=30)

    def restore(self, archive, database):
        self.root.mkdir(mode=0o700)
        self.socket.mkdir(mode=0o700)
        fd = os.open(self.root/'empty.pgpass', os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        os.close(fd)
        if database['locale_provider'] != 'c' or database['collate'] != database['ctype']:
            raise Refused('unsupported_source_locale')
        command([str(PG/'initdb'), '-D', str(self.data), '-U', 'b1_restore_admin', '--auth-local=trust',
                 '--auth-host=reject', '--encoding='+database['encoding'], '--locale='+database['collate']], seconds=30)
        self.start_attempted = True
        command([str(PG/'pg_ctl'), '-D', str(self.data), '-l', str(self.root/'server.log'), '-w', '-t', '10',
                 '-o', "-c listen_addresses='' -c unix_socket_directories='"+str(self.socket)+"' -c unix_socket_permissions=0700 -c log_min_error_statement=panic -c log_error_verbosity=terse", 'start'], seconds=15)
        self.started = True
        self.sql('CREATE DATABASE whereto_b1_verify TEMPLATE template0;', database='postgres')
        self.sql((ROOT/'deployment/sql/b1-fixture-roles-v1.sql').read_text())
        listing = command([str(PG/'pg_restore'), '--list', str(archive)], env=self.env, seconds=10).decode()
        validate_archive_listing(listing)
        command([str(PG/'pg_restore'), '--exit-on-error', '--single-transaction', '--no-password',
                 '-h', str(self.socket), '-U', 'b1_restore_admin', '-d', 'whereto_b1_verify', str(archive)],
                env=self.env, seconds=60)
        raw = self.sql((ROOT/'deployment/sql/b1-application-baseline-readonly-v2.sql').read_text(), user='postgres')
        if self.sql('SELECT count(*) FROM whereto.plans;', user='whereto_plan_runtime').strip() != b'0':
            raise Refused('restricted_RLS_refusal')
        return raw

    def stop(self):
        if self.start_attempted:
            # One explicit stop attempt for this fresh directory, even if startup became uncertain.
            self.start_attempted = False
            command([str(PG/'pg_ctl'), '-D', str(self.data), '-m', 'immediate', '-w', '-t', '10', 'stop'], seconds=15)
            self.started = False
