# SPDX-License-Identifier: BSD-2-Clause-Patent
"""Host side of step 3: the macos partition's content as an Android sparse image (runs in the amd64 container)."""
import runpy, json, hashlib, sys
S = runpy.run_path('/repo/image/system_disk.py')
PART = 78379008 * 4096
D = '/root/y700-build-2731/desktop/volumes/disk.img'
pages, present, meta = S['store_image'](D, '/out/store.img', PART)
hdr = S['store_header'](pages, present)
open('/out/store-header.bin', 'wb').write(hdr)
json.dump(dict(pages=pages, present=present, header_and_bitmap_sha256=meta, partition_bytes=PART), open('/out/store.json', 'w'), indent=1)
print(pages, present, meta)
