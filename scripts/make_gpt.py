#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Step 3: the new GPT from the tablet's own (out/step3/backup): only entry 17 (unixnu) changes, into 17-19. Writes files only."""
import struct, uuid, zlib
from pathlib import Path
O = Path(__file__).resolve().parent.parent/'out/step3'
p = (O/'backup/gpt-primary.bin').read_bytes(); t = (O/'backup/gpt-tail.bin').read_bytes()
LAST = 123871231
ph, ent, bent, bh = p[4096:8192], p[8192:12288], t[4096:8192], t[-4096:]
assert ent == bent
old = ent[16*128:17*128]
assert struct.unpack_from('<QQ', old, 32) == (45227776, 123870975) and old[56:].decode('utf-16le').rstrip('\0') == 'unixnu' and not any(ent[17*128:])
new = [('macos_esp', 45227776, 262144, 'C12A7328-F81F-11D2-BA4B-00A0C93EC93B'),
       ('macos_nvram', 45489920, 2048, '7E0056A9-C6BC-4A77-BDBA-D5535F1C827B'),
       ('macos', 45491968, 78379008, '7C3457EF-0000-11AA-AA11-00306543ECAC')]
e = bytearray(ent)
for i, (n, s, c, k) in enumerate(new, 16):
    e[i*128:(i+1)*128] = uuid.UUID(k).bytes_le + uuid.uuid4().bytes_le + struct.pack('<QQQ', s, s+c-1, 0) + n.encode('utf-16le').ljust(72, b'\0')
assert s + c - 1 == 123870975 and e[:16*128] == ent[:16*128]
def head(h):
    b = bytearray(h); struct.pack_into('<I', b, 88, zlib.crc32(e)); b[16:20] = bytes(4)
    struct.pack_into('<I', b, 16, zlib.crc32(b[:92])); return bytes(b)
(O/'gpt-new-primary.bin').write_bytes(p[:4096] + head(ph) + e + p[12288:])
(O/'gpt-new-tail.bin').write_bytes(t[:4096] + e + t[8192:-4096] + head(bh))
