#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""step3_esp.py SERIAL IMAGE: an esp-*.img of out/step3, made by make_esp_metal.sh. It must belong to the installed System volume: neither macOS 27.3 nor
27.3.1 starts with the image of the other. The live partition is saved first
as out/step3/backup/esp-live-SHA.img unless its digest is one of the images here."""
import hashlib, struct, subprocess as sp, sys, time
from pathlib import Path
W = Path(__file__).resolve().parent.parent; O = W/'out/step3'; SN, NAME = sys.argv[1:]; P, N = 4096, 262144; DEV = '/dev/block/sda17'
def log(*a): print(time.strftime('%T'), *a, flush=True)
def need(ok, m):
    if not ok: log('STOP:', m); sys.exit(1)
def su(cmd, **k): return sp.run(['adb', '-s', SN, 'shell', '-T', f"su -c '{cmd}'"], stdout=sp.PIPE, **k)
def live():
    su('sync; echo 3 > /proc/sys/vm/drop_caches'); r = su(f'sha256sum {DEV}').stdout.split(); need(len(r) == 2, 'digest'); return r[0].decode()
IMAGES = sorted(p.name for p in O.glob('esp*.img')); need(NAME in IMAGES, 'image name')
data = (O/NAME).read_bytes(); need(len(data) == P*N and data[510:512] == b'\x55\xaa', 'image'); sha = hashlib.sha256(data).hexdigest()
s = su('getprop ro.product.model; getprop ro.boot.slot_suffix; readlink /dev/block/by-name/macos_esp; cat /sys/block/sda/sda17/start /sys/block/sda/sda17/size; grep -c sda17 /proc/mounts; sha256sum /data/local/tmp/partio').stdout.decode().split()
need(s[:7] == ['TB322FC', '_b', DEV, str(45227776*8), str(N*8), '0', hashlib.sha256((O/'partio').read_bytes()).hexdigest()], f'tablet {s}')
have = live(); log('live', have)
known = {hashlib.sha256((O/n).read_bytes()).hexdigest(): n for n in IMAGES}
if have in known: log('live is', known[have])
else:
    b = O/f'backup/esp-live-{have[:12]}.img'; b.write_bytes(sp.run(['adb', '-s', SN, 'exec-out', f"su -c 'cat {DEV}'"], stdout=sp.PIPE).stdout)
    need(hashlib.sha256(b.read_bytes()).hexdigest() == have, 'backup'); log('saved', b.name)
import tempfile
with tempfile.TemporaryFile() as f:
    f.write(struct.pack('<IHHHHIIII', 0xED26FF3A, 1, 0, 28, 12, P, N, 1, 0) + struct.pack('<HHII', 0xCAC1, 0, N, 12 + len(data))); f.write(data); f.seek(0)
    need(su(f'/data/local/tmp/partio write {DEV} {N} 0 {N}', stdin=f).returncode == 0, 'write')
need(live() == sha, 'readback'); log(NAME, 'verified', sha)
