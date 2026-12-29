// SPDX-License-Identifier: BSD-2-Clause-Patent
// partio: bounded I/O on one partition of the tablet, for step 3 (runs as root on Android).
//   partio write DEV DEVBLOCKS FIRST COUNT < sparse   apply an Android sparse image to blocks [FIRST, FIRST+COUNT) of DEV
//   partio read  DEV DEVBLOCKS FIRST COUNT < extents  "START LEN\n" lines (relative to FIRST) -> those blocks on stdout
// DEV must be a block device of exactly DEVBLOCKS 4 KiB blocks; anything outside the window is refused before it is touched.
#define _GNU_SOURCE
#define _FILE_OFFSET_BITS 64
#include <errno.h>
#include <fcntl.h>
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/stat.h>
#include <unistd.h>
#include <linux/fs.h>

#define B 4096ull
#define BUF (4u << 20)
static void die(const char *m) { fprintf(stderr, "partio: STOP: %s (%s)\n", m, strerror(errno)); exit(1); }
static void in(void *p, size_t n) {
	for (char *c = p; n;) {
		ssize_t r = read(0, c, n);
		if (r < 0 && errno == EINTR) continue;
		if (r <= 0) die("input ended early");
		c += r; n -= (size_t)r;
	}
}
static void put(int fd, const char *p, size_t n, uint64_t at) {
	while (n) {
		ssize_t r = pwrite(fd, p, n, (off_t)at);
		if (r < 0 && errno == EINTR) continue;
		if (r <= 0) die("write");
		p += r; at += (uint64_t)r; n -= (size_t)r;
	}
}

int main(int c, char **v) {
	if (c != 6) { fprintf(stderr, "usage: partio write|read DEV DEVBLOCKS FIRST COUNT\n"); return 2; }
	int w = !strcmp(v[1], "write");
	if (!w && strcmp(v[1], "read")) return 2;
	uint64_t dev = strtoull(v[3], 0, 10), first = strtoull(v[4], 0, 10), count = strtoull(v[5], 0, 10), size = 0;
	int fd = open(v[2], (w ? O_RDWR | O_EXCL : O_RDONLY) | O_CLOEXEC);
	if (fd < 0) die("open");
	struct stat st;
	if (fstat(fd, &st)) die("stat");
	if (S_ISBLK(st.st_mode)) { if (ioctl(fd, BLKGETSIZE64, &size)) die("size"); }
	else if (getenv("PARTIO_TEST")) size = (uint64_t)st.st_size;
	else die("not a block device");
	if (size != dev * B) die("device size differs");
	if (!count || first > dev || count > dev - first) die("window outside the device");
	char *buf = aligned_alloc(4096, BUF);
	if (!buf) die("memory");

	if (!w) {
		uint64_t s, n;
		while (scanf("%" SCNu64 " %" SCNu64, &s, &n) == 2) {
			if (s > count || n > count - s) die("extent outside the window");
			for (uint64_t at = (first + s) * B, left = n * B; left;) {
				size_t k = left < BUF ? (size_t)left : BUF;
				ssize_t r = pread(fd, buf, k, (off_t)at);
				if (r <= 0) die("read");
				if (fwrite(buf, 1, (size_t)r, stdout) != (size_t)r) die("output");
				at += (uint64_t)r; left -= (uint64_t)r;
			}
		}
		if (fflush(stdout)) die("output");
		return 0;
	}

	struct { uint32_t magic; uint16_t major, minor, fh, ch; uint32_t blk, blocks, chunks, crc; } h;
	in(&h, 28);
	if (h.magic != 0xED26FF3A || h.major != 1 || h.fh != 28 || h.ch != 12 || h.blk != B || h.blocks != count) die("image header");
	uint64_t cur = 0, wrote = 0, synced = 0;
	for (uint32_t i = 0; i < h.chunks; i++) {
		struct { uint16_t type, res; uint32_t blocks, total; } k;
		in(&k, 12);
		if (k.blocks > count - cur) die("chunk outside the window");
		if (k.type == 0xCAC1) {
			if ((uint64_t)k.total != 12 + k.blocks * B) die("raw chunk size");
			for (uint64_t at = (first + cur) * B, left = k.blocks * B; left;) {
				size_t n = left < BUF ? (size_t)left : BUF;
				in(buf, n);
				put(fd, buf, n, at);
				at += n; left -= n;
			}
			wrote += k.blocks;
			if (wrote - synced >= (1u << 18)) {   // 1 GiB
				if (fdatasync(fd)) die("sync");
				synced = wrote;
				fprintf(stderr, "partio: %" PRIu64 " MiB\n", wrote >> 8);
			}
		} else if (k.type != 0xCAC3 || k.total != 12) die("chunk type");
		cur += k.blocks;
	}
	char extra;
	if (cur != count || read(0, &extra, 1) != 0) die("image end");
	if (fsync(fd)) die("sync");
	fprintf(stderr, "partio: done, %" PRIu64 " blocks written\n", wrote);
	return 0;
}
