// SPDX-License-Identifier: GPL-3.0-or-later
#include <cassert>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <sys/stat.h>
#include <unistd.h>
#include "../../one/runtime_files.h"

static void create(const char *name) {
    char path[512];
    std::snprintf(path, sizeof(path), "%s/%s", FG_CONSOLE_DIRECTORY, name);
    const int fd = open(path, O_CREAT | O_TRUNC | O_WRONLY, 0600);
    assert(fd >= 0 && write(fd, "preserve", 8) == 8);
    close(fd);
}

int main() {
    const char *keep[] = {"Lossless.dll", "module.img", "mvfg", "flow75", "fg-loader.txt",
                          "lsfg-err.txt", "lsfg-crash.txt", "PPSA38500.xml", "personal.txt"};
    for (const char *name : keep) create(name);
    for (const char *name : fg_old_diagnostics) create(name);
    assert(fg_cleanup_diagnostics() == sizeof(fg_old_diagnostics) / sizeof(fg_old_diagnostics[0]));
    assert(fg_cleanup_diagnostics() == 0); // Idempotent when the old diagnostics are absent.
    for (const char *name : keep) {
        char path[512], data[9] = {};
        std::snprintf(path, sizeof(path), "%s/%s", FG_CONSOLE_DIRECTORY, name);
        const int fd = open(path, O_RDONLY);
        assert(fd >= 0 && read(fd, data, 8) == 8 && !std::strcmp(data, "preserve"));
        close(fd);
    }
    puts("Cleanup policy: only known obsolete files removed; data/settings/unrelated files preserved.");
}
