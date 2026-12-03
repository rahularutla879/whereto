"""N1v6 v2. Default offline; live phases require a fresh exact scope approval."""
from pathlib import Path
import argparse,datetime,hashlib,ipaddress,json,os,re,signal,stat,subprocess,sys

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'backend/.local/53-N1v6-owner-caec0d0-20261203-v2'
SCOPE=ROOT/'deployment/cloud-run/network-N1v6-corrected-PROPOSED-v2.json'
LAUNCHER=Path('/opt/homebrew/bin/gcloud')
VERSION='590.0.0'
PROJECT='where-to-512422';REGION='us-east4';NAME='whereto-staging'
URL='https://www.googleapis.com/compute/v1/projects/'+PROJECT+'/regions/'+REGION+'/subnetworks/'+NAME
COMMAND=['/opt/homebrew/bin/gcloud','compute','networks','subnets','update',NAME,
         '--project='+PROJECT,'--region='+REGION,'--stack-type=IPV4_IPV6','--ipv6-access-type=EXTERNAL','--quiet']
# These relative paths are the observed installed layout, not inferred package paths.
SDK_FILES=('VERSION','bin/gcloud','lib/googlecloudsdk/api_lib/compute/client_adapter.py',
           'lib/googlecloudsdk/api_lib/compute/subnets_utils.py',
           'lib/surface/compute/networks/subnets/update.py',
           'lib/googlecloudsdk/core/properties/sections/compute.py')

def require(ok,label):
    if not ok:raise RuntimeError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':')).encode()
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def save(path,raw):
    if not isinstance(raw,bytes):raw=canonical(raw)
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'wb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    fd=os.open(path.parent,os.O_RDONLY)
    try:os.fsync(fd)
    finally:os.close(fd)
def read(name):return json.loads((OUT/name).read_bytes())
def discover_sdk(launcher):
    resolved=Path(launcher).resolve(strict=True)
    require(resolved.name=='gcloud' and resolved.parent.name=='bin','SDK launcher layout')
    sdk=resolved.parent.parent
    version=(sdk/'VERSION').read_text().strip()
    require(version==VERSION,'unexpected SDK version')
    files={}
    for relative in SDK_FILES:
        path=sdk/relative
        require(path.resolve(strict=True).is_relative_to(sdk) and path.is_file(),'SDK source outside root')
        files[relative]={'path':str(path.resolve(strict=True)),'sha256':sha(path.read_bytes())}
    return {'root':str(sdk),'version':version,'launcherResolved':str(resolved),'files':files}

def local_preflight():
    # Entire function is local data/file inspection. It must not start any subprocess.
    raw=SCOPE.read_bytes();scope=json.loads(raw)
    require(scope['version']=='53-N1v6-corrected-PROPOSED-v2','new authorization scope required')
    require(scope['command']==COMMAND and scope['evidenceDirectory']==str(OUT),'fixed command/evidence scope')
    require(scope['previousAuthorizationReusable'] is False,'old authorization forbidden')
    require(OUT.name!='53-N1v6-owner-caec0d0-20261203-v1','old evidence scope forbidden')
    require(OUT.parent.resolve(strict=True)==OUT.parent,'canonical evidence parent')
    sdk=discover_sdk(LAUNCHER)
    require(sdk==scope['sdk'],'SDK identity/hash changed')
    require(scope['pythonExecutable']==sys.executable and sys.version_info[:2]==(3,12),'pinned Python312')
    require(sha(Path(sys.executable).read_bytes())==scope['pythonSHA256'],'Python identity changed')
    expected_sources={'deployment/n1v6_runner.py','deployment/cloud-run/dual-stack-amendment-PROPOSED-v1.json',
       'deployment/cloud-run/network-N1-enrollment-complete-v1.json',
       'deployment/cloud-run/network-N1v6-stopped-before-cloud-v1.json'}
    require(set(scope['sourceSHA256'])==expected_sources,'complete source pins')
    for file,pin in scope['sourceSHA256'].items():
        path=ROOT/file
        require(not path.is_symlink() and sha(path.read_bytes())==pin,'reviewed source changed')
    previous=json.loads((ROOT/'deployment/cloud-run/network-N1v6-stopped-before-cloud-v1.json').read_bytes())
    require(previous['subnetUpdateInvocations']==0 and previous['attemptStoppedNoAutomaticReuse'] is True,'stopped history mismatch')
    _,operator=env()
    iam=ROOT/'backend/.local/b1-owner-enrollment-20261203/project-identities.json'
    require(sha(iam.read_bytes())==scope['expectedProjectIAMSHA256'],'reviewed IAM baseline changed')
    proposal=json.loads((ROOT/'deployment/cloud-run/dual-stack-amendment-PROPOSED-v1.json').read_bytes())
    require(COMMAND[1:]==proposal['minimalAmendment']['commandForSeparateApproval'][1:],'command drift')
    adapter=Path(sdk['files'][SDK_FILES[2]]['path']).read_text()
    properties=Path(sdk['files'][SDK_FILES[5]]['path']).read_text()
    require('service.client.num_retries = 0' in adapter and "'disable_batch_request'" in properties
            and "'force_batch_request'" in properties,'single-request no-retry source changed')
    return scope,{'localPreflight':'PASS','SDK':sdk,'scopeSHA256':sha(raw),
       'command':COMMAND,'readOnlyCommands':[render_read(args) for _,args in QUERIES],
       'cloudOperations':0,'oldAuthorizationReusable':False}
