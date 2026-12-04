#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise the imported production timing/copy code without a console."""
import os
from pathlib import Path
import re
import subprocess
import tempfile

module = Path(__file__).resolve().parents[1]
text = (module / 'loop_label_inline.inc').read_text()


def function(name):
    match = re.search(r'^.*\b' + name + r'\([^;]*?\)\s*\n\{', text, re.M)
    assert match, name
    start = text.index('{', match.start())
    end, depth = start + 1, 1
    while depth:
        depth += (text[end] == '{') - (text[end] == '}')
        end += 1
    return text[match.start():end]


start = text.index('        /* our base-rate lock')
end = text.index('        /* back-pressure from the display:', start)
limiter = text[start:end]
start = text.index('            /* build 12: the hook of seq+1')
end = text.index('            if (TSC_NS(w0, tsc())', start)
missed = text[start:end]
program = r'''
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <immintrin.h>
#include <initializer_list>
#define EV(...) ((void)0)
static uint64_t now_ticks = 0, vb_period = 16666667;
static unsigned vb_count = 0, error_at = 0, late_at = 0, vblank_index = 0;
static bool missed = false;
static uint64_t g_tsc_hz = 1000000000;
static uint64_t tsc() { return now_ticks += 1000; }
#define TSC_NS(a, b) ((b) - (a))
static int32_t sceVideoOutWaitVblank(int32_t h) {
    assert(h == 7);
    ++vb_count;
    vblank_index += 1 + (missed && vb_count % 7 == 0 ? 2 : 0);
    now_ticks = uint64_t(vblank_index) * vb_period + (vb_count == late_at ? 600000 : 0);
    return vb_count == error_at ? -17 : 0;
}
''' + function('fit_slope') + '\n' + function('fit_vblank') + r'''
static uint64_t g_last_flip_tsc = 0, g_loop_start_tsc = 0, g_period_ticks = 33333334;
static uint64_t g_limit_wait_ns = 0, g_limited = 0, g_flip_seq = 0;
static bool g_al_on=false;
static uint32_t al_read_label(){return 0;}
static void antilag_on_flip_entry(uint64_t,uint64_t,uint32_t,uint64_t){}
static void usleep(unsigned us) { now_ticks += uint64_t(us) * 1000; }
static void limit_frame() {
''' + limiter + r'''
}
static uint64_t g_late_blocks = 0;
enum { SLOT_READY = 1, SLOT_MISSED = 3, SLOT_CALLED = 2 };
struct Job { uint64_t seq; };
struct Slot { volatile int state; };
static bool late_block(Job j, Slot &s) {
    for (;;) {
''' + missed + r'''
        return false;
    }
    return true;
}
static uint64_t g_flush_ns = 0, g_ntcopy_ns = 0, g_copies = 0;
''' + function('frame_copy') + r'''
int main() {
    for (uint64_t period : {16666667ull, 16683350ull, 8333333ull, 8341675ull}) {
        vb_period = period;
        for (bool skip : {false,true}) for (unsigned late : {0u, 9u, 120u, 241u}) {
            missed = skip; vblank_index = 0;
            vb_count = error_at = 0; late_at = late; now_ticks = 0;
            int32_t rc = -99;
            const uint64_t fit = fit_vblank(7, 240, &rc);
            assert(rc == 0 && fit > period - 1000 && fit < period + 1000);
        }
    }
    missed = false; vblank_index = 0; vb_count = late_at = 0; error_at = 90;
    int32_t rc = 0;
    assert(fit_vblank(7, 240, &rc) == 0 && rc == -17);
    vb_count = error_at = 0;
    assert(fit_vblank(7, 1, &rc) == 0);
    for (uint64_t period : {33333334ull, 25000000ull}) {
        g_period_ticks = period;
        const uint64_t due = period * 11;
        g_last_flip_tsc = period * 10; now_ticks = due + period / 4;
        limit_frame(); assert(g_last_flip_tsc == due);
        g_last_flip_tsc = period * 10; now_ticks = due + period;
        limit_frame(); assert(g_last_flip_tsc > due && g_last_flip_tsc == now_ticks);
        g_last_flip_tsc = period * 10; now_ticks = due - 5000000;
        const uint64_t limited = g_limited;
        limit_frame(); assert(g_last_flip_tsc == due && g_limited == limited + 1);
    }
    Slot slot{SLOT_READY};
    g_flip_seq = 10;
    assert(!late_block(Job{10}, slot) && slot.state == SLOT_READY);
    g_flip_seq = 11;
    assert(late_block(Job{10}, slot) && slot.state == SLOT_MISSED && g_late_blocks == 1);
    slot.state = SLOT_CALLED;
    assert(late_block(Job{10}, slot) && slot.state == SLOT_CALLED && g_late_blocks == 1);
    puts("Refresh fit (59.94/60/119.88/120 Hz), wake jitter/errors, limiter cadence and late-block CAS: PASS.");
    __builtin_cpu_init();
    if (!__builtin_cpu_supports("avx2") || !__builtin_cpu_supports("clflushopt")) {
        puts("Copy execution: SKIPPED (host needs AVX2 + CLFLUSHOPT; PS5 Zen 2 supports both).");
        return 0;
    }
    for (size_t size : {0u, 1u, 63u, 64u, 127u, 128u, 129u, 256u, 4097u, 65536u}) {
        void *a = nullptr, *b = nullptr;
        assert(posix_memalign(&a, 64, size + 256) == 0 && posix_memalign(&b, 64, size + 256) == 0);
        auto *source = (uint8_t *)a + 64, *dest = (uint8_t *)b + 64;
        for (size_t i = 0; i < size; ++i) source[i] = uint8_t(i * 19 + 7);
        for (bool gpu : {false, true}) {
            memset(b, 0xA5, size + 256);
            frame_copy(dest, source, size, gpu);
            assert(memcmp(dest, source, size) == 0);
            for (size_t i = 0; i < 64; ++i) assert(((uint8_t *)b)[i] == 0xA5);
            for (size_t i = 64 + size; i < size + 256; ++i) assert(((uint8_t *)b)[i] == 0xA5);
        }
        free(a); free(b);
    }
    puts("Production Zen 2 copy: byte equality and boundary guards, CPU/GPU-source paths and tails: PASS.");
}
'''
with tempfile.TemporaryDirectory(prefix='fg-upstream-') as tmp:
    src, exe = Path(tmp) / 'test.cpp', Path(tmp) / 'test'
    src.write_text(program)
    subprocess.run([os.environ.get('CXX', 'c++'), '-std=c++17', '-O2', '-Wall', '-Wextra', '-Werror',
                    str(src), '-o', str(exe)], check=True)
    subprocess.run([str(exe)], check=True)
