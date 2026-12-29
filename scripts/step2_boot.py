#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""step2_boot.py SERIAL uefi|macos|dual: temporarily boot a test image from RAM. Only `fastboot boot`: nothing is flashed or erased."""
import hashlib, subprocess as sp, sys, time
from pathlib import Path
from pins import pin
W = Path(__file__).resolve().parent.parent
IMAGES = {'uefi': 'step2/uefi-only-v4.img', 'macos': 'step2/macos-ram-v4.img', 'dual': 'step4/boot-dual.img'}
SN = sys.argv[1]
IMG = W/'out'/IMAGES[sys.argv[2]]; SHA = pin(IMAGES[sys.argv[2]])
def need(ok, msg):
    if not ok: sys.exit('STOP: ' + msg)
def out(*a, t=10): return sp.run(a, stdout=sp.PIPE, stderr=sp.STDOUT, text=True, timeout=t).stdout
def log(*a): print(time.strftime('%T'), *a, flush=True)
def fb(): return any(l.split()[:2] == [SN, 'fastboot'] for l in out('fastboot', 'devices').splitlines())
def var(k): return next((l.split(':', 1)[1].strip() for l in out('fastboot', '-s', SN, 'getvar', k).splitlines() if l.startswith(k + ':')), '')
need(hashlib.sha256(IMG.read_bytes()).hexdigest() == SHA, 'image digest')
if not fb():
    prop = lambda p: out('adb', '-s', SN, 'shell', 'getprop', p).strip()
    need(prop('ro.product.model') == 'TB322FC' and prop('ro.boot.slot_suffix') == '_b', 'model or slot')
    log('reboot bootloader'); out('adb', '-s', SN, 'reboot', 'bootloader')
    end = time.monotonic() + 60
    while not fb():
        need(time.monotonic() < end, 'no fastboot in 60 s'); time.sleep(1)
v = {k: var(k) for k in ('product', 'current-slot', 'unlocked', 'battery-soc-ok', 'battery-voltage')}
log('fastboot', v)
need(v['current-slot'] in ('b', '_b') and v['unlocked'] == 'yes', 'slot or lock state')
r = sp.run(['fastboot', '-s', SN, 'boot', str(IMG)], stdout=sp.PIPE, stderr=sp.STDOUT, text=True, timeout=60)
log('boot rc', r.returncode, r.stdout.strip())
sys.exit(r.returncode)
