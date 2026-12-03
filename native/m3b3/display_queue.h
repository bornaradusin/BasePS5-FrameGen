// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once
#include <stdint.h>

#ifndef FG_LOW_LATENCY_TEST
#define FG_LOW_LATENCY_TEST 0
#endif

/* The experiment admits the next game submission with at most one pending
 * display flip, instead of two, in measured ~60 Hz / one-generated-frame mode.
 * Keep the normal limit for every other mode and failed refresh measurements.
 * This is back-pressure only: it never discards a frame or reuses a busy buffer. */
static inline int64_t fg_display_pending_limit(uint32_t gens, uint64_t vblank_ticks,
                                              uint64_t tsc_hz, int32_t refresh_rc)
{
#if FG_LOW_LATENCY_TEST
    if (gens == 1 && refresh_rc == 0 && vblank_ticks != 0 && tsc_hz >= 65 &&
        vblank_ticks >= tsc_hz / 65 && vblank_ticks <= tsc_hz / 55)
        return 1;
#else
    (void)vblank_ticks;
    (void)tsc_hz;
    (void)refresh_rc;
#endif
    return (int64_t)gens + 1;
}
