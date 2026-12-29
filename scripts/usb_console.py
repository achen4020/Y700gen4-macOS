#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""usb_console.py OUT SECONDS: save the tablet kernel console (ERHAIDBG port 1, replayed from boot). Read only: sends nothing."""
import glob, os, select, sys, termios, time, tty
out, limit = sys.argv[1], time.monotonic() + float(sys.argv[2])
fd = None; n = 0; seen = False
with open(out, 'wb', buffering=0) as f:
    while time.monotonic() < limit:
        if fd is None:
            p = glob.glob('/dev/cu.usbmodemERHAIDBG1')
            if not p:
                if seen: break
                time.sleep(.1); continue
            try:
                fd = os.open(p[0], os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK); tty.setraw(fd, termios.TCSANOW)
                a = termios.tcgetattr(fd); a[3] &= ~termios.ECHO; termios.tcsetattr(fd, termios.TCSANOW, a)
                print(time.strftime('%T'), '串口已打开', flush=True); seen = True
            except OSError as e:
                print(time.strftime('%T'), e, flush=True); fd = None; time.sleep(.2); continue
        try:
            if select.select([fd], [], [], .5)[0]:
                b = os.read(fd, 65536)
                if not b: raise OSError('EOF')
                f.write(b); n += len(b)
        except BlockingIOError: pass
        except OSError as e:
            print(time.strftime('%T'), '串口断开', e, flush=True); os.close(fd); fd = None; time.sleep(1)
print(time.strftime('%T'), '共', n, '字节 ->', out)
