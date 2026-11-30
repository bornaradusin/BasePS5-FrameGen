// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once
#include <stdio.h>
#include <unistd.h>
#ifndef FG_CONSOLE_DIRECTORY
#define FG_CONSOLE_DIRECTORY "/data/ps5-lsfg"
#endif

/* Only files created by the old verbose build. Never scan or recursively delete
 * the directory: DLL, module, settings, XML and unrelated files are preserved. */
static const char *const fg_old_diagnostics[] = {
    "isa.txt", "isa-all.txt", "chain.txt", "lsfg-heap.txt", "lsfg-step.txt",
    "lsfg-ok.txt", "worker.txt", "devmem.txt", "lsfg-dbg.txt", "lsfg-run.txt",
    "timing.txt", "lsfg-agc.txt", "lsfg-stdout.txt", "lsfg-crash-raw.txt",
    "hang.txt", "hang.bin", "probe.txt", "probe-img.txt", "golden.txt",
    "replica.txt", "cap-index.txt", "mv-index.txt", "cal-index.txt"
};

static inline unsigned fg_cleanup_diagnostics(void) {
    unsigned removed = 0;
    for (unsigned i = 0; i < sizeof(fg_old_diagnostics) / sizeof(fg_old_diagnostics[0]); ++i) {
        char path[256];
        const int n = snprintf(path, sizeof(path), "%s/%s", FG_CONSOLE_DIRECTORY, fg_old_diagnostics[i]);
        if (n > 0 && (size_t)n < sizeof(path) && unlink(path) == 0)
            ++removed;
    }
    return removed;
}
