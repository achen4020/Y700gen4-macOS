#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause-Patent
# Upstream's gpu-device host test with its 300 MB buffers mapped lazily: as written it needs more than the 8 GB Docker VM has.
W=$(cd "$(dirname "$0")/../.." && pwd)
exec docker run --rm --platform linux/amd64 -v "$W/src/inputs/upstream-v015:/u:ro" -v "$W/tests/gpu-device:/s:ro" y700-host:local bash -euc '
mkdir /tmp/u; cd /u; tar -cf - drivers/soc/gpu drivers/common tests/host-tests.toml | tar -xf - -C /tmp/u; python3 /s/lazy.py; cd /tmp/u
python3 -c "import tomllib;print([t for t in tomllib.load(open(\"tests/host-tests.toml\",\"rb\"))[\"test\"] if t[\"name\"]==\"gpu-device\"][0][\"run\"].replace(\"c++ \",\"c++ -no-pie \"))" > /tmp/b.sh
OUT=/tmp/o; export OUT; mkdir -p $OUT; bash -euo pipefail /tmp/b.sh'
