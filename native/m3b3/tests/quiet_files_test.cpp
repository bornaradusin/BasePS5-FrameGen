// SPDX-License-Identifier: GPL-3.0-or-later
#include <cassert>
#include <cerrno>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <sys/stat.h>
#include <unistd.h>
#ifndef FG_DATA_DIR
#error Set FG_DATA_DIR to a writable test directory.
#endif

static void save(const char *path, const char *text) {
    const int fd = open(path, O_CREAT | O_TRUNC | O_WRONLY, 0600);
    assert(fd >= 0 && write(fd, text, std::strlen(text)) == (ssize_t)std::strlen(text));
    close(fd);
}

int main() {
    // Functional data and settings stay readable/writable.
    save(FG_DATA_DIR "Lossless.dll", "dll fixture");
    save(FG_DATA_DIR "module.img", "module fixture");
    save(FG_DATA_DIR "mvfg", "");
    save(FG_DATA_DIR "flow75", "");
    save(FG_DATA_DIR "fg-loader.txt", "loader");
    save(FG_DATA_DIR "sensors.txt", "overlay readings");
    save(FG_DATA_DIR "guard", "");
    save(FG_DATA_DIR "auto.pid", "123 456");
    save(FG_DATA_DIR "lsfg-err.txt", "error");
    save(FG_DATA_DIR "lsfg-crash.txt", "crash");
    char data[32] = {};
    const int fd = open(FG_DATA_DIR "Lossless.dll", O_RDONLY);
    assert(fd >= 0 && read(fd, data, sizeof(data)) == 11 && !std::strcmp(data, "dll fixture"));
    close(fd);
    // Both native and legacy driver diagnostic paths are blocked before file creation.
    const char *blocked[] = {FG_DATA_DIR "isa-all.txt", FG_DATA_DIR "lsfg-ok.txt",
                             FG_DATA_DIR "lsfg-step.txt", FG_DATA_DIR "worker.txt",
                             "/data/ps5-lsfg-agc.txt", "/data/ps5-hang.bin"};
    for (const char *path : blocked) {
        errno = 0;
        assert(open(path, O_CREAT | O_WRONLY, 0600) == -1 && errno == EACCES);
        assert(fopen(path, "wb") == nullptr && errno == EACCES);
    }
    FILE *error = fopen(FG_DATA_DIR "lsfg-err.txt", "a");
    assert(error && fputs(" retained", error) >= 0 && fclose(error) == 0);
    struct stat st;
    assert(stat(FG_DATA_DIR "lsfg-err.txt", &st) == 0 && st.st_size == 14);
    puts("Quiet file policy: diagnostics/status files suppressed; functional files and errors usable.");
}
