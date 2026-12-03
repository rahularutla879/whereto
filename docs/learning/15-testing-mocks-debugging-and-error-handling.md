# 15 — Testing Mocks Debugging and Error Handling

## Test a connection probe without performing its connection

[Connectivity preparation](../task53-demo-connectivity-readiness.md) has 18 new offline tests: fictional socket/TLS transports check one SSLRequest without authentication or SQL, pinned source/peer, CA/hostname-required settings, timeout and no fallback behavior; actual OpenSSL rejects malformed fictional CA before any socket. Policy tests admit only the exact temporary agent binding and reject unrelated changes/replay/source/SDK drift.25 existing deployment-projection tests also pass. Strict audit denial proves new tests create no sockets/processes; regression exceptions allow only exact local shell-syntax/missing-proof checks. This is protocol/refusal testing, not live TLS, managed Redis/SQL or hosted-browser acceptance. No genuine secret/key or provider transport is exercised.

## Preserve a stopped runner; test a separate forensic validator

The [N1v6 captured-evidence review](../task53-n1v6-evidence-review.md) leaves the live runner/failure untouched and validates the complete pinned capture offline.69cases include34new exact-delta/integrity cases and35unchanged runner cases. Tests reject unrelated fields/resources, wrong route-specific priorities, changed evidence, duplicate identities and invented historical success. Actual captured fixtures stay private; tests use memory or temporary copies, with a process/network audit guard. Passing proves this captured amendment's metadata delta, not current Cloud state, runtime connectivity or financial authority.

## Test the local entrypoint before a once-only cloud operation

The [corrected N1v6 runner](../task53-n1v6-corrected-runner.md) tests the whole actual launcher/root/version/hash discovery and command-rendering path under process/network denial. Earlier delta tests passed while a wrong SDK source path still prevented startup; that stopped evidence remains unchanged.35cases now cover the real offline entrypoint plus fictional cloud-shaped preflight/update/readback, missing files, hash/version drift, duplicate/partial/uncertain operations and stop/refusal behavior. Fixture replies prove local control flow, not actual IAM, API shapes, IPv6 allocation, connectivity or bills. A new authorization is required before live phases.

## Complete fictional backup trace and failure injection

[B1 offline acceptance](../../deployment/cloud-run/b1-coordinator-offline-verification-v1.json) records64passing cases:26coordinator cases plus38existing helper checks. Native PostgreSQL17.12, verified loopback IPv6/TLS, test-only encrypted RSA3072/CMS keys, four hidden synthetic prompts and isolated exact restore are real local operations. GCS command responses, principals, custody and off-project directories are controlled fictional fixtures; no actual SDK/cloud/genuine-key acceptance is implied. Size/deadline/identity/IAM/archive/corruption mutations, abrupt process exit, uncertain upload and replay all refuse. Temporary clusters stop and fixture directories are removed. Preserve development failures and untested live boundaries; do not replay consumed genuine tests.

[Course contents](README.md) · [Glossary](GLOSSARY.md)


## Keep transport compatibility separate from hosted capacity

[run_demo_ipv6](../../experiments/hosted_ports/run_demo_ipv6.py) reuses the existing real financial SQL/witness fixture and restricted SQLPool. It verifies server-observed IPv6, certificate/hostname checks, unchanged1500ms/250ms deadline refusals and Redis TLS/ACL/CAS behavior; authored prices/responses are fixtures. Fresh process helpers enforce the same loopback IPv6 guard. A bounded probe-specific observer preserves SQL errors because the frozen observer intentionally accepts only IPv4 fixture hostnames. Do not repin that historical observer, interpret a failed logger as financial permission, or call this Supabase/Supavisor/Cloud Run/Nano acceptance. Preserve every development failure in the [verification record](../../deployment/cloud-run/demo-storage-verification-v1.json).

## Real six-role local application boundary

The real six-role local browser harness uses actual standalone Next.js, FastAPI and authenticated roles, verified local HTTPS provider transports, restricted SQL/witness roles and Redis TLS/ACL. Only the external fixture controller can use Docker; it is not part of the frontend. Mobile means Chromium emulation, not a physical handset. Preserve failed attempts: burst admission, stale emulated location, destination ambiguity and proven fixture OOM are distinct from the still-unattributed historical session_revision. Missing host crypto dependencies are errors, not passing tests. [Implementation and exact limits](../task52-real-six-role-browser.md).

## Separate packaging compatibility from security acceptance

