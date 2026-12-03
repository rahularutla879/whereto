"""N1v6 offline acceptance: real SDK inspection, fictional cloud-shaped replies.

Every subprocess/socket is forbidden except explicitly injected in-memory Popen
fixtures. No installed SDK file, credential, secret or cloud resource is altered.
"""
from pathlib import Path
from copy import deepcopy
import contextlib,datetime,io,json,os,subprocess,tempfile,unittest
from unittest.mock import patch
from deployment import n1v6_runner as n

class ActualSDKChecks(unittest.TestCase):
    def test_complete_installed_local_preflight_with_no_process_or_network(self):
        with patch('subprocess.Popen',side_effect=AssertionError('subprocess forbidden')) as popen, \
             patch('socket.socket',side_effect=AssertionError('network forbidden')) as sockets:
            scope,result=n.local_preflight()
            self.assertEqual(result['SDK']['version'],'590.0.0')
            self.assertEqual(result['SDK']['files']['lib/surface/compute/networks/subnets/update.py']['path'],
                 str(Path('/opt/homebrew/bin/gcloud').resolve().parent.parent/'lib/surface/compute/networks/subnets/update.py'))
            self.assertEqual(len(result['readOnlyCommands']),16)
            self.assertEqual(result['cloudOperations'],0)
            self.assertEqual(result['command'],n.COMMAND)
            popen.assert_not_called();sockets.assert_not_called()
    def test_default_CLI_is_complete_offline_not_live(self):
        with patch('subprocess.Popen',side_effect=AssertionError('process forbidden')) as popen, \
             patch('socket.socket',side_effect=AssertionError('network forbidden')) as sockets,contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(n.main([]),0)
            self.assertEqual(json.loads(output.getvalue())['localPreflight'],'PASS')
            popen.assert_not_called();sockets.assert_not_called()
    def test_old_runner_and_stopped_evidence_preserved(self):
        old=json.loads((n.ROOT/'deployment/cloud-run/network-N1v6-stopped-before-cloud-v1.json').read_bytes())
        self.assertEqual(n.sha(Path(old['runner']).read_bytes()),old['runnerSHA256'])
        self.assertFalse((Path(old['privateEvidenceDirectoryRelative'])/'AMENDMENT-CONSUMED.json').exists())

