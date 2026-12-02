#!/bin/bash
# PROPOSED: owner runs in their own Terminal only after separate exact approval.
# Never run with Codex, a background job, a terminal recorder or redirected input.
set +x
set -euo pipefail
umask 077
ulimit -c 0
if [[ "${1:-}" != "--owner-interactive-approved" || "$#" != 1 ]]; then
  echo 'STOP: separate owner approval and explicit flag required.' >&2; exit 78
fi
if [[ ! -t 0 || ! -t 1 || ! -t 2 ]]; then
  echo 'STOP: run personally in a foreground interactive Terminal.' >&2; exit 78
fi
SSL=/opt/homebrew/bin/openssl
PY=/Users/rahularutla/Documents/whereto/backend/.venv/bin/python
PROJECT=/Users/rahularutla/Documents/whereto
KEYS=/Users/rahularutla/.whereto-backup-v1
CERT="$KEYS/recipient.pem"
KEY="$KEYS/recovery.pem"
SPKI=41cf0205ea42cbbb4d781245f69dc88eb8e58fd47af2b7da0729c272f67683f1
[[ "$(/usr/bin/shasum -a 256 "$SSL" | /usr/bin/awk '{print $1}')" == da101a01999a93ea6eddfe1392752bce2b5a91a41e4b00e1d9656fc682a1dc85 ]]
[[ ! -L "$KEYS" && -d "$KEYS" && ! -L "$CERT" && -f "$CERT" && ! -L "$KEY" && -f "$KEY" ]]
for ENTRY in "$KEYS" "$CERT" "$KEY"; do
  [[ "$(/usr/bin/stat -f %u "$ENTRY")" == "$(/usr/bin/id -u)" ]]
  [[ "$(/bin/ls -lde "$ENTRY" | /usr/bin/wc -l | /usr/bin/tr -d ' ')" == 1 ]]
done
[[ "$(/usr/bin/stat -f %Lp "$KEYS")" == 700 ]]
[[ "$(/usr/bin/stat -f %Lp "$CERT")" == 600 && "$(/usr/bin/stat -f %Lp "$KEY")" == 600 ]]
[[ "$(/usr/bin/shasum -a 256 "$CERT" | /usr/bin/awk '{print $1}')" == cf0c3ed6cf675f10de9fb11f49b3274c56b10c42fbe95ea31d2ab31d279f6cd0 ]]
"$SSL" verify -check_ss_sig -CAfile "$CERT" "$CERT"
# Only after the above approval/TTY guards, the OWNER's shell reads one header.
IFS= read -r HEADER < "$KEY"
[[ "$HEADER" == '-----BEGIN ENCRYPTED PRIVATE KEY-----' ]]
unset HEADER
WORK=$(/usr/bin/mktemp -d /private/tmp/whereto-b1-owner-crypto-XXXXXXXX)
echo "Fictional-only test directory: $WORK"
trap 'echo "STOP: test incomplete; no retry or cleanup. Fictional files retained at $WORK." >&2' ERR
printf 'FICTIONAL WHERE TO BACKUP TEST ONLY\nNo real user, database or provider data.\n' > "$WORK/fictional.txt"
"$SSL" x509 -in "$CERT" -pubkey -noout > "$WORK/recipient-public.pem"
"$SSL" pkey -pubin -in "$WORK/recipient-public.pem" -outform DER -out "$WORK/recipient-public.der"
[[ "$(/usr/bin/shasum -a 256 "$WORK/recipient-public.der" | /usr/bin/awk '{print $1}')" == "$SPKI" ]]
echo 'Owner step 1 of 3: OpenSSL will prompt locally to verify the encrypted key pair.'
"$SSL" pkey -in "$KEY" -pubout -outform DER -out "$WORK/derived-PUBLIC-only.der"
/usr/bin/cmp -s "$WORK/recipient-public.der" "$WORK/derived-PUBLIC-only.der"
# Short definite-length DER fixture; the separate B1 export keeps -stream.
"$SSL" cms -encrypt -binary -outform DER -aes-256-gcm -recip "$CERT" \
  -keyopt rsa_padding_mode:oaep -keyopt rsa_oaep_md:sha256 -keyopt rsa_mgf1_md:sha256 \
  -in "$WORK/fictional.txt" -out "$WORK/fictional.cms"
"$PY" -B "$PROJECT/deployment/b1_owner_tag_fixture.py" "$WORK/fictional.cms" "$WORK/tampered.cms"
echo 'Owner step 2 of 3: OpenSSL will prompt locally for authenticated fictional decryption.'
"$SSL" cms -decrypt -binary -inform DER -in "$WORK/fictional.cms" \
  -recip "$CERT" -inkey "$KEY" -out "$WORK/recovered.partial"
/usr/bin/cmp -s "$WORK/fictional.txt" "$WORK/recovered.partial"
/bin/mv "$WORK/recovered.partial" "$WORK/recovered.authenticated.txt"
echo 'Owner step 3 of 3: OpenSSL will prompt locally; tag-tampered decryption must fail with exit 4.'
if "$SSL" cms -decrypt -binary -inform DER -in "$WORK/tampered.cms" \
  -recip "$CERT" -inkey "$KEY" -out /dev/null; then
  echo 'STOP: tampered ciphertext was accepted.' >&2; exit 1
else
  STATUS=$?; [[ "$STATUS" == 4 ]]
fi
# This unrelated unencrypted key is disposable fictional test material, not recovery.pem.
"$SSL" req -new -x509 -newkey rsa:3072 -noenc -sha256 -days 1 \
  -subj /CN=FICTIONAL-WRONG-RECIPIENT \
  -keyout "$WORK/FICTIONAL-wrong-key.pem" -out "$WORK/FICTIONAL-wrong-cert.pem"
if "$SSL" cms -decrypt -binary -inform DER -in "$WORK/fictional.cms" \
  -recip "$WORK/FICTIONAL-wrong-cert.pem" -inkey "$WORK/FICTIONAL-wrong-key.pem" -out /dev/null; then
  echo 'STOP: wrong recipient was accepted.' >&2; exit 1
else
  STATUS=$?; [[ "$STATUS" == 4 ]]
fi
[[ "$(/usr/bin/stat -f %Lp "$KEY")" == 600 ]]
[[ "$(/usr/bin/shasum -a 256 "$CERT" | /usr/bin/awk '{print $1}')" == cf0c3ed6cf675f10de9fb11f49b3274c56b10c42fbe95ea31d2ab31d279f6cd0 ]]
trap - ERR
echo 'PASS: encrypted key header, public pair match, AES256-GCM/RSA-OAEP round-trip, exact plaintext, tag tamper refusal and wrong-recipient refusal.'
echo 'No private key exported/copied; no passphrase captured; no database/cloud operation. Retain only this PASS confirmation for review.'
echo "Fictional test artifacts retained at $WORK; no automatic deletion."