[Candidate overlay tests](../../deployment/test_trixie_candidate.py) prove unchanged application output bytes, a distinct candidate cohort and rejection of unrelated lock/promotion changes. Existing 175 backend/provider cases also pass using the Trixie venv, with immutable test source mounted read-only and no network. Test-process setup is distinct from production startup; all eight normal candidate/control images refuse missing enrollment. Existing TLS/SQL/Redis and immutable multi-process browser/restart fixtures verify the actual new role images without real providers. Record the unchanged expired-date frontend failure and each setup refusal rather than modifying frozen tests or weakening guards. [Exact scope/unrun checks](../task52-trixie-compatibility.md).


## Verify retention without legal or live-provider claims

[Unit tests](../../backend/test_google_retention.py) reject extra content fields and IDs masquerading as checkpoints. [Disposable integration cases](../../experiments/shared_state/test_google_reference_cache.py) exercise real encrypted Redis plus restricted PostgreSQL for TTL/no renewal, key corruption, revision/revocation, cleanup and unchanged gross charges. Authored transport fixtures exercise real planner/React code, not a substitute planner. Desktop/mobile browser checks verified cards/View Plan/logo; they did not verify Cloud Run IAM or real Maps quality. Record the existing expired-date frontend failure rather than repinning it.

For images, compare package+version+advisory using one fixed scanner DB across baseline/candidate, not just totals. Rebuilding unchanged dependencies is not remediation. Preserve earlier failed fixture/sandbox attempts separately from final runs; distinguish a source inspection from a browser test and a safe startup refusal from authenticated readiness. [Exact current scope](../task52-security-and-google-data.md).

## A test is a controlled claim

A **test** runs code under declared conditions and compares actual behavior with expected behavior. A **unit test** targets a small piece; an **integration test** exercises connected pieces; an **end-to-end test** follows a larger user journey. A **mock** replaces a dependency; a **fixture** supplies known data. Developers use them to reproduce failures without relying on changing external services. Where To? particularly needs invented venue/routes/model responses so verification does not spend money or expose owner data.

A green test with fake Google data establishes behavior for that fixture, not accuracy of real Google data. A test file that starts the actual FastAPI app with fake providers can establish HTTP integration, but is not automatically a browser check. Full hosted database and POSIX PTY lifecycle tests are opt-in. PTY means **pseudoterminal**, a simulated terminal used to test process ownership and shutdown.

## Read an existing deterministic-clock example

From [backend/TESTING.md](../../backend/TESTING.md):

```python
request = OutingRequest(activities=["coffee"], location="New York", date="2026-11-07")
problem = outing_problem(request, now=datetime(2030, 1, 1, tzinfo=timezone.utc))
self.assertEqual(problem[0], 'outing_date_expired')
```

Line 1 constructs a request with a declared historical date. Line 2 supplies a later aware instant explicitly; an **aware datetime** carries timezone information. Line 3 asserts that the calendar rejects it as expired. Inputs are a request and clock, output is a calendar problem, and a wrong result fails the test. No AI, Maps or SQL is needed. The surrounding example uses `calendar_clock` for scenario defaults; explicit `now` still takes precedence.

**Assertions** express expected facts. A failing assertion is evidence to investigate, not permission to loosen the rule. Calendar, route-evidence, monotonic session and accounting clocks have different meanings. Historical November 7 fixtures failed after real dates advanced; the repair introduced isolated scenario clocks rather than weakening production expiry. `route_evidence_clock` controls freshness separately, and `fixture_api --factory` explicitly controls child-server test calendars.

## Find the right test family

| Change or question | Existing starting point |
|---|---|
| Candidate identity/product | `backend/test_planner.py` |
| Scheduling/scoring | `backend/test_ranking.py`, `test_feasibility.py` |
| Source/calendar validation | `test_interpretation.py`, `test_journey.py`, `test_date_resolution.py` |
| Partial order/return/timing | `test_advanced_routing.py`, `test_advanced_timing.py` |
| Geographic incident | `test_hitec_geography.py` |
| Worker/rate/privacy | `test_request_management.py`, `test_planning_admission.py` |
| Saving/security | `test_saved_plans.py`, `test_database_security.py` |
| Browser-facing adapters | `lib/planning-client.test.ts`, `lib/request-management.test.ts` |
| HTTP proxies | `app/api/interpret/route.test.ts`, `app/api/plans/generate/route.test.ts` |
| Frozen cloud research | `backend/test_task52_q1.py` through `test_task52_q4c.py` and ordering suites |
| Default-OFF V5.1 interpretation to synthetic planning | `backend/test_v51_ordering_preservation.py` |

