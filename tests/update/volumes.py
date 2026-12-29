#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""volumes.py DIR: mount volumes read-only in the build's Linux guest. What macOS put on the installed Preboot volume that the
original does not have, and the Data volume before and after the update: names, sizes and times of every entry (only their digest
and count are printed for /Users)."""
import difflib,os,sys
from pathlib import Path
D=Path(sys.argv[1]).resolve();P=4096
C=Path('/root/y700-build');os.environ.update(APFS_PREBUILT_DIR=str(C/'prebuilt-host-tools'),APFS_GUEST_ROOT=str(C/'desktop/volumes/tools/guest-6.14.0-29-generic'))
sys.path[:0]=['/w/src/y700-macos/image','/w/src/y700_metal/macos-26C91/tools']
import apfs_vm as vm,system_disk as sd
pages=78376448;off,size=sd.geometry(pages*P)[1];part=((1+sd.bitmap_blocks(pages))*P+off,size)
T=D/'guest';T.mkdir(exist_ok=True);tools=vm.Tools(T)
LIST='find . \\( -type f -o -type l \\) -exec stat -c "%s %n" {} + | sort -k2'
DATA='''for d in Users Applications Library private; do echo "@@ $d $(find $d | wc -l) $(find $d -exec stat -c '%n %s %Y %u %g %f' {} + 2>/dev/null | sort | sha256sum | cut -c1-16)"; done
echo "@@ apps $(ls -d Applications/*.app | sed 's#.*/##' | tr '\\n' ',')"; n=0
h=$(find Users Applications -type f -size -200k -size +0 | sort | awk 'NR%40==0' | while read -r f; do sha256sum < "$f"; done | sha256sum | cut -c1-16); echo "@@ contents of every 40th file $h"'''
def job(name,image,volume,script,window):
    text=vm.volume_job(tools,name,(image,*window),volume,script,T/f'{name}.log',writable=False,memory_mib=3072)
    return [l.rstrip() for l in text.splitlines()]
what=sys.argv[2]
if what=='preboot':
    keep=lambda ls:[l for l in ls if l[:1].isdigit() and ' ./' in l]
    a=keep(job('preboot-old',C/'desktop/volumes/disk.img',2,LIST,(off,size)));b=keep(job('preboot-live',D/'live/macos.img',2,LIST,part))
    print('files',len(a),len(b))
    for l in difflib.unified_diff(a,b,'original','tablet',lineterm='',n=0):print(l)
else:
    a,b=([l for l in job('data-'+n,D/i,1,DATA,part) if l.startswith('@@')] for n,i in (('live','live/macos.img'),('after','after.img')))
    print(*b,sep='\n');assert a==b and len(a)>=6,(a,b);print('PASS the Data volume reads the same before and after')
