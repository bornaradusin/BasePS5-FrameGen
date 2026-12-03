#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise the real hook back-pressure block with a simulated display queue."""
import os
from pathlib import Path
import subprocess
import tempfile

module = Path(__file__).resolve().parents[1]
loop = (module / "loop_label_inline.inc").read_text()
start = loop.index("        /* back-pressure from the display:")
end = loop.index("        /* the gate:", start)
block = loop[start:end]
program = r'''
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <vector>
#include "display_queue.h"
#define G6_FSR3 1
static bool g_fsr3_on=false;
static uint32_t g_gens = 1;
static uint64_t g_vblank_ticks = 1000000000ull / 60, g_tsc_hz = 1000000000ull;
static int32_t g_refresh_rc = 0;
static uint64_t g_bp_waits = 0, g_bp_wait_ns = 0, now_ns = 0;
static std::vector<int64_t> pending;
static unsigned polls = 0, sleeps = 0;
static int64_t vo_pending(int32_t handle) {
    assert(handle == 7 && !pending.empty());
    const unsigned i = polls++;
    return pending[i < pending.size() ? i : pending.size() - 1];
}
static uint64_t tsc() { return now_ns; }
#define TSC_NS(a, b) ((b) - (a))
static void usleep(unsigned us) { assert(us == 500); ++sleeps; now_ns += us * 1000ull; }
static void run_hook_wait() {
    const uint64_t b = 7;
''' + block + r'''
}
static void scenario(std::vector<int64_t> queue, unsigned expected_sleeps) {
    pending = queue; polls = sleeps = 0; now_ns = g_bp_waits = g_bp_wait_ns = 0;
    run_hook_wait();
    assert(sleeps == expected_sleeps);
    assert(polls == sleeps + 1);
    assert(g_bp_waits == (sleeps ? 1u : 0u));
    assert(g_bp_wait_ns == sleeps * 500000ull);
}
int main() {
    // Unknown/failed refresh and alternate modes retain the normal queue limits.
    assert(fg_display_pending_limit(1, 0, g_tsc_hz, 0) == 2);
    assert(fg_display_pending_limit(1, g_vblank_ticks, g_tsc_hz, -1) == 2);
    assert(fg_display_pending_limit(1, g_vblank_ticks, 0, 0) == 2);
    assert(fg_display_pending_limit(0, g_vblank_ticks, g_tsc_hz, 0) == 1);
    assert(fg_display_pending_limit(2, g_tsc_hz / 120, g_tsc_hz, 0) == 3);
    assert(fg_display_pending_limit(1, g_tsc_hz / 120, g_tsc_hz, 0) == 2);
    for (unsigned hz : {24u, 30u, 50u, 75u, 90u, 100u, 120u, 144u, 240u})
        assert(fg_display_pending_limit(1, g_tsc_hz / hz, g_tsc_hz, 0) == 2);
    for (unsigned hz : {55u, 56u, 59u, 60u, 64u, 65u})
        assert(fg_display_pending_limit(1, g_tsc_hz / hz, g_tsc_hz, 0) == (FG_LOW_LATENCY_TEST ? 1 : 2));
    assert(fg_display_pending_limit(1, 16683350, g_tsc_hz, 0) == (FG_LOW_LATENCY_TEST ? 1 : 2)); // 59.94 Hz
    // Exercise actual production waits, including draining, errors and bounded stalls.
    scenario({0}, 0);
    scenario({1}, 0);
    scenario({2, 1}, FG_LOW_LATENCY_TEST ? 1 : 0);
    scenario({4, 3, 2, 1, 0}, FG_LOW_LATENCY_TEST ? 3 : 2);
    scenario({4}, 200); // Original 100 ms bound, never an unbounded wait.
    scenario({-1}, 0); // Failed status query never blocks the game.
    scenario({3, -1}, 1);
    g_refresh_rc = -1;
    scenario({2}, 0);
    g_refresh_rc = 0; g_gens = 2; g_vblank_ticks = g_tsc_hz / 120;
    scenario({3}, 0);
    scenario({4, 3}, 1);
    g_fsr3_on=true;g_gens=1;g_vblank_ticks=g_tsc_hz/60;
    scenario({2,1},FG_LOW_LATENCY_TEST?1:0);
    scenario({2,1},1); // Upstream FSR3 recovery; our low-latency build already holds at one.
    g_vblank_ticks=g_tsc_hz/120;
    scenario({2},0);scenario({2},0); // No inadvertent 120-Hz threshold reduction.
    puts(FG_LOW_LATENCY_TEST ? "60 Hz test queue: PASS; other modes/error handling/bounded waits preserved."
                             : "Default queue: PASS; baseline thresholds/waits preserved.");
}
'''
with tempfile.TemporaryDirectory(prefix="fg-queue-") as temp:
    src = Path(temp) / "test.cpp"
    src.write_text(program)
    for enabled in (0, 1):
        exe = Path(temp) / f"test-{enabled}"
        subprocess.run([os.environ.get("CXX", "c++"), "-std=c++17", "-O2", "-Wall", "-Wextra", "-Werror",
                        f"-DFG_LOW_LATENCY_TEST={enabled}", "-I" + str(module), str(src), "-o", str(exe)], check=True)
        subprocess.run([str(exe)], check=True)
