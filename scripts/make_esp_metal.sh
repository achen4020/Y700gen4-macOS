# SPDX-License-Identifier: BSD-2-Clause-Patent
# make_esp_metal.sh [NAME]: ESP image out/step3/esp-NAME.img with out/NAME/BOOT.BIN (default metal): boot payload, identity, boot menu, sensor pack.
# make_esp_metal.sh NAME menu: esp-NAME-menu.img, with the touch menu of scripts/menu.sh and the text menu as UniXNU.prev.efi.
# Run in the build host, /w = the repository.
set -e
V=${1:-metal}; O=/w/out/step3; I=$O/esp-$V.img; B=/w/out/$V/BOOT.BIN; U=/w/out/full/UniXNU.efi; X=
if [ "$2" = menu ]; then
  M=/w/out/menu; I=$O/esp-$V-menu.img; U=$M/UniXNU.efi
  X="EFI/UniXNU/UniXNU.prev.efi:/w/out/full/UniXNU.efi EFI/UniXNU/menu-land.pak:$M/menu-land.pak EFI/UniXNU/menu-port.pak:$M/menu-port.pak EFI/UniXNU/touch.bin:/w/src/backups/touch_fw/novatek_ts_csot_3k_fw.bin"
fi
rm -f $I
mformat -i $I -C -F -S 5 -M 4096 -T 262144 -h 1 -s 1 -c 1 -H 45227776 -v MACOS_ESP ::
mmd -i $I ::/EFI ::/EFI/DARWIN ::/EFI/UniXNU
for f in "EFI/DARWIN/BOOT.BIN $B" "EFI/DARWIN/IDENTITY.BIN $O/IDENTITY.BIN" "EFI/UniXNU/UniXNU.efi $U" "EFI/UniXNU/unixnu.toml /w/config/unixnu-dual.toml" "EFI/DARWIN/erhai-sensors.pack $O/erhai-sensors.pack"; do
  set -- $f; mcopy -i $I $2 ::/$1; mcopy -i $I ::/$1 - | cmp - $2; echo same $1; done
for f in $X; do mcopy -i $I ${f#*:} ::/${f%%:*}; mcopy -i $I ::/${f%%:*} - | cmp - ${f#*:}; echo same ${f%%:*}; done
stat -c %s $I; sha256sum $I
