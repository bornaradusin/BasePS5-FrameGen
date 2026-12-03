#!/usr/bin/env python3
"""Run actual refresh validation and live frame-step code with host-owned memory."""
from pathlib import Path
import re, subprocess, tempfile
m=Path(__file__).resolve().parents[1];s=(m/'loop_label_inline.inc').read_text()
def fn(name):
 a=re.search(r'^static .*\b'+name+r'\([^;]+?\)\s*\n\{',s,re.M).start();b=s.index('{',a)+1;depth=1
 while depth:depth+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
p=r'''
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <set>
#include <string>
#include <initializer_list>
static uint32_t step=0;
#define GT_STEP (&step)
#define GT_STEP_RW (&step)
'''+ '\n'.join(l for l in s.splitlines() if l.startswith(('#define GT_STEP_STOCK ','#define GT_STEP_PATCHED ')))+r'''
static bool g_step_ours=false,g_hold2=false;
static uint64_t g_step_writes=0,g_step_restores=0;
enum {MODE_40_120,MODE_60_120,MODE_30_60,MODE_UNLOCKED,MODE_OFF,MODE_OTHER,IT_MODE=0};
static int g_ival[1]={MODE_OFF};
static std::set<std::string> flags;
static bool sw_on(const char *p){return flags.count(p);}
static void flog(const char *,const char *,...){}
static uint64_t period_for(uint32_t gens,uint64_t vb){return (gens+1)*vb;}
''' + fn('refresh_known')+'\n'+fn('live_step')+'\n'+fn('live_period')+r'''
int main(){
 for(double hz:{59.94,60.,119.88,120.,50.,100.})assert(refresh_known(hz)==hz);
 for(double hz:{0.,24.,30.,75.,131.08,239.,300.})assert(refresh_known(hz)==0.);
 assert(refresh_known(119.9)>119.&&refresh_known(60.2)>59.);
 for(int mode:{MODE_40_120,MODE_60_120,MODE_UNLOCKED}){
  step=GT_STEP_STOCK;g_step_ours=false;g_ival[IT_MODE]=mode;live_step();
  assert(step==GT_STEP_PATCHED&&g_step_ours);
  for(int off:{MODE_30_60,MODE_OFF}){
   g_ival[IT_MODE]=off;live_step();assert(step==GT_STEP_STOCK&&!g_step_ours);
  }
 }
 step=GT_STEP_PATCHED;g_step_ours=false;g_ival[IT_MODE]=MODE_OFF;live_step();assert(step==GT_STEP_PATCHED);
 step=0xdeadbeef;g_step_ours=false;g_ival[IT_MODE]=MODE_40_120;live_step();assert(step==0xdeadbeef&&!g_step_ours);
 flags.insert("/data/ps5-lsfg/nolivestep");step=GT_STEP_STOCK;live_step();assert(step==GT_STEP_STOCK);flags.clear();
 g_hold2=true;assert(live_period(1,8333333)==33333332);
 g_hold2=false;assert(live_period(1,16666667)==33333334);
 puts("Production refresh-rate validation and live timing: known/implausible rates, all frame-rate modes, owned-step restoration, foreign-step refusal and 30-to-60 hold at 120 Hz: PASS.");
}
'''
with tempfile.TemporaryDirectory(prefix='fg-live-timing-') as d:
 f=Path(d)/'test.cpp';e=f.with_suffix('');f.write_text(p)
 subprocess.run(['c++','-std=c++17','-O1','-Wall','-Wextra','-Werror',str(f),'-o',str(e)],check=True)
 subprocess.run([str(e)],check=True)
