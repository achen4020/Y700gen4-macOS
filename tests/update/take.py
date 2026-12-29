#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""take.py BACKUP DIR: a backup of step5_backup.py into DIR/live, by its extents, with the digest checked on the copy."""
import hashlib,json,os,shutil,sys
from pathlib import Path
A,B=Path(sys.argv[1]),Path(sys.argv[2])/'live';P=4096
B.mkdir(parents=True)
for f in ('macos.extents','manifest.json'):shutil.copyfile(A/f,B/f)
h=hashlib.sha256()
with open(A/'macos.img','rb') as s,open(B/'macos.img','x+b') as d:
    d.truncate(os.fstat(s.fileno()).st_size)
    ext=[tuple(map(int,l.split())) for l in (A/'macos.extents').read_text().splitlines()]
    for a,n in ext:
        while n:
            k=min(n,1024);b=os.pread(s.fileno(),k*P,a*P);assert len(b)==k*P and os.pwrite(d.fileno(),b,a*P)==len(b);a+=k;n-=k
    os.fsync(d.fileno())
    for a,n in ext:
        while n:k=min(n,1024);h.update(os.pread(d.fileno(),k*P,a*P));a+=k;n-=k
assert h.hexdigest()==json.loads((B/'manifest.json').read_text())['macos']['sha256']
print('PASS copy',h.hexdigest())
