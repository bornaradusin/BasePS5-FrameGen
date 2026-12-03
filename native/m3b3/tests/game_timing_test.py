#!/usr/bin/env python3
from pathlib import Path
import subprocess,tempfile,re
m=Path(__file__).resolve().parents[1];t=(m/'loop_label_inline.inc').read_text()
a=t.index('#define GT_STEP ');b=t.index('/* a screen refreshes',a);code=t[a:b]
code=re.sub(r'#define GT_STEP .*', '#define GT_STEP (&step)',code,count=1)
program=r'''
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <set>
#include <string>
static uint32_t step;
static uint64_t g_tsc_hz=1000000000;
static std::set<std::string> flags;
static bool sw_on(const char *p){return flags.count(p);}
'''+code+r'''
int main(){
 const uint64_t hz60=16666667,hz120=8333333,hz119=8341675;
 step=GT_STEP_STOCK;game_fps_read();assert(g_game_fps==30);
 assert(period_for(0,hz60)==hz60*2&&period_for(1,hz60)==hz60*2);
 assert(period_for(0,hz120)==hz120*4&&period_for(2,hz120)==hz120*4);
 step=GT_STEP_PATCHED;flags.insert("/data/ps5-lsfg/patch-fps-40");game_fps_read();assert(g_game_fps==40);
 assert(period_for(0,hz120)==hz120*3&&period_for(2,hz120)==hz120*3);
 assert(period_for(0,hz119)==hz119*3&&period_for(2,hz119)==hz119*3);
 flags.clear();flags.insert("/data/ps5-lsfg/patch-120hz");game_fps_read();assert(g_game_fps==40);
 flags.insert("/data/ps5-lsfg/patch-fps-full");game_fps_read();assert(!g_game_fps);
 assert(period_for(0,hz120)==hz120&&period_for(1,hz120)==hz120*2);
 flags.clear();game_fps_read();assert(!g_game_fps);
 puts("Actual game-speed safeguards: stock 30fps, 40 lock/119.88Hz, generator OFF and unlocked/full-rate cases: PASS.");
}
'''
with tempfile.TemporaryDirectory(prefix='fg-timing-') as d:
 p=Path(d)/'t.cpp';e=Path(d)/'t';p.write_text(program)
 subprocess.run(['c++','-std=c++17','-Wall','-Wextra','-Werror',str(p),'-o',str(e)],check=True);subprocess.run([str(e)],check=True)
