# 12 — PostgreSQL Supabase Sessions and Saved Plans

## Current once-only B1 implementation

The [coordinator](../task53-b1-coordinator.md) now enforces the shared3session/60s direct-IPv6/TLS source window,250ms initial dump-lock wait and six-table/dependency scope. A complete fictional native PG17.12 encrypted export/restore passes exact table digests/counts, schema/grants/forced-RLS/dependencies and restricted-role refusal. Restore is a fresh Unix-socket-only cluster with no source credentials and matching available locale. Genuine backup/locale/data recovery remains untested and unauthorized; the consumed owner-key prerequisite passed separately. Historical pending statements below describe their earlier checkpoints.

## Current local B1 prerequisite boundary

The [final non-production checks](../task53-b1-final-nonproduction.md) verified installed absolute-path PG17.12 tool hashes and version/help commands; no server was started or database contacted. Major17 tools support the observed17.11 source in version terms, while actual TLS/locale/export/recovery remains untested. The public RSA3072 recipient is verified; private-key encryption/pair match and custody are still pending. The proposed owner-only Terminal test requires separate approval and hidden local OpenSSL passphrase prompts. Fictional encrypted-key/round-trip/tamper/wrong-recipient tests passed; a synthetic-key pass is not owner-key acceptance. Never stream failed or unauthenticated decryption into restore. Older absent-tool statements below describe earlier checkpoints. Original B1v2 pins are preserved; future execution must bind current reviewed inputs.

## B1 destination seam: ciphertext only, exact recovery proof

The owner replaced iCloud with a [proposed private GCS destination](../task53-b1-gcs-backups.md). Existing export/crypto/source-before-after/forced-RLS comparators are unchanged. `check_b1_fixture.main(transfer=...)` permits a fictional destination roundtrip before real isolated PG17 restore; it is not a production upload hook. `check_b1_gcs_fixture` checks object generation and downloaded SHA256 against the trusted B1 receipt, then reuses authenticated decryption and exact six-table recovery. In-memory GCS success does not verify actual IAM, network upload or cloud recovery. No genuine data/key was used. Existing60s export and1500/250ms app deadlines remain.


## Executable B1 fixture findings

The [owner-prerequisite checkpoint](../task53-b1-owner-prerequisites.md) proves only fictional encrypted recovery. Use the new v2 proposal: pg_dump's default stdout requires omitting `--file=-`. ACL fingerprints compare effective privileges, grantors and grantability, not raw array representation; altered grants or forced RLS are still detected. The original v1 records remain historical. Cached isolated PG17 passed six-table recovery, but native Mac tools, real locale/account export and off-site restoration still need owner enrollment. No genuine backup key or live application data was used.

## B1 application-only encrypted recovery preparation

The [B1 workflow](../task53-b1-application-backup.md) keeps the six application tables and schema grants/RLS while excluding platform secret stores and role settings. A schema-selected dump does not automatically include external dependencies. The new baseline SQL is a future explicitly authorized data-read operation, not another catalog-only B0. Source before/after and fixture must match table hashes/counts, schema/policy/constraint/index/trigger fingerprints and relevant runtime permissions. Managed administrator membership recovery is explicitly outside the local application fixture.

`deployment/b1_pipeline.py` has no CLI/credential loader; it provides bounded process groups and exclusive ciphertext output only after future operator approval. A successful pipe test is not an encryption/backup test. AES-GCM decryption can emit data before the authentication result; complete verification must precede pg_restore. PG17 tools and a genuine backup-only public recipient are not enrolled. No real baseline export or restore has run.

## Connection success is not protected-role capacity acceptance

