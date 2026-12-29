#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""overlap.py PART: every block the volumes of the main container own (their trees and file extents) is owned once and marked
used, and the space manager's count of free blocks is what its bitmaps have."""
import sys
sys.path.insert(0,'/w/src/y700_metal')
import update as u
p=u.Part(sys.argv[1]);s=p.update();t=s.tools;txn=t.Transaction(s.live)
n=t.u64(txn.sb,40);free=bytearray(n)
for a,c in txn.unused_runs():free[a:a+c]=b'\1'*c       # reading the bitmaps compares them with the counts
own=bytearray(n);bad=0;total=0
for i,_,block,apsb in txn.volumes():
    runs=list(t.Volume(s.live,block,apsb).runs());size=0
    for a,c in runs:
        size+=c
        if any(own[a:a+c]):print('volume',i,'shares',a,c);bad+=1
        if any(free[a:a+c]):print('volume',i,'free',a,c);bad+=1
        own[a:a+c]=b'\1'*c
    total+=size;print('volume',i,'runs',len(runs),'blocks',size,flush=True)
print('used',n-sum(free),'owned by volumes',total,'free',sum(free));assert not bad;print('PASS no block is shared or free')
