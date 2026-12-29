#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""step5_backup.py SERIAL [NAME]: read the installed macOS (Android with root, macOS off) into out/step5/NAME, default live. Reads only.
macos.img is a sparse file of the whole macos partition: header, bitmap and every page the bitmap marks; the rest reads as zero.
nvram.img and esp.img are whole partitions. manifest.json holds the digests, taken on the tablet again after the copy.
It holds the user's files: keep it on this Mac, out of Git."""
import hashlib, json, os, struct, subprocess as sp, sys, time
from pathlib import Path
W = Path(__file__).resolve().parent.parent; SN = sys.argv[1]; OUT = W/'out/step5'/(sys.argv[2] if len(sys.argv) > 2 else 'live'); P = 4096
IO = '/data/local/tmp/partio'
PARTS = {'macos': ('/dev/block/sda19', 45491968, 78379008), 'nvram': ('/dev/block/sda18', 45489920, 2048), 'esp': ('/dev/block/sda17', 45227776, 262144)}
def log(*a): print(time.strftime('%T'), *a, flush=True)
def need(ok, m):
    if not ok: log('STOP:', m); sys.exit(1)
def su(cmd, **k): return sp.run(['adb', '-s', SN, 'shell', '-T', f"su -c '{cmd}'"], stdout=sp.PIPE, **k)
def reader(part, extents, tail=''):
    dev, _, n = PARTS[part]
    f = OUT/f'{part}.extents'; f.write_text(''.join(f'{a} {c}\n' for a, c in extents))
    return sp.Popen(['adb', '-s', SN, 'shell', '-T', f"su -c '{IO} read {dev} {n} 0 {n}{tail}'"], stdin=f.open('rb'), stdout=sp.PIPE, bufsize=0)
def fetch(part, extents, path=None):
    """The blocks of EXTENTS into PATH (or returned) and their digest."""
    p = reader(part, extents); h = hashlib.sha256(); keep = []; total = sum(c for _, c in extents)*P; got = 0; t = mark = time.monotonic()
    fd = os.open(path, os.O_RDWR) if path else None
    for a, c in extents:
        at, left = a*P, c*P
        while left:
            b = p.stdout.read(min(left, 4 << 20)); need(b, f'{part}: stream ended at {got} of {total}')
            h.update(b); got += len(b); left -= len(b)
            if fd is None: keep.append(b)
            else:
                need(os.pwrite(fd, b, at) == len(b), 'short write'); at += len(b)
            if time.monotonic() - mark > 20: mark = time.monotonic(); log(f'{part}: {got >> 20} of {total >> 20} MiB, {got/1e6/(mark - t):.0f} MB/s')
    need(not p.stdout.read(1) and p.wait() == 0, f'{part}: rc {p.returncode}')
    if fd is not None: os.fsync(fd); os.close(fd)
    return h.hexdigest(), b''.join(keep)
def again(part, extents):
    su('echo 3 > /proc/sys/vm/drop_caches')
    p = reader(part, extents, ' | sha256sum'); s = p.stdout.read().split(); need(p.wait() == 0 and len(s) == 2, f'{part}: digest'); return s[0].decode()
def local(path, extents):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for a, c in extents:
            f.seek(a*P); left = c*P
            while left: b = f.read(min(left, 4 << 20)); need(b, 'local read'); h.update(b); left -= len(b)
    return h.hexdigest()

need(not OUT.exists(), f'{OUT} exists')
s = su('getprop ro.product.model; getprop ro.boot.slot_suffix; sha256sum ' + IO + '; cat /proc/mounts | grep -cE "sda1[789]"').stdout.decode().split()
need(s == ['TB322FC', '_b', hashlib.sha256((W/'out/step3/partio').read_bytes()).hexdigest(), IO, '0'], f'tablet {s}')
for part, (dev, first, n) in PARTS.items():
    s = su(f'readlink /dev/block/by-name/macos{"" if part == "macos" else "_" + part}; cat /sys/block/sda/{dev[-5:]}/start /sys/block/sda/{dev[-5:]}/size').stdout.decode().split()
    need(s == [dev, str(first*8), str(n*8)], f'{part} {s}')
OUT.mkdir(parents=True, mode=0o700); M = {}
head = fetch('macos', [(0, 1)])[1]; magic, ver, size, pages = struct.unpack_from('<8sIIQ', head)
need((magic, ver, size) == (b'SHNGDATA', 1, 64), 'store header'); maps = -(-pages // 32768); base = 1 + maps
bits = fetch('macos', [(0, base)])[1][P:]; ext = [[0, base]]
for i, byte in enumerate(bits):
    if not byte: continue
    for k in range(8):
        if byte >> k & 1:
            b = base + 8*i + k
            if ext[-1][0] + ext[-1][1] == b: ext[-1][1] += 1
            else: ext.append([b, 1])
need(ext[-1][0] + ext[-1][1] <= base + pages, 'bitmap')
log('pages', pages, 'extents', len(ext), 'GiB', round(sum(c for _, c in ext)*P / 2**30, 2))
for part, e in (('esp', [[0, 262144]]), ('nvram', [[0, 2048]]), ('macos', ext)):
    path = OUT/f'{part}.img'; fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_RDWR, 0o600); os.ftruncate(fd, PARTS[part][2]*P); os.close(fd)
    t = time.monotonic(); got = fetch(part, e, path)[0]; log(part, 'copied in %.0f s' % (time.monotonic() - t))
    M[part] = dict(sha256=got, blocks=sum(c for _, c in e), extents=len(e))
    (OUT/'manifest.json').write_text(json.dumps(M, indent=1))
for part, e in (('esp', [[0, 262144]]), ('nvram', [[0, 2048]]), ('macos', ext)):
    need(again(part, e) == M[part]['sha256'], f'{part}: the tablet reads otherwise now'); need(local(OUT/f'{part}.img', e) == M[part]['sha256'], f'{part}: local copy')
    M[part]['verified'] = True; (OUT/'manifest.json').write_text(json.dumps(M, indent=1)); log(part, 'verified', M[part]['sha256'])
log('PASS backup in', OUT)
