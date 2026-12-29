#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause-Patent
# rehearse.sh copy|main|isc|check ARGS: y700_metal/update.py; rehearse.sh flow DIR [STEP...]: tests/update/flow.py, both in the build
# host, in /root/y700-build-2731. Files only, never the tablet.
W=$(cd "$(dirname "$0")/.." && pwd); s=src/y700_metal/update.py
[ "$1" != flow ] || { s=tests/update/flow.py; shift; }
[ "$1" != volumes ] || { s=tests/update/volumes.py; shift; }
exec docker run --rm --platform linux/amd64 -v y700-build-root:/root -v "$W:/w:ro" -e PYTHONDONTWRITEBYTECODE=1 -e PATH="/d/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin" \
  -v "$W/docker:/d:ro" -w /root/y700-build-2731 y700-host:local python3 -Bu /w/$s "$@"
