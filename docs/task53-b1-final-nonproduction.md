# Final local B1 prerequisites — genuine key test awaiting approval

December 2, 2026. [Exact nonsecret verification](../deployment/cloud-run/b1-final-nonproduction-verification-v1.json). No live database connection, backup, token mint, upload, cloud query/mutation, provider request, network amendment or financial grant was performed. G1/G2 are consumed and must not be replayed.

## Installed tools and public recipient

Postgres.app 2.9.7/build394 was previously copied once and verified; it was not reinstalled. The absolute `/Applications/Postgres.app/Contents/Versions/17/bin/` executables `psql`, `pg_dump`, `pg_restore`, `initdb`, `pg_ctl` and `postgres` each match the installation-record SHA256 and passed **only `--version` and `--help`**, reporting17.12. No GUI, cluster or service was started; no PATH, Homebrew, Python or SDK setting changed. This proves those commands load locally, not real TLS/export/locale/restore behavior.

PostgreSQL17.12 tools are compatible in version terms with the previously observed17.11 server: both are major17, and [pg_dump supports older servers](https://www.postgresql.org/docs/17/app-pgdump.html#APP-PGDUMP-NOTES). [Minor releases](https://www.postgresql.org/support/versioning/) contain compatible fixes. No fresh server version or native restore claim is made. Later approved recovery must still verify source encoding/locale/provider/extensions and the exact source version under its finite scope.

The existing public certificate is unchanged: RSA3072; public parameters, self-signature and current validity passed; SPKI SHA256 **`41cf0205ea42cbbb4d781245f69dc88eb8e58fd47af2b7da0729c272f67683f1`**. Directory0700/certificate0600/private-file0600, current-user ownership, no symlinks or extended ACLs passed. `recovery.pem` was inspected by **metadata only**, never opened, decrypted, hashed or copied. Encryption/pair match/passphrase and independent custody remain unverified for that genuine key.

## Prepared owner-only fictional cryptographic test — DO NOT RUN YET

The [proposed foreground script](../deployment/b1_owner_crypto_test_PROPOSED.sh) requires a separate exact owner approval and a real interactive Terminal. Codex must not launch it, collect Terminal input, use a pseudo-terminal to automate it, or load the genuine private key. No key creation/rotation or genuine ciphertext decryption is currently authorized.

After separate approval, the owner would run in **Mac Terminal**, with the working folder `/Users/rahularutla/Documents/whereto`:

```sh
/bin/bash /Users/rahularutla/Documents/whereto/deployment/b1_owner_crypto_test_PROPOSED.sh --owner-interactive-approved
```

Review and compare the script/helper hashes in the verification record before that later execution. Enter the existing passphrase only into OpenSSL's local hidden prompts. Do not record the Terminal session or share the passphrase. The script disables command tracing/core dumps and uses no password arguments, environment variable, pipe, log, passphrase file or private-key export. Ordinary foreground OpenSSL children alone load the key after that future approval. This boundary is owner procedure and approval guards, not an independent OS authorization system.

That exact future test permits:

1. Recheck metadata/public certificate/OpenSSL identity; the owner's shell reads only the private PEM header to require encrypted PKCS8.
2. Prompt1: derive **public SPKI only** from the encrypted key and compare it byte-for-byte with the pinned certificate's public key.
3. Encrypt one fixed fictional message using AES256-GCM CMS and RSA-OAEP/SHA256/MGF1-SHA256. For this small test, use definite DER; the existing B1 export's streaming encryption remains unchanged.
4. Prompt2: decrypt to a local0600 `.partial` file, require exit0, compare the exact fictional bytes, then promote the authenticated result. Never pipe unverified plaintext to PostgreSQL.
5. Prompt3: decrypt a version with exactly one authentication-tag bit changed, discarding all output. Require OpenSSL exit4; a parse/I/O/option error is not a passed authentication test.
6. Generate one unrelated disposable **fictional** RSA3072 key/certificate in the0700 test directory. Decrypt the original fixture using that wrong recipient, discard output and require exit4.

Three genuine-key loads total, all interactive. The private key stays in place and is not exported/copied; only derived public bytes are saved. The unrelated fictional key is test material, never a recovery key. No database or network operation is in this script. Unexpected failures stop without retry/repair. Synthetic plaintext/ciphertext/public bytes and the fictional wrong key remain in a new unsynced `/private/tmp/whereto-b1-owner-crypto-*` directory; no automatic deletion. Only share the final PASS confirmation and test path, not secret material.

**Rehearsal actually executed:**8 tests using disposable fictional keys, including encrypted PKCS8 with a clearly synthetic test password, plus3 existing prerequisite guards:11passed. Real OpenSSL verified the round-trip, byte comparison, wrong-recipient exit4, and tag-only tamper exit4 while the changed CMS still parsed. Script syntax passed and approval/TTY guards refused before key access. This does **not** certify the owner key or simulate the owner's interactive passphrase entry.

## Saved cloud evidence and historical B1 inputs

Read-only local hashing confirmed all6 pinned G1 completion files, both preceding public-evidence hashes and all88 pinned G2 completion files. Saved records establish point-in-time G1 completion and four G2 writer operations, each once/exit0, with account-scoped token minting and bucket objectCreator only. No cloud state was refreshed, no token requested and no consumed operation repeated. Recovery/deletion principals remain unassigned.

The original [B1v2 proposal](../deployment/cloud-run/b1-application-backup-PROPOSED-v2.json) remains unchanged and **executionAuthorized=false**. Three recorded input pins differ from current Git. Their pinned content was found at `d995be06b881572b939d4c6952f8a5e17f455644` and reviewed against current content:

- `deployment/check_b1_fixture.py`: added the optional fictional transfer seam and renamed the fixture ciphertext to `application.dump.cms`.
- `docs/task53-b1-application-backup.md`: replaced the superseded iCloud proposal with GCS guidance.
- `docs/task53-b1-owner-prerequisites.md`: separated download from installation authority and updated GCS/owner actions.

All other B1v2 pins match. Preserve the original pins and records as history; the new verification records current hashes separately. A future live batch/enrollment must bind and review the actual current inputs rather than treating this old proposal as an enrolled execution runner. Earlier documents' absent-tool/absent-G2/key-creation statements are historical; do not reinstall tools, rerun G2 or recreate the owner key.

## Remaining owner choices and bounded future B1 authority

1. Approve only the exact owner-operated fictional key test above, then report PASS. That approval is separate from any real backup/decryption/restore.
2. Choose recovery-key/passphrase custody: who can recover both after loss of this Mac, how the encrypted key and passphrase recovery are separately protected, and a private custody reference. Do not send their names, key or passphrase to chat. Custody is not established by this local test.
3. Select a named read-only recovery operator and protected off-project location for **an independently verified ciphertext copy plus trusted generation/size/SHA256 receipt**. The GCS writer cannot read objects; existing project-owner access is not independent custody. No new recovery IAM grant is authorized here. The key and passphrase must remain separate from ciphertext storage; deletion can remain unassigned.
4. Separately review/enroll the exact current B1 runner/operator/recipient/source pins and authorize one application-only job: **at most3 source sessions sharing60seconds total**, direct IPv6 with verify-full TLS/2s connection timeout,250ms initial dump-lock wait, zero retries/fallback; exact before/custom-dump/after for the six `whereto` tables and safe role metadata; preserve RLS/grants and unchanged application1500ms/250ms deadlines. Accept only the reviewed pg_dump operator-timeout exception. Require a quiet/no-DDL window and stop on dependency/source drift.
5. Explicitly include at most4 create-only ciphertext uploads, **64MiB combined**, generation-bound independent download/hash comparison, the trusted off-project copy, then owner-interactive authenticated decryption and one new FileVault-protected isolated local PG17 Unix-socket restore. Approve temporary plaintext, locale/encoding/provider compatibility, exact six-table content/schema/owners/grants/forced-RLS/dependency comparisons and exact-path cleanup. Never use a live database or financial/witness recovery as the target. No full Supabase/platform recovery claim.

GCS retention remains7days unlocked plus7days soft delete; the local planning bounds remain300MiB live/600MiB including deleted copies, three verified generations plus one pre-change generation. These are not provider-enforced byte or spending caps. Independent custody and successful off-site recovery remain mandatory before calling a real backup verified. No N1v6/N2, API activation, provider traffic, new grants or financial authority follows from these prerequisites.
