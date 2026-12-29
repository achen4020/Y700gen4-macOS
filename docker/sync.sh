#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause-Patent
# Copy the Mac checkout (mounted at /mac) to the Linux volume. Downloads already in the volume are kept.
set -e
mkdir -p /root/project/inputs
cd /mac && tar -cf - --exclude=./inputs/apple --exclude=./out . | tar -xf - -C /root/project
git config --global --add safe.directory '*'