def env():
    path=ROOT/'backend/.local/b1-owner-enrollment-20261203/operator.json'
    s=path.lstat()
    require(stat.S_ISREG(s.st_mode) and stat.S_IMODE(s.st_mode)==0o600 and s.st_uid==os.getuid(),'private operator metadata')
    operator=json.loads(path.read_bytes())['writerOperator']
    require(sha(('user:'+operator).encode())=='5fc5a2a624174781620bd545f290c505bbfe68cd955c55646c572672fb714897','operator identity')
    return {'HOME':str(Path.home()),'LC_ALL':'C','CLOUDSDK_PYTHON':sys.executable,
      'CLOUDSDK_CORE_ACCOUNT':operator,'CLOUDSDK_CORE_DISABLE_FILE_LOGGING':'true',
      'CLOUDSDK_CORE_DISABLE_PROMPTS':'1','CLOUDSDK_CORE_SHOULD_PROMPT_TO_ENABLE_API':'false',
      'CLOUDSDK_COMPONENT_MANAGER_DISABLE_UPDATE_CHECK':'true',
      'CLOUDSDK_COMPUTE_FORCE_BATCH_REQUEST':'false','CLOUDSDK_COMPUTE_DISABLE_BATCH_REQUEST':'true'},operator

QUERIES=[
 ('auth',['auth','list']),
 ('iam',['projects','get-iam-policy',PROJECT]),
 ('network',['compute','networks','describe',NAME]),
 ('subnet',['compute','networks','subnets','describe',NAME,'--region='+REGION]),
 ('subnets',['compute','networks','subnets','list']),
 ('routes',['compute','routes','list']),
 ('firewalls',['compute','firewall-rules','list']),
 ('routers',['compute','routers','list']),
 ('addresses',['compute','addresses','list']),
 ('instances',['compute','instances','list']),
 ('forwarding-rules',['compute','forwarding-rules','list']),
 ('run',['run','services','list','--region='+REGION]),
 ('project-quota',['compute','project-info','describe']),
 ('region-quota',['compute','regions','describe',REGION]),
 ('policy-ipv6',['resource-manager','org-policies','describe','compute.disableAllIpv6','--effective']),
 ('policy-external',['resource-manager','org-policies','describe','compute.disableVpcExternalIpv6','--effective'])]

def render_read(args):
    return [str(LAUNCHER),*args,'--project='+PROJECT,'--format=json','--quiet']

def call(folder,name,args,*,mutation=False):
    directory=OUT/folder
    full=COMMAND if mutation else render_read(args)
    save(directory/(name+'.intent.json'),{'UTC':now(),'argv':full,'mutation':mutation})
    process=None
    try:
        environment,_=env()
        process=subprocess.Popen(full,env=environment,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE,start_new_session=True)
        try:stdout,stderr=process.communicate(timeout=90 if mutation else 40)
        except BaseException:
            os.killpg(process.pid,signal.SIGKILL);process.wait();raise
        save(directory/(name+'.stdout'),stdout);save(directory/(name+'.stderr'),stderr)
        save(directory/(name+'.exit.json'),{'exit':process.returncode,'UTC':now()})
        require(process.returncode==0,'command exit '+name)
        if mutation:
            # Standard gcloud completion status is allowed; no warnings or prompts.
            lines=[line.strip() for line in stderr.decode().splitlines() if line.strip()]
            require(all(line=='Updated ['+URL+'].' for line in lines),'unexpected update diagnostic')
            require(not re.search(rb'(?i)error|warning|permission|billing|charge|enable api',stdout),'unexpected update output')
            return None
        require(not stderr,'read diagnostic '+name)
        return json.loads(stdout)
    except BaseException:
        save(directory/(name+'.STOP.json'),{'UTC':now(),'noRetry':True,'mutationMayBeUncertain':mutation})
        raise

def snapshot(phase):
    folder=OUT/phase;folder.mkdir(mode=0o700)
    result={}
    for name,args in QUERIES:
        result[name]=call(phase,name,args)
        print(phase+'/'+name+': PASS',flush=True)
    save(folder/'snapshot.json',result)
    return result

