#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""step3_data.py SERIAL PART: write PART (esp|nvram|store|header) inside the old unixnu partition (sda17) and read it back.
The GPT is not touched. Only blocks of sda17 can be written: partio opens that partition and checks its size and the window."""
import hashlib, json, struct, subprocess as sp, sys, time
from pathlib import Path
W = Path(__file__).resolve().parent.parent; O = W/'out/step3'; SN, PART = sys.argv[1:]
DEV, BLOCKS, P = '/dev/block/sda17', 78643200, 4096
WINDOW = {'esp': (0, 262144), 'nvram': (262144, 2048), 'store': (264192, 78379008), 'header': (264192, 1)}
def log(*a): print(time.strftime('%T'), *a, flush=True)
def need(ok, m):
    if not ok: log('STOP:', m); sys.exit(1)
def su(cmd, **k): return sp.run(['adb', '-s', SN, 'shell', '-T', f"su -c '{cmd}'"], stdout=sp.PIPE, text=True, **k)
J = json.loads((O/'store.json').read_text()); first, count = WINDOW[PART]
state = su('getprop ro.product.model; getprop ro.boot.slot_suffix; readlink /dev/block/by-name/unixnu; cat /sys/block/sda/sda17/start /sys/block/sda/sda17/size; grep -c sda17 /proc/mounts; sha256sum /data/local/tmp/partio').stdout.split()
want = ['TB322FC', '_b', DEV, str(45227776*8), str(BLOCKS*8), '0', hashlib.sha256((O/'partio').read_bytes()).hexdigest()]
need(state[:7] == want, f'tablet state {state}')
raw = lambda data: struct.pack('<IHHHHIIII', 0xED26FF3A, 1, 0, 28, 12, P, count, 1, 0) + struct.pack('<HHII', 0xCAC1, 0, count, 12 + len(data)) + data
if PART == 'store':
    source, ext, sha = open(O/'store.img', 'rb'), (O/'store.extents').read_text(), J['raw_sha256']
else:
    data = {'esp': lambda: (O/'esp.img').read_bytes(), 'nvram': lambda: bytes(count*P), 'header': lambda: (O/'store-header.bin').read_bytes()}[PART]()
    need(len(data) == count*P, 'length')
    tmp = O/f'{PART}.sparse'; tmp.write_bytes(raw(data)); source, ext, sha = open(tmp, 'rb'), f'0 {count}\n', hashlib.sha256(data).hexdigest()
log('write', PART, 'sda17 blocks', first, '-', first + count - 1)
t = time.monotonic(); r = su(f'/data/local/tmp/partio write {DEV} {BLOCKS} {first} {count}', stdin=source); need(r.returncode == 0, f'write rc {r.returncode}')
log('written in %.0f s; reading back from flash' % (time.monotonic() - t))
su('sync; echo 3 > /proc/sys/vm/drop_caches')
t = time.monotonic(); r = su(f'/data/local/tmp/partio read {DEV} {BLOCKS} {first} {count} | sha256sum', input=ext)
need(r.returncode == 0 and r.stdout.split()[:1] == [sha], f'readback {r.stdout!r} want {sha}')
log(PART, 'verified', sha, 'in %.0f s' % (time.monotonic() - t))
