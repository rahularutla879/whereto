# N1v6 corrected runner — offline verified, no cloud execution

December 3, 2026. The previous runner and [stopped attempt](../deployment/cloud-run/network-N1v6-stopped-before-cloud-v1.json) remain unchanged. That authorization is not reusable. The replacement is [deployment/n1v6_runner.py](../deployment/n1v6_runner.py), with a [new v2 scope](../deployment/cloud-run/network-N1v6-corrected-PROPOSED-v2.json) and [exact offline acceptance](../deployment/cloud-run/network-N1v6-corrected-offline-verification-v2.json).

## Corrected local discovery

Resolve `/opt/homebrew/bin/gcloud` strictly, then derive the SDK root from that actual launcher. The observed resolved launcher is `/opt/homebrew/share/google-cloud-sdk/bin/gcloud`; `VERSION` contains exactly `590.0.0`. The update source is:

```text
/opt/homebrew/share/google-cloud-sdk/lib/surface/compute/networks/subnets/update.py
```

Supporting modules are under `lib/googlecloudsdk/api_lib/compute/` and `lib/googlecloudsdk/core/properties/sections/compute.py`. The original failure incorrectly placed `surface` under `lib/googlecloudsdk`. No SDK file, symlink, Python environment or configuration was changed; SDK files were only read, never imported or executed during discovery. No fallback path or guessed alternate SDK is accepted.

The complete local preflight verifies all six observed SDK files and their hashes, exact version/resolved root, Python identity, runner/reviewed amendment/N1/stopped-record pins, private operator identity metadata and saved project-IAM baseline hash. It verifies and renders all16read-only commands and the exact one update command before any cloud process can start.

## Preserved execution boundary

- Default CLI mode is **offline**, with no subprocess or network operation. Live `preflight`, `amend`, `verify` phases require a fresh exact v2 scope hash approval; the old scope and old evidence directory refuse.
- A fresh owner0700 evidence directory is fixed at `backend/.local/53-N1v6-owner-caec0d0-20261203-v2`; it was not created by offline acceptance. Files are exclusive0600 and fsynced. Duplicate phases, stopped state or an interrupted exclusive update intent cannot resume or execute again.
- Live preflight still reads subnet/routes/IAM/quotas/IPv6 policies/conflicts and checks the original owner identity, exact reviewed IAM, fixed IPv4/PGA, no unexpected resources or policy restrictions. Freshness is bounded to300seconds before amendment. A changed source, SDK, scope or snapshot refuses.
- The update argv is unchanged apart from resolving the reviewed gcloud executable to its absolute entrypoint. Process-only batch overrides preserve the inspected SDK's single-request `num_retries=0` path; no SDK settings are written. Only the exact subnet update can run. No IAM, N1/N2, resources, APIs, secrets, B1, database/Redis or provider/financial operation is included.
- Standard successful update status is admitted; warnings, permission/billing/error diagnostics, nonzero exits, timeout, unknown changes or verification mismatch stop without retry/repair. The exclusive mutation intent remains consumed after uncertainty.
- Independent readback still checks global external `/64`, IPv4/PGA and all unchanged fields; old IPv4 routes, firewalls/IAM and other inventoried resources must remain equal. Only the expected automatic IPv6 routes and bounded IPv6 quota usage delta are admitted. Actual provider responses remain unverified; unknown shapes/deltas stop, not silently pass.

## Exact verification

Working folder `/Users/rahularutla/Documents/whereto`:

```sh
backend/.venv/bin/python -B -m unittest deployment.test_n1v6_runner -v
backend/.venv/bin/python -B -m deployment.n1v6_runner offline
```

**35 tests passed;0failures,0errors,0skips.** Final acceptance ran under an audit guard rejecting external process creation/signals and socket/network operations; no such actual audit events occurred. Real installed local preflight passed. The complete33-command lifecycle trace is fictional:16preflight replies, one update reply and16independent verification replies, implemented entirely in memory. No gcloud subprocess or live metadata request ran.

Negative cases include every missing SDK file, changed file/Python/source hashes, wrong versions, escaped SDK symlink, command drift, incomplete source pins, absent/wrong approval, old evidence scope, duplicate phases, interrupted consumed intent, partial preflight/update/verification failure, process-start failure, timeout, warnings/invalid JSON, stale snapshot, IAM/network/policy/quota conflicts and forbidden route/PGA/IPv4/paid-resource changes. Earlier local stopped evidence and the old runner hash remain unchanged.

This verifies local readiness, not current cloud state, actual Google allocation, API diagnostics/timing, quota accounting, connectivity or posted charges. No runtime/browser/application test was needed or claimed. B1 and financial controls remain unchanged. Developer-handbook chapters15and18 were updated; chapter14 reviewed, unchanged; all20chapters retained.

## Fresh exact owner authorization required

Runner SHA256: `19aed436cf61863c0d6f7a5fce7eda7ea46c9f5b57cddcc277354c80f0006671`.

New scope file SHA256: `ebfefd02855209d636bba78be1311ac742b1f9123e851e71baa0ab63ca280709`.

> I authorize one new N1v6 attempt using `deployment/n1v6_runner.py` SHA256 `19aed436cf61863c0d6f7a5fce7eda7ea46c9f5b57cddcc277354c80f0006671` and v2 scope SHA256 `ebfefd02855209d636bba78be1311ac742b1f9123e851e71baa0ab63ca280709`. Perform its fresh read-only subnet, route, IAM, quota, IPv6-policy and conflict checks, then invoke the unchanged reviewed subnet update exactly once in project `where-to-512422`, region `us-east4`, subnet `whereto-staging`. Permit only dual-stack conversion and Google's external IPv6 /64 with associated automatic routing. Preserve IPv4 `10.92.0.0/26`, Private Google Access, existing routes/firewalls/IAM and all other resources. Independently verify the result and record sanitized evidence. Stop on error, permission requirement, charge, unexpected change or uncertainty; no retries or repair. Do not reuse the previous authorization or execute N1/N2, service-agent IAM, databases, Redis, secrets, B1, provider calls, financial grants or deployment. Stop after this N1v6 result.

Only after that fresh approval, the three separately recorded phases use the same scope hash:

```sh
backend/.venv/bin/python -B -m deployment.n1v6_runner preflight --approved-scope-sha256 ebfefd02855209d636bba78be1311ac742b1f9123e851e71baa0ab63ca280709
backend/.venv/bin/python -B -m deployment.n1v6_runner amend --approved-scope-sha256 ebfefd02855209d636bba78be1311ac742b1f9123e851e71baa0ab63ca280709
backend/.venv/bin/python -B -m deployment.n1v6_runner verify --approved-scope-sha256 ebfefd02855209d636bba78be1311ac742b1f9123e851e71baa0ab63ca280709
```

Run no later phase after any STOP. These commands have **not** been executed. Offline preparation is not fresh live execution authority.
