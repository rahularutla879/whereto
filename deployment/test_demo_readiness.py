"""Fictional protocol/policy fixtures only. No cloud, SQL, DNS or live sockets."""
import copy
import hashlib
import json
import socket
import ssl
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from deployment import demo_readiness as d
from deployment import ipv6_tls_probe as p


def target():
    # Deliberately not a real CA; fake TLS below cannot contact a network.
    ca = '-----BEGIN CERTIFICATE-----\nFICTIONAL\n-----END CERTIFICATE-----\n'
    return dict(projectRef='abcdefghijklmnopqrst', host='db.abcdefghijklmnopqrst.supabase.co',
                ipv6='2606:4700:4700::1111', caPEM=ca, caSHA256=hashlib.sha256(ca.encode()).hexdigest())


def transport():
    raw, ctx, secured = Mock(), Mock(), Mock()
    raw.__enter__ = Mock(return_value=raw)
    raw.__exit__ = Mock(return_value=False)
    raw.getsockname.return_value = ('2600:1900:4090:b9f::1', 40000, 0, 0)
    raw.recv.return_value = b'S'
    ctx.check_hostname, ctx.verify_mode = True, ssl.CERT_REQUIRED
    ctx.wrap_socket.return_value = secured
    secured.__enter__ = Mock(return_value=secured)
    secured.__exit__ = Mock(return_value=False)
    secured.getpeername.return_value = (target()['ipv6'], 5432, 0, 0)
    secured.version.return_value = 'TLSv1.3'
    secured.getpeercert.return_value = b'fictional DER'
    return raw, ctx, secured


