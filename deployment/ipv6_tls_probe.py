"""One unauthenticated PostgreSQL SSLRequest over pinned external IPv6.

Preparation only. No app imports, DNS, SQL, credentials, retries or fallback.
The reviewed target must be a NEW empty demo project, never original whereto.
Cloud execution additionally requires separate IAM, image-risk and job approvals.
"""
import argparse
import hashlib
import ipaddress
import json
import re
import signal
import socket
import ssl
import time
from pathlib import Path

SUBNET = ipaddress.IPv6Network('2600:1900:4090:b9f::/64')
ORIGINAL = 'ogfdsprpjiossjsgxkhf'
SSL_REQUEST = bytes.fromhex('0000000804d2162f')


def require(value, message):
    if not value:
        raise ValueError(message)


def validate(target):
    require(type(target) is dict and set(target) == {
        'projectRef', 'host', 'ipv6', 'caPEM', 'caSHA256'}, 'exact public target fields required')
    ref = target['projectRef']
    require(isinstance(ref, str) and re.fullmatch('[a-z]{20}', ref) and ref != ORIGINAL,
            'separate demo project required')
    require(target['host'] == 'db.' + ref + '.supabase.co', 'direct hostname mismatch')
    require(isinstance(target['ipv6'], str) and '%' not in target['ipv6'], 'unscoped IPv6 literal required')
    ip = ipaddress.IPv6Address(target['ipv6'])
    require(ip.is_global and ip.ipv4_mapped is None and ip.sixtofour is None
            and ip.teredo is None, 'native global IPv6 required')
    ca = target['caPEM']
    require(isinstance(ca, str) and len(ca) <= 16384 and ca.startswith('-----BEGIN CERTIFICATE-----\n')
            and ca.endswith('-----END CERTIFICATE-----\n')
            and 'PRIVATE' not in ca, 'bounded public CA certificate required')
    require(hashlib.sha256(ca.encode()).hexdigest() == target['caSHA256'], 'public CA hash mismatch')
    return str(ip)


def probe(target, *, connect_socket=socket.socket, context=ssl.SSLContext, clock=time.monotonic):
    """Call only after separate exact approval; injectable transports are for offline tests."""
    ipv6 = validate(target)
    end = clock() + 20

    def remaining():
        seconds = end - clock()
        require(seconds > 0, 'shared 20-second deadline exceeded')
        return seconds

    ctx = context(ssl.PROTOCOL_TLS_CLIENT)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    # PROTOCOL_TLS_CLIENT defaults must not be changed by a caller/environment.
    require(ctx.check_hostname and ctx.verify_mode == ssl.CERT_REQUIRED, 'verified TLS required')
    ctx.load_verify_locations(cadata=target['caPEM'])
    with connect_socket(socket.AF_INET6, socket.SOCK_STREAM) as raw:
        raw.settimeout(remaining())
        raw.connect((ipv6, 5432, 0, 0))  # exactly one connect; never resolve/fallback
        local = ipaddress.IPv6Address(raw.getsockname()[0])
        require(local in SUBNET, 'source outside verified subnet /64')
        raw.settimeout(remaining())
        raw.sendall(SSL_REQUEST)
        raw.settimeout(remaining())
        require(raw.recv(1) == b'S', 'server refused PostgreSQL TLS')
        raw.settimeout(remaining())
        with ctx.wrap_socket(raw, server_hostname=target['host']) as secured:
            require(secured.version() in ('TLSv1.2', 'TLSv1.3'), 'unexpected TLS version')
            peer = ipaddress.IPv6Address(secured.getpeername()[0])
            require(peer == ipaddress.IPv6Address(ipv6), 'peer address changed')
            cert = secured.getpeercert(binary_form=True)
            require(cert, 'verified peer certificate absent')
            remaining()
            return {'result': 'PASS', 'checks': 'IPv6 source, pinned peer, verified CA/hostname TLS',
                    'tls': secured.version(), 'peerCertificateSHA256': hashlib.sha256(cert).hexdigest(),
                    'connections': 1, 'SQLStatements': 0, 'authenticationMessages': 0}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('public_target', type=Path)
    p.add_argument('--approved-tls-only', action='store_true')
    a = p.parse_args()
    if not a.approved_tls_only:
        p.error('separate exact owner approval required; no connection attempted')
    require(not a.public_target.is_symlink() and a.public_target.stat().st_size <= 20000,
            'bounded nonsymlink public target required')
    target = json.loads(a.public_target.read_text())

    def expired(*_):
        raise TimeoutError('hard 20-second deadline exceeded')

    signal.signal(signal.SIGALRM, expired)
    signal.alarm(20)
    try:
        print(json.dumps(probe(target), sort_keys=True))
    finally:
        signal.alarm(0)


if __name__ == '__main__':
    main()
