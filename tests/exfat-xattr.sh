# SPDX-License-Identifier: BSD-2-Clause-Patent
# exfat-xattr.sh: on the tablet, extended attributes on a temporary exFAT image (upstream #662), the time to start a program, CPUs in use
cd /private/tmp; rm -f xat.dmg; hdiutil create -quiet -size 40m -fs ExFAT -volname XATEST xat.dmg && hdiutil attach -quiet -nobrowse -mountpoint /private/tmp/xatmnt xat.dmg
echo hi > xsrc.txt; xattr -w com.example.test value xsrc.txt
cp xsrc.txt xatmnt/a.txt; echo "cp rc=$?"; xattr -w com.example.test value xatmnt/a.txt; echo "xattr rc=$?"; xattr -l xatmnt/a.txt; ditto xsrc.txt xatmnt/b.txt; echo "ditto rc=$?"; ls -la xatmnt | tail -4
hdiutil detach -quiet xatmnt; rm -f xat.dmg xsrc.txt; rmdir xatmnt 2>/dev/null
python3 - <<'P'
import subprocess,time,statistics as s
r=[]
for _ in range(7):
    t=time.time()
    for _ in range(40): subprocess.run(['/usr/bin/true'])
    r.append((time.time()-t)/40*1000)
print('spawn ms median %.2f'%s.median(r))
P
sysctl hw.ncpu hw.activecpu kern.osversion kern.version | cut -c1-150; sysctl machdep.sm8750_gpu_memory | head -1 | grep -o 'faults.*'; uptime; echo ==END
