# N1v6 closed from preserved evidence — never repeat the amendment

The December 3, 2026 amendment is verified from its preserved independent readback, captured at `2026-12-03T18:28:16Z`. No new Google Cloud request or resource change was made for this review. This closes the one subnet amendment checkpoint, not Cloud Run connectivity or application deployment acceptance. [Sanitized completion](../deployment/cloud-run/network-N1v6-verification-complete-v3.json).

## Official documentation and the two differences

| Captured difference | Finding |
|---|---|
| `ipv6GceEndpoint=VM_AND_FR` appeared | The [subnetwork REST API](https://docs.cloud.google.com/compute/docs/reference/rest/v1/subnetworks/get) explicitly describes this field as output-only and this value as a subnet receiving IPv6 directly from Google's pool. It describes endpoint capability; it does not mean a VM or forwarding rule was created. Both inventories remain empty. |
| Subnet route priority `0`, default route priority `1000` | [Routes documentation](https://docs.cloud.google.com/vpc/docs/routes) says IPv6 subnet routes are generated during subnet changes, are evaluated before custom routes, and external IPv6 produces a system `::/0` route. The [route API](https://docs.cloud.google.com/compute/docs/reference/rest/v1/routes) permits priority0 and gives1000 as the default. The captured subnet route uses the local-network next hop; `::/0` uses the internet gateway. |

Documentation boundary: current English documentation explains subnet-first precedence rather than promising a universal numeric priority for every subnet route. The exact `0` is corroborated by this captured automatic route and all43pre-existing subnet routes. Accepting this exact pair is an inference from documented routing semantics plus pinned observed metadata, not a claim that generic static-route default1000 applies to subnet routes. The separate validator admits only0 for this captured subnet route and1000 for its distinct default, never either value interchangeably. The current docs do not justify the old validator's1000-for-both assumption.

The API also defines the subnet fingerprint as an optimistic-locking resource hash, so a changed fingerprint accompanies this changed resource. It is checked for valid encoding, difference and consistency between the independent describe/list results.

## Complete captured difference

All139indexed files retain their recorded SHA256 values, and the evidence index retains its previously published hash. The individual32read-only results match the two complete snapshots, with exit0 and empty stderr. The recorded exclusive intent and exact command establish one update invocation, exit0. The original STOP marker remains; no historical success marker is written.

- **Only three snapshot categories differ:** target subnet, its aggregate-inventory entry, and routes. Every other category is identical: IAM, authorized account metadata, network, firewalls, instances, addresses, routers, forwarding rules, regional Run inventory, both IPv6 policies and project/regional quotas.
- **Only five target-subnet fields differ:** `stackType`, `fingerprint`, `ipv6AccessType`, `externalIpv6Prefix`, `ipv6GceEndpoint`. All other fields are equal. IPv4 `10.92.0.0/26`, gateway, Private Google Access, private IPv6 Google Access setting, purpose, region, resource ID and overlap setting are preserved. Assigned external range is `2600:1900:4090:b9f::/64`.
- **All43subnet identities remain:** the42other subnets are unchanged. The target's separate describe and aggregate-list entries agree exactly.
- **All45existing routes are unchanged. Exactly two were added:** the assigned `/64` to the same local network at priority0, and `::/0` to the same project's default internet gateway at priority1000. Their server identities, names, timestamps inside the authorized update window, descriptions and complete field sets are checked. There are no new instances, forwarding rules, static address reservations, routers/NAT or Run services.

The API/CLI inventory has documented visibility limits for other route types; see [Use routes](https://docs.cloud.google.com/vpc/docs/using-routes). This finding is limited to the complete captured inventory and exact authorized subnet PATCH. It is not a newly observed current-cloud-state assertion or a complete effective-routing/connectivity test. No additional live request is needed to close this captured amendment; any later deployment readiness check needs its own authorization.

## Separate validator and tests

`deployment/n1v6_evidence_v3.py` is an offline-only module with no cloud executor, subprocess or network client. It neither imports nor resumes the old runner. [Bindings](../deployment/cloud-run/network-N1v6-evidence-bindings-v3.json) pin the unchanged runner, approved scope, earlier failure records, offline results and139-file capture index. Unknown fields, changed old routes, new third routes, changed resources, wrong next hops, tags, duplicate identities, endpoint/prefix/priority substitutions, malformed fingerprints and evidence tampering refuse.

From `/Users/rahularutla/Documents/whereto`:

```sh
backend/.venv/bin/python -B -m deployment.n1v6_evidence_v3
backend/.venv/bin/python -B -m unittest deployment.test_n1v6_evidence_v3 deployment.test_n1v6_runner -v
```

**69tests pass:**34new captured-evidence/integrity cases and35unchanged historical-runner cases. Final acceptance ran under a process/network-denying audit hook with zero external events. Tests requiring owner-private captured evidence are local forensic checks; the sanitized repository alone does not contain that metadata. No original private evidence was copied into Git. The tests that alter metadata use memory or disposable temporary copies; the originals remain hash-identical.

The [v2 stopped result](../deployment/cloud-run/network-N1v6-updated-verification-stopped-v2.json), runner, authorization and failure are preserved byte-for-byte. The new v3 finding supersedes the incomplete verification status; it does not rewrite history or grant permission. The amendment authorization is consumed permanently. **Never rerun N1v6.**

Next is separately approved private-demo work. N2, Cloud Run service-agent IPv6 IAM, Redis purchase, database/bootstrap, secrets, model/provider/security/financial approvals and deployment remain unexecuted/unapproved by this review. B1 stays deferred with its checks intact. Genuine independent financial-witness administration/restore control remains unresolved and mandatory.