class ProbeTests(unittest.TestCase):
    def run_probe(self, raw=None, ctx=None, clock=None):
        r, c, _ = transport()
        return p.probe(target(), connect_socket=Mock(return_value=raw or r),
                       context=Mock(return_value=ctx or c), clock=clock or (lambda: 0))

    def test_single_ssl_request_no_authentication_or_sql(self):
        raw, ctx, secured = transport()
        factory = Mock(return_value=raw)
        result = p.probe(target(), connect_socket=factory, context=Mock(return_value=ctx))
        self.assertEqual(result['result'], 'PASS')
        factory.assert_called_once_with(socket.AF_INET6, socket.SOCK_STREAM)
        raw.connect.assert_called_once_with((target()['ipv6'], 5432, 0, 0))
        raw.sendall.assert_called_once_with(bytes.fromhex('0000000804d2162f'))
        raw.recv.assert_called_once_with(1)
        secured.sendall.assert_not_called()
        ctx.wrap_socket.assert_called_once_with(raw, server_hostname=target()['host'])
        ctx.load_verify_locations.assert_called_once_with(cadata=target()['caPEM'])
        self.assertEqual(ctx.minimum_version, ssl.TLSVersion.TLSv1_2)

    def test_original_database_refused_before_socket(self):
        t = target(); t.update(projectRef=p.ORIGINAL, host='db.'+p.ORIGINAL+'.supabase.co')
        with self.assertRaisesRegex(ValueError, 'separate'):
            p.validate(t)

    def test_targets_refused(self):
        for change in ({'host':'pooler.supabase.com'}, {'ipv6':'127.0.0.1'},
                       {'ipv6':'::1'}, {'ipv6':'fd20::1'}, {'ipv6':'::ffff:8.8.8.8'},
                       {'ipv6':'2606:4700::1%en0'}, {'caSHA256':'0'*64},
                       {'caPEM':'PRIVATE KEY'}, {'password':'forbidden'}, {'projectRef':None}):
            with self.subTest(change=change), self.assertRaises((ValueError, TypeError)):
                p.validate({**target(), **change})

    def test_ca_parsed_by_real_openssl_before_network(self):
        factory = Mock()
        with self.assertRaises(ssl.SSLError):
            p.probe(target(), connect_socket=factory)
        factory.assert_not_called()
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        self.assertTrue(ctx.check_hostname)
        self.assertEqual(ctx.verify_mode, ssl.CERT_REQUIRED)

    def test_bad_tls_settings_refused(self):
        for attr, value in [('check_hostname',False), ('verify_mode',ssl.CERT_NONE)]:
            raw, ctx, _ = transport(); setattr(ctx, attr, value)
            with self.assertRaisesRegex(ValueError,'verified TLS'):
                self.run_probe(raw, ctx)
            raw.connect.assert_not_called()

    def test_wrong_source_refused_before_ssl_request(self):
        raw, ctx, _ = transport(); raw.getsockname.return_value = ('2001:db8::1',1,0,0)
        with self.assertRaisesRegex(ValueError,'source outside'):
            self.run_probe(raw, ctx)
        raw.sendall.assert_not_called()

    def test_ssl_refusal_never_falls_back(self):
        for reply in (b'N', b'', b'E'):
            raw, ctx, _ = transport(); raw.recv.return_value = reply
            with self.assertRaisesRegex(ValueError,'server refused'):
                self.run_probe(raw, ctx)
            self.assertEqual(raw.connect.call_count, 1)
            ctx.wrap_socket.assert_not_called()

    def test_connection_failure_not_retried(self):
        raw, ctx, _ = transport(); raw.connect.side_effect = TimeoutError('fixture timeout')
        with self.assertRaises(TimeoutError):
            self.run_probe(raw, ctx)
        self.assertEqual(raw.connect.call_count, 1)
        raw.sendall.assert_not_called()

    def test_untrusted_certificate_refused(self):
        raw, ctx, _ = transport()
        ctx.wrap_socket.side_effect = ssl.SSLCertVerificationError('fixture wrong hostname/CA')
        with self.assertRaises(ssl.SSLCertVerificationError):
            self.run_probe(raw, ctx)
        self.assertEqual(raw.connect.call_count, 1)

    def test_peer_tls_certificate_and_deadline_failures(self):
        for change in ('peer', 'version', 'certificate', 'deadline'):
            raw, ctx, secured = transport(); clock = lambda: 0
            if change == 'peer': secured.getpeername.return_value = ('2606:4700::2',5432,0,0)
            if change == 'version': secured.version.return_value = 'TLSv1.1'
            if change == 'certificate': secured.getpeercert.return_value = b''
            if change == 'deadline': clock = Mock(side_effect=[0,0,0,0,0,21])
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.run_probe(raw, ctx, clock)

    def test_cli_requires_approval_before_file_or_network(self):
        with patch('sys.argv',['probe','/nonexistent']), self.assertRaises(SystemExit) as e:
            p.main()
        self.assertEqual(e.exception.code, 2)


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.before = {'etag':'old', 'version':1, 'auditConfigs':[], 'bindings':[
            {'role':'roles/run.serviceAgent','members':[d.AGENT]},
            {'role':'roles/owner','members':['user:fictional@example.test']}]}
        self.after = copy.deepcopy(self.before)
        self.after.update(etag='new', version=3)
        self.after['bindings'].append({'role':d.ROLE,'members':[d.AGENT],'condition':d.CONDITION.copy()})

    def test_exact_temporary_grant_only(self):
        self.assertTrue(d.validate_iam_delta(self.before,self.after))

    def test_unrelated_or_expanded_changes_refused(self):
        for mode in ('owner','role','member','condition','audit','etag','version','field','null','missing'):
            a = copy.deepcopy(self.after)
            if mode == 'owner': a['bindings'].pop(1)
            if mode == 'role': a['bindings'][-1]['role']='roles/compute.admin'
            if mode == 'member': a['bindings'][-1]['members'].append('user:fictional@example.test')
            if mode == 'condition': a['bindings'][-1].pop('condition')
            if mode == 'audit': a['auditConfigs']=[{'service':'allServices'}]
            if mode == 'etag': a['etag']='old'
            if mode == 'version': a['version']=1
            if mode == 'field': a['bindings'][-1]['unexpected']=True
            if mode == 'null': a['unexpected']=None
            if mode == 'missing': a['bindings'].pop()
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                d.validate_iam_delta(self.before,a)

    def test_replay_and_duplicate_members_refused(self):
        with self.assertRaisesRegex(ValueError,'duplicate or uncertain'):
            d.validate_iam_delta(self.after,self.after)
        self.after['bindings'][-1]['members'].append(d.AGENT)
        with self.assertRaisesRegex(ValueError,'duplicate IAM members'):
            d.validate_iam_delta(self.before,self.after)

    def test_exact_role_agent_project_and_expiration(self):
        argv = d.iam_command()
        self.assertEqual(argv[1:4],['projects','add-iam-policy-binding','where-to-512422'])
        self.assertIn('--role=roles/compute.publicIpAdmin',argv)
        self.assertIn('--member='+d.AGENT,argv)
        self.assertIn('2026-12-05T00:00:00Z',argv[-2])

    def test_current_offline_preparation_and_six_published_images(self):
        result = d.prepare()
        self.assertTrue(result['verifiedOffline'])
        self.assertFalse(result['executionReady'])
        self.assertEqual(result['cloudOperations'],0)
        self.assertIsNone(result['probeDeployCommand'])

    def test_changed_source_pin_refused(self):
        original = json.loads(d.SCOPE.read_bytes())
        original['sourceSHA256']['deployment/ipv6_tls_probe.py']='0'*64
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / 'fictional-scope.json'
            file.write_text(json.dumps(original))
            with patch.object(d, 'SCOPE', file), self.assertRaisesRegex(ValueError,'source changed'):
                d.prepare()

    def test_changed_sdk_source_or_launcher_refused(self):
        for mode in ('launcher', 'hash', 'missing'):
            scope = json.loads(d.SCOPE.read_bytes())
            if mode == 'launcher':
                scope['SDK']['launcherResolved'] = '/fictional/changed/gcloud'
            elif mode == 'hash':
                scope['SDK']['files']['VERSION']['sha256'] = '0'*64
            else:
                scope['SDK']['files']['missing-fixture-only'] = {'path':'/missing','sha256':'0'*64}
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as folder:
                file = Path(folder) / 'fictional-scope.json'
                file.write_text(json.dumps(scope))
                with patch.object(d, 'SCOPE', file), self.assertRaises((ValueError, FileNotFoundError)):
                    d.prepare()


if __name__ == '__main__':
    unittest.main()
