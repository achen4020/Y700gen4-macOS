#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Unpack the prebuilt objects of v0.14.0 into /root/y700-build once, before the patch scripts change them (runs in the build host)."""
import runpy
from pathlib import Path
R, O = Path('/root/project'), Path('/root/y700-build'); S = O/'.y700-hydrated-v0.14.0'
if S.is_file(): print('already unpacked')
else:
    O.mkdir(exist_ok=True)
    runpy.run_path(str(R/'y700-macos/tools/build-support/prebuilt.py'))['unpack'](R/'inputs/prebuilt/v0.14.0', O)
    S.write_text('ok\n'); print('unpacked into', O)
