"""Fictional keys and plaintext only; never open or decrypt the owner's key."""
from pathlib import Path
import hashlib
import subprocess
import tempfile
import unittest
from deployment.b1_owner_tag_fixture import tamper_tag

ROOT = Path(__file__).resolve().parents[1]
SSL = '/opt/homebrew/bin/openssl'
ENCRYPT = [SSL, 'cms', '-encrypt', '-binary', '-outform', 'DER', '-aes-256-gcm']
OAEP = ['-keyopt', 'rsa_padding_mode:oaep', '-keyopt', 'rsa_oaep_md:sha256', '-keyopt', 'rsa_mgf1_md:sha256']


class OwnerCryptoFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.work = tempfile.TemporaryDirectory(prefix='whereto-b1-SYNTHETIC-ONLY-', dir='/private/tmp')
        cls.p = Path(cls.work.name)
        if hashlib.sha256(Path(SSL).read_bytes()).hexdigest() != 'da101a01999a93ea6eddfe1392752bce2b5a91a41e4b00e1d9656fc682a1dc85':
            raise RuntimeError('OpenSSL binary pin changed')
        for name in ('correct', 'wrong'):
            subprocess.run([SSL, 'req', '-new', '-x509', '-newkey', 'rsa:3072', '-noenc', '-sha256', '-days', '1',
                            '-subj', '/CN=FICTIONAL-' + name, '-keyout', str(cls.p / (name + '.key')),
                            '-out', str(cls.p / (name + '.crt'))], check=True, capture_output=True, timeout=30)
        cls.plain = b'FICTIONAL WHERE TO BACKUP TEST ONLY\n\x00\xffNo real data.\n'
        cls.cipher = subprocess.run(ENCRYPT + ['-recip', str(cls.p / 'correct.crt')] + OAEP,
                                   input=cls.plain, check=True, capture_output=True, timeout=10).stdout

    @classmethod
    def tearDownClass(cls):
        cls.work.cleanup()  # Only this newly-created fictional fixture directory.

    def decrypt(self, raw, name='correct'):
        return subprocess.run([SSL, 'cms', '-decrypt', '-binary', '-inform', 'DER',
                               '-recip', str(self.p / (name + '.crt')), '-inkey', str(self.p / (name + '.key'))],
                              input=raw, capture_output=True, timeout=10)

    def test_authenticated_exact_roundtrip(self):
        r = self.decrypt(self.cipher)
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout, self.plain)

    def test_authentication_tag_tamper_not_parse_damage(self):
        changed = tamper_tag(self.cipher)
        self.assertEqual(len(changed), len(self.cipher))
        self.assertEqual(sum(a != b for a, b in zip(changed, self.cipher)), 1)
        subprocess.run([SSL, 'cms', '-cmsout', '-inform', 'DER', '-noout'],
                       input=changed, check=True, capture_output=True, timeout=10)
        self.assertEqual(self.decrypt(changed).returncode, 4)
        # Partial plaintext, if emitted, is never accepted after a failed exit.

    def test_wrong_recipient_refused(self):
        self.assertEqual(self.decrypt(self.cipher, 'wrong').returncode, 4)

    def test_public_pair_match_and_mismatch(self):
        derived = subprocess.run([SSL, 'pkey', '-in', str(self.p / 'correct.key'), '-pubout', '-outform', 'DER'],
                                 check=True, capture_output=True).stdout
        certpub = subprocess.run([SSL, 'x509', '-in', str(self.p / 'correct.crt'), '-pubkey', '-noout'],
                                 check=True, capture_output=True).stdout
        public = subprocess.run([SSL, 'pkey', '-pubin', '-outform', 'DER'], input=certpub,
                                check=True, capture_output=True).stdout
        wrong = subprocess.run([SSL, 'pkey', '-in', str(self.p / 'wrong.key'), '-pubout', '-outform', 'DER'],
                               check=True, capture_output=True).stdout
        self.assertEqual(derived, public)
        self.assertNotEqual(derived, wrong)

    def test_encrypted_fictional_pkcs8_pair(self):
        # Synthetic fixture password only; never an owner secret or an interactive-key test.
        password = b'FICTIONAL-TEST-PASSWORD-NOT-OWNER-SECRET\n'
        encrypted = self.p / 'FICTIONAL-encrypted.key'
        subprocess.run([SSL, 'pkey', '-in', str(self.p / 'correct.key'), '-aes-256-cbc',
                        '-passout', 'stdin', '-out', str(encrypted)], input=password,
                       check=True, capture_output=True, timeout=10)
        self.assertEqual(encrypted.read_bytes().splitlines()[0], b'-----BEGIN ENCRYPTED PRIVATE KEY-----')
        derived = subprocess.run([SSL, 'pkey', '-in', str(encrypted), '-passin', 'stdin',
                                  '-pubout', '-outform', 'DER'], input=password,
                                 check=True, capture_output=True, timeout=10).stdout
        original = subprocess.run([SSL, 'pkey', '-in', str(self.p / 'correct.key'),
                                   '-pubout', '-outform', 'DER'],
                                  check=True, capture_output=True, timeout=10).stdout
        self.assertEqual(derived, original)

    def test_tag_helper_rejects_wrong_or_truncated_format(self):
        for raw in (b'', b'not CMS' * 20, self.cipher[:-1], self.cipher + b'extra', b'\x30\x80' + self.cipher):
            with self.assertRaises(ValueError):
                tamper_tag(raw)

    def test_owner_script_refuses_before_key_access(self):
        script = str(ROOT / 'deployment/b1_owner_crypto_test_PROPOSED.sh')
        for args in ([], ['--owner-interactive-approved']):
            r = subprocess.run(['/bin/bash', script] + args, stdin=subprocess.DEVNULL, capture_output=True)
            self.assertEqual(r.returncode, 78)
            self.assertIn(b'STOP:', r.stderr)

    def test_owner_script_has_no_passphrase_transport_or_background_command(self):
        text = (ROOT / 'deployment/b1_owner_crypto_test_PROPOSED.sh').read_text()
        for option in ('-passin', '-passout', 'read -s', 'tee ', 'pg_dump', 'gcloud'):
            self.assertNotIn(option, text)
        self.assertIn('[[ ! -t 0 || ! -t 1 || ! -t 2 ]]', text)
        self.assertIn('set +x', text)
        self.assertIn('ulimit -c 0', text)


if __name__ == '__main__':
    unittest.main()
