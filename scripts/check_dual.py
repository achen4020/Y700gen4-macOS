#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""check_dual.py STOCK_BOOT DUAL: the dual-boot image carries the unchanged stock kernel, and the same UEFI as the RAM image that boots here."""
import runpy, sys, struct, gzip, hashlib
from pathlib import Path
W = Path(__file__).resolve().parent.parent; H = runpy.run_path(str(W/'src/y700-macos/tools/boot-hook.py'))
a, b = (Path(p).read_bytes() for p in sys.argv[1:]); A, B = H['read_android_v4'](a), H['read_android_v4'](b)
size = lambda d: struct.unpack_from('<I', d, 8)[0]
raw = b[4096:4096+size(b)]; v4 = (W/'out/step2/uefi-only-v4.img').read_bytes(); uk = gzip.decompress(v4[4096:4096+size(v4)])
m = raw.index(H['STAGE0_META_MAGIC']); off, code1, have, uefi, usize = struct.unpack_from('<QIIQQ', raw, m+16)
um = uk.index(H['STAGE0_META_MAGIC']); uuefi, uusize = struct.unpack_from('<QQ', uk, um+32)
k = A['kernel']; diff = [i for i in range(len(k)) if raw[i] != k[i]]
checks = {'stock kernel recovered': A['kernel'] == B['kernel'], 'header': A['header'][12:] == B['header'][12:], 'partition size': len(b) == len(a) == 96 << 20,
 'only entry branch and image size differ': set(diff) <= set(range(4, 8)) | set(range(16, 24)), 'entry goes to Stage 0': 4 + ((struct.unpack_from('<I', raw, 4)[0] & 0x3ffffff) << 2) == off,
 'Android kept': have == 1 and code1 == struct.unpack_from('<I', k, 4)[0], 'UEFI same as uefi-only-v4': usize == uusize and raw[uefi:uefi+usize] == uk[uuefi:uuefi+uusize]}
for n, ok in checks.items(): print('PASS' if ok else 'FAIL', n)
print(hashlib.sha256(b).hexdigest()); sys.exit(not all(checks.values()))
