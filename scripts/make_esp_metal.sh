# SPDX-License-Identifier: BSD-2-Clause-Patent
# make_esp_metal.sh [NAME]: ESP image out/step3/esp-NAME.img with out/NAME/BOOT.BIN (default metal): boot payload, identity, boot menu, sensor pack.
# Run in the build host, /w = the repository.
set -e
V=${1:-metal}; O=/w/out/step3; I=$O/esp-$V.img; B=/w/out/$V/BOOT.BIN; rm -f $I
mformat -i $I -C -F -S 5 -M 4096 -T 262144 -h 1 -s 1 -c 1 -H 45227776 -v MACOS_ESP ::
mmd -i $I ::/EFI ::/EFI/DARWIN ::/EFI/UniXNU
for f in "EFI/DARWIN/BOOT.BIN $B" "EFI/DARWIN/IDENTITY.BIN $O/IDENTITY.BIN" "EFI/UniXNU/UniXNU.efi /w/out/full/UniXNU.efi" "EFI/UniXNU/unixnu.toml /w/config/unixnu-dual.toml" "EFI/DARWIN/erhai-sensors.pack $O/erhai-sensors.pack"; do
  set -- $f; mcopy -i $I $2 ::/$1; mcopy -i $I ::/$1 - | cmp - $2; echo same $1; done
stat -c %s $I; sha256sum $I