P1 verified the existing saved-plan identity on Free PostgreSQL 17.11 over direct verified-TLS IPv6. It did not install the real profile. `SQLPool._check()` calls `private_runtime.connection_identity()`, which measures actual protected policy as well as DDL/ACLs. Missing genuine policy/role enrollment cannot be replaced by another metadata probe or a test grant. The [next scopes](../task53-demo-qualification-next-actions.md) separate catalog-only backup inventory, encrypted recovery proof, independent witness custody, additive installation and a bounded actual-role pool test. That later test still does not authorize reservations, provider sends or a live financial workload. Review backup coverage before exporting managed/extension-owned objects; exclude credentials/Vault secrets explicitly and retain the existing backup timing gate.

## Free-project operator preflight and backup boundary

The [prepared catalog SQL](../../deployment/sql/supabase-free-preflight-readonly-v1.sql) needs separate owner permission before loading existing private database credentials. It reads metadata only under 1500 ms statement/250 ms lock deadlines; verify-full TLS must also be enforced by the client. Catalog counts cannot qualify Nano CPU or restricted financial routines. A later workload test remains necessary.

A logical backup needs separate data-read authority, encryption recipient, off-site recovery custodian and restore verification. pg_dump resets its SQL timeouts, so startup PGOPTIONS cannot silently preserve the application deadline; a finite backup-operator timing scope must be approved separately. Dumps exclude Storage object bytes and dashboard configuration; role passwords are intentionally excluded and require separate recovery enrollment. The [prepared comparison SQL](../../deployment/sql/backup-restore-verify-readonly-v1.sql) covers selected metadata, not complete restore correctness. [Exact procedure, exclusions and gates](../task53-free-preflight-backup.md). No live backup or restore has run.

[Course contents](README.md) · [Glossary](GLOSSARY.md)

## Persistent data survives a process restart

A **database** organizes durable data. **PostgreSQL** is the database engine; **Supabase** hosts the project's PostgreSQL service. This application uses Python's `psycopg` driver and a restricted SQL login, rather than exposing a public Supabase client to the browser. **SQL**, Structured Query Language, expresses database reads and writes. A **table** groups rows with named columns; a **primary key** uniquely identifies a row; a **foreign key** links related rows.

The executable schema is in [0001_initial_planning.sql](../../backend/migrations/0001_initial_planning.sql) and [0002_private_saved_plans.sql](../../backend/migrations/0002_private_saved_plans.sql). A **migration** is a versioned schema change. Do not run migrations as a handbook exercise. [database_migrate.py](../../backend/database_migrate.py) uses locking/checksums/atomic application; administrator credentials must never become runtime credentials.

| Table | Relationship and purpose |
|---|---|
| `schema_migrations` | Migration identity and checksum history |
| `plans` | Saved plan root, mode/version, hashed access, expiry and selected position |
| `plan_constraints` | One row per plan; normalized date, activities, travel and preference requirements |
| `generated_itineraries` | Saved option membership and ordering under a plan |
| `itinerary_stops` | Ordered stops under one saved itinerary |
| `source_metadata` | Source/provider references, with identifier-only storage policy |

`jsonb` is PostgreSQL's structured JSON representation; it is used for bounded app-owned preferences and fictional snapshots, not as permission to retain entire real Google responses. The schema includes historical broader mode possibilities; current runtime only offers driving/walking. `original_request` is a schema column, but current save construction does not write a raw original request there. Inspect `write_document`, rather than inferring retention from a column's existence.

## A real database policy

From migration 0002:

```sql
CREATE POLICY private_plan ON whereto.plans TO whereto_plan_runtime
  USING (access_hash = current_setting('whereto.access_hash', true) AND access_expires_at > now())
  WITH CHECK (access_hash = current_setting('whereto.access_hash', true) AND access_expires_at > now());
```

Line 1 creates a policy for the restricted runtime role. Line 2 restricts visible existing rows to the transaction's configured access hash and unexpired plans. Line 3 applies equivalent checks to inserted rows. Input is a SQL operation under this role plus a transaction-local access setting; output is only allowed rows or a denied operation. Related-table policies follow parent visibility through foreign keys. This is **RLS**, Row Level Security: the database enforces row access independently of interface buttons. Administrative/BYPASSRLS authority is different and must stay outside runtime configuration.

