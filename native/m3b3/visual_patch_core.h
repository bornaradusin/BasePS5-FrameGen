// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once
#include <stddef.h>
#include "visual_patch_data.h"

typedef int (*vp_read_fn)(void *, uint32_t, void *, size_t);
typedef int (*vp_write_fn)(void *, uint32_t, const void *, size_t);
enum vp_result { VP_UNCHANGED, VP_APPLIED, VP_REFUSED, VP_IO_ERROR, VP_WRITE_ERROR, VP_ROLLBACK_ERROR };

/* Check the known surrounding instructions, excluding only the replaceable site. */
static inline int vp_context_ok(void *ctx, vp_read_fn read_mem, const struct vp_site *site,
                                const uint8_t expected[64]) {
    uint8_t current[64];
    if (read_mem(ctx, site->rva - 32u, current, sizeof(current)) != 0) return 0;
    return !memcmp(current, expected, 32) &&
        !memcmp(current + 32 + site->len, expected + 32 + site->len, 32 - site->len);
}

/* Call only with the game stopped. Preflight every site before any write, accept
 * only the documented originals/variants, verify readback, and roll back this
 * feature's entire transaction on a failed or partial write. */
static inline enum vp_result vp_apply_group(void *ctx, vp_read_fn read_mem, vp_write_fn write_mem,
        const struct vp_site *sites, const uint8_t *const *targets, size_t count) {
    uint8_t before[3][64], check[64];
    int changed[3] = {0, 0, 0}, any = 0;
    if (!count || count > 3) return VP_REFUSED;
    for (size_t i = 0; i < count; ++i) {
        const struct vp_site *s = &sites[i];
        if (!s->len || s->len > sizeof(check) || !vp_known(s, targets[i])) return VP_REFUSED;
        if (read_mem(ctx, s->rva, before[i], s->len) != 0) return VP_IO_ERROR;
        if (!vp_known(s, before[i])) return VP_REFUSED;
        any |= changed[i] = memcmp(before[i], targets[i], s->len) != 0;
    }
    if (!any) return VP_UNCHANGED;
    for (size_t i = 0; i < count; ++i) {
        const struct vp_site *s = &sites[i];
        if (!changed[i]) continue;
        if (write_mem(ctx, s->rva, targets[i], s->len) == 0 &&
            read_mem(ctx, s->rva, check, s->len) == 0 && !memcmp(check, targets[i], s->len)) continue;
        int restored = 1;
        for (size_t j = 0; j <= i; ++j) {
            const struct vp_site *old = &sites[j];
            if (changed[j] && (write_mem(ctx, old->rva, before[j], old->len) != 0 ||
                read_mem(ctx, old->rva, check, old->len) != 0 || memcmp(check, before[j], old->len))) restored = 0;
        }
        return restored ? VP_WRITE_ERROR : VP_ROLLBACK_ERROR;
    }
    return VP_APPLIED;
}
