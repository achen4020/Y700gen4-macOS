#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""tablet_sh.py 'COMMAND' [SECONDS]: run one command in the USB debug shell (ERHAIDBG port 3) and print its output."""
import os, re, select, sys, termios, time, tty
fd = os.open('/dev/cu.usbmodemERHAIDBG3', os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK); tty.setraw(fd, termios.TCSANOW)
def rd(t, stop=None):
    b = b''; end = time.monotonic() + t
    while time.monotonic() < end:
        if select.select([fd], [], [], .1)[0]:
            try: b += os.read(fd, 65536)
            except BlockingIOError: pass
            if stop and re.search(stop, b): break
    return b
rd(.3); m = 'E%dZ' % os.getpid()
os.write(fd, f"\n{sys.argv[1]}; echo {m[:1]}''{m[1:]} $?\n".encode())
out = rd(float(sys.argv[2]) if len(sys.argv) > 2 else 20, (m + r' \d+').encode()).decode('utf-8', 'replace').replace('\r', '')
print(out); os.close(fd)
