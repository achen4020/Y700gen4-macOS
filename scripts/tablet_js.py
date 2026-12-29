#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""tablet_js.py FILE.js: run a JXA script as the logged-in tablet user (through tablet_sh.py)."""
import base64, subprocess as sp, sys
from pathlib import Path
W = Path(__file__).resolve().parent
def sh(c, t='25'): return sp.run([sys.executable, W/'tablet_sh.py', c, t], stdout=sp.PIPE, text=True).stdout
b = base64.b64encode(Path(sys.argv[1]).read_bytes()).decode()
for i in range(0, len(b), 700): sh(f"echo {b[i:i+700]} {'>>' if i else '>'} /tmp/j.b64", '5')
o = sh("tr -d '\\n' < /tmp/j.b64 | base64 -d > /tmp/j.js; chmod 644 /tmp/j.js; echo BEG''IN; launchctl asuser 501 sudo -u erhai osascript -l JavaScript /tmp/j.js 2>&1")
print(o.split('BEGIN\n', 1)[-1])
