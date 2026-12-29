# SPDX-License-Identifier: BSD-2-Clause-Patent
from pathlib import Path
p=Path('/tmp/u/drivers/soc/gpu/tests/GpuHost.h'); s=p.read_text()
def r(a,b):
    global s; assert s.count(a)==1,a; s=s.replace(a,b)
r('bytes(static_cast<uint8_t *>(std::aligned_alloc(Page,size))),physical(size/Page)','bytes(static_cast<uint8_t *>(size>=Lazy?lazy(size):std::aligned_alloc(Page,size))),physical(size/Page)')
r('        std::memset(bytes,0,size);\n        newest=this;','        if(size<Lazy)std::memset(bytes,0,size);\n        newest=this;')
r('~Pages() {evict();std::free(bytes);}','~Pages() {evict();const size_t n=physical.size()*Page;if(n>=Lazy)::munmap(bytes,n);else std::free(bytes);}')
r('struct Pages {\n','struct Pages {\n    static constexpr size_t Lazy=64u<<20;\n    static void *lazy(size_t n) {void *p=::mmap(nullptr,n,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_NORESERVE,-1,0);if(p==MAP_FAILED)std::abort();return p;}\n')
s=s.replace('#include <','#include <sys/mman.h>\n#include <',1); p.write_text(s)
