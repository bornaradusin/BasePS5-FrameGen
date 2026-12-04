#!/usr/bin/env python3
"""Exercise the production live-upscaler state machine with mapped host fixtures."""
from pathlib import Path
import re, subprocess, tempfile
m=Path(__file__).resolve().parents[1]
s=(m/'upscale_live.inc').read_text()
mapping={'UL_SLOT10':'(uintptr_t(&slot10))','UL_SLOT10_ORIG':'(uintptr_t(&original))',
 'UL_RESET_PENDING':'(uintptr_t(&pending_reset))','UL_IN_RESET':'(uintptr_t(&::in_reset))',
 'UL_RENDERER_UP':'(uintptr_t(&renderer_up))','UL_KIND_NOW':'(uintptr_t(&mock_kind))',
 'UL_G_RENDER':'(uintptr_t(render_size))','UL_G_POST':'(uintptr_t(post_size))'}
for k,v in mapping.items():s=re.sub(r'^#define '+k+r' .*$', '#define '+k+' '+v,s,flags=re.M)
p=r'''
#include <cassert>
#include <cstdint>
#include <cstddef>
#include <cstring>
#include <cstdio>
#include <set>
#include <string>
#include <initializer_list>
alignas(16) static uint8_t object[256];
static uint64_t slot10,mock_active,g_mv_calls=0,ticks=0;
static uint8_t pending_reset=0,in_reset=0,renderer_up=1;
static uint32_t mock_kind=6,render_size[2]={},post_size[2]={},boot_scale,boot_post;
#define MV_OBJ_FALLBACK (uintptr_t(object))
#define MV_ACTIVE_ADDR (uintptr_t(&mock_active))
static bool mv_plausible(uint64_t a){return a>=uintptr_t(object)&&a<uintptr_t(object)+sizeof(object);}
static uint64_t mv_ld(uint64_t,uint64_t){return 0;}
static void mv_desc_size(uint32_t,uint32_t,uint32_t *w,uint32_t *h){*w=*h=0;}
static std::set<std::string> flags;
static bool sw_on(const char *p){return flags.count(p);}
static void sw_set(const char *p,bool on){if(on)flags.insert(p);else flags.erase(p);}
static void flog(const char *,const char *,...){}
static int protections=0,fail_protect=0;
static int mprotect(void *,size_t,int){return ++protections==fail_protect?-1:0;}
static uint64_t tsc(){return ++ticks;}
#define TSC_NS(a,b) ((b)-(a))
#define NS_TO_TSC(n) (n)
static void original(uint64_t self){
 memcpy((void *)(self+0x90),&boot_scale,4);memcpy((void *)(self+0x94),&boot_post,4);
}
''' + s + r'''
static uint32_t bits(float f){uint32_t b;memcpy(&b,&f,4);return b;}
static void finish_reset(){
 assert(pending_reset);in_reset=1;ul_slot10_hook(uintptr_t(object));in_reset=0;pending_reset=0;ul_poll();
}
int main(){
 for(uint32_t h:{1440u,1296u,1260u,1188u,1116u,1080u,960u,720u,540u}){
  flags.clear();g_ul_ready=g_ul_on=g_ul_stuck=false;g_ul_removing=g_ul_req_open=false;
  g_ul_mode=g_ul_applied=UL_KEEP;g_ul_tries=0;pending_reset=in_reset=0;renderer_up=1;
  boot_scale=boot_post=bits(float(h)/2160.f);original(uintptr_t(object));
  memcpy(object+0x48,&h,4);mock_active=uintptr_t(object);slot10=uintptr_t(&original);
  ul_install();assert(g_ul_ready&&!g_ul_on&&slot10==uintptr_t(&original));
  sw_set(UL_FLAG_TAA,true);sw_set(UL_FLAG_720,true);ul_poll();assert(g_ul_on);
  // The pending choice does not affect a size query before the game's reset.
  ul_slot10_hook(uintptr_t(object));assert(ul_ld32(uintptr_t(object),0x90)==boot_scale);
  assert(g_ul_applied==UL_KEEP&&pending_reset);
  finish_reset();assert(g_ul_applied==UL_720);
  assert(ul_ld32(uintptr_t(object),0x90)==(h>=720?UL_RENDER_BITS[UL_720]:boot_scale));
  // OFF first restores the launch-sized images, then restores the original vtable pointer.
  sw_set(UL_FLAG_TAA,false);ul_poll();assert(g_ul_on&&pending_reset);
  finish_reset();assert(!g_ul_on&&g_ul_applied==UL_KEEP&&slot10==uintptr_t(&original));
  // No write over another mod's vtable pointer.
  slot10=77;assert(!ul_vt_write(uintptr_t(&original),66)&&slot10==77);
 }
 // A renderer that cannot accept a reset is left alone.
 pending_reset=0;renderer_up=0;assert(!ul_request_reset("test",false)&&!pending_reset);renderer_up=1;
 // A failed writable-page request leaves the original slot untouched.
 slot10=uintptr_t(&original);fail_protect=protections+1;
 assert(!ul_vt_write(slot10,55)&&slot10==uintptr_t(&original));fail_protect=0;
 // Repeated resets that do not execute the hook are bounded; the lower-size hook remains until next launch.
 flags.clear();sw_set(UL_FLAG_TAA,true);sw_set(UL_FLAG_720,true);slot10=uintptr_t(&ul_slot10_hook);
 g_ul_ready=g_ul_on=true;g_ul_stuck=false;g_ul_removing=g_ul_req_open=false;
 g_ul_mode=g_ul_applied=UL_720;g_ul_tries=0;sw_set(UL_FLAG_TAA,false);
 for(int i=0;i<UL_MAX_TRIES+UL_SLOW_TRIES+2;++i){ticks+=UL_SLOW_NS+1;ul_poll();pending_reset=0;}
 assert(g_ul_stuck&&g_ul_on&&g_ul_tries==UL_MAX_TRIES+UL_SLOW_TRIES+1&&slot10==uintptr_t(&ul_slot10_hook));
 // A later game reset recovers OFF even after retries were exhausted.
 in_reset=1;ul_slot10_hook(uintptr_t(object));in_reset=0;ul_poll();
 assert(!g_ul_on&&!g_ul_stuck&&slot10==uintptr_t(&original));
 // Canonicalise 4K's implicit 1080p render so it does not request redundant resets.
 flags.clear();g_ul_out_ok=true;sw_set(UL_FLAG_OUT4K,true);
 assert(ul_switch_mode()==(UL_OUT4K|UL_1080));
 assert(g_ul_resets_done>0);
 puts("Production live upscaler: nine launch sizes, reset-only size changes, native restoration, foreign pointer/protection refusal and bounded failed reset: PASS.");
}
'''
with tempfile.TemporaryDirectory(prefix='fg-upscale-') as d:
 f=Path(d)/'test.cpp';e=f.with_suffix('');f.write_text(p)
 subprocess.run(['c++','-std=c++17','-O1','-Wall','-Wextra','-Wno-unused-function','-Wno-unused-variable',str(f),'-o',str(e)],check=True)
 subprocess.run([str(e)],check=True)