## Save is a server-owned selection

`receipts.issue` builds a minimized safe document only from server-generated results. The browser submits `SaveRequest`: receipt, access token, candidate IDs and selected ID. The generated result already supplies the access token; successful `save` returns `{saved: true}`, and the browser can then expose the link. It does not send arbitrary replacement venue snapshots. `Receipts.select` checks membership, expiry and selection. `safe_document` retains real Google Place IDs and app-owned constraints, while excluding real provider metrics/content and private origins. Mock fictional snapshots stay labeled fictional. Advanced version 2 stores the selected advanced option with app-owned order, omission and requirement provenance; it does not persist the private route origin or Google travel metrics.

```mermaid
sequenceDiagram
  participant B as Browser
  participant N as Next.js
  participant F as Python saves
  participant D as PostgreSQL RLS
  F-->>B: Generated result plus save receipt
  B->>N: Explicit save with selected membership
  N->>F: Bounded local-only POST
  F->>F: Check receipt and build safe selection
  F->>D: One restricted transaction with access hash
  D-->>F: Commit all rows or roll back
  F-->>B: Saved success acknowledgement
  B->>F: Reopen capability via Next.js
  F->>D: Read under hash and expiry policy
  D-->>B: Saved app data via backend and proxy
```

A **transaction** treats related writes as one unit: commit all or roll them all back. `database` sets transaction-local role/access/timeouts and uses one connection per action; `write_document` inserts the plan tree. The runtime connection semaphore allows four local concurrent connections; connection timeout is five seconds, statement timeout five seconds and lock timeout two seconds. A failure at any stop must not leave a partial saved plan. **Idempotency** means repeating an equivalent action does not create an unintended duplicate; token hash/fingerprint checks bind the saved selection.

## Private links and refresh

A **capability** is an unguessable bearer secret granting a specific operation. Saved access tokens are 43-character URL-safe values representing 32 random bytes; the database stores a SHA-256 digest, a one-way derived value, not the raw token. Anyone holding the link can read it within its 30-day lifetime. This is not an account/login system. Links currently cannot be revoked through an owner account; forgetting one on the device removes only that local copy.

Reopening reads saved app-owned structure. Real routes are unavailable in reopened saves because they were not retained as fresh travel evidence. Deliberately opening a saved real link may trigger bounded current Pro details under the approved local policy. Optional contacts/hours have explicit gates; replay metadata prevents automatic repeats of one refresh action. Database retrieval and paid refresh are different operations.

`PersistenceError` distinguishes not configured, wrong role, connection/authentication/access, transaction, stale receipt and unavailable link failures. The interface keeps current cards if saving fails and must never create a success link for a failed transaction. No hosted database operation was run for this course.

## Container persistence is not shared session authority

Container images contain neither `.env.persistence` nor administrator credentials. A future approved backend needs a restricted runtime login, verified TLS CA mount and secret injection; a missing configuration must refuse saving. Native assembled-payload tests verify that refusal. They also demonstrate that a receipt issued before a backend restart is rejected afterward. Existing saved SQL rows and process-local capability/session state have different lifetimes. The proposed durable operational SQL ledger and ephemeral Redis evidence are not implemented by adding a Dockerfile.

## Five key takeaways

1. PostgreSQL stores durable relational data.
2. Supabase hosting does not mean a public browser database client.
3. Transactions keep saved plan trees atomic.
4. RLS checks hash-scoped access and expiry.
5. Private links are bearer capabilities rather than accounts.

## What the local V5.1 save fixture proves

`MemoryDocuments` in `scripts/task52_v51_application_fixture.py` is a disposable store used only by an explicitly started test process. The existing save service validates the receipt, access-token binding, candidate IDs and selected itinerary before this store receives a document. Reopening validates the existing `SavedDocument` shape and returns that one selection, including occurrence indexes and optional-stop relationships. Current timing remains unverified.

