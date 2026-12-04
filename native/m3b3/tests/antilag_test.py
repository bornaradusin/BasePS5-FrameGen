#!/usr/bin/env python3
"""Exercise the production pre-input pacer against a deterministic clock."""
from pathlib import Path
import subprocess, tempfile
m = Path(__file__).resolve().parents[1]
s = (m / 'antilag.inc').read_text()
program = r'''
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <set>
#include <string>
#define TSC_NS(a,b) ((b)-(a))
#define NS_TO_TSC(n) (n)
static uint64_t ticks=1000000000, slept=0;
static uint32_t label=0;
static volatile uint32_t *g_label=&label;
static bool g_loop_ready=true,g_stopped=false,disable_during_sleep=false;
static uint64_t g_flip_seq=10,g_last_flip_tsc=0,g_period_ticks=33333333;
static uint64_t tsc(){ticks+=10000;return ticks;}
static void ps5vk_flush_cpu_cache(const void *,unsigned){}
static std::set<std::string> flags;
static bool sw_on(const char *p){return flags.count(p);}
static void flog(const char *,const char *,...){}
static int usleep(unsigned);
''' + s + r'''
static int usleep(unsigned us){slept+=uint64_t(us)*1000;ticks+=uint64_t(us)*1000;
 if(disable_during_sleep)g_al_on=false;
 return 0;}
static void reset(){
 g_al_on=false;g_al_prev_on=false;g_al_last_wake=g_al_prev_enter=0;
 g_al_extra_margin_ns=0;g_al_ft_ewma_ns=33333333;g_al_ren_cpu_ns=13000000;
 g_al_last_gpu_seq=0;g_al_last_gpu_tsc=0;g_al_gpu_dt_ns=33333333;
 g_al_last_enter_tsc=0;g_al_slept_frame=false;g_al_gpu_bound_sleep=false;
 g_loop_ready=true;g_stopped=false;disable_during_sleep=false;slept=0;flags.clear();
 ticks=1000000000;label=9;g_flip_seq=10;g_period_ticks=33333333;g_last_flip_tsc=ticks;
}
int main(){
 reset();antilag_poll();assert(!g_al_on);antilag_on_pad_pre(1,false);assert(!slept);
 flags.insert("/data/ps5-lsfg/antilag");antilag_poll();assert(g_al_on);
 ticks+=10000000;g_last_flip_tsc=ticks;antilag_on_pad_pre(1,false);
 assert(slept>0&&g_al_last_sleep_us<=18050); // capped, including mock-clock polling overhead
 uint64_t before=ticks;antilag_on_pad_pre(1,false);assert(ticks-before<100000); // duplicate pad read
 reset();flags.insert("/data/ps5-lsfg/antilag");antilag_poll();
 antilag_on_pad_pre(1,true);assert(!slept); // menu open never paces
 g_loop_ready=false;antilag_on_pad_pre(1,false);assert(!slept);
 g_loop_ready=true;g_stopped=true;antilag_on_pad_pre(1,false);assert(!slept);
 reset();flags.insert("/data/ps5-lsfg/antilag");antilag_poll();disable_during_sleep=true;
 antilag_on_pad_pre(1,false);assert(!g_al_on&&g_al_last_sleep_us<18050);
 reset();flags.insert("/data/ps5-lsfg/antilag");antilag_poll();
 g_al_extra_margin_ns=6000000;flags.clear();antilag_poll();assert(!g_al_on&&!g_al_extra_margin_ns);
 reset();antilag_on_gpu_done(1,ticks);antilag_on_gpu_done(2,ticks+33333333);
 assert(g_al_last_gpu_seq==2&&g_al_gpu_dt_ns>=33000000&&g_al_gpu_dt_ns<=34000000);
 puts("Production Anti-Lag: OFF default, live enable/disable, bounded pacing, duplicate reads, menu/stopped bypass and GPU timing: PASS.");
}
'''
with tempfile.TemporaryDirectory(prefix='fg-antilag-') as d:
    src=Path(d)/'test.cpp';exe=Path(d)/'test';src.write_text(program)
    subprocess.run(['c++','-std=c++17','-O1','-Wall','-Wextra','-Wno-unused-function',str(src),'-o',str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
