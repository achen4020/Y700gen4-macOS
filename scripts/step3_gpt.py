#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""step3_gpt.py SERIAL commit|restore: after the data is verified, write the new GPT (backup copy first, then the primary).
Writes only LBA 1-2 and the two backup blocks (entries 123871227, header 123871231) of /dev/block/sda; restore puts the old ones back."""
import hashlib, subprocess as sp, sys, time
from pathlib import Path
W = Path(__file__).resolve().parent.parent; O = W/'out/step3'; SN, MODE = sys.argv[1:]; P = 4096; TAIL = 123871226; DEV = '/dev/block/sda'
def log(*a): print(time.strftime('%T'), *a, flush=True)
def need(ok, m):
    if not ok: log('STOP:', m); sys.exit(1)
def su(cmd, **k): return sp.run(['adb', '-s', SN, 'shell', '-T', f"su -c '{cmd}'"], stdout=sp.PIPE, stderr=sp.PIPE, **k)
def read(lba, n=6):
    su('sync; echo 3 > /proc/sys/vm/drop_caches'); r = su(f'dd if={DEV} bs=4096 skip={lba} count={n} 2>/dev/null'); need(r.returncode == 0 and len(r.stdout) == n*P, 'read'); return r.stdout
old = [(O/'backup'/n).read_bytes() for n in ('gpt-primary.bin', 'gpt-tail.bin')]
new = [(O/n).read_bytes() for n in ('gpt-new-primary.bin', 'gpt-new-tail.bin')]
a, b = (old, new) if MODE == 'commit' else (new, old); need(MODE in ('commit', 'restore'), 'mode')
s = su(f'getprop ro.product.model; getprop ro.boot.slot_suffix; blockdev --getsize64 {DEV}').stdout.split()
need(s == [b'TB322FC', b'_b', b'507376566272'], f'tablet {s}')
if MODE == 'commit':
    for n in ('nvram', 'esp', 'store-write', 'header'): need(' verified ' in (W/f'logs/step3/{n}.log').read_text(), f'{n} not verified')
need((read(0), read(TAIL)) == tuple(a), 'the live GPT is not the expected one')
def put(lba, data):
    r = su(f'dd of={DEV} bs=4096 seek={lba} conv=notrunc,fsync', input=data); need(r.returncode == 0, r.stderr.decode()); log('wrote LBA', lba, len(data)//P)
put(TAIL + 1, b[1][P:2*P]); put(TAIL + 5, b[1][5*P:]); need(read(TAIL) == b[1], 'backup copy readback')
put(1, b[0][P:3*P]); need(read(0) == b[0], 'primary readback')
log(MODE, 'done, both copies verified')
