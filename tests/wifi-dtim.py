#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Broadcast reception and ping to the tablet, from a computer on the same network. wifi-dtim.py send TABLET_IP | recv
recv runs on the tablet for 25 s and counts the numbered datagrams of UDP port 45871; send sends 150 of them and pings."""
import re, socket, subprocess, sys, time
PORT, N = 45871, 150
if sys.argv[1] == 'recv':
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(('', PORT))
    got, end = set(), time.time() + 25
    while (left := end - time.time()) > 0:
        s.settimeout(left)
        try: got.add(s.recv(100))
        except socket.timeout: break
    print(f'broadcasts received: {len(got)} of {N}')
else:
    ip = sys.argv[2]
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    for i in range(N):
        s.sendto(b'y700-%d' % i, (ip.rsplit('.', 1)[0] + '.255', PORT)); time.sleep(0.1)
    print(subprocess.run(['ping', '-c', '30', '-i', '1', ip], capture_output=True, text=True).stdout.strip().splitlines()[-2:])