def preflight_checks(s,operator):
    require(s['auth']==[{'account':operator,'status':'ACTIVE'}],'authorized accounts changed')
    previous=json.loads((ROOT/'backend/.local/b1-owner-enrollment-20261203/project-identities.json').read_bytes())
    require(s['iam']==previous,'project IAM changed')
    require(any(b['role']=='roles/owner' and 'user:'+operator in b['members'] for b in s['iam']['bindings']),'owner IAM absent')
    n=s['network'];sub=s['subnet']
    require(n['name']==NAME and n['autoCreateSubnetworks'] is False and not n.get('peerings'),'network conflict')
    require(sub['selfLink']==URL and sub['network']==n['selfLink'] and sub['stackType']=='IPV4_ONLY'
            and sub['ipCidrRange']=='10.92.0.0/26' and sub['privateIpGoogleAccess'] is True
            and sub.get('purpose','PRIVATE')=='PRIVATE' and not sub.get('externalIpv6Prefix')
            and not sub.get('internalIpv6Prefix') and not sub.get('secondaryIpRanges'),'subnet mismatch')
    own=[x for x in s['subnets'] if x['network']==n['selfLink']]
    require(own==[sub],'subnet inventory conflict')
    routes=[x for x in s['routes'] if x['network']==n['selfLink']]
    require(sorted(x['destRange'] for x in routes)==['0.0.0.0/0','10.92.0.0/26'],'route conflict')
    require(not [f for f in s['firewalls'] if f['network']==n['selfLink']],'custom firewall conflict')
    for key in ('routers','addresses','instances','forwarding-rules','run'):
        require(s[key]==[],'resource usage conflict '+key)
    for key in ('policy-ipv6','policy-external'):
        require(s[key].get('booleanPolicy',{}).get('enforced',False) is False
                and not s[key].get('listPolicy',{}),'IPv6 policy restriction')
    require(s['region-quota']['name']==REGION and s['region-quota']['status']=='UP','region unavailable')
    quotas={q['metric']:q for q in s['region-quota']['quotas']}
    require('STATIC_EXTERNAL_IPV6_ADDRESS_RANGES' in quotas,'missing regional IPv6 quota')
    q=quotas['STATIC_EXTERNAL_IPV6_ADDRESS_RANGES']
    require(q['limit']>q['usage'] and q['usage']==0,'regional IPv6 quota conflict')
    for q in s['project-quota'].get('quotas',[]):
        if q['metric'] in ('NETWORKS','SUBNETWORKS'):
            require(q['usage']<=q['limit'],'network quota exceeded')

def normalized(items):return sorted(items,key=lambda x:x.get('selfLink',x.get('name','')))
def verify_delta(before,after):
    a=after['subnet'];b=before['subnet']
    require(a.get('stackType')=='IPV4_IPV6' and a.get('ipv6AccessType')=='EXTERNAL','dual stack not active')
    prefix=ipaddress.ip_network(a.get('externalIpv6Prefix',''),strict=True)
    require(prefix.version==6 and prefix.prefixlen==64 and prefix.is_global,'external global /64 absent')
    require(not a.get('internalIpv6Prefix'),'unexpected internal IPv6')
    permitted={'stackType','ipv6AccessType','externalIpv6Prefix','ipv6CidrRange','gatewayAddressV6','fingerprint'}
    require({k:v for k,v in a.items() if k not in permitted}=={k:v for k,v in b.items() if k not in permitted},'unexpected subnet field change')
    if a.get('ipv6CidrRange'):require(ipaddress.ip_network(a['ipv6CidrRange'])==prefix,'IPv6 ranges differ')
    if a.get('gatewayAddressV6'):require(ipaddress.ip_address(a['gatewayAddressV6']) in prefix,'IPv6 gateway outside range')
    require(normalized([x for x in before['subnets'] if x['selfLink']!=URL])==normalized([x for x in after['subnets'] if x['selfLink']!=URL]),'other subnet changed')
    require(next(x for x in after['subnets'] if x['selfLink']==URL)==a,'independent subnet inventory mismatch')
    old=before['routes'];new=after['routes']
    old_by={x['selfLink']:x for x in old};new_by={x['selfLink']:x for x in new}
    require(all(new_by.get(k)==v for k,v in old_by.items()),'existing route changed')
    added=[v for k,v in new_by.items() if k not in old_by]
    require(len(added)==2 and {r['destRange'] for r in added}=={str(prefix),'::/0'},'unexpected added routes')
    require(all(r['network']==a['network'] and r.get('priority')==1000 for r in added),'unexpected IPv6 route network/priority')
    default=next(r for r in added if r['destRange']=='::/0')
    require(default.get('nextHopGateway','').endswith('/global/gateways/default-internet-gateway'),'IPv6 default gateway mismatch')
    local=next(r for r in added if r['destRange']==str(prefix))
    require(local.get('nextHopNetwork')==a['network'],'IPv6 subnet route mismatch')
    for key in ('auth','iam','network','firewalls','routers','addresses','instances','forwarding-rules','run','policy-ipv6','policy-external'):
        left,right=before[key],after[key]
        if isinstance(left,list):left,right=normalized(left),normalized(right)
        require(left==right,'unexpected state change '+key)
    require(before['project-quota']==after['project-quota'],'project quota/settings change')
    br,ar=before['region-quota'],after['region-quota']
    require({k:v for k,v in br.items() if k!='quotas'}=={k:v for k,v in ar.items() if k!='quotas'},'region metadata change')
    bq={q['metric']:q for q in br['quotas']};aq={q['metric']:q for q in ar['quotas']}
    require(set(bq)==set(aq),'quota list change')
    for metric,q in bq.items():
        expected=dict(q)
        if metric=='STATIC_EXTERNAL_IPV6_ADDRESS_RANGES':
            require(aq[metric]['usage'] in (q['usage'],q['usage']+1),'unexpected IPv6 quota usage')
            expected['usage']=aq[metric]['usage']
        require(aq[metric]==expected,'unexpected quota delta '+metric)
    return str(prefix)

