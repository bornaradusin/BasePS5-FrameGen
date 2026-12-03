#!/usr/bin/env python3
from pathlib import Path
import subprocess,tempfile,re
m=Path(__file__).resolve().parents[1];s=(m/'post_rcas.inc').read_text()
def fn(name):
 a=re.search(r'^static .*\b'+name+r'\([^;]+?\)\s*\n\{',s,re.M).start();b=s.index('{',a)+1;depth=1
 while depth:depth+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
p=r'''
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <vector>
using VkCommandBuffer=int;
#define G6_FSR3 1
#define FG_PROF(bit) 0u
struct post_push{uint32_t flags,seq,w,h;float sharpness,vibrance,contrast;uint32_t pad;};
static bool g_post_ready=true,g_fg_hdr=false,g_fg_hdr_voted=true,g_fg_copy=false,g_lh_forced=false,g_lh_installed=false;
static bool g_fg_hud_mask=true,g_fg_hud_extra=true,g_fg_hud_always=true;
static int g_post_imgs=3;
static int g_post_set_real_2[3][2]={{200,201},{202,203},{204,205}};
static int g_post_rcas=2,g_post_color=1,g_fg_hdr_votes=0;
static bool g_fg_post_pre=false,g_fsr3_post_pre=false,g_fg_post_sets=true,g_fsr3_post_sets=true;
struct Backend{uint64_t count=8;uint64_t Count(){return count;}} backend;
static Backend *g_backend=&backend;
static uint64_t g_post_slot_count[3]={~0ull,~0ull,~0ull};
static uint64_t g_post_blocks=0,g_post_once_blocks=0,g_post_dispatches=0;
static int g_post_set_real[3]={100,101,102},g_post_set_gen[3][2][2]={},g_post_set_copy[3][2][2]={};
static const unsigned POST_W=3840,POST_H=2160;
enum{POST_P_RCAS,POST_P_COPY};
static std::vector<int> dispatches;
static void post_dispatch(VkCommandBuffer,int,int set,const post_push &){dispatches.push_back(set);}
static uint32_t g_lh_installed_fmt=0;
static void lh_install(bool installed,uint32_t fmt){g_lh_installed=installed;g_lh_installed_fmt=fmt;}
static void lh_clear_overrides(){}static void lh_apply_overrides(){}
'''
record=fn('post_rcas_record')
# Descriptor-override operations are independent of dispatch scheduling; model their existing state explicitly.
record=record.replace('const bool save_inst = g_lh_installed;','const bool save_inst = g_lh_installed;')
print('',end='')
p+=fn('post_wanted')+'\n'+fn('post_constants')+'\n'+fn('post_rcas_once')+'\n'+record+r'''
int main(){
 assert(post_rcas_once(1,10,2,false,true,true)==2);assert((dispatches==std::vector<int>{101,102}));
 dispatches.clear();backend.count=9;
 assert(post_rcas_once(1,11,0,true,false,true)==0);assert((dispatches==std::vector<int>{100}));assert(g_fsr3_post_pre&&!g_fg_post_pre);
 dispatches.clear();backend.count=10;
 assert(post_rcas_once(1,12,1,true,false,false)==1);assert((dispatches==std::vector<int>{100,101}));
 dispatches.clear();assert(post_rcas_once(1,12,1,false,false,true)==-1&&dispatches.empty()); // LSFG/HYBRID
 g_fg_hdr=true;assert(post_rcas_once(1,12,1,true,false,true)==-1);g_fg_hdr=false;
 assert(post_rcas_once(1,12,0,true,false,true)==-1); // mismatched history slot
 assert(post_rcas_record(1,12,1,1,0)==1&&dispatches.size()==3); // existing LSFG 1 generated frame
 dispatches.clear();assert(post_rcas_record(1,12,1,2,0)==1&&dispatches.size()==5);
 dispatches.clear();g_post_imgs=2;
 assert(post_rcas_once(1,12,1,true,false,true)==-1 && dispatches.empty());
 assert(post_rcas_record(1,12,1,1,0)==0 && dispatches.size()==3 && dispatches.back()==202);
 dispatches.clear();assert(post_rcas_record(1,12,1,2,1)==1 && dispatches.size()==5 && dispatches.back()==203);
 dispatches.clear();g_post_rcas=g_post_color=0;
 assert(post_rcas_once(1,12,1,true,false,true)==-1&&post_rcas_record(1,12,1,2,0)==-1&&dispatches.empty());
 puts("Actual post-processing schedule: first/missed history repair, one-pass reuse, LSFG/HYBRID/HDR fallback, slot mismatch and OFF: PASS.");
}
'''
with tempfile.TemporaryDirectory(prefix='fg-post-') as d:
 f=Path(d)/'t.cpp';e=Path(d)/'t';f.write_text(p)
 subprocess.run(['c++','-std=c++17','-O2','-Wall','-Wextra','-Wno-unused-variable','-Wno-unused-function',str(f),'-o',str(e)],check=True);subprocess.run([str(e)],check=True)
