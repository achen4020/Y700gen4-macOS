#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause-Patent
# menu.sh assets|check|build|qemu: the touch boot menu (src/y700_menu). Nothing here touches the tablet.
# assets: its pictures into out/menu, drawn by Chrome on this Mac (needs numpy and the network for the font; VERSION=27.3.1 is on a card)
# check:  the host tests, with sanitizers
# build:  out/menu/UniXNU.efi and the test program, in the build host; the source tree stays in the Docker volume y700-menu-build
# qemu:   the test program under QEMU's UEFI (docker build --platform linux/arm64 -t y700-qemu:local - < docker/qemu.Dockerfile)
set -e
cd "$(dirname "$0")/.."; W=$PWD; M=$W/src/y700_menu; O=$W/out/menu; L=$W/logs/menu; FW=$W/src/backups/touch_fw/novatek_ts_csot_3k_fw.bin
mkdir -p "$O" "$L"
case "$1" in
assets) python3 "$M/assets.py" "$O" --version "${VERSION:-27.3.1}" ;;
check)
  T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; F='-O1 -g -std=gnu11 -fsanitize=address,undefined -fno-sanitize-recover=undefined'
  clang $F "$M/test_touch.c" -o "$T/touch"; "$T/touch" "$FW"
  clang $F "$M/scene.c" "$M/test_scene.c" -o "$T/scene"; "$T/scene" "$O/menu-land.pak" "$O/menu-port.pak" "$T" ;;
build)
  for v in menu test; do
    docker run --rm --platform linux/amd64 -v y700-build-root:/root:ro -v y700-menu-build:/m -v "$M:/menu:ro" -v "$L:/o" y700-host:local bash /menu/build.sh $v
  done
  cp "$L/UniXNU-menu.efi" "$O/UniXNU.efi" ;;
qemu) docker run --rm -v "$L:/o" -v "$O:/out:ro" -v "$FW:/fw.bin:ro" -v "$M/uefi-test/run.py:/run.py:ro" y700-qemu:local python3 /run.py ;;
*) sed -n '3,8p' "$0"; exit 2 ;;
esac
