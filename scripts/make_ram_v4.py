#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""RAM test image with the macOS kernel (out/dual/BOOT.BIN), header v4 without a DTB (see make_step2_v4.py), for `fastboot boot`.
Test-only changes: -v (kernel log on the screen) and erhai-boot-guard 360 -> 120 s."""
import gzip, hashlib, runpy, struct, sys
from pathlib import Path
W = Path(__file__).resolve().parent.parent
H = runpy.run_path(str(W/'src/y700-macos/tools/boot-hook.py'))
raw = (W/'out/dual/BOOT.BIN').read_bytes()
sizes = struct.unpack_from('<4I', raw)
args = raw[16:1040].rstrip(b'\0')
new = b'-v ' + args
assert len(new) < 1000 and b'-v' not in args.split()
adt0 = 1040 + sizes[0]; adt = raw[adt0:adt0 + sizes[1]]
assert adt.count(b'erhai-boot-guard=360 ') == 1
adt = adt.replace(b'erhai-boot-guard=360 ', b'erhai-boot-guard=120 ')
bundle = raw[:16] + new.ljust(1024, b'\0') + raw[1040:adt0] + adt + raw[adt0 + sizes[1]:]
assert len(bundle) == len(raw)
board = H['load_board_config'](H['DEFAULT_BOARD'], None)
stage0 = (W/'out/boot/stage0.bin').read_bytes()
shim = H['read_uefi_input']((W/'out/dual/boot-esp-persistent.img').read_bytes())['shim']
base = H['compose_standalone'](stage0, H['validate_stage0_template'](stage0), shim, board)
full = H['embed_bundle'](shim, bundle, (W/'out/dual/UniXNU.efi').read_bytes())
kernel = H['compose_standalone'](stage0, H['validate_stage0_template'](stage0), full, board)
# the same code path as the image that already booted here
v = W/'out/step2/uefi-only-v4.img'; vb = v.read_bytes()
assert gzip.decompress(vb[4096:4096 + struct.unpack_from('<I', vb, 8)[0]]) == base
img = H['write_android_v4'](vb[:H['V4_HEADER_BYTES']], gzip.compress(kernel, 6, mtime=0), b'')
size, = struct.unpack_from('<Q', kernel, 16)
end = board['kernel_load'] + size
print('命令行', len(new), '字节; 解压后', len(kernel) >> 20, 'MiB; 载入到', hex(board['kernel_load']), '-', hex(end), '上限', hex(board['initrd_top'] - board['dtb_window']))
assert end <= 0xb8000000 and b'OnePlus Pad 2 Pro' not in img
p = W/'out/step2/macos-ram-v4.img'; p.write_bytes(img)
print(p.name, len(img), hashlib.sha256(img).hexdigest())
