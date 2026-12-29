#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""tablet_put.py FILE DEST: copy a file to the tablet's macOS through the USB debug shell (base64, checked by SHA-256)."""
import base64, gzip, hashlib, os, re, select, sys, termios, time, tty
data = open(sys.argv[1], 'rb').read(); dest = sys.argv[2]; b = base64.b64encode(gzip.compress(data, 9)).decode()
fd = os.open('/dev/cu.usbmodemERHAIDBG3', os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK); tty.setraw(fd, termios.TCSANOW)
def rd(t, stop):
    o = b''; end = time.monotonic() + t
    while time.monotonic() < end:
        if select.select([fd], [], [], .05)[0]:
            try: o += os.read(fd, 65536)
            except BlockingIOError: pass
            if re.search(stop, o): return o
    raise SystemExit('timeout: ' + o[-300:].decode('utf-8', 'replace'))
def cmd(c, n, t=10): os.write(fd, f"{c}; echo Q''{n}Z\n".encode()); return rd(t, f'Q{n}Z'.encode())
cmd('stty -echo; rm -f /tmp/put.b64', 0)
for i, k in enumerate(range(0, len(b), 800), 1): cmd(f'echo {b[k:k+800]} >> /tmp/put.b64', i)
o = cmd(f"base64 -d < /tmp/put.b64 | gunzip > '{dest}'; rm /tmp/put.b64; shasum -a 256 '{dest}'; stty echo", 'end', 20)
ok = hashlib.sha256(data).hexdigest().encode() in o; print(dest, len(data), 'ok' if ok else o.decode('utf-8', 'replace')); sys.exit(not ok)
