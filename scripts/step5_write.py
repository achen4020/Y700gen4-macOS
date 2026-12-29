#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""step5_write.py SERIAL main|isc|restore|state: write the images of y700_metal/update.py (out/step5/images) or put the backup
(out/step5/live) back into the macos partition, from Android with root and macOS off.
main, isc: the tablet must hold exactly what the images were worked out on (the digest of every page). The new pages and the bitmap
go first and are read back whole; only then the checkpoint that makes them the system. A stop before that leaves the installed one.
restore: header, bitmap and every page of the backup. The boot partition (step3_esp.py) has to go with the system.
Tests: Y700_FILE=PATH writes that file instead, with Y700_PARTIO, a partio of this machine, and Y700_OUT in place of out/step5."""
import hashlib, json, os, struct, subprocess as sp, sys, threading, time
from pathlib import Path
W = Path(__file__).resolve().parent.parent; O = Path(os.environ.get('Y700_OUT', W/'out/step5')); P = 4096
IO, DEV, FIRST, N = '/data/local/tmp/partio', '/dev/block/sda19', 45491968, 78379008
STEPS = ('pages', 'bitmap', 'commit', 'copy'); FILE = os.environ.get('Y700_FILE'); LOCAL = os.environ.get('Y700_PARTIO', '')
def log(*a): print(time.strftime('%T'), *a, flush=True)
def need(ok, m):
    if not ok: log('STOP:', m); sys.exit(1)
def su(cmd, **k): return sp.run(['adb', '-s', SN, 'shell', '-T', f"su -c '{cmd}'"], stdout=sp.PIPE, **k)
def extents(path):
    """[start, blocks, file offset] of the RAW chunks."""
    out = []
    with open(path, 'rb') as f:
        magic, _, _, fh, ch, blk, total, chunks, _ = struct.unpack('<IHHHHIIII', f.read(28)); at, off = 0, 28
        need((magic, fh, ch, blk, total) == (0xED26FF3A, 28, 12, P, N), f'{path} header')
        for _ in range(chunks):
            f.seek(off); kind, _, n, size = struct.unpack('<HHII', f.read(12)); need(kind in (0xCAC1, 0xCAC3), 'chunk')
            if kind == 0xCAC1: out.append((at, n, off + 12))
            at += n; off += size
    need(at == N, f'{path} length'); return out
def digest(ext, get):
    h = hashlib.sha256()
    for a, n, off in ext:
        while n: k = min(n, 1024); h.update(get(off, k*P)); off += k*P; n -= k
    return h.hexdigest()
def read(ext):
    """The digest of these blocks on the tablet, from flash."""
    text = ''.join(f'{a} {n}\n' for a, n, *_ in ext).encode()
    if FILE:
        with open(O/'.extents', 'wb') as f: f.write(text)
        h = hashlib.sha256()
        with open(O/'.extents', 'rb') as f, sp.Popen([LOCAL, 'read', FILE, str(N), '0', str(N)], stdin=f, stdout=sp.PIPE) as p:
            while b := p.stdout.read(4 << 20): h.update(b)
        need(p.returncode == 0, 'read'); return h.hexdigest()
    su('sync; echo 3 > /proc/sys/vm/drop_caches'); r = su(f'{IO} read {DEV} {N} 0 {N} | sha256sum', input=text); s = r.stdout.split()
    need(r.returncode == 0 and len(s) == 2, 'read'); return s[0].decode()
def write(source):
    p = sp.Popen([LOCAL, 'write', FILE, str(N), '0', str(N)] if FILE else ['adb', '-s', SN, 'shell', '-T', f"su -c '{IO} write {DEV} {N} 0 {N}'"], stdin=sp.PIPE)
    for b in source: p.stdin.write(b)
    p.stdin.close(); need(p.wait() == 0, 'write')
def whole(path):
    with open(path, 'rb') as f:
        while b := f.read(4 << 20): yield b
def ready():
    if FILE: return
    s = su('getprop ro.product.model; getprop ro.boot.slot_suffix; readlink /dev/block/by-name/macos; cat /sys/block/sda/sda19/start /sys/block/sda/sda19/size; grep -c sda19 /proc/mounts; sha256sum ' + IO).stdout.decode().split()
    need(s == ['TB322FC', '_b', DEV, str(FIRST*8), str(N*8), '0', hashlib.sha256((W/'out/step3/partio').read_bytes()).hexdigest(), IO], f'tablet {s}')
def backup():
    ext = []
    for line in (O/'live/macos.extents').read_text().splitlines(): a, n = map(int, line.split()); ext.append((a, n, a*P))
    m = json.loads((O/'live/manifest.json').read_text())['macos']; need(m.get('verified'), 'backup not verified'); return ext, m['sha256']
def apply(kind):
    I = O/'images'; info = json.loads((I/f'{kind}.json').read_text())['steps']; ext = {}; want = {}
    for s in STEPS:
        path = I/f'{kind}-{s}.sparse'
        with open(path, 'rb') as f: need(hashlib.file_digest(f, 'sha256').hexdigest() == info[s]['sha256'], f'{path} digest')
        ext[s] = extents(path); need(sum(n for _, n, _ in ext[s]) == info[s]['blocks'], 'blocks')
        with open(path, 'rb') as f: want[s] = digest(ext[s], lambda off, n: os.pread(f.fileno(), n, off))
    base = json.loads((I/f'{kind}-base.json').read_text()); need(read(base['extents']) == base['sha256'], 'the tablet does not hold what these images were made for'); log(kind, 'base matches')
    for group in (STEPS[:2], STEPS[2:3], STEPS[3:]):
        for s in group: log('write', kind, s, info[s]['blocks'], 'blocks'); write(whole(I/f'{kind}-{s}.sparse'))
        for s in group: need(read(ext[s]) == want[s], f'{s} does not read back' + (': nothing was committed, the installed system stays' if group == STEPS[:2] else '')); log(s, 'verified')
    log('PASS', kind, 'written')
def restore():
    ext, sha = backup(); f = open(O/'live/macos.img', 'rb')
    def stream(ext):
        parts = []; cur = 0
        for a, n, _ in ext:
            if a > cur: parts.append((0xCAC3, a - cur, None))
            parts.append((0xCAC1, n, a)); cur = a + n
        if cur < N: parts.append((0xCAC3, N - cur, None))
        yield struct.pack('<IHHHHIIII', 0xED26FF3A, 1, 0, 28, 12, P, N, len(parts), 0)
        for kind, n, a in parts:
            yield struct.pack('<HHII', kind, 0, n, 12 + (n*P if a is not None else 0))
            while a is not None and n:
                k = min(n, 1024); b = os.pread(f.fileno(), k*P, a*P); need(len(b) == k*P, 'backup read'); yield b; a += k; n -= k
    need(digest(ext, lambda off, n: os.pread(f.fileno(), n, off)) == sha, 'local backup'); log('backup is whole; writing')
    # The header last: until then the driver opens no store here.
    a, n, _ = ext[0]; need(a == 0 and n > 1, 'extents'); body = [(1, n - 1, P)] + ext[1:]
    zero = struct.pack('<IHHHHIIII', 0xED26FF3A, 1, 0, 28, 12, P, N, 2, 0) + struct.pack('<HHII', 0xCAC1, 0, 1, 12 + P) + bytes(P) + struct.pack('<HHII', 0xCAC3, 0, N - 1, 12)
    write([zero]); write(stream(body)); write(stream([(0, 1, 0)])); need(read(ext) == sha, 'does not read back'); log('PASS restored')
if __name__ == '__main__':
    SN, WHAT = sys.argv[1:]; ready()
    if WHAT == 'restore': restore()
    elif WHAT == 'state': ext, sha = backup(); log('the tablet', 'holds the backup' if read(ext) == sha else 'DIFFERS from the backup')
    else: need(WHAT in ('main', 'isc'), 'main|isc|restore|state'); apply(WHAT)
