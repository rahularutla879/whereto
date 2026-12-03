"""Strict OFFLINE validation of the one captured N1v6 amendment. No executor.

This does not import, change or resume the stopped runner. It reads pinned local
metadata and accepts only this amendment's documented, exact automatic delta.
"""
from pathlib import Path, PurePosixPath
import base64
import datetime
import hashlib
import ipaddress
import json
import re
import stat

ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/'deployment/cloud-run/network-N1v6-evidence-bindings-v3.json'
PROJECT='where-to-512422'
NETWORK=f'https://www.googleapis.com/compute/v1/projects/{PROJECT}/global/networks/whereto-staging'
SUBNET=f'https://www.googleapis.com/compute/v1/projects/{PROJECT}/regions/us-east4/subnetworks/whereto-staging'
PREFIX='2600:1900:4090:b9f::/64'
CATEGORIES={'addresses','auth','firewalls','forwarding-rules','iam','instances','network','policy-external',
            'policy-ipv6','project-quota','region-quota','routers','routes','run','subnet','subnets'}

class Refused(ValueError):pass
def require(condition,label):
    if not condition:raise Refused(label)
def digest(raw):return hashlib.sha256(raw).hexdigest()
def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def equal(left,right):return canonical(left)==canonical(right)
def decode(raw):
    def pairs(items):
        value={}
        for key,item in items:
            require(key not in value,'duplicate JSON key');value[key]=item
        return value
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(Refused('nonfinite JSON')))
def bytes_at(path):
    require(not path.is_symlink(),'symlink evidence')
    s=path.stat()
    require(stat.S_ISREG(s.st_mode) and 0<s.st_size<=4*1024**2,'bounded regular evidence')
    return path.read_bytes()
def keyed(items,field):
    require(type(items)is list,'inventory list')
    values={}
    for item in items:
        require(type(item)is dict and type(item.get(field))is str and item[field] not in values,'duplicate/missing inventory identity')
        values[item[field]]=item
    return values
def timestamp(value):return datetime.datetime.fromisoformat(value)

def verify_delta(before,after,*,start,end):
    require(set(before)==set(after)==CATEGORIES,'complete captured categories')
    for key in CATEGORIES-{'subnet','subnets','routes'}:
        require(equal(before[key],after[key]),'unrelated change: '+key)
    b,a=before['subnet'],after['subnet']
    require(b.get('selfLink')==a.get('selfLink')==SUBNET and b.get('network')==a.get('network')==NETWORK,'target identity')
    require(b.get('ipCidrRange')==a.get('ipCidrRange')=='10.92.0.0/26'
            and b.get('privateIpGoogleAccess')is True and a.get('privateIpGoogleAccess')is True,'IPv4/PGA preservation')
    added={'ipv6AccessType','externalIpv6Prefix','ipv6GceEndpoint'}
    changed={'stackType','fingerprint'}|added
    require(not (set(b)&added) and set(a)==set(b)|added,'exact added subnet fields')
    require(equal({k:v for k,v in b.items() if k not in changed},{k:v for k,v in a.items() if k not in changed}),'unrelated subnet field')
    require(b.get('stackType')=='IPV4_ONLY' and a.get('stackType')=='IPV4_IPV6','stack transition')
    require(a['ipv6AccessType']=='EXTERNAL' and a['ipv6GceEndpoint']=='VM_AND_FR','exact documented endpoint/access')
    require(a['externalIpv6Prefix']==PREFIX,'captured assignment only')
    prefix=ipaddress.ip_network(PREFIX,strict=True)
    require(prefix.version==6 and prefix.prefixlen==64 and prefix.is_global,'global /64')
    require(a['fingerprint']!=b['fingerprint'],'changed subnet fingerprint')
    for value in (a['fingerprint'],b['fingerprint']):
        require(len(base64.b64decode(value,validate=True))==8,'fingerprint encoding')
    sub_b,sub_a=keyed(before['subnets'],'selfLink'),keyed(after['subnets'],'selfLink')
    require(set(sub_b)==set(sub_a) and equal(sub_b.get(SUBNET),b) and equal(sub_a.get(SUBNET),a),'independent subnet inventory')
    require(all(equal(value,sub_a[key]) for key,value in sub_b.items() if key!=SUBNET),'other subnet changed')
    rb,ra=keyed(before['routes'],'selfLink'),keyed(after['routes'],'selfLink')
    require(all(equal(ra.get(key),value) for key,value in rb.items()),'old route removed/changed')
    new=[value for key,value in ra.items() if key not in rb]
    require(len(new)==2 and {r.get('destRange') for r in new}=={PREFIX,'::/0'},'exactly two expected IPv6 routes')
    require(len({r.get('id') for r in after['routes']})==len(after['routes']),'duplicate route ID')
    t0,t1=timestamp(start),timestamp(end)
    for r in new:
        local=r['destRange']==PREFIX
        hop='nextHopNetwork' if local else 'nextHopGateway'
        require(set(r)=={'creationTimestamp','description','destRange','id','kind','name','network','priority','selfLink',hop},'unexpected route fields')
        require(r['network']==NETWORK and r['kind']=='compute#route','route resource/network')
        require(type(r['priority'])is int and r['priority']==(0 if local else 1000),'route-specific exact priority')
        require(r[hop]==(NETWORK if local else f'https://www.googleapis.com/compute/v1/projects/{PROJECT}/global/gateways/default-internet-gateway'),'exact next hop')
        require(re.fullmatch(r'default-route-r-[0-9a-f]{16}' if local else r'default-route-[0-9a-f]{16}',r['name']),'system route name')
        require(r['selfLink']==f'https://www.googleapis.com/compute/v1/projects/{PROJECT}/global/routes/'+r['name'],'route identity')
        require(type(r['id'])is str and re.fullmatch('[1-9][0-9]*',r['id']),'server route ID')
        require(t0<=timestamp(r['creationTimestamp'])<=t1,'route creation outside authorized update')
        require(r['description']==(f'Default local ipv6 route to the subnetwork {PREFIX}.' if local else 'IPv6 default route to the Internet'),'captured automatic route description')
    existing_local=[r for r in before['routes'] if r.get('nextHopNetwork')]
    require(existing_local and all(r['priority']==0 for r in existing_local),'captured preexisting subnet-route convention')
    return {'verifiedFromCapturedEvidence':True,'externalIpv6Prefix':PREFIX,
      'onlyChangedCategories':['routes','subnet','subnets'],
      'onlyChangedSubnetFields':sorted(changed),'existingSubnetRoutesAtPriority0':len(existing_local),
      'preservedSubnetCount':len(sub_b),'otherSubnetsUnchanged':len(sub_b)-1,
      'existingRoutesUnchanged':len(rb),'addedRoutes':{'subnetPriority':0,'defaultPriority':1000},
      'allOtherCapturedCategoriesUnchanged':sorted(CATEGORIES-{'subnet','subnets','routes'}),
      'currentCloudStateOrConnectivityVerified':False,'amendmentMustNeverBeRepeated':True}