These are repository-relative paths; [the file map](PROJECT_FILE_MAP.md) links every indexed source/test. Normally enabled tests use fixtures; do not enable hosted resource or lifecycle flags as a study shortcut.

## Debug by locating the first wrong boundary

**Debugging** is finding why observed behavior differs from intended behavior. Start with the visible message, HTTP status and safe code/correlation ID. In browser Developer Tools, the Network panel can distinguish `/api/interpret` failure from `/api/plans/generate` or `/api/plans/advanced`. Do not export raw requests, tokens or origin payloads into shared reports.

A failed frontend fetch could mean a dead proxy/backend, a validation refusal, malformed upstream JSON or a provider failure. [failure-diagnostics.ts](../../lib/failure-diagnostics.ts), [proxy-failures.ts](../../lib/proxy-failures.ts) and [backend/failures.py](../../backend/failures.py) preserve categories. A **stack trace** shows function calls around an exception; a sanitized production message deliberately hides sensitive internals. Review private local traces carefully rather than logging whole bodies.

The launcher inherits terminal output; there is no guaranteed application log file containing every prior request. Operational counters and sanitized events cannot recover all original response fields. The Hitech incident's missing original response demonstrates why uncertainty should be reported instead of filled with a plausible cause.

For the explicit V5.1 development path, run `backend/.venv/bin/python -m unittest backend.test_v51_ordering_preservation -v`. Compare the raw graph, legacy snapshot and final result in the fixture before investigating routes. A missing edge in the raw snapshot is an extraction problem. A proved edge present only in the raw snapshot identifies the legacy deletion branch. A proved handoff followed by a missing route is a planning-evidence problem. Keep snapshot text local. [Development tests](../../backend/test_v51_ordering_preservation.py)

## Commands and honest reporting

`npm test` runs the declared TypeScript tests. `npm run test:backend` runs unittest discovery through the existing virtual environment. `npm run lint` checks code style/errors; `npm run build` compiles a production frontend bundle; `npm run typecheck` checks types. Build replaces generated `.next/types`, so run typecheck after the build completes. Compilation is not behavior verification, and a successful build does not mean backend production activation is allowed.

For this documentation-only delivery, link/organization/source checks are appropriate. Running paid services or all opt-in tests would not validate prose and would exceed scope. See [VERIFICATION.md](VERIFICATION.md) for exactly what was checked now. See [DEBUGGING_PLAYBOOK.md](DEBUGGING_PLAYBOOK.md) for symptoms and bounded read-only investigation.

## Native packaging smoke versus real containers

`deployment/test_packaging.py` tests manifest assembly, safe launch refusal, real temporary Uvicorn/Node startup, proxy health, a loopback fake unavailable AI service, missing-SQL refusal, receipt loss after restart and clean shutdown. It requires standalone output from `npm run build`. These are native-process tests, not Docker verification. `sh deployment/container-smoke.sh` is the separate Linux image test; it exits 78 when a local Docker engine is missing rather than claiming success. The script publishes no ports, uses no external network at runtime and never deploys or pushes an image.

## Actual container smoke acceptance

The approved named Colima context is selected per command: `DOCKER_CONTEXT=colima-whereto-task52 sh deployment/container-smoke.sh`. Native tests remain separate. The container check now verifies mock planning, absent-SQL refusal, frontend/backend diagnostic protection, no published ports, non-privileged/read-only/capability-dropped execution, graceful stop and stale-receipt rejection after restart. Next deliberately exits 143 after its awaited SIGTERM cleanup; this is accepted alongside zero, while SIGKILL 137 and OOM are rejected. Backend shutdown-complete logging is required. Only a fictional receipt is streamed from tmpfs with `docker exec`; it is never printed or treated as real authority. [Actual results and limitations](../task52-local-container-verification.md).

## Testing a bounded dependency patch

The backend builder now performs `pip check` after installing the Linux hash lock. Runtime images still contain no pip/npm installer. Packaging tests compare every historical requirement, permit only the exact reviewed pyasn1 0.6.5 exception and check its wheel hash; they also assert the old requirements-file SHA. The historical local venv is not overwritten. Backend regressions can be exercised using an isolated verified universal wheel, while actual image imports and existing container smoke prove the deployed dependency is loaded. Comparing old and patched images under the same advisory database separates a fix from scanner-database drift. [Tests and exact evidence](../task52-container-security-verification.json).

