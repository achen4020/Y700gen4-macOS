# SPDX-License-Identifier: BSD-2-Clause-Patent
# wait_android.sh SERIAL SECONDS: wait for a freshly booted Android
SN=$1; N=$2
for i in $(seq "$N"); do u=$(adb -s "$SN" shell 'getprop sys.boot_completed; cut -d. -f1 /proc/uptime' 2>/dev/null | tr -d '\r' | tr '\n' ' '); set -- $u; [ "$1" = 1 ] && [ "${2:-9999}" -lt 200 ] && { echo "Android up, uptime $2 s, $(date +%T)"; exit 0; }; sleep 1; done; echo "no Android"; fastboot devices; exit 1
