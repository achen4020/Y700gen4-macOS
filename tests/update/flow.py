#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""flow.py DIR: the whole update on files, in the build host (docker/rehearse.sh flow DIR). DIR/live holds a backup of step5_backup.py;
DIR/after.img becomes the updated partition, DIR/images what the tablet gets, DIR/tablet.img stands for the tablet:
refused on another state, updated by step5_write.py, compared with after.img, and restored from the backup."""
import json,os,subprocess as sp,sys
from pathlib import Path
D=Path(sys.argv[1]).resolve();W=Path('/w');P=4096
env=dict(os.environ,Y700_OUT=str(D),Y700_FILE=str(D/'tablet.img'),Y700_PARTIO='/root/y700-build-2731/host/partio',PARTIO_TEST='1')
def update(*a):sp.run([sys.executable,'-Bu',W/'src/y700_metal/update.py',*map(str,a)],check=True)
def tablet(what,ok=True):
    r=sp.run([sys.executable,'-Bu',W/'scripts/step5_write.py','test',what],env=env)
    assert (r.returncode==0)==ok,(what,r.returncode)
def clone(a,b):sp.run(['cp','--sparse=always',a,b],check=True)
def data(f):
    at,end=0,os.fstat(f.fileno()).st_size
    while True:
        try:s=os.lseek(f.fileno(),at,os.SEEK_DATA)
        except OSError:return
        at=os.lseek(f.fileno(),s,os.SEEK_HOLE)
        yield s,at
def same(a,b):
    with open(a,'rb') as x,open(b,'rb') as y:
        for f,g in ((x,y),(y,x)):
            for s,e in data(f):
                while s<e:
                    n=min(4<<20,e-s);assert os.pread(f.fileno(),n,s)==os.pread(g.fileno(),n,s),(a,b,s);s+=n
    print('PASS same',a.name,b.name,flush=True)
steps=sys.argv[2:] or ['make','check','write','restore']
if 'make' in steps:
    clone(D/'live/macos.img',D/'after.img')
    update('main',D/'after.img',D/'images');update('isc',D/'after.img',D/'images')
if 'check' in steps:update('check',D/'after.img')
if 'write' in steps:
    clone(D/'live/macos.img',D/'tablet.img')
    tablet('isc',ok=False)            # its base is the partition after main
    same(D/'live/macos.img',D/'tablet.img')
    tablet('main');tablet('main',ok=False);tablet('isc')
    same(D/'after.img',D/'tablet.img')
if 'restore' in steps:tablet('restore');tablet('state')
print('PASS flow',*steps)