## Five key takeaways

1. Tests establish behavior under specific conditions.
2. Mocks prevent external cost but do not verify real availability.
3. Separate clocks make time-dependent tests meaningful.
4. Compile, test, browser and live evidence are distinct.
5. Investigate the first failed boundary rather than guessing a provider cause.

## Local application-boundary V5.1 checks

Run `backend/.venv/bin/python -m unittest backend.test_v51_application_fixture -v` for fixture isolation, API optional-stop omission, unreachable-route refusal and whole-trip timing. Run `node --import tsx --test lib/v51-application.test.ts` for the actual Next interpretation proxy, FastAPI advanced sessions, frontend card adaptation and selected save/reopen. The Node suite launches disposable loopback backends with minimal environments; each independent scenario owns its normal fresh process allowance. It never increases a running session's budget.

The fixture blocks external HTTP, outbound sockets, real database connections and model factories. The browser smoke uses only synthetic public names and local requests. A provisional card with unknown visit duration is not a verified feasible whole-trip schedule. Cards retain the existing “Real venues” presentation for provider-shaped fixtures; all fixture venue names are explicitly Synthetic and have no verified live availability. Do not follow their Maps links.

For debugging, compare source → supplied raw graph → validated handoff → session answers → option occurrence order → saved selected graph. The generalized helper remains fresh-only; the fixture bridge below handles bounded manual controls. Included optional stops lack an active-card optional badge in the current UI; the saved view preserves typed optional metadata. Do not fix that presentation by changing the extraction. [Scope, browser results and exact incomplete historical IDs](../task52-v51-local-application-integration.md).

## Manual/pending compatibility checks

Run `backend/.venv/bin/python -m unittest backend.test_v51_manual_pending -v` for source edits, tampered/expired pending state, raw-identity changes, deterministic overlays and expired planning/save capabilities. `node --import tsx --test lib/v51-application.test.ts` additionally crosses the actual Next proxies, FastAPI session boundary, planner and selected save/reopen service. The four tests include fresh source edits and pending reuse; fake-provider acquisition counts stay unchanged for a valid pending answer.

The application fixture owns a fresh default provider-budget object per fixture lifetime and restores the prior object on exit. This isolates test contexts without increasing limits or resetting a running session. Calendar freshness and advanced answers share the frozen timezone-aware reference; monotonic capability expiry and provider accounting clocks remain independent. If a changed source is refused, inspect the new source proof before considering any old graph. Never turn an effective pending snapshot into raw evidence to make a test pass. [Exact verification](../task52-v51-manual-pending-verification.json).

## Check your understanding

15.Q1. What is a fixture?
15.Q2. What does an assertion do?
15.Q3. Why not move every expired fixture date forward?
15.Q4. Does a build prove planning behavior?
15.Q5. Can sanitized aggregate logs recover every original response?

## Code-reading exercise — 15.R

Read one test in test_hitec_geography.py and identify invented inputs, replaced dependencies and the assertion.

## Inactive shared-state and financial authority

The synthetic PostgreSQL harness runs core security tests followed by V3 financial tests and a real SIGKILL/restart of the disposable database. The financial fixture installs all grants in one transaction. Tests bypass the Python wrapper to attempt price, unit, provider, scope and clock manipulation; the restricted SQL principal must refuse them. Two spawned workers compete at outing/session/day/minute/admission boundaries. A protected fixture clock tests exact 60-second and 10-second rollover, local midnight and DST without waiting in real time; runtime cannot set that clock. Existing interpreter/planner/save tests and native refresh tests still use fake evidence. Passing these tests does not demonstrate real API pricing, hosted failover, browser integration or production performance.

[Financial policy audit, tests and limitations](../task52-financial-authority.md)

## Practical exercise — 15.P

After inspecting backend/TESTING.md, run only backend/.venv/bin/python -m unittest backend.test_planner -v in a disposable learning checkout if desired. Record actual output, not expected totals.