No PostgreSQL connection, persistent user document or migration is involved. This workflow proves selection, serialization and UI reopening; it does not reproduce SQL transactions, RLS or durable expiry. Existing persistence/security tests remain necessary. Stopping the fixture loses its test saves. Never treat a synthetic private link as a durable saved outing.

## Saved revisions after edits

The local manual/pending tests reuse the real receipt selection boundary. Mixing a previous receipt with a new revision's access token or candidates refuses; saving the selected current option retains its new source occurrence order and required/optional metadata. Expired receipts refuse before the memory store is called. The saved view already distinguishes required and optional visits; included optional visits still lack an active-card badge, since no fixture-only presentation hook exists.

A textarea edit does not revoke every previously issued bearer capability on the server. Existing old tokens remain bound to their old session until their ordinary expiry. The frontend drops them when replacing the request; a production-wide revision/revocation protocol remains separate work. No real PostgreSQL writes are part of this fixture.

## Check your understanding

12.Q1. What connects stops to itineraries?
12.Q2. What does rollback do?
12.Q3. Are raw saved access tokens stored in SQL?
12.Q4. Does forgetting a link revoke shared copies?
12.Q5. Do saved real plans retain fresh route metrics?

## Code-reading exercise — 12.R

Read database, write_document and read_document in saved_plans.py, then locate the matching RLS policy.

## Inactive shared-state and financial authority

The inactive V3 financial front door is in `experiments/shared_state/financial_routines.sql`. The runtime can execute that routine but cannot directly change pricing, scopes, plans, ledger rows or the private core. A separate non-login issuer enrolls a validated session into a persistent budget root and outing, then approves the request kind, dimensions, variant and digest. PostgreSQL calculates the price; the worker never supplies a charge. For example, a 2×3 Driving matrix reserves six `matrix_pro_element` units at the checked-in integer rate. All request lines and the consumed capability commit together. The schema is a disposable local fixture, not a Supabase migration. Bootstrap/routine ownership remains privileged and separately controlled.

[Financial policy audit, tests and limitations](../task52-financial-authority.md)

## Practical exercise — 12.P

Draw one plan with two option rows and their stops. Mark which rows must commit together; do not connect to Supabase.

