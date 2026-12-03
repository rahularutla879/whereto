# Next private-demo actions — December 3, 2026

Preparation from `79be3d96410051a4391f18b0962568c0f44e19cd`. N1 and N1v6 are complete and permanently consumed. B1 stays deferred, unchanged. No cloud mutation, database connection, secret access, purchase or provider call occurred. The [source-bound proposal](../deployment/cloud-run/demo-connectivity-PROPOSED-v1.json) contains exact identities, six existing published manifests, cost assumptions and unfilled gates. It is not execution authority.

## Current account findings

- **Supabase:** signed-in dashboard shows one organization, `Where To`, Free, with one project, `whereto`. The new-project form is available without a quota warning, and specific `us-east-1` is offered. [Supabase's rule](https://supabase.com/docs/guides/platform/billing-on-supabase) is two active Free projects across organizations where the account is Owner or Administrator; paused projects do not count. **One remaining slot is inferred from the account inventory and form**, not guaranteed regional allocation. Nothing was created, no password entered/generated, no SQL/data/settings opened. Smallest new target: one `whereto-private-demo` Free project in that organization, specific North Virginia `us-east-1`, no GitHub integration and Data API disabled. Its actual ref, PostgreSQL version, host, CA, capacity and empty baseline remain unverified until separately approved creation. GCP `us-east4` and Supabase `us-east-1` are different provider region identifiers.
- **Redis:** authenticated unpaid configuration reconfirmed **Essentials / Google Cloud / us-east4 / RAM-only250MB / dataset250MB / HA None / persistence None / version8.8 offered / $6 per month, $0.008 per hour displayed, before tax**. UI shows100GBnetwork,256connections,4CIDR rules,1000ops/sec. Monthly and hourly display are rounded; do not infer exact744-hour billing from either. No payment method is enrolled. Draft cancelled and zero databases independently observed afterward. The default HA+AOF configuration instead quoted$10 with125MBdataset; noHA+AOF quoted$7. Never accept those defaults silently.
- **Run agent:** three fresh read-only CLI queries at `2026-12-03T19:29:32Z` read the public-IP role, default Run-agent role and project policy. The exact agent `service-895186533714@serverless-robot-prod.iam.gserviceaccount.com` has only `roles/run.serviceAgent` in that project policy. Public-IP role absent there. This is not a full hierarchy/deny/effective-permissions simulation. Private raw responses remain0700/0600 under `backend/.local/demo-readiness-20261203-v2`; only sanitized agent bindings, role permissions and response hashes are committed. An earlier sandbox invocation stopped before its first query because gcloud could not open credentials.db; the authorized read-only queries then succeeded outside that sandbox. No credential values were read or printed.

## IPv6 IAM: documented requirement, broad permission set

[Cloud Run's external dual-stack instructions](https://docs.cloud.google.com/run/docs/configuring/vpc-dual-stack-subnet) explicitly require **Compute Public IP Admin on the service agent**. The default Run role already contains some regional address operations, but that does not establish external IPv6 sufficiency. Fresh role metadata enumerates51permissions, including regional and global addresses, internal address operations, public advertised/delegated prefixes and tag/policy changes. [Role definition](https://docs.cloud.google.com/iam/docs/roles-permissions/compute).

This is a documented supported predefined role requirement, **not proof that all51individual permissions are necessary**. No smaller officially specified permission set for this external-IPv6 path was found. A guessed custom `addresses.use` subset is not a verified supported alternative. A subnet-only grant/resource-name condition would not establish project-level address/prefix create/list permissions; do not describe it as confinement to `whereto-staging` or `us-east4`. Internal IPv6 does not reach the public Supabase endpoint; NAT64 is unsupported; paid Supabase IPv4 changes the selected cost/path. None is an enrolled replacement.

Smallest **verified supported predefined-role request**: one project-level binding, only this existing Google-managed agent, retain `roles/run.serviceAgent`, no workload/human/organization/folder grants. The prepared request narrows **time**, expiring at **2026-12-05T00:00:00Z**; it does not narrow resource/region reach. During that window the agent can manage project-wide address/prefix resources, including later NAT addresses. Expiry disables the additional access but leaves a conditional policy entry. Cold starts after expiry can fail; renewal or removal needs separate approval. Do not grant now merely to leave it idle while image/target gates remain. [IAM Conditions](https://docs.cloud.google.com/iam/docs/conditions-overview).

Exact proposed command, **not executed**:

```sh
/opt/homebrew/bin/gcloud projects add-iam-policy-binding where-to-512422 \
  --member=serviceAccount:service-895186533714@serverless-robot-prod.iam.gserviceaccount.com \
  --role=roles/compute.publicIpAdmin \
  '--condition=expression=request.time < timestamp("2026-12-05T00:00:00Z"),title=whereto-ipv6-connectivity-review-v1,description=Temporary external IPv6 Direct VPC preparation only' \
  --quiet
```

Before a later attempt: independently verify source/scope/SDK/agent and fresh policy-v3/role/permission state, future expiry and no duplicate binding; create an exclusive local intent, invoke only the approved command once and independently validate the complete policy delta with `validate_iam_delta`. Stop on errors/conflicts/unexpected changes; no repair/replay or automatic renewal. Fresh policy may differ from the captured baseline: review rather than overwrite it. IAM itself has no expected immediate charge. This request authorizes neither IP allocation nor a workload.

## Bounded connectivity test prepared, not deployable yet

[`deployment/ipv6_tls_probe.py`](../deployment/ipv6_tls_probe.py) uses only Python's standard library. It refuses the original `whereto` project ref, credentials/extra target fields, IPv4/local/mapped/tunnel/scoped addresses, hostname substitution and changed public CA hash. Against a separately enrolled empty project's pinned direct IPv6 address it opens **one**5432socket, checks local source inside verified `2600:1900:4090:b9f::/64`, sends exactly PostgreSQL's8-byteSSLRequest, requires`S`, then verifies CA chain, hostname and TLS≥1.2. No authentication message or SQL follows. Shared20-second socket deadline plus CLI hard alarm; zero DNS, retries or fallback. Certificate/peer/source/deadline failure stops. Successful TLS does not prove SQL credentials/capacity or the application.

Proposed hosted test: one temporary Cloud Run **job**, not a seventh permanent service, using the existing backend amd64 digest and existing backend workload identity, overriding app startup with the exact reviewed probe/public target; same network/subnet, Direct VPC all-traffic,1CPU/512MiB,1task/parallelism1/retries0, task timeout120s, no secret mounts/provider credentials/public endpoint. Source and public target must be embedded into an exact reviewed command before approval; no new image or source deployment is assumed. Proposed setup limit$0.10 is **not approved**. One create, metadata verification, one execution, result readback and exact temporary-job deletion need their own explicit resource/cost approval and durable local execution intent. [Job flags](https://docs.cloud.google.com/sdk/gcloud/reference/run/jobs/create).

**No runnable job deployment command is emitted today:** target does not exist, public CA/AAAA not enrolled, and selected image's runtime security findings remain unaccepted. An artifact-storage signature does not accept runtime risk. [Direct VPC](https://docs.cloud.google.com/run/docs/configuring/vpc-direct-vpc) warns startup connectivity can take over a minute; timeout is a failed/uncertain single test, never authority for a retry. Preserve subnet address capacity for six max1services and revision overlap; do not assume six services means six NAT billing assignments. No N1/N1v6 replay or new network/connector is needed.

## N2 and Redis purchase boundary

Unchanged [N2 proposal](../deployment/cloud-run/network-N2-PROPOSED-v1.sh) creates one reserved staticIPv4`whereto-staging-egress`, router`whereto-staging`, and Public NAT`whereto-staging`. No N2 command ran. Existing all-subnet NAT scope covers future eligible subnets too; fresh inventory must confirm only the intended custom subnet before approval. Do not enlarge/rewrite the old batch silently. Router is a routing control resource, not a separately provisioned VM.

[Current NAT prices](https://cloud.google.com/nat/pricing): $0.0014/assigned-VM-hour up to32; table lists$0.044/hour above32; $0.045/GiBprocessed both directions; one usedIPv4$0.005/hour plus internet transfer. [Unused reservedIPv4](https://cloud.google.com/vpc/network-pricing) is$0.01/hour. A744-hour worksheet:

| Assumption | Monthly USD before processing/egress/tax |
|---|---:|
| One used staticIPv4 |3.72|
| Reserved but unusedIPv4 |7.44|
| Gateway+one usedIP, exactly one billed assignment |4.7616|
| Conservative32-assignment tier+one usedIP |37.0512|
| That conservative network worksheet+nominalRedis |43.0512|

The32-assignment tier uses32×.0014=.0448/hour, conservatively above the rounded.044over32display. Earlier$36.46gateway/IP worksheets used that rounded ceiling; **use$37.06network/$43.06withRedis** for this conservative subtotal. Actual assignment count and posted charges remain unverified; six Run services are not evidence of six billable VMs. These are estimates, not a hard bill cap or all-in hosting budget. Min0Run does not make the staticIP or Redis subscription free. Schedule N2/Redis near the real test window to avoid idle recurring charges; IPv6 TLS testing needs neither N2 nor Redis.

**R1 proposed:** exactly one empty isolated`whereto-demo-evidence-v1` at the reconfirmed$6quote, noHA/persistence/add-ons/auto-upgrade. Fresh quote/taxes and owner payment/terms required before purchase. No original data, key or application credentials. Paid Essentials [supports TLS but does not enable it by default](https://redis.io/docs/latest/operate/rc/security/database-security/tls-ssl/). Free30MB/noTLS is not compatible. The250MBnominal dataset has room above128MiBevidence, but actual capacity/overhead, client/version8.8Lua semantics and real TLS/ACL behavior remain unverified. The plan still advertises daily/instant backups despite persistenceNone: verify and control snapshot/export behavior separately, never infer disabled backups.

**Separate R2 security/test approval:** only that new database, verified CA/hostname TLS and plaintext refusal, publisher/reader ACLs with default access disabled, noeviction, explicit observedNAT`/32`allowlist, exact existing Lua/CAS/absolute-expiry/replay/refusal tests. Proposed fictional bounds:≤64keys/1MiB/256commands,2clients,one60-secondwindow,zero retries. Exact test runner/ACL/allowlist/settings must be reviewed against the created endpoint before approval. No real session/Google content or financial state. If required controls are unavailable, quarantine and stop; no tier upgrade/fallback. R1purchase alone does not authorize R2settings/allowlist/commands.

## Shortest sequence and exact owner boundaries

1. **Recommended next: create the separate empty Free target.** Costs$0under the observed entitlement and obtains the actual direct host/public CA/version for a meaningful connectivity scope. Owner enters and retains the database password; Codex must not inspect it. Recheck entitlement/region and stop on upgrade/payment/quota/capacity changes. No SQL/financial schemas or original project change. Review current published-image findings in parallel; no risk acceptance inferred.
2. Approve the one temporary agent binding above when image/target gates permit scheduling; independently verify it. Then separately approve the exact one-job TLS test after its missing source-bound target/risk/job fields are filled. No infrastructure SQL or provider call is needed for that test.
3. Near readiness, separately approve paid N2 with its actual cost envelope, then R1emptyRedis purchase and R2quarantinedsecurity/fictionaltests. No paid alternative is automatically selected.
4. Separately review/install only the new empty target's restricted operational bootstrap after actualPG17/managed-role/capacity/DDLcompatibility checks. Existing five reviewed operational SQL projections are not yet a complete managed installer. Old I1/B1 prerequisites for the **original** project stay intact. No fixtures, policy seeds, grants or financial schemas are implicitly authorized by creating the target.
5. Before genuine six-role readiness: select a genuinely independent financial-witness administrator **and restore controller**; enroll real witness/epoch/recovery authority. Owner's second Google account is not independence. Also finish qualified model/human review, current full-payload count/rate/fee policy, application credentials, Google content/dispatcher OAuth, finite financial authority, current image-security disposition, actual storage/capacity contracts, sealed18role-secret versions, audiences/private invoker IAM and owner-onlyIAPtester. Reuse six published immutable images/foundation/source-bound compiler, min0/max1, factoryconcurrency8/others1; no rebuild, replacement architecture or synthetic authority is approved here. Current source startup calls`private_runtime.connection_identity()` and`provider_witness.assert_runtime`; an empty DB or IAPURL cannot make it start genuinely.
6. Only then separately approve the exact private six-service deployment/hosting cost and bounded genuine provider acceptance. Financial recovery readiness remains mandatory; deferring the original application B1 is not permission to lose financial authority/history. No financial witness selection means genuine provider traffic and full functional demo remain blocked. Offline model/security/IAP work and separately approved empty infrastructure can continue.

Exact smallest next authorization:

> I authorize creation of exactly ONE empty **Free** Supabase project named`whereto-private-demo` in my existing`Where To`Free organization, specific region`us-east-1`, with no Git integration and Data API disabled. Recheck the remaining Free slot and zero-cost terms first. I will enter and retain the database password myself; do not read, generate, log or store it. Stop on any upgrade, payment, quota/capacity conflict or uncertainty, without retry or fallback. Record only sanitized project/version/direct-host/public-CA metadata after creation. Do not access or change existing`whereto`, execute SQL/install schemas, change IAM/allowlists, purchase Redis/N2, deploy Run, access secrets, executeB1, call providers or issue financial grants.

This is a request for the next approval, not an action already authorized. The temporary IAM request is independently reviewable above and can be authorized separately; do not combine it with target creation by implication.

## Verification

Acceptance criteria: current account observations; exact supported IAM scope and risk; preserved historical/source/image pins; inert bounded probe and approval proposals; negative/offline tests; no forbidden operation. **18newtests pass** with socket/process creation denied. **25existing hosting/publication/network-projection tests pass**, allowing only local`sh -n`syntax checks and existingNodeproof-refusal commands against nonexistent fictional proof paths; all sockets/cloud executors denied. Total43pass,zero skipped/failures/errors and zero forbiddenI/Oattempts in the final harness. The first overbroad harness blocked six legitimate local syntax/proof subprocesses; corrected harness explicitly allowed only those exact commands, without changing production tests. Tests use fictional protocol/policy transports, with realOpenSSL malformed-CA refusal; they are **not real TLS/cloud/Redis/PostgreSQL or six-service/browser acceptance**. Browser verification covered only signed-in account/quote UI, not the application.

Working folder`/Users/rahularutla/Documents/whereto`; offline check only:

```sh
backend/.venv/bin/python -B -m deployment.demo_readiness
backend/.venv/bin/python -B -m unittest deployment.test_demo_readiness deployment.test_hosting_batch deployment.test_publication_batch deployment.test_network_storage
```

Handbook14/15/18 reviewed and updated; remaining chapters unaffected. Historical financial ledgers, consumed scopes, original N1v6runner/captures and B1/key/tools are unchanged. Prior unrelated owner-enrollment planning remains uncommitted separately.
