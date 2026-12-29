#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""step4_boot.py SERIAL dual|stock: write boot_b with the dual-boot image, or put the factory image back, and read it back from Android.
Works from Android (USB debugging) or with the tablet already in fastboot (rescue: hold power + volume down about 10 s). Writes only boot_b."""
import hashlib, subprocess as sp, sys, time
from pathlib import Path
from pins import pin
W = Path(__file__).resolve().parent.parent; SN, WHAT = sys.argv[1:]
IMG = {'dual': (W/'out/step4/boot-dual.img', pin('step4/boot-dual.img')),
       'stock': (W/'out/step4/backup/boot_b.bin', pin('step4/backup/boot_b.bin'))}
def log(*a): print(time.strftime('%T'), *a, flush=True)
def need(ok, m):
    if not ok: log('STOP:', m); sys.exit(1)
def out(*a, t=20): return sp.run(a, stdout=sp.PIPE, stderr=sp.STDOUT, text=True, timeout=t).stdout
def fb(): return any(l.split()[:2] == [SN, 'fastboot'] for l in out('fastboot', 'devices').splitlines())
def var(k): return next((l.split(':', 1)[1].strip() for l in out('fastboot', '-s', SN, 'getvar', k).splitlines() if l.startswith(k + ':')), '')
def live():
    s = out('adb', '-s', SN, 'shell', "su -c 'echo 3 > /proc/sys/vm/drop_caches; sha256sum /dev/block/by-name/boot_b'").split(); return s[0] if len(s) == 2 else '?'
for n, (p, h) in IMG.items(): need(hashlib.sha256(p.read_bytes()).hexdigest() == h, f'{n} image digest')
path, sha = IMG[WHAT]
if not fb():
    prop = lambda p: out('adb', '-s', SN, 'shell', 'getprop', p).strip()
    need(prop('ro.product.model') == 'TB322FC' and prop('ro.boot.slot_suffix') == '_b', 'model or slot')
    have = live(); log('live boot_b', have, [n for n, v in IMG.items() if v[1] == have]); need(have in [v[1] for v in IMG.values()], 'boot_b is neither known image')
    if have == sha: log('already', WHAT); sys.exit(0)
    out('adb', '-s', SN, 'reboot', 'bootloader'); end = time.monotonic() + 60
    while not fb(): need(time.monotonic() < end, 'no fastboot in 60 s'); time.sleep(1)
v = {k: var(k) for k in ('product', 'current-slot', 'unlocked', 'battery-soc-ok', 'partition-size:boot_b')}; log('fastboot', v)
need(v['product'] == 'elden_prc_wifi' and v['current-slot'] in ('b', '_b') and v['unlocked'] == 'yes' and v['battery-soc-ok'] == 'yes', 'state')
need(not v['partition-size:boot_b'] or int(v['partition-size:boot_b'].split()[-1], 16) == path.stat().st_size, 'partition size')
r = sp.run(['fastboot', '-s', SN, 'flash', 'boot_b', str(path)], stdout=sp.PIPE, stderr=sp.STDOUT, text=True, timeout=60); log('flash rc', r.returncode, r.stdout.strip())
need(r.returncode == 0, 'flash failed; the tablet stays in fastboot: run this again, or with "stock"')
out('fastboot', '-s', SN, 'reboot'); log('rebooting'); time.sleep(10); end = time.monotonic() + 80
while out('adb', '-s', SN, 'shell', 'getprop', 'sys.boot_completed').strip() != '1': need(time.monotonic() < end, 'no Android in 90 s (is the menu or macOS on the screen?)'); time.sleep(1)
got = live(); need(got == sha, f'READBACK {got}'); log(WHAT, 'verified', got)
