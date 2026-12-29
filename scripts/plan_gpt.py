#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""plan_gpt.py: from the factory GPT of a 512 GB TB322FC, work out the one with a 300 GiB partition "unixnu" behind a smaller userdata.
Reads out/step3/stock/gpt-primary.bin (LBA 0-5) and gpt-tail.bin (the last 6 blocks), writes gpt-unixnu-primary.bin and
gpt-unixnu-tail.bin beside them. Writes files only, never the tablet. Putting this table on the tablet ERASES the Android user data."""
import struct, sys, uuid, zlib
from pathlib import Path
O = Path(__file__).resolve().parent.parent/'out/step3/stock'; P = 4096
USER, CUT, END, LAST = 5972392, 45227776, 123870976, 123871231   # userdata start, unixnu start, unixnu end + 1, last LBA
def need(ok, m):
    if not ok: sys.exit('STOP: ' + m)
def crc(h):
    b = bytearray(h[:92]); b[16:20] = bytes(4); return zlib.crc32(b)
p, t = ((O/f'gpt-{n}.bin').read_bytes() for n in ('primary', 'tail'))
need(len(p) == len(t) == 6*P, 'length'); ph, ent, bent, bh = p[P:2*P], p[2*P:3*P], t[P:2*P], t[-P:]
for h, me, other in ((ph, 1, LAST), (bh, LAST, 1)):
    need(h[:8] == b'EFI PART' and struct.unpack_from('<I', h, 12)[0] == 92 and struct.unpack_from('<I', h, 16)[0] == crc(h), 'GPT header')
    need(struct.unpack_from('<QQQQ', h, 24) == (me, other, 6, 123871226), 'not the 512 GB layout')
    need(struct.unpack_from('<III', h, 80) == (32, 128, zlib.crc32(ent)), 'entries')
need(ent == bent, 'the two copies differ')
u = ent[15*128:16*128]
need(u[56:].decode('utf-16le').rstrip('\0') == 'userdata' and struct.unpack_from('<QQ', u, 32) == (USER, 123871226), 'entry 16 is not the factory userdata')
need(not any(ent[16*128:]), 'there are partitions behind userdata')
e = bytearray(ent); struct.pack_into('<Q', e, 15*128 + 40, CUT - 1)
e[16*128:17*128] = uuid.UUID('0FC63DAF-8483-4772-8E79-3D69D8477DE4').bytes_le + uuid.uuid4().bytes_le + struct.pack('<QQQ', CUT, END - 1, 0) + 'unixnu'.encode('utf-16le').ljust(72, b'\0')
def head(h):
    b = bytearray(h); struct.pack_into('<I', b, 88, zlib.crc32(e)); struct.pack_into('<I', b, 16, crc(b)); return bytes(b)
(O/'gpt-unixnu-primary.bin').write_bytes(p[:P] + head(ph) + e + p[3*P:])
(O/'gpt-unixnu-tail.bin').write_bytes(t[:P] + e + t[2*P:-P] + head(bh))
print('userdata', USER, '-', CUT - 1, '%.1f GiB' % ((CUT - USER)*P/2**30), '| unixnu', CUT, '-', END - 1, '%.1f GiB' % ((END - CUT)*P/2**30))
