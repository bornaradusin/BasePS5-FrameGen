// SPDX-License-Identifier: GPL-3.0-or-later
// Integration checks for file operations issued by the prebuilt driver.
#include <cassert>
#include <cerrno>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <string>
#include <sys/stat.h>
#include <unistd.h>

#ifndef FG_DATA_DIR
#error Build this test with FG_DATA_DIR set to a writable test directory.
#endif

int main() {
    const int fd = open("/data/ps5-lsfg-agc.txt", O_CREAT | O_TRUNC | O_WRONLY, 0600);
    assert(fd >= 0);
    assert(write(fd, "driver", 6) == 6);
    assert(close(fd) == 0);
    struct stat st;
    assert(stat(FG_DATA_DIR "lsfg-agc.txt", &st) == 0 && st.st_size == 6);
    assert((st.st_mode & 0777) == 0600);

    // A normal read passes no variadic mode argument.
    const int read_fd = open("/data/ps5-lsfg-agc.txt", O_RDONLY);
    assert(read_fd >= 0);
    char bytes[7] = {};
    assert(read(read_fd, bytes, 6) == 6 && !std::strcmp(bytes, "driver"));
    close(read_fd);

    // The driver's hang writer uses stdio and appends an extension to its prefix.
    FILE *f = fopen("/data/ps5-hang.bin", "wb");
    assert(f && fwrite("dump", 1, 4, f) == 4);
    assert(fclose(f) == 0);
    assert(stat(FG_DATA_DIR "hang.bin", &st) == 0 && st.st_size == 4);

    f = fopen("/data/fg/worker.txt", "a");
    assert(f && fputs("legacy", f) >= 0 && fclose(f) == 0);
    assert(stat(FG_DATA_DIR "worker.txt", &st) == 0 && st.st_size == 6);

    // Current paths and unrelated device paths are not rewritten.
    const int canonical = open(FG_DATA_DIR "worker.txt", O_RDONLY);
    assert(canonical >= 0);
    close(canonical);
    const int device = open("/dev/null", O_RDONLY);
    assert(device >= 0 && read(device, bytes, 1) == 0);
    close(device);

    const std::string too_long = "/data/ps5-" + std::string(700, 'x');
    errno = 0;
    assert(open(too_long.c_str(), O_WRONLY) == -1 && errno == ENAMETOOLONG);
    puts("Single-folder driver file I/O checks passed.");
}
