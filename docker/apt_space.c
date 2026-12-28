#define _GNU_SOURCE
#include <stdlib.h>
#include <string.h>
#include <sys/statvfs.h>

/* Report the configured workspace size to APT while the kernel filter keeps
 * the shared backing filesystem statistics restricted. */
int statvfs(const char *path, struct statvfs *space) {
    (void)path;
    const char *quota = getenv("TASI_WORKSPACE_GIB");
    memset(space, 0, sizeof *space);
    space->f_bsize = space->f_frsize = 4096;
    space->f_blocks = space->f_bfree = space->f_bavail =
        (unsigned long)atoi(quota ? quota : "1") << 18;
    return 0;
}

extern __typeof(statvfs) statvfs64_compat __asm__("statvfs64")
    __attribute__((alias("statvfs")));
