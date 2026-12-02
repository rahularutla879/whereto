"""Mutate only the authentication tag of this small fictional DER CMS fixture.

No credentials, private-key reader, network, database, or production CMS parser.
"""
from pathlib import Path
import os
import sys

AUTH = bytes.fromhex('2a864886f70d0109100117')
AES256GCM = bytes.fromhex('60864801650304012e')


def node(raw, offset, limit):
    if offset + 2 > limit:
        raise ValueError('truncated DER')
    tag = raw[offset]
    length = raw[offset + 1]
    start = offset + 2
    if length & 128:
        count = length & 127
        if not 1 <= count <= 4 or start + count > limit:
            raise ValueError('fixture requires definite DER')
        length = int.from_bytes(raw[start:start + count], 'big')
        start += count
    end = start + length
    if end > limit:
        raise ValueError('truncated DER value')
    return tag, start, end


def children(raw, start, end):
    items = []
    while start < end:
        item = node(raw, start, end)
        items.append(item)
        start = item[2]
    return items


def tamper_tag(raw):
    if not 32 < len(raw) < 65536:
        raise ValueError('small fictional fixture only')
    outer = node(raw, 0, len(raw))
    if outer[0] != 0x30 or outer[2] != len(raw):
        raise ValueError('ContentInfo expected')
    info = children(raw, outer[1], outer[2])
    if len(info) != 2 or info[0][0] != 6 or raw[info[0][1]:info[0][2]] != AUTH or info[1][0] != 0xA0:
        raise ValueError('AuthEnvelopedData expected')
    wrapped = children(raw, info[1][1], info[1][2])
    if len(wrapped) != 1 or wrapped[0][0] != 0x30:
        raise ValueError('AuthEnvelopedData sequence expected')
    fields = children(raw, wrapped[0][1], wrapped[0][2])
    if [f[0] for f in fields] != [2, 0x31, 0x30, 4]:
        raise ValueError('unexpected fictional envelope fields')
    encrypted = children(raw, fields[2][1], fields[2][2])
    if len(encrypted) != 3 or encrypted[1][0] != 0x30:
        raise ValueError('encrypted content expected')
    algorithm = children(raw, encrypted[1][1], encrypted[1][2])
    if not algorithm or algorithm[0][0] != 6 or raw[algorithm[0][1]:algorithm[0][2]] != AES256GCM:
        raise ValueError('AES256-GCM expected')
    mac = fields[-1]
    if mac[2] - mac[1] != 16:
        raise ValueError('16-byte GCM authentication tag expected')
    changed = bytearray(raw)
    changed[mac[1]] ^= 1
    return bytes(changed)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: b1_owner_tag_fixture.py INPUT.cms NEW-TAMPERED.cms')
    raw = Path(sys.argv[1]).read_bytes()
    changed = tamper_tag(raw)
    fd = os.open(sys.argv[2], os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'wb') as output:
        output.write(changed)
