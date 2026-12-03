// SPDX-License-Identifier: GPL-3.0-or-later
// Keep diagnostics from the prebuilt driver in the same directory as the module.
// Link this module with --wrap=open and --wrap=fopen.
#include <cerrno>
#include <cstdarg>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include "logging_config.h"

#ifndef FG_DATA_DIR
#define FG_DATA_DIR "/data/ps5-lsfg/"
#endif

static const char *data_path(const char *path, char *buffer, size_t size) {
    if (!path || std::strncmp(path, FG_DATA_DIR, std::strlen(FG_DATA_DIR)) == 0 ||
        std::strcmp(path, "/data/ps5-lsfg") == 0)
        return path;
    const char *tail;
    if (std::strncmp(path, "/data/ps5-", 10) == 0)
        tail = path + 10;
    else if (std::strncmp(path, "/data/fg/", 9) == 0)
        tail = path + 9;
    else
        return path;
    if (std::strncmp(tail, "fg-", 3) == 0 && !std::strchr(tail, '.'))
        tail += 3;
    const int n = std::snprintf(buffer, size, "%s%s", FG_DATA_DIR, tail);
    if (n < 0 || static_cast<size_t>(n) >= size) {
        errno = ENAMETOOLONG;
        return nullptr;
    }
    return buffer;
}

extern "C" int __real_open(const char *, int, ...);
extern "C" FILE *__real_fopen(const char *, const char *);

static bool suppressed_diagnostic(const char *path) {
#if FG_VERBOSE_DIAGNOSTICS
    (void)path;
    return false;
#else
    if (!path || std::strncmp(path, FG_DATA_DIR, std::strlen(FG_DATA_DIR)) != 0)
        return false;
    const char *name = std::strrchr(path, '/');
    name = name ? name + 1 : path;
    const char *extension = std::strrchr(name, '.');
    if (!extension || (std::strcmp(extension, ".txt") &&
                       std::strcmp(extension, ".bin") && std::strcmp(extension, ".raw")))
        return false;
    return std::strcmp(name, "fg-loader-prev.txt") && std::strcmp(name, "fg-loader.txt") && std::strcmp(name, "sensors.txt") && std::strcmp(name, "lsfg-err.txt") &&
           std::strcmp(name, "lsfg-crash.txt");
#endif
}

extern "C" int __wrap_open(const char *path, int flags, ...) {
    char buffer[512];
    const char *mapped = data_path(path, buffer, sizeof(buffer));
    if (path && !mapped)
        return -1;
    if (suppressed_diagnostic(mapped)) {
        errno = EACCES;
        return -1;
    }
    if (flags & O_CREAT) {
        va_list ap;
        va_start(ap, flags);
        const int mode = va_arg(ap, int);
        va_end(ap);
        return __real_open(mapped, flags, mode);
    }
    return __real_open(mapped, flags);
}

extern "C" FILE *__wrap_fopen(const char *path, const char *mode) {
    char buffer[512];
    const char *mapped = data_path(path, buffer, sizeof(buffer));
    if (path && !mapped)
        return nullptr;
    if (suppressed_diagnostic(mapped)) {
        errno = EACCES;
        return nullptr;
    }
    return __real_fopen(mapped, mode);
}