def verify_captured():
    binding=decode(bytes_at(MANIFEST))
    require(binding['version']=='53-N1v6-evidence-bindings-v3','binding version')
    for file,pin in binding['preservedSourceSHA256'].items():
        require(digest(bytes_at(ROOT/file))==pin,'preserved source changed')
    stopped=decode(bytes_at(ROOT/binding['stoppedRecord']))
    require(stopped['result']=='UPDATE_SUCCEEDED_ONCE_VERIFICATION_STOPPED'
            and stopped['amendment']['invocations']==1 and stopped['amendment']['exit']==0,'one successful consumed amendment')
    evidence=ROOT/stopped['privateEvidenceDirectoryRelative']
    require(evidence.resolve(strict=True)==evidence,'canonical preserved evidence')
    index_raw=bytes_at(evidence/'evidence-index.json')
    require(digest(index_raw)==stopped['evidenceIndexSHA256']==binding['evidenceIndexSHA256'],'evidence index identity')
    index=decode(index_raw)
    require(len(index)==stopped['evidenceFilesIndexed']==139,'complete evidence index')
    require({str(p.relative_to(evidence)) for p in evidence.rglob('*') if p.is_file()}==set(index)|{'evidence-index.json'},'unindexed evidence artifact')
    for file,pin in index.items():
        relative=PurePosixPath(file)
        require(not relative.is_absolute() and '..' not in relative.parts,'evidence path escape')
        path=evidence/file
        # Empty successful stderr is intentional; still hash it exactly.
        require(not path.is_symlink() and path.is_file() and path.stat().st_size<=4*1024**2,'regular indexed evidence')
        require(digest(path.read_bytes())==pin,'captured evidence changed')
    read=lambda file:decode((evidence/file).read_bytes())
    require(not (evidence/'VERIFIED.json').exists(),'do not rewrite historical failure')
    require(read('STOPPED.json')['phase']=='verify' and read('STOPPED.json')['noRetry']is True,'stopped state')
    consumed=read('AMENDMENT-CONSUMED.json');done=read('amend/PASS.json')
    require(consumed['attempt']==done['attempts']==1 and consumed['noRetry']is True and done['exit']==0,'exclusive consumed intent')
    scope=decode(bytes_at(ROOT/binding['approvedScope']))
    require(digest(bytes_at(ROOT/binding['approvedScope']))==stopped['approvedScopeSHA256'],'original approval identity')
    require(read('scope.json')['scopeSHA256']==stopped['approvedScopeSHA256'],'captured approval binding')
    require(read('amend/update.intent.json')['argv']==consumed['command']==scope['command'],'exact one update command')
    require(read('amend/update.exit.json')['exit']==0,'update exit')
    require(len(list((evidence/'amend').glob('*.intent.json')))==1,'exact mutation intent count')
    before,after=read('before/snapshot.json'),read('after/snapshot.json')
    require(read('preflight-PASS.json')['snapshotSHA256']==digest((evidence/'before/snapshot.json').read_bytes()),'preflight evidence binding')
    for phase,snapshot in (('before',before),('after',after)):
        require(len(list((evidence/phase).glob('*.intent.json')))==16,'read-only invocation count')
        plans={tuple(v) for v in scope['freshReadOnlyCommands']}
        require(len(plans)==16,'complete read-only plan')
        for name in CATEGORIES:
            intent=read(f'{phase}/{name}.intent.json')
            require(tuple(intent['argv']) in plans and intent['mutation']is False,'fixed read-only plan')
            plans.remove(tuple(intent['argv']))
            require(read(f'{phase}/{name}.exit.json')['exit']==0,'metadata exit')
            require((evidence/f'{phase}/{name}.stderr').read_bytes()==b'','metadata diagnostic')
            require(equal(read(f'{phase}/{name}.stdout'),snapshot[name]),'snapshot differs from individual readback')
    result=verify_delta(before,after,start=read('amend/update.intent.json')['UTC'],end=read('amend/update.exit.json')['UTC'])
    result.update(evidenceFilesHashVerified=139,updateInvocations=1,newCloudOperations=0,
                  afterCaptureUTC=read('STOPPED.json')['UTC'])
    return result

if __name__=='__main__':
    print(json.dumps(verify_captured(),sort_keys=True))
