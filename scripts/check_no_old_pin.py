# SPDX-License-Identifier: BSD-2-Clause-Patent
"""No 8-byte piece of the OnePlus video firmware digest may remain in BOOT.BIN; the Lenovo one must be there twice."""
import sys
b=open(sys.argv[1],'rb').read(); o=bytes.fromhex('4fbe0a9709449bbb714a20acad9503b5e4e8feff51e0b76988370d1e753f9c65'); n=bytes.fromhex('19c4538183c45fcb6ce9f5834d52bfabd123abb57adfdc8d5ec97507533efd02')
old=[b.count(o[k:k+8]) for k in range(0,32,8)]; new=[b.count(n[k:k+8]) for k in range(0,32,8)]
print('old pieces',old,'new pieces',new); sys.exit(any(old) or min(new)<2)