def execute_phase(mode,approved_hash):
    scope,local=local_preflight()
    require(approved_hash==local['scopeSHA256'],'fresh exact owner scope approval required')
    require(mode in ('preflight','amend','verify'),'unknown live phase')
    require(not (OUT/'STOPPED.json').exists(),'attempt stopped; no reuse')
    if mode=='preflight':
        OUT.mkdir(mode=0o700)
        save(OUT/'scope.json',{'UTC':now(),'onceOnlyOwnerAuthorization':True,'command':COMMAND,'scopeSHA256':approved_hash,
            'priceReference':'https://cloud.google.com/vpc/network-pricing','fixedExternalIPv6SubnetAddressCharge':'No charge per official documentation; posted invoice not measured'})
        s=snapshot('before');_,operator=env();preflight_checks(s,operator)
        save(OUT/'preflight-PASS.json',{'UTC':now(),'snapshotSHA256':sha((OUT/'before/snapshot.json').read_bytes()),'command':COMMAND,'scopeSHA256':approved_hash})
        print('PREFLIGHT PASS; no amendment attempted',flush=True)
    elif mode=='amend':
        require(read('scope.json')['scopeSHA256']==approved_hash,'source/scope changed')
        passed=read('preflight-PASS.json')
        require(passed['scopeSHA256']==approved_hash and passed['command']==COMMAND,'preflight scope changed')
        require(sha((OUT/'before/snapshot.json').read_bytes())==passed['snapshotSHA256'],'preflight changed')
        age=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat(passed['UTC'])).total_seconds()
        require(0<=age<300,'stale preflight')
        (OUT/'amend').mkdir(mode=0o700)
        # This durable intent is created before the sole gcloud update invocation.
        save(OUT/'AMENDMENT-CONSUMED.json',{'UTC':now(),'attempt':1,'command':COMMAND,'noRetry':True})
        call('amend','update',[],mutation=True)
        save(OUT/'amend/PASS.json',{'UTC':now(),'exit':0,'attempts':1})
        print('UPDATE EXIT 0 ONCE; independent verification required',flush=True)
    elif mode=='verify':
        require((OUT/'amend/PASS.json').exists(),'update not confirmed')
        require(read('scope.json')['scopeSHA256']==approved_hash,'source/scope changed')
        after=snapshot('after');prefix=verify_delta(read('before/snapshot.json'),after)
        save(OUT/'VERIFIED.json',{'UTC':now(),'prefix':prefix,'mutationAttempts':1,'verified':True})
        print('VERIFIED: '+prefix,flush=True)

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase',choices=('offline','preflight','amend','verify'),nargs='?',default='offline')
    parser.add_argument('--approved-scope-sha256')
    args=parser.parse_args(argv)
    if args.phase=='offline':
        _,result=local_preflight()
        print(json.dumps(result,sort_keys=True))
        return 0
    try:
        execute_phase(args.phase,args.approved_scope_sha256)
        return 0
    except BaseException:
        if OUT.is_dir() and not (OUT/'STOPPED.json').exists():
            save(OUT/'STOPPED.json',{'UTC':now(),'phase':args.phase,'noRetry':True})
        raise

if __name__=='__main__':
    try:raise SystemExit(main())
    except SystemExit:raise
    except BaseException as error:
        print('STOP: '+type(error).__name__+': '+str(error)+'; no retry or repair',flush=True)
        raise SystemExit(1)
