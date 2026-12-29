#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""tablet_get.py SRC FILE: copy a file from the tablet's macOS through the USB debug shell (base64, checked by SHA-256)."""
import base64, hashlib, os, re, select, sys, termios, time, tty
src, dst = sys.argv[1:]
fd = os.open('/dev/cu.usbmodemERHAIDBG3', os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK); tty.setraw(fd, termios.TCSANOW)
def rd(t, stop):
    o = bytearray(); end = time.monotonic() + t
    while time.monotonic() < end:
        if select.select([fd], [], [], .05)[0]:
            try: o += os.read(fd, 65536)
            except BlockingIOError: continue
            if re.search(stop, o[-400:]): return bytes(o)
    raise SystemExit(f'timeout after {len(o)} bytes')
os.write(fd, b"\nstty -echo; echo RE''ADY\n"); rd(8, rb'READY')
os.write(fd, f"echo BE''GIN; base64 < '{src}'; echo EN''D; shasum -a 256 '{src}'; stty echo; echo DO''NE\n".encode())
o = rd(80, rb'DONE').replace(b'\r', b''); body = re.search(rb'BEGIN\n(.*?)END\n([0-9a-f]{64})', o, re.S)
data = base64.b64decode(re.sub(rb'[^A-Za-z0-9+/=]', b'', body[1])); ok = hashlib.sha256(data).hexdigest().encode() == body[2]
print(len(data), 'ok' if ok else 'DIGEST DIFFERS'); ok and open(dst, 'wb').write(data); sys.exit(not ok)
