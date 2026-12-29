#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Repack out/step2/uefi-only.img (header v2, OnePlus DTB) as header v4 without a DTB, so the tablet's ABL uses its own
vendor_boot and dtbo. Same container as the local images that boot on this tablet: gzip kernel, no ramdisk, no AVB footer."""
import gzip, hashlib, runpy, struct
from pathlib import Path
W = Path(__file__).resolve().parent.parent
H = runpy.run_path(str(W/'src/y700-macos/tools/boot-hook.py'))
src = (W/'out/step2/uefi-only.img').read_bytes()
v2 = H['read_v2_boot'](src[:H['parse_avb_footer'](src)['original_size']])
kernel = v2['kernel']
code0, code1, text, size, flags = struct.unpack_from('<IIQQQ', kernel)
assert kernel[56:60] == b'ARMd' and size >= len(kernel) and not v2['ramdisk']
# A plain v4 header: no ramdisk, no command line, no signature. Version, header size and the rest as the images that boot on this tablet.
head = struct.pack('<8s9I', b'ANDROID!', 0, 0, 0, 1584, 0, 0, 0, 0, 4).ljust(H['V4_HEADER_BYTES'], b'\0')
out = H['write_android_v4'](head, gzip.compress(kernel, 9, mtime=0), b'')
n, = struct.unpack_from('<I', out, 8)
assert gzip.decompress(out[4096:4096+n]) == kernel and b'OnePlus Pad 2 Pro' not in out
p = W/'out/step2/uefi-only-v4.img'; p.write_bytes(out)
print(p, len(out), hashlib.sha256(out).hexdigest())