See [separate answers and guidance](EXERCISE_SOLUTIONS.md#chapter-12).

[Previous chapter](11-google-places-and-routes-apis.md) · [Contents](README.md) · [Next chapter](13-state-management-caching-and-request-lifecycles.md)


## Purpose-specific refresh authority

Saved documents intentionally omit original interpretation evidence. The owner approved a fresh, narrow refresh purpose: reopen using current access/RLS/expiry checks, bind the selected saved itinerary and allowed IDs, and allow only the existing Details refresh operations. `Broker.refresh` rechecks the exact document before each reservation/send. Its stable-key replay identity is claimed in SQL with the first charged request for the existing 1800-second replay window. Viewing a plan needs no provider grant. Tests fake saved access; they do not write owner data, add a migration or prove hosted RLS integration.

See [Task 52 action bridge](../task52-provider-action-bridge.md) for exact boundaries and verification.


## Preflight: connection capacity and restore safety

The existing Supabase database was inspected read-only: PostgreSQL17.11,60 maximum connections and3 reserved slots. This is not proof of available pool capacity. The current four-slot Python semaphore is per process; two replicas and overlapping rollouts multiply connections. A future operational schema needs separate ownership and restricted routines without altering saved-plan RLS. Account plan, pooler limits and actual backups still need console verification. Restoring a backup may erase consumed capabilities and charges, so future recovery must invalidate the old authority epoch and reconcile independent exposure before paid work restarts.

See the [Task 52 preflight](../task52-private-staging-preflight.md) and [implementation gates](../task52-staging/IMPLEMENTATION.md). No production behavior changed in this documentation checkpoint.


## Encrypted evidence commitments

The inactive local `evidence.sql` adds an issuer-owned ciphertext commitment and a five-second, exact-command read attestation. The restricted worker cannot update these tables or call the old protocol directly. A trusted verifier must decrypt the Redis record before requesting an attestation. PostgreSQL consumes it with the financial transition; a saved DTO or matching digest alone grants nothing. Details/refresh membership can retain its existing1800-second reference lifetime, while new provider actions still need fresh ownership/RLS/admission checks. An older SQL restore is blocked by an external epoch mismatch; independent hosted epoch ownership and financial reconciliation remain unimplemented.

See [implemented evidence boundary and limitations](../task52-shared-evidence.md). Production behavior is unchanged.


## Inactive application grant and separate witness database

`experiments/shared_state/application_grants.sql` adds one immutable, operator-owned synthetic grant over all approved roots. PostgreSQL derives Maps and fictional inference charges from protected rates; workers cannot change prices, grant expiry or history. A separate authenticated issuer login can approve plans, and a separate counter login can attest complete fictional inputs; neither is the schema owner. The new front door is `app_protocol`, not the older arbitrary-charge routine.

`grant_witness.sql` runs on a different disposable PostgreSQL volume. It permanently records reservation and delivery claims outside the operational snapshot. Restoring only one database to an earlier tested financial prefix makes their histories disagree and quarantines the whole grant. This does not detect every administrator rollback of the witness itself; its epoch/revocation history still needs independently controlled hosted recovery. The two databases are not one distributed transaction; missing phases stop work. This is a local recovery prototype, not a Supabase migration or verified hosted independence. See the [implementation and trust limits](../task52-application-financial-authority.md).

## Inactive Task52 native reconstruction

The [native reconstruction profile](../task52-native-session-reconstruction.md) restores the actual Python sessions from encrypted Redis data while PostgreSQL owns the revision, worker fence, original root/outing and durable turn state. `native_sessions.sql` gives the restricted worker only a protected protocol; issuer-only routines bind source checkpoints and immutable commitments. A second SQL witness mirrors checkpoint commitments, including zero-cost history changes, so restoring an old options page cannot silently reset exploration history. No operational migration runs on Supabase.

Selected receipts differ from consumed financial capabilities. `SelectedReceipt.select` reconstructs the native safe document and bound access digest, then runs existing `Receipts.select` with the caller's current bearer. Selection remains reusable until its original expiry; a separate selection-only ticket does not authorize Maps. Saved refresh still calls current saved-document access/RLS/expiry checks and uses durable refresh consumption. Tests use synthetic saved documents; they do not write owner data or certify hosted RLS.

## Inactive authenticated native-ticket routing

The [service-isolation profile](../task52-service-isolation.md) adds append-only `service_routes`, `service_turns` and `service_inputs` in **disposable** operational PostgreSQL, with authentication nonces in the independently retained witness database. A route is an opaque owner-bound index into encrypted native evidence, not a spending capability. A mutating continuation consumes its route/revision once; a source turn interrupted by process death stays blocked. A repeated initial request ID also refuses, even with a fresh caller token. Selection-only receipt routes remain reusable and cannot dispatch providers.

Ordinary workers have no SQL credentials. Only the trusted factory's restricted issuer login can publish routes. The dispatcher has a separate delivery-only SQL login: it cannot approve or reserve, modify financial history or count model tokens. Existing native revision/fence/expiry, protected grants and independent witness checks still apply. These routines are not migrations for the owner's Supabase project; normal saved-plan schema/RLS and startup are unchanged.

## Authentication-only SQL roles

The inactive [hosted nonce routine](../../experiments/hosted_identity/nonce.sql) gives the backend a restricted witness login for epoch reads and its own service nonce namespace. The frontend has no database credential: backend/factory independently check current epoch and consume its signed forwarding scope. That restricted role grants no table mutation, financial reserve, issuer, delivery or recovery authority. Nonces are append-only and bounded; database failure denies authentication rather than using a memory fallback. Only disposable databases receive this schema. Existing saved-plan PostgreSQL/RLS and bearer-capability authorization are unchanged; private IAP tester identity does not become a saved-plan account.

## Authentication replay facts do not create a planning session

The new public status verifier consumes request/user nonces in the existing independent witness using its restricted backend login. It has no operational/issuer/counter/recovery or Redis credential. An authenticated health request therefore proves no source ownership or spending permission. A future public outing handle must map to a current native route/revision/fence and original root/outing, not create a new allowance. Selected receipts must remain reusable, and saved bearer/RLS/expiry/membership remain independent of IAP tester identity. No saved schema or real database is changed.


## Owned ordinary locator, unchanged financial root

`experiments/ordinary_hosted/factory.py` reuses existing protected service-route rows and encrypted locators. Its owner namespace includes verified IAP identity and the public adapter build. Current SQL session/revision/fence, native evidence and independent epoch remain mandatory. Answers advance revision without renewing expiry; all actions retain the original outing/root/inference identity. Anonymous saved capabilities and RLS remain unchanged, with private saved routes still unavailable. See [Task 52 ordinary integration](../task52-ordinary-hosted-integration.md).


## Inactive ordinary private browser checkpoint

The new disposable SQL/witness readiness functions run in READ ONLY transactions, are owned by the existing NOLOGIN owner, revoke PUBLIC execute, and grant only issuer/factory-witness access. They compare protected grant/configuration and complete committed history without reserving or updating sessions. Ordinary workers have no direct execute or table-write privileges. No real migration occurs. See the [UI/recovery report](../task52-ordinary-private-ui.md).


### Shared storage does not make every dependency portable

The network component reuses the encrypted Redis evidence, SQL grants/reservations and independent witness. It adds no migration, new financial scope or worker database privilege. Redis data still needs current SQL source/revision/fence/epoch checks. A network outage cannot reset committed charges.

One remaining hosted issue is outside those durable tables: `experiments/service_isolation/runtime.py` stores a live admission callback in the factory process's `PENDING` dictionary until dispatch is checked. A callback reaching a different replica or restarted factory refuses. Do not serialize that callable or replace its checks with a digest. Hosted rollout needs an explicit exact-owner/drain or durable revalidation design before it can claim independent factory replicas. [Detailed limitations](../task52-production-service-packaging.md#reliability-resource-and-security-findings).

### Task 52 private role continuation (inactive candidate)

`private_runtime/connections.py` verifies TLS hostname/CA, exact database/session/current login/memberships and protected enrollment purpose on every checkout. Bounded connection reuse resets session state and never retries failed financial operations. The witness uses session advisory locks, so transaction poolers are unsupported. `deployment/sql/hosted-*-contract-v1.sql` are inert isolated-schema candidates, not applied Supabase migrations or worker bootstrap permissions. Saved-plan schema/RLS are unchanged.

See [continuation evidence and limitations](../task52-private-role-continuation.md). Normal application behavior remains unchanged.

### Inactive real-provider financial SQL profile

`private_runtime/real_finance/profile.py` source-pins and projects the existing SQL into `provider_state/provider_rules/provider_witness`; it does not edit old SQL or install into Supabase. Both independently administered databases need matching reviewed immutable policies and explicit enrollment. Empty installers issue no rates/grant/epoch. INSERT validation plus immutable configuration allow per-operation current-rate checks without repeating full JSON validation. Existing hosted SQLPool contracts measure the new schema/build and refuse test clocks or DDL drift. Saved-plan schema/RLS is unchanged. See [the implementation report](../task52-real-financial-authority.md).

### Native response receipts and atomic provider batches

The inactive real-application SQL extension delegates existing financial state transitions, adds issuer-only raw-response/normalized-usage hashes, and requires matching valid receipts before successful model completion. It revokes the runtime's direct parent-protocol entry in that separate extension. Full Google batches validate before approval; final delivery rechecks admission. Original financial SQL, saved-plan schema/RLS and historical journal are unchanged; no real migration is applied. [Application extension](../task52-real-native-application.md).
