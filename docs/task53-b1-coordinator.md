# Once-only B1 coordinator — offline acceptance

`deployment.b1_coordinator` assembles the existing stream, CMS, GCS policy/transfer and baseline helpers. Import is inert. The CLI refuses incomplete enrollment; the [pending manifest](../deployment/cloud-run/b1-coordinator-PROPOSED-v1.json) is deliberately unauthorized. [Acceptance record](../deployment/cloud-run/b1-coordinator-offline-verification-v1.json) binds the tested source hashes. Historical B1v2, G1, G2 and consumed owner-key test records remain unchanged.

## Implemented boundary

- Export claims an exclusive, fsynced ledger before cloud/source operations. Every source/upload/download intent is durable. Interrupted or uncertain export is consumed, including a lost upload response; there is no retry, resume, overwrite or fallback. Do not delete the ledger or choose another run ID to evade consumption.
- Three source sessions (before baseline, dump, after baseline) share one monotonic 60-second window. The selected direct IPv6, hostname, CA, verify-full TLS, role/version and read-only environment are checked; initial dump lock wait is 250ms. Before-dump coverage rejects extra relations, unknown dependencies, financial schemas, unsafe roles, schema drift and unsupported native locale. Existing baseline statement/lock limits remain 1500/250ms. pg_dump's own statement-timeout behavior is the existing explicitly reviewed exception, bounded by the shared external clock.
- Only the six approved `whereto` tables and reviewed dependencies enter the archive. A public-certificate-only stream caps the four ciphertexts together at 64MiB, including the encrypted receipt. No source dump plaintext file is written. Uploads use the enrolled create-only writer and generation-match zero. A distinct enrolled reader retrieves each exact returned generation once; downloaded SHA256 values must match the trusted receipt, including the fourth ciphertext. No fifth cloud object is needed.
- Export stops at `AWAITING_OWNER`. It generates and hashes `OWNER-DECRYPT-ONLY.sh`; it never reads a private key. Only the separately approved foreground owner Terminal step can load the encrypted key, with four hidden OpenSSL prompts. Its exclusive intent prevents repeating key loads. Authentication must finish for all four downloaded objects before recovery; a partial file never qualifies.
- A fresh recovery process loads no source credential/configuration and claims recovery separately. It inspects the authenticated archive for exactly six table definitions/data entries, then restores to fresh FileVault-protected native PG17 paths with Unix sockets only and host connections rejected. Counts/content digests, schema/owners/grants, forced RLS, dependencies, locale and restricted-role refusal must match. Only the task-created cluster is stopped. Ciphertexts and the trusted receipt are copied and rehashed at the enrolled off-project destination before `VERIFIED`.

Private roots must be canonical owner0700 directories without extended ACLs; files use exclusive owner0600 creation. Work, durable ledger, off-project ciphertext and trusted-receipt parents must be separate. Automatic deletion/repair is absent: retain stopped artifacts and ledger for review. A folder's location alone cannot prove independence; actual custody and independent media remain owner enrollment gates.

## Exact offline checks and limits

From `/Users/rahularutla/Documents/whereto`:

```sh
backend/.venv/bin/python -B -m unittest deployment.test_b1_coordinator deployment.test_b1_pipeline deployment.test_b1_gcs deployment.test_b1_gcs_writer deployment.test_b1_prerequisites deployment.test_b1_owner_crypto -v
```

64 tests pass, including 26 coordinator cases. The complete path uses actual disposable PostgreSQL17.12, verified localhost IPv6/TLS, fictional encrypted RSA3072 keys, AES256-GCM/RSA-OAEP, four hidden synthetic prompts, a fresh isolated restore and exact off-project fixture copy/hash checks. Controlled GCS-shaped responses exercise the actual command adapter without invoking gcloud. Negative cases cover aggregate/receipt size, accumulated deadlines, source/CA/environment drift, coverage/grants/RLS/dependencies, unsupported locale, IAM/capacity/generation mismatches, corrupt downloads/recovery, abrupt exit, lost upload response, replay, owner gates and archive scope. Temporary source and restore clusters stop; fictional directories are removed.

Development failures were retained in the acceptance record: a nonregular password-file warning, shell guard behavior, journal argument collision, fixture PTY collection, subprocess reaping and archive foreign-key/whitespace handling. They were corrected before acceptance. This does **not** test live Supabase data/schema/CA/locale, real SDK inventory responses/IAM/transfers, genuine private-key use, live FileVault gates, actual independent custody/media or application/browser deployment. No historical genuine-key test or G1/G2 operation was repeated. No financial control or runtime source cohort changed.

## Smallest remaining owner actions

1. Name the actual recovery custodian privately; confirm an encrypted key recovery copy survives loss of this Mac/project and a separately protected passphrase recovery method. Select the independent ciphertext destination and separately trusted receipt custody. Do not send key/passphrase contents to Codex. GCS itself is not independent custody.
2. Name the distinct recovery-reader principal and verify its existing bucket read/list authority. Missing authority requires a separately reviewed narrow role/binding approval; B1 cannot grant it or replay G2. No deletion identity is needed.
3. Confirm the quiet source window and transfer/retention budget (the prior proposal is USD1 one-time/USD1 monthly, not a provider hard cap). Then privately enroll exact ledger/work/custody paths, selected IPv6, existing CA/operator-config hashes and source schema/version identity. The reference schema hash in the pending manifest is from migrations on a fictional server; it is not a live observation. Any genuine mismatch stops before dump; do not loosen a gate to proceed.
4. Review the resulting complete manifest's canonical SHA256, coordinator/source/tool hashes and exact run ID/object names. Separately authorize **one** bounded B1 export/four uploads/four exact-generation downloads, the owner-interactive four-object decryption and one isolated recovery/off-project verification. This checkpoint authorizes none of those genuine operations. Return to private Cloud Run only after reporting B1's verified result; hosting/network authorization remains separate.

## Future execution interface — not authorized now

The manifest is private0600 JSON; its approval hash is SHA256 of UTF8 JSON with sorted keys and compact separators (`canonical()`), not the pretty-printed file hash. All implementation sources, installed executables, public recipient, SDK entrypoint, writer ID/operator and source identities are pinned. Missing real references/confirmations refuse; fictional fixture identities cannot enroll the live CLI.

```sh
cd /Users/rahularutla/Documents/whereto
backend/.venv/bin/python -B -m deployment.b1_coordinator export --manifest OWNER_PRIVATE_MANIFEST --approved-manifest-sha256 OWNER_APPROVED_CANONICAL_SHA256
```

After `AWAITING_OWNER`, independently review the emitted owner script/hash and run that exact script in a native foreground Terminal with `--owner-decrypt-approved`, only under the later explicit approval. No automatic private-key process or passphrase transport is permitted. After its four authenticated successes, the separately claimed continuation is:

```sh
backend/.venv/bin/python -B -m deployment.b1_coordinator recover --manifest OWNER_PRIVATE_MANIFEST --approved-manifest-sha256 OWNER_APPROVED_CANONICAL_SHA256
```

These are interface examples with deliberately unfilled arguments. Any STOP or uncertainty ends the attempt permanently; no automatic retry/repair. Uploaded ciphertext alone is not a verified recovery point.
