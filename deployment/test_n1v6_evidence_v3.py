"""Offline captured-evidence acceptance/refusal; original evidence is read-only."""
from copy import deepcopy
from pathlib import Path
import contextlib,io,json,shutil,tempfile,unittest
from unittest.mock import patch
from deployment import n1v6_evidence_v3 as v

class CapturedDeltaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.binding=v.decode(v.MANIFEST.read_bytes())
        cls.stopped=v.decode((v.ROOT/cls.binding['stoppedRecord']).read_bytes())
        cls.evidence=v.ROOT/cls.stopped['privateEvidenceDirectoryRelative']
        cls.original={str(p):v.digest(p.read_bytes()) for p in cls.evidence.rglob('*') if p.is_file()}
    @classmethod
    def tearDownClass(cls):
        assert all(v.digest(Path(p).read_bytes())==pin for p,pin in cls.original.items()),'original evidence changed'
    def setUp(self):
        self.before=v.decode((self.evidence/'before/snapshot.json').read_bytes())
        self.after=v.decode((self.evidence/'after/snapshot.json').read_bytes())
        self.start=v.decode((self.evidence/'amend/update.intent.json').read_bytes())['UTC']
        self.end=v.decode((self.evidence/'amend/update.exit.json').read_bytes())['UTC']
        self.addCleanup(patch.stopall)
        patch('subprocess.Popen',side_effect=AssertionError('process forbidden')).start()
        patch('socket.socket',side_effect=AssertionError('network forbidden')).start()
    def check(self):return v.verify_delta(self.before,self.after,start=self.start,end=self.end)
    def reject(self):
        with self.assertRaises((v.Refused,ValueError,KeyError)):self.check()
    def test_complete_actual_captured_evidence(self):
        result=v.verify_captured()
        self.assertTrue(result['verifiedFromCapturedEvidence'])
        self.assertEqual(result['evidenceFilesHashVerified'],139)
        self.assertEqual(result['existingRoutesUnchanged'],45)
        self.assertEqual(result['otherSubnetsUnchanged'],42)
        self.assertEqual(result['existingSubnetRoutesAtPriority0'],43)
        self.assertEqual(result['newCloudOperations'],0)
    def test_captured_exact_delta_positive(self):
        self.assertEqual(self.check()['addedRoutes'],{'subnetPriority':0,'defaultPriority':1000})
    def test_all_other_captured_categories_must_be_identical(self):
        original=deepcopy(self.after)
        for key in v.CATEGORIES-{'subnet','subnets','routes'}:
            self.after=deepcopy(original);self.after[key]={'UNRELATED':'CHANGE'}
            with self.subTest(key=key):self.reject()
    def test_missing_or_new_top_level_categories_refuse(self):
        self.after['unknown']={};self.reject()
        self.after.pop('unknown');self.after.pop('auth');self.reject()
    def test_boolean_integer_type_substitution_is_not_equal(self):
        self.after['network']['autoCreateSubnetworks']=0;self.reject()
    def test_all_unrelated_subnet_fields_must_remain_equal(self):
        original=deepcopy(self.after)
        for key in self.before['subnet']:
            if key in ('stackType','fingerprint'):continue
            self.after=deepcopy(original);self.after['subnet'][key]='UNRELATED CHANGE'
            with self.subTest(key=key):self.reject()
    def test_new_unknown_subnet_field_refuses(self):
        self.after['subnet']['unexpectedOutputOnlyField']=True;self.reject()
    def test_internal_IPv6_or_private_access_addition_refuses(self):
        self.after['subnet']['internalIpv6Prefix']='fd20::/64';self.reject()
    def test_VM_ONLY_or_unknown_endpoint_refuses(self):
        for value in ('VM_ONLY','UNKNOWN',None):
            self.after['subnet']['ipv6GceEndpoint']=value;self.reject()
    def test_changed_access_type_or_stack_refuses(self):
        self.after['subnet']['ipv6AccessType']='INTERNAL';self.reject()
        self.after['subnet']['ipv6AccessType']='EXTERNAL';self.after['subnet']['stackType']='IPV6_ONLY';self.reject()
    def test_other_global_prefix_is_not_whitelisted(self):
        self.after['subnet']['externalIpv6Prefix']='2600:1900:4090:ba0::/64';self.reject()
    def test_malformed_or_unchanged_fingerprint_refuses(self):
        self.after['subnet']['fingerprint']='malformed';self.reject()
        self.after['subnet']['fingerprint']=self.before['subnet']['fingerprint'];self.reject()
    def test_describe_list_disagreement_refuses(self):
        next(s for s in self.after['subnets'] if s['selfLink']==v.SUBNET)['fingerprint']='mismatch';self.reject()
    def test_other_subnet_change_refuses(self):
        next(s for s in self.after['subnets'] if s['selfLink']!=v.SUBNET)['privateIpGoogleAccess']=True
        self.reject()
    def test_new_or_removed_subnet_refuses(self):
        self.after['subnets'].pop();self.reject()
    def test_duplicate_subnet_identity_refuses(self):
        self.after['subnets'].append(deepcopy(self.after['subnets'][0]));self.reject()
    def test_old_IPv4_route_change_refuses(self):
        self.after['routes'][0]['priority']=17;self.reject()
    def test_old_route_removal_refuses(self):
        self.after['routes'].pop(0);self.reject()
    def test_third_route_or_duplicate_identity_refuses(self):
        self.after['routes'].append(deepcopy(self.after['routes'][-1]));self.reject()
    def new_route(self,local):
        return next(r for r in self.after['routes'] if r['destRange']==(v.PREFIX if local else '::/0'))
    def test_subnet_priority1000_and_default_priority0_refuse(self):
        self.new_route(True)['priority']=1000;self.reject()
        self.new_route(True)['priority']=0;self.new_route(False)['priority']=0;self.reject()
    def test_priority_boolean_not_accepted_as_zero(self):
        self.new_route(True)['priority']=False;self.reject()
    def test_next_hop_or_network_change_refuses(self):
        self.new_route(True)['nextHopNetwork']='different network';self.reject()
        self.new_route(True)['nextHopNetwork']=v.NETWORK;self.new_route(False)['network']='different network';self.reject()
    def test_extra_route_tag_warning_or_next_hop_refuses(self):
        for field,value in [('tags',[]),('warnings',[]),('nextHopInstance','VM')]:
            self.new_route(True)[field]=value;self.reject();self.new_route(True).pop(field)
    def test_route_wrong_kind_name_identity_description_refuses(self):
        r=self.new_route(True);original=deepcopy(r)
        for field,value in [('kind','compute#other'),('name','custom-route'),('id','0'),('description','custom description')]:
            r.update(original);r[field]=value;self.reject()
    def test_created_outside_update_window_refuses(self):
        self.new_route(True)['creationTimestamp']='2026-12-02T00:00:00+00:00';self.reject()
        self.new_route(True)['creationTimestamp']='2026-12-04T00:00:00+00:00';self.reject()
    def test_duplicate_JSON_and_nonfinite_values_refuse(self):
        for raw in (b'{"same":1,"same":2}',b'{"bad":NaN}'):
            with self.assertRaises(v.Refused):v.decode(raw)

class EvidenceIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.original_root=v.ROOT
        self.binding=v.decode(v.MANIFEST.read_bytes())
        self.temp=tempfile.TemporaryDirectory(prefix='n1v6-v3-integrity-',dir='/private/tmp')
        self.root=Path(self.temp.name)
        for file in self.binding['preservedSourceSHA256']:
            target=self.root/file;target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(v.ROOT/file,target)
        stopped=v.decode((v.ROOT/self.binding['stoppedRecord']).read_bytes())
        self.evidence=self.root/stopped['privateEvidenceDirectoryRelative']
        shutil.copytree(v.ROOT/stopped['privateEvidenceDirectoryRelative'],self.evidence)
        manifest=self.root/v.MANIFEST.relative_to(v.ROOT);manifest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(v.MANIFEST,manifest)
        self.addCleanup(self.temp.cleanup);self.addCleanup(patch.stopall)
        patch.object(v,'ROOT',self.root).start();patch.object(v,'MANIFEST',manifest).start()
        patch('subprocess.Popen',side_effect=AssertionError('process forbidden')).start()
        patch('socket.socket',side_effect=AssertionError('network forbidden')).start()
    def reject(self):
        with self.assertRaises((v.Refused,FileNotFoundError)):v.verify_captured()
    def test_copied_capture_positive_no_executor(self):self.assertTrue(v.verify_captured()['verifiedFromCapturedEvidence'])
    def test_corrupt_snapshot_refuses(self):
        (self.evidence/'after/snapshot.json').write_text('{}');self.reject()
    def test_missing_indexed_file_refuses(self):
        (self.evidence/'before/subnet.stdout').unlink();self.reject()
    def test_extra_unindexed_artifact_refuses(self):
        (self.evidence/'unrecorded-command.intent').write_text('{}');self.reject()
    def test_modified_index_refuses(self):
        p=self.evidence/'evidence-index.json';p.write_bytes(p.read_bytes()+b' ');self.reject()
    def test_symlink_indexed_file_refuses(self):
        p=self.evidence/'after/subnet.stdout';p.unlink();p.symlink_to(self.evidence/'before/subnet.stdout');self.reject()
    def test_preserved_runner_or_failure_record_changed_refuses(self):
        p=self.root/'deployment/n1v6_runner.py';p.write_bytes(p.read_bytes()+b'\n');self.reject()
    def test_forged_historical_success_marker_refuses(self):
        (self.evidence/'VERIFIED.json').write_text('{}');self.reject()

if __name__=='__main__':unittest.main(verbosity=2)
