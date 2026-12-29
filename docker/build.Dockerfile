# SPDX-License-Identifier: BSD-2-Clause-Patent
# x86_64 build host for the Y700 scripts. QEMU is the native arm64 build: its TCG would otherwise run under Rosetta.
# Plain HTTP mirrors time out here, so use HTTPS. The base image has no CA certificates yet: TLS peer checks are off
# for apt only, and apt still checks the GPG signature of every index and package.
FROM ubuntu:24.04
ARG MIRROR=https://mirrors.tuna.tsinghua.edu.cn
RUN dpkg --add-architecture arm64 \
 && printf 'Acquire::https::Verify-Peer "false";\nAcquire::Retries "4";\nAcquire::https::Timeout "20";\n' > /etc/apt/apt.conf.d/99mirror \
 && printf 'Types: deb\nArchitectures: amd64\nURIs: %s/ubuntu/\nSuites: noble noble-updates noble-security\nComponents: main universe\nSigned-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg\n\nTypes: deb\nArchitectures: arm64\nURIs: %s/ubuntu-ports/\nSuites: noble noble-updates noble-security\nComponents: main universe\nSigned-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg\n' "$MIRROR" "$MIRROR" > /etc/apt/sources.list.d/ubuntu.sources \
 && apt-get update
RUN DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    git tar cpio dpkg zstd file busybox-static mtools python3 python3-cryptography python3-yaml liblzfse1 \
    clang-18 llvm-18 lld-18 libclang-rt-18-dev gcc g++ gcc-13 make patch device-tree-compiler xz-utils curl ca-certificates \
    docker.io uuid-dev libssl-dev nasm acpica-tools gcc-aarch64-linux-gnu libelf1t64 rsync bison flex
RUN DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends qemu-system-x86:arm64
RUN for t in clang clang++ llvm-mc llvm-objcopy llvm-objdump llvm-nm llvm-ar llvm-otool llvm-readobj llvm-lipo ld64.lld ld.lld lld-link llvm-rc llvm-lib llvm-strip; do \
      [ -e /usr/bin/$t-18 ] && ln -sf /usr/bin/$t-18 /usr/local/bin/$t; done; rm -f /etc/apt/apt.conf.d/99mirror; true
