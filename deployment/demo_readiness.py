"""Offline-only source checks and IAM approval rendering. No cloud executor."""
import collections
import hashlib
import json
import shlex
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCOPE = ROOT / 'deployment/cloud-run/demo-connectivity-PROPOSED-v1.json'
AGENT = 'serviceAccount:service-895186533714@serverless-robot-prod.iam.gserviceaccount.com'
ROLE = 'roles/compute.publicIpAdmin'
CONDITION = {'title': 'whereto-ipv6-connectivity-review-v1',
             'description': 'Temporary external IPv6 Direct VPC preparation only',
             'expression': 'request.time < timestamp("2026-12-05T00:00:00Z")'}


def iam_command():
    return ['/opt/homebrew/bin/gcloud', 'projects', 'add-iam-policy-binding', 'where-to-512422',
            '--member=' + AGENT, '--role=' + ROLE,
            '--condition=' + ','.join(k + '=' + CONDITION[k] for k in ('expression', 'title', 'description')),
            '--quiet']


def validate_iam_delta(before, after):
    """Admit exactly one temporary agent binding; preserve every unrelated policy field."""
    def bindings(policy):
        values = []
        for b in policy.get('bindings', []):
            if set(b) - {'role', 'members', 'condition'}:
                raise ValueError('unknown IAM binding field')
            if len(b['members']) != len(set(b['members'])):
                raise ValueError('duplicate IAM members')
            values.append(json.dumps({**b, 'members': sorted(b['members'])}, sort_keys=True))
        return collections.Counter(values)
    old, new = bindings(before), bindings(after)
    if any(b['role'] == ROLE and AGENT in b['members'] for b in before.get('bindings', [])):
        raise ValueError('grant exists: refuse duplicate or uncertain execution')
    expected = json.dumps({'role': ROLE, 'members': [AGENT], 'condition': CONDITION}, sort_keys=True)
    if new != old + collections.Counter([expected]):
        raise ValueError('unrelated IAM change or missing exact grant')
    excluded = {'bindings', 'etag', 'version'}
    if {k:v for k,v in before.items() if k not in excluded} != {k:v for k,v in after.items() if k not in excluded}:
        raise ValueError('unrelated IAM policy field changed')
    if after.get('version') != 3 or not after.get('etag') or after['etag'] == before.get('etag'):
        raise ValueError('new version3 policy/etag required')
    return True


def prepare():
    scope = json.loads(SCOPE.read_bytes())
    if scope['authorized'] is not False or scope['executionReady'] is not False:
        raise ValueError('preparation cannot confer execution authority')
    for name, expected in scope['sourceSHA256'].items():
        file = ROOT / name
        if not file.resolve().is_relative_to(ROOT) or file.is_symlink() or hashlib.sha256(file.read_bytes()).hexdigest() != expected:
            raise ValueError('source changed: ' + name)
    if scope['IAM']['commandForSeparateApproval'] != iam_command():
        raise ValueError('exact one-binding proposal changed')
    sdk = scope['SDK']
    if str(Path('/opt/homebrew/bin/gcloud').resolve(strict=True)) != sdk['launcherResolved']:
        raise ValueError('SDK launcher changed')
    if (Path(sdk['root']) / 'VERSION').read_text().strip() != '590.0.0':
        raise ValueError('SDK version changed')
    for relative, expected in sdk['files'].items():
        file = Path(sdk['root']) / relative
        if str(file.resolve(strict=True)) != expected['path'] or hashlib.sha256(file.read_bytes()).hexdigest() != expected['sha256']:
            raise ValueError('SDK source changed')
    # Reuse the current publication verifier, not a second image-identity format.
    from deployment.hosting_batch import published_config
    config = published_config()
    if set(scope['publishedAMD64Manifests']) != set(config['workloads']):
        raise ValueError('exact six published roles required')
    for role, workload in config['workloads'].items():
        if scope['publishedAMD64Manifests'][role] != workload['registryManifest']:
            raise ValueError('published image changed')
    if len(config['workloads']) != 6:
        raise ValueError('six roles required')
    return {'verifiedOffline': True, 'cloudOperations': 0, 'executionReady': False,
            'scopeSHA256': hashlib.sha256(SCOPE.read_bytes()).hexdigest(),
            'IAMCommandForSeparateApproval': shlex.join(iam_command()),
            'probeDeployCommand': None, 'reason': scope['TLSProbe']['unresolvedGates']}


if __name__ == '__main__':
    print(json.dumps(prepare(), indent=2, sort_keys=True))