class FixtureChecks(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='n1v6-offline-',dir='/private/tmp')
        self.root=Path(self.temp.name)
        self.out=self.root/'fresh-attempt'
        sdk=self.root/'sdk';(sdk/'bin').mkdir(parents=True)
        for relative in n.SDK_FILES:
            p=sdk/relative;p.parent.mkdir(parents=True,exist_ok=True)
            contents='FICTIONAL SDK FILE\n'
            if relative=='VERSION':contents='590.0.0\n'
            if relative.endswith('client_adapter.py'):contents='service.client.num_retries = 0\n'
            if relative.endswith('sections/compute.py'):contents="'disable_batch_request'\n'force_batch_request'\n"
            p.write_text(contents)
        self.launcher=self.root/'gcloud';self.launcher.symlink_to(sdk/'bin/gcloud')
        self.scope=json.loads(n.SCOPE.read_bytes())
        self.scope.update(sdk=n.discover_sdk(self.launcher),evidenceDirectory=str(self.out))
        self.path=self.root/'scope.json'
        self.path.write_bytes(n.canonical(self.scope))
        self.addCleanup(self.temp.cleanup)
        self.addCleanup(patch.stopall)
        patch.object(n,'OUT',self.out).start();patch.object(n,'SCOPE',self.path).start()
        patch.object(n,'LAUNCHER',self.launcher).start()
        patch('socket.socket',side_effect=AssertionError('network forbidden')).start()
        self.forbidden=patch('subprocess.Popen',side_effect=AssertionError('unmocked process forbidden')).start()
        _,self.operator=n.env()
        network='https://www.googleapis.com/compute/v1/projects/'+n.PROJECT+'/global/networks/'+n.NAME
        sub={'selfLink':n.URL,'name':n.NAME,'network':network,'stackType':'IPV4_ONLY','ipCidrRange':'10.92.0.0/26',
             'privateIpGoogleAccess':True,'purpose':'PRIVATE','fingerprint':'FICTIONAL-before'}
        self.before={key:[] for key in ('routers','addresses','instances','forwarding-rules','run','firewalls')}
        self.before.update(auth=[{'account':self.operator,'status':'ACTIVE'}],
            iam=json.loads((n.ROOT/'backend/.local/b1-owner-enrollment-20261203/project-identities.json').read_bytes()),
            network={'name':n.NAME,'selfLink':network,'autoCreateSubnetworks':False},subnet=sub,subnets=[sub],
            routes=[{'selfLink':'FICTIONAL-default-v4','network':network,'destRange':'0.0.0.0/0'},
                    {'selfLink':'FICTIONAL-subnet-v4','network':network,'destRange':'10.92.0.0/26'}],
            **{'project-quota':{'quotas':[]},'region-quota':{'name':n.REGION,'status':'UP','quotas':[
                 {'metric':'STATIC_EXTERNAL_IPV6_ADDRESS_RANGES','limit':200,'usage':0}]},
               'policy-ipv6':{'booleanPolicy':{}},'policy-external':{'booleanPolicy':{}}})
        self.after=deepcopy(self.before)
        sub=self.after['subnet'];sub.update(stackType='IPV4_IPV6',ipv6AccessType='EXTERNAL',
             externalIpv6Prefix='2600:1900:4000::/64',fingerprint='FICTIONAL-after')
        self.after['subnets']=[sub]
        self.after['routes'] += [
           {'selfLink':'FICTIONAL-subnet-v6','network':network,'destRange':'2600:1900:4000::/64','priority':1000,'nextHopNetwork':network},
           {'selfLink':'FICTIONAL-default-v6','network':network,'destRange':'::/0','priority':1000,
            'nextHopGateway':'https://www.googleapis.com/compute/v1/projects/'+n.PROJECT+'/global/gateways/default-internet-gateway'}]
        self.calls=[];self.fail=None;self.invalid_json=False;self.diagnostic=False;self.mutated=False
    def scope_hash(self):return n.sha(self.path.read_bytes())
    def write_scope(self):self.path.write_bytes(n.canonical(self.scope))
    def fake_popen(self,argv,**kwargs):
        self.calls.append(list(argv))
        self.assertEqual(kwargs['env']['CLOUDSDK_COMPUTE_FORCE_BATCH_REQUEST'],'false')
        self.assertEqual(kwargs['env']['CLOUDSDK_COMPUTE_DISABLE_BATCH_REQUEST'],'true')
        mutation=argv==n.COMMAND
        if mutation:
            self.assertTrue((self.out/'AMENDMENT-CONSUMED.json').exists())
            self.assertFalse(self.mutated,'duplicate mutation')
            self.mutated=True
            name='update';stdout=b'';stderr=('Updated ['+n.URL+'].\n').encode()
        else:
            name=next(key for key,args in n.QUERIES if argv==n.render_read(args))
            stdout=n.canonical((self.after if self.mutated else self.before)[name]);stderr=b''
            if self.invalid_json:stdout=b'not JSON'
        failed=self.fail==name
        if failed:stderr=b'FICTIONAL ERROR; no real request'
        if self.diagnostic:stderr=b'FICTIONAL WARNING; no real request'
        return type('FictionalProcess',(),{'returncode':1 if failed else 0,
                   'communicate':lambda self,timeout:(stdout,stderr)})()
    def phase(self,mode,approval=None):
        with patch('subprocess.Popen',side_effect=self.fake_popen),contextlib.redirect_stdout(io.StringIO()):
            return n.main([mode,'--approved-scope-sha256',approval or self.scope_hash()])
    def preflight(self):self.phase('preflight')
    def test_complete_fake_preflight_once_update_and_independent_verify(self):
        self.preflight();self.phase('amend');self.phase('verify')
        self.assertEqual(sum(c==n.COMMAND for c in self.calls),1)
        self.assertEqual(len(self.calls),33)
        self.assertTrue((self.out/'VERIFIED.json').exists())
    def test_missing_each_SDK_file_refuses_before_process(self):
        for relative in n.SDK_FILES:
            p=Path(self.scope['sdk']['files'][relative]['path']);raw=p.read_bytes();p.unlink()
            try:
                with self.assertRaises((RuntimeError,FileNotFoundError)):n.local_preflight()
            finally:p.write_bytes(raw)
        self.forbidden.assert_not_called()
    def test_changed_each_SDK_hash_refuses_before_process(self):
        for relative in n.SDK_FILES:
            if relative=='VERSION':continue
            p=Path(self.scope['sdk']['files'][relative]['path']);raw=p.read_bytes();p.write_bytes(raw+b'changed')
            try:
                with self.assertRaises(RuntimeError):n.local_preflight()
            finally:p.write_bytes(raw)
        self.forbidden.assert_not_called()
    def test_unexpected_versions_even_with_updated_scope_refuse(self):
        version=Path(self.scope['sdk']['root'])/'VERSION'
        for value in ('589.0.0','591.0.0','590.0.1','not-a-version'):
            version.write_text(value)
            with self.assertRaises(RuntimeError):n.local_preflight()
    def test_missing_launcher_refuses(self):
        self.launcher.unlink()
        with self.assertRaises(FileNotFoundError):n.local_preflight()
    def test_SDK_source_symlink_outside_root_refuses(self):
        source=Path(self.scope['sdk']['root'])/'lib/surface/compute/networks/subnets/update.py'
        source.unlink();outside=self.root/'outside.py';outside.write_text('FICTIONAL')
        source.symlink_to(outside)
        with self.assertRaises(RuntimeError):n.local_preflight()
    def test_changed_python_hash_refuses(self):
        self.scope['pythonSHA256']='0'*64;self.write_scope()
        with self.assertRaises(RuntimeError):n.local_preflight()
    def test_source_pin_change_refuses(self):
        for file in self.scope['sourceSHA256']:
            scope=deepcopy(self.scope);scope['sourceSHA256'][file]='0'*64
            self.path.write_bytes(n.canonical(scope))
            with self.assertRaises(RuntimeError):n.local_preflight()
    def test_incomplete_source_cohort_refuses(self):
        self.scope['sourceSHA256'].pop('deployment/n1v6_runner.py');self.write_scope()
        with self.assertRaises(RuntimeError):n.local_preflight()
    def test_command_or_old_authorization_scope_change_refuses(self):
        for key,value in [('command',n.COMMAND+['--enable-private-ip-google-access']),
                          ('previousAuthorizationReusable',True),('version','53-N1v6-v1')]:
            scope=deepcopy(self.scope);scope[key]=value;self.path.write_bytes(n.canonical(scope))
            with self.assertRaises(RuntimeError):n.local_preflight()
    def test_missing_or_wrong_fresh_approval_refuses_before_cloud(self):
        for argv in (['preflight'],['amend'],['verify'],['preflight','--approved-scope-sha256','0'*64]):
            with self.assertRaises(RuntimeError):n.main(argv)
        self.forbidden.assert_not_called();self.assertFalse(self.out.exists())
    def test_old_evidence_path_cannot_be_reused(self):
        old=self.out.parent/'53-N1v6-owner-caec0d0-20261203-v1'
        self.scope['evidenceDirectory']=str(old);self.write_scope()
        with patch.object(n,'OUT',old),self.assertRaises(RuntimeError):n.local_preflight()
    def test_duplicate_preflight_refuses_without_more_calls(self):
        self.preflight();count=len(self.calls)
        with self.assertRaises(FileExistsError):self.phase('preflight')
        self.assertEqual(len(self.calls),count)
    def test_duplicate_update_refuses_without_more_calls(self):
        self.preflight();self.phase('amend');count=len(self.calls)
        with self.assertRaises(FileExistsError):self.phase('amend')
        self.assertEqual(len(self.calls),count)
    def test_duplicate_verification_refuses_without_more_calls(self):
        self.preflight();self.phase('amend');self.phase('verify');count=len(self.calls)
        with self.assertRaises(FileExistsError):self.phase('verify')
        self.assertEqual(len(self.calls),count)
    def test_partial_read_failure_stops_and_cannot_resume(self):
        self.fail='iam'
        with self.assertRaises(RuntimeError):self.preflight()
        self.assertEqual(len(self.calls),2);self.assertFalse(self.mutated)
        with self.assertRaises(RuntimeError):self.phase('amend')
        self.assertEqual(len(self.calls),2)
    def test_uncertain_update_failure_consumes_intent(self):
        self.preflight();self.fail='update'
        with self.assertRaises(RuntimeError):self.phase('amend')
        self.assertTrue((self.out/'AMENDMENT-CONSUMED.json').exists())
        count=len(self.calls)
        with self.assertRaises(RuntimeError):self.phase('amend')
        self.assertEqual(len(self.calls),count);self.assertEqual(sum(c==n.COMMAND for c in self.calls),1)
    def test_interruption_after_exclusive_intent_cannot_execute(self):
        self.preflight();n.save(self.out/'AMENDMENT-CONSUMED.json',{'interrupted':True})
        count=len(self.calls)
        with self.assertRaises(FileExistsError):self.phase('amend')
        self.assertEqual(len(self.calls),count);self.assertFalse(self.mutated)
    def test_process_start_failure_stops_without_retry(self):
        with patch('subprocess.Popen',side_effect=OSError('FICTIONAL process start failed')) as popen,contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(OSError):n.main(['preflight','--approved-scope-sha256',self.scope_hash()])
            self.assertEqual(popen.call_count,1)
        self.assertTrue((self.out/'STOPPED.json').exists())
    def test_timeout_kills_fixture_process_and_stops_without_retry(self):
        process=type('FictionalTimeoutProcess',(),{'pid':123456789,'wait':lambda self:None,
             'communicate':lambda self,timeout:(_ for _ in ()).throw(subprocess.TimeoutExpired('FICTIONAL',timeout))})()
        with patch('subprocess.Popen',return_value=process) as popen,patch('os.killpg') as kill,contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(subprocess.TimeoutExpired):n.main(['preflight','--approved-scope-sha256',self.scope_hash()])
            self.assertEqual(popen.call_count,1);kill.assert_called_once_with(process.pid,n.signal.SIGKILL)
        self.assertTrue((self.out/'STOPPED.json').exists())
    def test_invalid_JSON_or_warning_stops_first_read(self):
        self.invalid_json=True
        with self.assertRaises(ValueError):self.preflight()
        self.assertEqual(len(self.calls),1)
    def test_read_warning_stops_first_read(self):
        self.diagnostic=True
        with self.assertRaises(RuntimeError):self.preflight()
        self.assertEqual(len(self.calls),1)
    def test_snapshot_tamper_stops_before_update(self):
        self.preflight();(self.out/'before/snapshot.json').write_text('{}')
        with self.assertRaises(RuntimeError):self.phase('amend')
        self.assertFalse(self.mutated)
    def test_stale_or_future_preflight_stops_before_update(self):
        self.preflight();p=self.out/'preflight-PASS.json';record=json.loads(p.read_bytes())
        record['UTC']=(datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(minutes=6)).isoformat();p.write_bytes(n.canonical(record))
        with self.assertRaises(RuntimeError):self.phase('amend')
        self.assertFalse(self.mutated)
    def test_changed_scope_after_preflight_stops_before_update(self):
        self.preflight();approved=self.scope_hash();self.scope['freshOwnerApprovalRequired']='changed';self.write_scope()
        with self.assertRaises(RuntimeError):self.phase('amend',approved)
        self.assertFalse(self.mutated)
    def test_IAM_mismatch_preflight_no_update(self):
        self.before['iam']={'bindings':[]}
        with self.assertRaises(RuntimeError):self.preflight()
        self.assertFalse(self.mutated)
    def test_network_or_policy_or_quota_conflict_refuses(self):
        for key in ('IPv4','PGA','policy','quota','usage'):
            s=deepcopy(self.before)
            if key=='IPv4':s['subnet']['ipCidrRange']='10.93.0.0/26'
            if key=='PGA':s['subnet']['privateIpGoogleAccess']=False
            if key=='policy':s['policy-ipv6']['booleanPolicy']['enforced']=True
            if key=='quota':s['region-quota']['quotas'][0]['limit']=0
            if key=='usage':s['instances']=[{'name':'FICTIONAL conflict'}]
            with self.assertRaises(RuntimeError):n.preflight_checks(s,self.operator)
    def test_bad_or_non_global_or_wrong_prefix_refuses(self):
        for value in ('not-ip','2001:db8::/64','2600:1900:4000::/56'):
            a=deepcopy(self.after);a['subnet']['externalIpv6Prefix']=value
            with self.assertRaises((RuntimeError,ValueError)):n.verify_delta(self.before,a)
    def test_preserved_fields_IAM_routes_and_paid_resource_drift_refuse(self):
        for key in ('IPv4','PGA','IAM','route','paid'):
            a=deepcopy(self.after)
            if key=='IPv4':a['subnet']['ipCidrRange']='10.93.0.0/26'
            if key=='PGA':a['subnet']['privateIpGoogleAccess']=False
            if key=='IAM':a['iam']={}
            if key=='route':a['routes'][0]['destRange']='::/0'
            if key=='paid':a['addresses']=[{'name':'FICTIONAL charged resource'}]
            with self.assertRaises(RuntimeError):n.verify_delta(self.before,a)
    def test_partial_verify_failure_never_marks_success(self):
        self.preflight();self.phase('amend');self.fail='subnet'
        with self.assertRaises(RuntimeError):self.phase('verify')
        self.assertFalse((self.out/'VERIFIED.json').exists())
    def test_refused_verification_delta_cannot_resume(self):
        self.preflight();self.phase('amend');self.after['subnet']['privateIpGoogleAccess']=False
        with self.assertRaises(RuntimeError):self.phase('verify')
        count=len(self.calls)
        with self.assertRaises(RuntimeError):self.phase('verify')
        self.assertEqual(len(self.calls),count)
    def test_exclusive_file_claim_is_never_overwritten(self):
        p=self.root/'claim';n.save(p,{'once':True})
        with self.assertRaises(FileExistsError):n.save(p,{'once':False})
        self.assertEqual(json.loads(p.read_bytes()),{'once':True})

if __name__=='__main__':unittest.main(verbosity=2)
