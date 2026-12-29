#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""pins.py NAME...: record the SHA-256 of files under out/ (e.g. step4/boot-dual.img) in out/pins.json, once each.
step2_boot.py and step4_boot.py only take images recorded here. Record an image after its checks passed, and
step4/backup/boot_b.bin only while boot_b is known to be the factory image. A changed file needs --replace."""
import hashlib, json, sys
from pathlib import Path
O = Path(__file__).resolve().parent.parent/'out'; F = O/'pins.json'
def load(): return json.loads(F.read_text()) if F.is_file() else {}
def pin(name):
    v = load().get(name)
    if not v: sys.exit(f'STOP: {name} is not recorded, see scripts/pins.py')
    return v
if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if a != '--replace']; have = load()
    if not names: sys.exit(__doc__)
    for n in names:
        sha = hashlib.sha256((O/n).read_bytes()).hexdigest()
        if have.get(n, sha) != sha and '--replace' not in sys.argv: sys.exit(f'STOP: {n} was recorded as {have[n]}, now {sha}')
        have[n] = sha; print(sha, n)
    F.write_text(json.dumps(have, indent=1, sort_keys=True) + '\n')
