# SPDX-License-Identifier: BSD-2-Clause-Patent
# sdam.sh SERIAL: print PMIC SDAM2 bytes: 0x50 one-shot boot request, 0x70 boot stage (b1 Stage 0, b2 UEFI, b3 loader, b4 XNU). Read only.
adb -s "$1" shell "su -c 'for d in /sys/bus/nvmem/devices/*; do readlink -f \$d/of_node | grep -q \"7100\$\" && { echo \$d; od -An -tx1 -j \$((0x50)) -N 2 \$d/nvmem; od -An -tx1 -j \$((0x70)) -N 2 \$d/nvmem; od -An -tx1 -j \$((0x44)) -N 1 \$d/nvmem; }; done'"
