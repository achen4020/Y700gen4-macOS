#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause-Patent
# TurnipMetal (v0.15.0) build on top of the full build already in the volume. metal.sh sync|apps|stage|link|pack|check
# Y700_METAL_STAGE is the build folder in the volume, Y700_KERNEL=v0.17.0 takes that release's kernel,
# Y700_KERNEL=v1.0.0 or v1.0.1 that release's kernel, GPU, video, thermal and storage drivers (v1.0.1 also fixes awdl0),
# Y700_KERNEL=v1.1.0 that release's kernel, GPU and storage drivers with v1.0.1's Metal bundle, DSP service and awdl0,
# Y700_VOLUMES=/root/y700-build-2731/desktop/volumes the system disk of macOS 27.3.1 (all three for every step).
# sync copies only the files that changed since 917f843, never the patched firmware.
set -e
W=$(cd "$(dirname "$0")/.." && pwd)
case $1 in
sync) cd "$W/src"
  { git diff --name-only 917f843; git ls-files -o --exclude-standard; find inputs/upstream-v015 inputs/prebuilt/v0.15.0 inputs/prebuilt/v0.17.0 inputs/upstream-v100 inputs/turnipmetal-v100 inputs/prebuilt/v1.0.0 inputs/upstream-v101 inputs/turnipmetal-v101 inputs/prebuilt/v1.0.1 inputs/upstream-v110 inputs/turnipmetal-v110 inputs/prebuilt/v1.1.0 -type f -o -type l; } | sort -u > "$W/out/metal-files.txt"
  exec docker run --rm --platform linux/amd64 -v y700-build-root:/root -v "$W:/w:ro" y700-host:local \
    bash -c 'cd /w/src && tar -cf - -T /w/out/metal-files.txt | tar -xf - -C /root/project && cd /root/project && mkdir -p inputs/{upstream-v015,upstream-v100,turnipmetal-v100,upstream-v101,turnipmetal-v101,upstream-v110,turnipmetal-v110}/.git/refs/{heads,tags} && git -c safe.directory=* -C inputs/upstream-v015 rev-parse HEAD && set -o pipefail && tar -cf - -C /w/src -T /w/out/metal-files.txt | tar --compare -f - -C /root/project >/tmp/differ 2>&1; ! grep -E "Contents differ|Size differs|No such file|Symlink differs|type differs" /tmp/differ || exit 1; echo "same: $(wc -l < /w/out/metal-files.txt) files"';;
stage|link|pack) c="python3 -Bu y700_metal/$1.py";;
# The menu bar app of this tree; stage puts it into the Project volume.
apps) c='python3 -Bu y700_status/apps.py';;
# macOS 27.3.1 (26C91) in /root/y700-build-2731, from the files fetch-inputs.py put in inputs/apple/26C91.
system) c='python3 -Bu y700_metal/system.py';;
check) c='bash y700_metal/check.sh';;
*) echo "usage: metal.sh sync|system|apps|stage|link|pack|check"; exit 2;;
esac
export Y700_ENV="-e Y700_STAGE=/root/y700-port -e Y700_USB_SHELL=${Y700_USB_SHELL:-1} -e STATUS_SDK=/root/sdk/MacOSX26.2.sdk -e Y700_DARWIN_HEADERS=/root/sdk/MacOSX26.2.sdk${Y700_METAL_STAGE:+ -e Y700_METAL_STAGE=$Y700_METAL_STAGE}${Y700_KERNEL:+ -e Y700_KERNEL=$Y700_KERNEL}${Y700_VOLUMES:+ -e Y700_VOLUMES=$Y700_VOLUMES}"
exec "$W/docker/host.sh" "y700-metal-$1" "$c"
