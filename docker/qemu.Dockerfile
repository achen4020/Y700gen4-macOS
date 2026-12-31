# SPDX-License-Identifier: BSD-2-Clause-Patent
# y700-qemu:local: QEMU's arm64 UEFI machine for the touch menu's test (src/y700_menu/uefi-test/run.py).
# docker build --platform linux/arm64 -t y700-qemu:local - < docker/qemu.Dockerfile
FROM debian:trixie-slim
RUN apt-get update -q && apt-get install -qy --no-install-recommends qemu-system-arm qemu-efi-aarch64 mtools dosfstools python3 && rm -rf /var/lib/apt/lists/*
