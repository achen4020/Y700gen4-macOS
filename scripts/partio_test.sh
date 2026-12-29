# SPDX-License-Identifier: BSD-2-Clause-Patent
set -e
cd /tmp; aarch64-linux-gnu-gcc -O2 -Wall -Wextra -Werror -static -o /w/out/step3/partio /w/scripts/partio.c
gcc -O2 -Wall -Wextra -Werror -o p /w/scripts/partio.c; export PARTIO_TEST=1
python3 - <<'P'
import os,struct,random
random.seed(1); P=4096
dev=os.urandom(1000*P); open('dev','wb').write(dev); open('orig','wb').write(dev)
def img(chunks,blocks): 
    o=struct.pack('<IHHHHIIII',0xED26FF3A,1,0,28,12,P,blocks,len(chunks),0)
    for t,n,d in chunks: o+=struct.pack('<HHII',t,0,n,12+len(d))+d
    return o
a,b=os.urandom(5*P),os.urandom(7*P)
open('good','wb').write(img([(0xCAC1,5,a),(0xCAC3,80,b''),(0xCAC1,7,b),(0xCAC3,8,b'')],100))
open('over','wb').write(img([(0xCAC3,96,b''),(0xCAC1,5,a)],100)); open('size','wb').write(img([(0xCAC1,5,a)],200)); open('short','wb').write(img([(0xCAC1,5,a)],100)[:9000])
e=bytearray(dev); e[300*P:305*P]=a; e[385*P:392*P]=b; open('want','wb').write(e); open('rd','wb').write(a+b)
P
bad() { if "$@" 2>/dev/null; then echo "NOT REFUSED: $*"; exit 1; fi; }
bad ./p write dev 1000 300 100 < over; bad ./p write dev 1000 300 100 < size; bad ./p write dev 999 300 100 < good; bad ./p write dev 1000 950 100 < good
cmp dev orig; echo "refused: nothing written"
./p write dev 1000 300 100 < good; cmp dev want; printf '0 5\n85 7\n' | ./p read dev 1000 300 100 | cmp - rd
bad sh -c "printf '99 2\n' | ./p read dev 1000 300 100 >/dev/null"; bad ./p write dev 1000 300 100 < short
unset PARTIO_TEST; bad ./p write dev 1000 300 100 < good; echo ALL OK
