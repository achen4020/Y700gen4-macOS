# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Independent check of store.img against disk.img; writes the extents list and the digest the tablet must give back."""
import struct, os, hashlib, json
P=4096; f=open('/out/store.img','rb'); d=os.open('/root/y700-build-2731/desktop/volumes/disk.img',os.O_RDONLY); size=os.fstat(d).st_size
J=json.load(open('/out/store.json')); m,_,_,_,_,b,blocks,chunks,_=struct.unpack('<IHHHHIIII',f.read(28)); assert b==P and blocks==78379008
first=1+-(-J['pages']//32768); cur=0; h=hashlib.sha256(); ext=[]; end=0; cnt=0; bm=None; bits=bytearray((first-1)*P); z=bytes(P)
def zero_gap(a,e):   # disk bytes [a,e) hold no data that the image leaves out
    while a<e:
        try: s=os.lseek(d,a,os.SEEK_DATA)
        except OSError: return
        if s>=e: return
        t=min(e,os.lseek(d,s,os.SEEK_HOLE))
        while s<t:
            x=os.pread(d,min(4<<20,t-s),s); assert x.count(0)==len(x),('data left out',s); s+=len(x)
        a=t
for i in range(chunks):
    t,_,n,tot=struct.unpack('<HHII',f.read(12))
    if t==0xCAC1:
        x=f.read(n*P); assert len(x)==n*P; h.update(x)
        if ext and ext[-1][0]+ext[-1][1]==cur: ext[-1][1]+=n
        else: ext.append([cur,n])
        if cur==0: assert n==first and x[:P]==z; bm=x[P:]
        else:
            p=cur-first; assert p>=0 and p+n<=J['pages']; zero_gap(end,p*P)
            assert os.pread(d,n*P,p*P)==x,('differs',p); end=(p+n)*P; cnt+=n
            for q in range(p,p+n): bits[q>>3]|=1<<(q&7)
    else: assert t==0xCAC3 and tot==12
    cur+=n
assert cur==blocks and not f.read(1) and cnt==J['present'] and bytes(bits)==bm; zero_gap(end,size)
open('/out/store.extents','w').write(''.join(f'{a} {n}\n' for a,n in ext))
J['raw_sha256']=h.hexdigest(); J['raw_blocks']=sum(n for _,n in ext); json.dump(J,open('/out/store.json','w'),indent=1); print('ok',len(ext),'extents',J)
