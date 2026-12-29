# SPDX-License-Identifier: BSD-2-Clause-Patent
import re,sys
b=open(sys.argv[1],'rb').read().replace(b'\r',b''); s=re.sub(r'[^\x09\x0a\x20-\x7e]','.',b.decode('latin1')); open(sys.argv[1][:-4]+'.txt','w').write(s)
L=s.split('\n'); print(len(L),'lines')
for p,n in ((r'^NativeUfs: (?!stage|DMA)|^NativeRamBlock',16),(r'^ErhaiTouch',25),(r'^Sm8750Gpu',22),(r'(?i)rooted|root device|launchd|apfs.*mount|WindowServer|boot-guard|loginwindow',25),(r'(?i)panic|fault|crash|jetsam|FAILED',20)):
    r=[x[:200] for x in L if re.search(p,x)]; print(f'\n=== {p} ({len(r)})'); print('\n'.join(r[:n//2]+(['  ...'] if len(r)>n else [])+r[n//2:][-(n//2):]))
print('\n=== tail'); print('\n'.join(x[:200] for x in L[-12:]))
