// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#ifndef VS_CONFIG_PATH
#define VS_CONFIG_PATH "/data/ps5-lsfg/visuals.cfg"
#endif

/* Fixed presets from the existing XML scaling method. Stock = no scale override.
 * Five-percent steps here produce dimensions divisible by four at 4K. Higher
 * than stock scales need separate heap work, so they are not offered here. */
static const int VS_RESOLUTIONS[] = {0, 25, 30, 35, 40, 45, 50, 55, 60, 65, 101, 102, 103, 104};
#define VS_RESOLUTION_COUNT 14
static const int VS_LOD_SCALES[] = {0, 50, 60, 70, 75, 80, 90, 100};
#define VS_LOD_COUNT 8
struct vs_config {
    int resolution, vignette, depth_of_field, lens_flare, motion_blur, lod_scale, weather_fix;
};
static inline void vs_defaults(struct vs_config *c) {
    c->lod_scale = 0;
    c->weather_fix = 2; /* DYNAMIC by default; explicit OFF is preserved. */
    c->resolution = 60; /* preserve this user's working preset without an XML */
    c->vignette = c->depth_of_field = c->lens_flare = c->motion_blur = 1;
}
static inline int vs_resolution_index(int value) {
    for (int i = 0; i < VS_RESOLUTION_COUNT; ++i)
        if (VS_RESOLUTIONS[i] == value) return i;
    return 8;
}
static inline int vs_resolution_valid(int value) {
    return (value >= 101 && value <= 104) || value == 0 || (value >= 25 && value <= 65 && value % 5 == 0);
}
static inline int vs_lod_index(int value) {
    for (int i = 0; i < VS_LOD_COUNT; ++i) if (VS_LOD_SCALES[i] == value) return i;
    return 0;
}
static inline int vs_lod_valid(int value) {
    return (value >= 101 && value <= 104) || value == 0 || (vs_lod_index(value) != 0);
}
/* 1 = loaded, 0 = absent/unreadable, -1 = incompatible config. Defaults always
 * exist, and a damaged value cannot select a dangerous or arbitrary scale. */
static inline int vs_load(struct vs_config *c) {
    vs_defaults(c);
    FILE *f = fopen(VS_CONFIG_PATH, "r");
    if (!f) return 0;
    char line[160], key[40], tail;
    int value, version = 1, weather_method_version = 1;
    while (fgets(line, sizeof(line), f)) {
        if (sscanf(line, " %39[^= \t]=%d %c", key, &value, &tail) != 2) continue;
        if (!strcmp(key, "version")) version = value;
        else if (!strcmp(key, "weather_method_version")) weather_method_version = value;
        else if (!strcmp(key, "resolution") && vs_resolution_valid(value)) c->resolution = value;
        else if (!strcmp(key, "lod_scale") && vs_lod_valid(value)) c->lod_scale = value;
        else if (!strcmp(key, "weather_fix") && value >= 0 && value <= 2) c->weather_fix = value;
        else if (value == 0 || value == 1) {
            if (!strcmp(key, "vignette")) c->vignette = value;
            else if (!strcmp(key, "depth_of_field")) c->depth_of_field = value;
            else if (!strcmp(key, "lens_flare")) c->lens_flare = value;
            else if (!strcmp(key, "motion_blur")) c->motion_blur = value;
            else if (!strcmp(key, "weather_fix")) c->weather_fix = value;
        }
    }
    fclose(f);
    if (version != 1) { vs_defaults(c); return -1; }
    if (weather_method_version < 2 && c->weather_fix == 1) c->weather_fix = 2;
    return 1;
}
static inline int vs_save(const struct vs_config *c) {
    if (!vs_resolution_valid(c->resolution) || !vs_lod_valid(c->lod_scale) ||
        (unsigned)c->vignette > 1 || (unsigned)c->depth_of_field > 1 ||
        (unsigned)c->lens_flare > 1 || (unsigned)c->motion_blur > 1 || (unsigned)c->weather_fix > 2) return -1;
    char text[224];
    const int n = snprintf(text, sizeof(text),
        "version=1\nweather_method_version=2\nresolution=%d\nvignette=%d\ndepth_of_field=%d\nlens_flare=%d\nmotion_blur=%d\nlod_scale=%d\nweather_fix=%d\n",
        c->resolution, c->vignette, c->depth_of_field, c->lens_flare, c->motion_blur, c->lod_scale, c->weather_fix);
    if (n <= 0 || (size_t)n >= sizeof(text)) return -1;
    const int fd = open(VS_CONFIG_PATH ".tmp", O_WRONLY | O_CREAT | O_TRUNC, 0777);
    if (fd < 0) return -1;
    size_t done = 0;
    while (done < (size_t)n) {
        const ssize_t w = write(fd, text + done, (size_t)n - done);
        if (w < 0 && errno == EINTR) continue;
        if (w <= 0) break;
        done += (size_t)w;
    }
    const int closed = close(fd);
    if (done == (size_t)n && closed == 0 && rename(VS_CONFIG_PATH ".tmp", VS_CONFIG_PATH) == 0) return 0;
    (void)unlink(VS_CONFIG_PATH ".tmp");
    return -1;
}