See [separate answers and guidance](EXERCISE_SOLUTIONS.md#chapter-15).

[Previous chapter](14-security-rate-limits-accounting-and-reliability.md) · [Contents](README.md) · [Next chapter](16-git-github-and-the-development-workflow.md)


## Testing the inactive action bridge

Run `backend/.venv/bin/python experiments/shared_state/run_local.py` from the repository root with the approved dedicated Colima profile. It creates/removes only its own synthetic PostgreSQL volume/containers, exposes no host port, copies reviewed runtime files and injects authored responses. `test_bridge.py` calls actual ordinary/advanced planning, pending answers, options, lookup, contact, refresh and selected receipt selection. Its crash test kills a worker after committed intent/dispatch. `test_action_identity.py` separately compares seven stored OpenAI legacy result hashes and 27 Qwen ordering results under the current build; it does not bypass an old evaluator. Old B2/Q1–Q4 checks intentionally refuse changed source identities: report those refusals, never silently repin them. These tests are not browser or hosted verification.

See [Task 52 action bridge](../task52-provider-action-bridge.md) for exact boundaries and verification.


## Disposable Redis and PostgreSQL evidence tests

Run `PYTHONPATH=. backend/.venv/bin/python -m experiments.shared_state.run_evidence` after downloading the isolated hash-pinned Linux test wheels. The harness uses the approved local Colima context, no host mounts/ports and loopback-only container networking. It exercises existing SQL/financial/bridge tests, new encryption/CAS/role tests, synthetic TLS certificates, Redis loss and an actual older synthetic SQL snapshot restore. Every created container/volume is removed. This does not test hosted Memorystore, real user data or Google accuracy. See the report for exact commands and failures; do not point the fixture at Supabase.

See [implemented evidence boundary and limitations](../task52-shared-evidence.md). Production behavior is unchanged.


## Two-database grant and restore tests

Run `PYTHONPATH=. backend/.venv/bin/python -m experiments.shared_state.run_grants` from the repository root with the existing approved Colima profile running and the hash-verified evidence wheels cached. This harness creates disposable operational PostgreSQL, separate witness PostgreSQL, Redis and an isolated client, all with synthetic accounts. It removes its own containers/volumes in `finally`; it never copies the real evaluation journal. Keep the existing VM resource limits.

The test profile composes actual legacy interpretation/planning and saved-refresh contracts with fake providers, rather than inventing a second planner. Tests distinguish gross reserved exposure from reported token usage. Restore drills export only newly authored synthetic schemas, restore one component at a time, and require full-grant quarantine. Process/database kills test committed-state recovery, not power-loss or multi-region durability. Existing frozen tests are run separately without changing their source pins. See [exact verification](../task52-application-financial-verification.json).

## Testing native restart continuation

Run the inactive profile with `python3 -m experiments.shared_state.run_native` from the repository root, using only the already approved disposable Colima environment and hash-checked local test wheels. It reuses the grant harness; it is not a hosted runner or evaluation grant. Fresh `spawn` processes reconstruct ordinary pending/options and advanced resolver/history state from SQL/Redis, using their own fake dependencies. JSON-only test IPC carries internal ticket scalars, not pickled application objects. An actual child exits after durable BEGIN to prove it cannot be automatically retried.

Distinguish stale revision/fence, missing Redis, expired route, incompatible build/key and BUSY-turn refusals. Do not reset SQL/witness history or call providers to make reconstruction succeed. Source edits require new validation. A separate selection-only ticket can remain viewable while active routing has expired. Actual PostgreSQL snapshot and SIGKILL/restart drills differ from ordinary unit mocks; none proves power-loss or hosted regional recovery. Exact commands and outcomes: [verification](../task52-native-session-verification.json).

## Authenticated service-process tests

The [local runner](../../experiments/service_isolation/run_local.py) uses disposable stores plus separate factory, counter, dispatcher, recovery and ordinary-worker containers. Tests invoke fresh worker processes through TLS, not privileged objects handed to a worker. Private bootstrap credentials remain in the test controller. The code volume is read-only; root filesystem is read-only; capabilities are dropped and there is no Docker socket, host mount or external network interface.

The normal cohort covers pending/advanced continuation, cross-owner and stale revision refusal, reusable selected receipts, refresh replay, bad signatures/audiences/roles/epochs/builds, durable nonce replay, restricted SQL, restart/outage and restored history. Explicitly synthetic failure cohorts pause delivery after reservation and terminate processes or revoke admission, checking committed exposure is retained. This is process-crash evidence, not proof of power-loss/hosted failover durability. Sanitized service errors contain only reason/stage/SQLSTATE/frame names; never log source bodies or credentials. See the [exact verification record](../task52-service-isolation-verification.json) for results and limitations.

## Offline Google-shaped identity tests

`python3 -m experiments.hosted_identity.run_local` uses the frozen local harness with new offline identities and authentication-only roles. The trusted controller alone holds synthetic RSA/EC issuer keys; services receive public fixture JWKS and only their own preissued workload tokens/proof keys. Separate frontend/backend/factory processes verify scoped user ownership through actual native planners. Pure token tests, Node forwarding tests and PostgreSQL/Redis process tests prove different things; none is a real Google/IAP/browser or hosted-readiness test. [Exact results and untested conditions](../task52-hosted-identity-verification.json).

## Test the real seam without claiming hosted planning

`experiments.hosted_startup.run_local` uses actual Next HTTP handlers and two actual FastAPI status processes, signed synthetic identities, fake metadata and fresh SQL/Redis/witness resources. Its Docker-exec transport and custom Next driver are test infrastructure, excluded from production images. Backend environment remains ordinary development; AI preparation alone is faked. Neither production admission check is patched. Business requests refuse and SQL confirms zero provider operations. Parent native/financial tests are separate evidence, not proof those flows traverse the new public facade.

A restart test must wait for bounded non-billable socket readiness rather than assume Python is ready after one second. Preserve failed cohorts and immutable source pins; do not weaken tests to obtain a green total. Distinguish SDK unit tests, actual HTTP process tests, native container smoke, browser checks and hosted acceptance. [Exact results](../task52-hosted-startup-verification.json) list what was not run.


## Ordinary HTTP acceptance and clock-pair regression

`experiments.ordinary_hosted.run_local` exercises actual Next/FastAPI requests and the existing `generateOuting` client using disposable PostgreSQL/Redis and offline identities. That client driver is not a browser UI test or real IAM/provider verification. `test_reliability.py` reproduces a one-millisecond loss in the original native `Session.state` clock-pair conversion and checks the new exact-integer adapter. The earlier redacted SQL refusal remains unattributed; sanitized reason/category/SQLSTATE/stack locations help future diagnosis. Never log raw queries, credentials or source bodies, or repin frozen tests to hide failures. See [Task 52 ordinary integration](../task52-ordinary-hosted-integration.md).


## Inactive ordinary private browser checkpoint

Separate real desktop/mobile browser observations from HTTP, unit and container results. The new controller tests cover late responses, expiry, no retries, no browser raw evidence, normal404 and non-entitling readiness. Controlled missing evidence yields SQLSTATE P0001; lock contention yields55P03 under unchanged deadlines. Neither proves the cause of an older unattributed refusal. See the [UI/recovery report](../task52-ordinary-private-ui.md).


### Reproducing the new network checks

Run `backend/.venv/bin/python -m unittest private_runtime.test_https -v` for isolated TLS bounds/hostname/response failures, and `node_modules/.bin/tsx --test lib/server-https.test.ts` for the Node channel. These tests bind temporary local ports and generate fictional certificates with installed OpenSSL. They do not contact Google. The local full runner is `backend/.venv/bin/python -m experiments.ordinary_network.run_local`; it requires the approved disposable Docker engine, existing pinned backend image and a previously built/probed frontend image identity file as described in the deployment report.

The runner is test-only: bootstrap uses disposable admin credentials, while application processes have restricted credentials. Do not copy it into hosted startup. Record final cohorts separately from earlier import, fixture, lint or socket failures. The final flow collects inclusive timings in `/tmp/network-ordinary-latency.json`; overlapping stage totals cannot be added. Roughly54 seconds for a synthetic three-request flow is a performance limitation, not a cloud SLO pass. Never rerun a real uncertain send for a timing sample.

### Task 52 private role continuation (inactive candidate)

New tests are in `private_runtime/test_dispatch_owner.py`, `test_dispatch_processes.py`, `test_projection.py` and `experiments/hosted_ports/`. The disposable fixture runs real restricted SQL principals/TLS Redis and distinct role processes. Its offline identity launcher stays outside images. Read current cohort evidence before interpreting a pass: source import, image liveness, direct HTTP, full browser and reserved-send crash recovery prove different things. Debug only sanitized category/SQLSTATE/filename/function/line; never print controller code containing credentials.

See [continuation evidence and limitations](../task52-private-role-continuation.md). Normal application behavior remains unchanged.


### Task 52 closed frontend and immutable recovery checks

`experiments/hosted_ports/pinned_run.py` snapshots and hashes source/image inputs before tests, runs from read-only files, captures the actually loaded assertion bytecode and checks the files afterward. Sealed fictional keys and complete requests stay outside Git. Python traceback source can differ from loaded bytecode after a file changes; a test demonstrates that mechanism without claiming it explains an earlier unattributed failure. `deployment/verify_closed_frontend.py --images /tmp/task52-closed-front-images.json --output /tmp/task52-closed-image-checks.json` performs network-disabled local image/refusal checks; it requires the approved local Docker context, not cloud access. See [verification report](../task52-closed-frontend-verification.md).


## Frozen evaluation tests and original private evidence

The [Task52B replay launcher](../task52b-execution-boundary.md) explicitly composes unchanged B2 imports with a pinned read-only evidence port. A matching source checkout alone cannot replay private responses. Never copy the paid journal into a fixture, edit historical hashes or weaken a test to remove that distinction. New writer/crash tests use synthetic storage and keys only. Their original-journal checks never request a writable OS descriptor, even to test rejection; mode/flag guards are tested without risking owner files. Privileged test imports are explicit opt-in and skipped by normal backend discovery.

A passing fictional send is not provider acceptance, real-token evidence, independent review, power-loss durability or operational enrollment. Report adapter mistakes and interrupted runs separately from final passes, and keep raw-model correctness separate from normalization and guarded safety.

## Real provider codecs with offline response fixtures

Run `PYTHONPATH=.:backend backend/.venv/bin/python -m unittest backend.test_provider_responses` from the repository root for response validation, deterministic date clarification and actual ordinary planner/card DTO checks. These use source-neutral authored response records and a transport substitute, not live provider data. `python -m experiments.shared_state.run_real_responses` extends the unchanged disposable grant harness with three codec/Maps financial checks and the existing grant/recovery suite; `--response-only` limits a rerun to the new cases. It requires the existing approved Colima profile and exact hash-locked evidence wheels, and removes only its own containers/volumes. The fictional inference envelope does not certify real token costs. Preserve failed attempts; distinguish unit stand-ins from SQL-backed checks and DTO checks from browser verification.

## Diagnosing a protected SQL refusal

`experiments.shared_state.financial_diagnostics` is an isolated test observer, not an application endpoint. It reports SQLSTATE, safe category/function/line identifiers and aggregate protected metadata, never bound values or raw content. From the repository root, `PYTHONPATH=.:backend backend/.venv/bin/python -m experiments.shared_state.financial_diagnostics --cohort all --native-resources` uses the existing native fixture CPU profile. Without that flag the original half-CPU diagnostic remains available; do not confuse its retained timeout with a passing functional cohort. Both keep1500ms statement/250ms lock deadlines and financial/attestation checks unchanged.

`run_real_responses` now selects the same native resource profile by default and removes anonymous volumes only for its own newly created container IDs. A capacity correction is not permission to raise security deadlines, retry an uncertain send or claim hosted readiness. Preserve failed cohorts and hashes; a generic refusal without an underlying SQLSTATE cannot be retrospectively declared explained by a later passing run.


## Testing an inactive image promotion

Run the existing packaging tests plus `deployment.test_zlib_candidate` and `deployment.test_candidate_promotion`. Set `TASK52_SECURITY_DEB` only to the exact independently downloaded hash-verified Debian archive; otherwise its build-projection case explicitly skips. The helper never downloads it or changes ordinary startup. Tests prove unchanged application bytes, package guards and exact inactive replacement hashes. Authenticated multi-process/browser/recovery checks still require disposable SQL/Redis and the separate fixture-only frontend. Preserve first failed attempts and immutable loaded assertions; a passing rerun is not retrospective attribution.


## Test the original resource shape without writing original evidence

The [explicit enrollment harness](../../scripts/task52b_run_original_enrollment_tests.py) uses the matching frozen source environment, an owner-authorized complete historical journal copy, a separate child-fact directory and fictional credentials. Parent/child processes, verified local TLS, constrained SQL and a separate same-lock post-append fold exercise the actual adapter. Fixture signatures test verification mechanics; they are not real approvals. Preserve every failed development run alongside final counts, and independently verify the original ten rows, 324 private files and consumed readiness scopes before/after. Normal discovery intentionally skips this opt-in cohort; no full-backend or browser claim follows.

## Deployment configuration tests are not cloud acceptance

`deployment.test_cloud_run` exercises the offline compiler with fictional subjects/URLs and rejects source substitution, local addresses, wrong SQL scopes, non-TLS URLs, secret values, permissive identities and unsafe rollback. Packaging/provider-focused cohorts add coverage but do not prove actual IAM/IAP, hosted storage or a working browser. The current frontend suite has an unchanged Nov14 expired-date fixture: its local HTTP response is422/outing_date_expired. Preserve that evidence rather than changing frozen tests to claim a full pass. [Exact current checks and unexecuted gates](../task53-private-cloud-configuration-verification.json).

## Provider-shaped HTTP versus complete service acceptance

`backend.test_provider_callbacks` starts an independent local TLS responder and routes the real fixed-endpoint callbacks to it with fictional credentials, counts and prices. The existing validator, deterministic pending answer, Places/Routes transports and ordinary planner produce actual card DTOs. This proves network/codec/application compatibility, not model quality, Cloud IAM, six-role authentication, durable real accounting or browser behavior. Stand-in authority is explicitly labeled. [Exact results](../task52-real-provider-callbacks-verification.json).

### Testing the real financial profile

Run `PYTHONPATH=. backend/.venv/bin/python -m unittest private_runtime.real_finance.test_profile -v` for offline source/projection checks. `PYTHONPATH=. backend/.venv/bin/python -m private_runtime.real_finance.run_sql` requires the existing approved disposable Docker fixture images/wheels and local VM; it installs actual SQL into its own two isolated databases, uses encrypted Redis and fictional provider HTTP responses. It never enrolls a real grant or uses credentials. Separate-process spending, count crash, one-component restore and outage tests prove bounded financial invariants, not hosted throughput. Source creation is staged before the concurrent reservation race after a documented 55P03 gate contention. Cleanup targets only recorded task resources. [Exact results and failed development attempts](../task52-real-financial-authority-verification.json).

### Testing native code against actual real financial SQL

`PYTHONPATH=. backend/.venv/bin/python -m private_runtime.real_application.run_native` reuses the approved serial disposable SQL/witness/Redis harness and finite backend source projection. A separate TLS process supplies authored provider HTTP responses; actual restricted SQL roles perform counting/reservation/delivery and receipt validation. It tests the native flow, deterministic answers, replay/source/expiry/admission failures, lost-worker refusal and financial restore drills. It does not run all six services or prove live provider/model/browser quality. [Machine-readable results and development failures](../task52-real-native-application-verification.json).

### Test reconstruction in the same admitted mode

A new source-ticket regression reproduced a notes mismatch when retained interpretation was validated outside the real broker action. The interpreter consults the real-mode guard, so merely deserializing correct typed evidence was insufficient. The fix restores the existing admitted real-mode context and keeps full canonical comparison. Source-only tests use actual disposable operational/witness PostgreSQL and Redis with local HTTPS provider fixtures; independent worker processes are distinct from six authenticated service processes or browser acceptance. Failed development runs and exact omitted scopes remain in [the verification record](../task52-real-source-ticket-verification.json).

### Independent-process real RPC verification

From the repository root, `PYTHONPATH=. backend/.venv/bin/python -c "from private_runtime.real_application.run_native import main; main(service_only=True)"` uses the existing disposable no-network Docker harness, actual operational/witness PostgreSQL and Redis, offline signed identities and controlled HTTPS provider fixtures. Factory/backend replacement tests source-only resume, protected financial authority and terminal replay refusal. Five roles with six process instances do not mean six roles: Next.js and desktop/mobile browsers are not exercised. `test_diagnostics.py` observes only fixture session flags for session_revision; it never logs SQL params or content. Preserve failed attempts and exact source/test hashes, rather than treating a later pass as an explanation. [Exact implementation and verification](../task52-real-factory-rpc.md).

## Real-role packaging checkpoint — November19,2026

Actual image verification now uses disposable SQL/witness/Redis and external read-only fixture volumes; no fixture responder/signer is installed into production images. The actual Next.js UI passed desktop/mobile Chrome emulation and image-level replacement/replay/uncertainty tests. Production default CMD is separately checked to refuse. External fixture trust is not proof of Cloud IAM/IAP, live model accuracy or real Maps behavior. Exact logs include failed development attempts, the unchanged expired-date frontend failure, host-only missing cryptography, and frozen old compiler source refusal. [Implementation and exact results](../task52-real-role-packaging.md).

## Owner artifact enrollment checkpoint — November19,2026

New operator-tool tests use ephemeral fictional Ed25519 keys held in memory and controlled Docker/scan ports. They test the actual existing frontend verifier, source-context byte substitution, image/config binding, exact publication scope and fail-closed missing owner proof. No fixture signer or owner metadata is enrolled in a production image. Six unchanged images were re-inspected; prior browser/SQL evidence is reused, not counted as a new browser run. [Exact workflow and decisions](../task52-owner-enrollment-handoff.md).
