"""Pipeline child: encrypt stdin with a public certificate; cap ciphertext output.

No private-key operation. Killed with the pipeline's encryptor process group.
"""
import os
import subprocess
import sys
from deployment.b1_coordinator_io import encrypt_argv


def main():
    if len(sys.argv) != 3:
        raise SystemExit(78)
    limit = int(sys.argv[2])
    if not 0 < limit <= 64*1024**2:
        raise SystemExit(78)
    p = subprocess.Popen(encrypt_argv(sys.argv[1]), stdin=sys.stdin.buffer,
                         stdout=subprocess.PIPE, stderr=sys.stderr)
    count = 0
    try:
        while True:
            chunk = p.stdout.read(65536)
            if not chunk:
                break
            count += len(chunk)
            if count > limit:
                raise RuntimeError('ciphertext_limit')
            sys.stdout.buffer.write(chunk)
        if p.wait() != 0:
            raise RuntimeError('encryption_failed')
        sys.stdout.buffer.flush()
    except BaseException:
        p.kill()
        p.wait()
        raise SystemExit(1) from None
    finally:
        p.stdout.close()


if __name__ == '__main__':
    main()
