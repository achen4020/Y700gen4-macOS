#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause-Patent
# Full combination build (SD card, audio, ...). Extra arguments go to y700_sdhc/build.py.
W=$(cd "$(dirname "$0")/.." && pwd)
export Y700_ENV='-e Y700_ACF=/root/y700-av/stock.acf -e Y700_ACDB=/root/y700-av/stock.acdb -e Y700_STAGE=/root/y700-port -e STATUS_SDK=/root/sdk/MacOSX26.2.sdk -e Y700_DARWIN_HEADERS=/root/sdk/MacOSX26.2.sdk'
exec "$W/docker/host.sh" y700-full "python3 -B y700_sdhc/build.py $*"
