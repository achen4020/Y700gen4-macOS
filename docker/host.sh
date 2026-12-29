#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause-Patent
# host.sh NAME COMMAND: run COMMAND in the x86_64 build host with the volume at /root and the docker shim first in PATH.
set -e
W=$(cd "$(dirname "$0")/.." && pwd); name=$1; shift
exec docker run --rm --name "$name" --platform linux/amd64 -v y700-build-root:/root -v "$W/docker:/d:ro" \
  -v /var/run/docker.sock:/var/run/docker.sock -e PYTHONDONTWRITEBYTECODE=1 ${Y700_ENV:-} \
  -e PATH=/d/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin -w /root/project y700-host:local \
  bash -c 'git config --global --add safe.directory "*"; '"$*"
