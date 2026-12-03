#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Compile the actual hook functions with host process and memory mocks."""
from pathlib import Path
import subprocess, tempfile
root = Path(__file__).resolve().parents[2]
one = (root/'one/ps5fg.c').read_text()
mv = (root/'m3b3/mvview.inc').read_text()
def function(text, name):
    marker = text.index(name+'(')
    a = text.rfind('\n', 0, marker)+1
    b = text.index('{', marker)
    depth, i = 1, b+1
    while depth:
        depth += (text[i]=='{')-(text[i]=='}')
        i += 1
    return text[a:i]

program = r'''
#include <cassert>
#include <cstdint>
#include <cstring>
#include <cstdarg>
#include <cstdio>
#include <csignal>
#include <map>
#include <string>
#include <sys/types.h>
#define kill mock_kill
static std::map<uintptr_t,uint8_t> mem;
static int stopped=0,stop_calls=0,resumes=0,writes=0,fail_call=0,fail_rollback=0;
static bool stop_denied=false,stop_delayed=false,read_denied=false,world=true;
static std::string logs;
static void out(const char *fmt,...) {
 char b[512];va_list ap;va_start(ap,fmt);vsnprintf(b,sizeof(b),fmt,ap);va_end(ap);logs+=b;
}
static void put(uintptr_t a,const void *p,size_t n) {auto b=(const uint8_t*)p;for(size_t i=0;i<n;++i)mem[a+i]=b[i];}
static void put64(uintptr_t a,uint64_t v){put(a,&v,8);}
static uint64_t get64(uintptr_t a){uint64_t v=0;for(size_t i=0;i<8;++i)v|=uint64_t(mem[a+i])<<(i*8);return v;}
static int rd(pid_t,uintptr_t a,void *dst,size_t n){
 if(read_denied)return -1;
 auto b=(uint8_t*)dst;
 for(size_t i=0;i<n;++i){auto it=mem.find(a+i);if(it==mem.end())return -1;b[i]=it->second;}return 0;
}
static int wr(pid_t,uintptr_t a,const void *src,size_t n){
 ++writes;
 if(writes==fail_call||writes==fail_rollback){put(a,src,n/2);return -1;}
 put(a,src,n);return 0;
}
static int kill(pid_t,int sig){
 if(sig==SIGSTOP){++stop_calls;if(stop_denied)return -1;if(!stop_delayed)stopped=1;}
 else {assert(sig==SIGCONT);++resumes;stopped=0;}return 0;
}
static int proc_stopped(pid_t){return stopped;}
#define VA_APPLY_SLOT 0x100u
#define VA_APPLY_SLOT_PSSR 0x110u
#define VA_APPLY_ORIG 0x200u
#define VA_APPLY_ORIG_PSSR 0x300u
#define VA_STUB 0x400u
#define VA_STUB_PSSR 0x420u
#define VA_COUNT 0x500u
#define STUB_LEN 21u
#define WORLD_SAMPLE_MS 50
#define WORLD_MIN_CALLS 1
#define WORLD_SAMPLES 2
#define WORLD_MAX_S 1
static constexpr uintptr_t base=0x10000000u;
static void sleep_ms(int n){
 if(world&&n==25&&(get64(base+VA_APPLY_SLOT)==base+VA_STUB||get64(base+VA_APPLY_SLOT_PSSR)==base+VA_STUB_PSSR))
  put64(base+VA_COUNT,get64(base+VA_COUNT)+1);
}
static void poll_alloc_log(pid_t,uintptr_t){}
static void watch_registrations(pid_t,uintptr_t,const char*){}
''' + function(one,'set_ptrs')+'\n'+function(one,'install_count_stub')+'\n'+function(one,'wait_for_world') + r'''
static void reset(){
 mem.clear();stopped=stop_calls=resumes=writes=fail_call=fail_rollback=0;
 stop_denied=stop_delayed=read_denied=false;world=true;logs.clear();
}
static void world_fixture(){
 reset();put64(base+VA_APPLY_SLOT,base+VA_APPLY_ORIG);put64(base+VA_APPLY_SLOT_PSSR,base+VA_APPLY_ORIG_PSSR);
 for(uintptr_t a: {base+VA_STUB,base+VA_STUB_PSSR})for(size_t i=0;i<STUB_LEN;++i)mem[a+i]=0xcc;
}
int main(){
 const uintptr_t at[2]={0x1000,0x2000};
 const uint64_t orig[2]={0xabcdef1234567890ull,0x1122334455667788ull},to[2]={0x9988776655443322ull,0xfedcba9876543210ull};
 auto fixture=[&](){reset();put64(at[0],orig[0]);put64(at[1],orig[1]);};
 fixture();assert(set_ptrs(42,2,at,to,orig)==0);assert(get64(at[0])==to[0]&&get64(at[1])==to[1]&&stop_calls==1&&resumes==1);
 fixture();stop_denied=true;assert(set_ptrs(42,2,at,to,orig)==-1&&!writes&&!resumes);
 fixture();stop_delayed=true;assert(set_ptrs(42,2,at,to,orig)==-1&&!writes&&resumes==1);
 fixture();put64(at[1],777);assert(set_ptrs(42,2,at,to,orig)==-1&&!writes&&get64(at[1])==777);
 fixture();read_denied=true;assert(set_ptrs(42,2,at,to,orig)==-1&&!writes);
 for(int bad: {1,2}){
  fixture();auto before=mem;fail_call=bad;
  assert(set_ptrs(42,2,at,to,orig)==-1&&mem==before&&resumes==1);
 }
 fixture();fail_call=2;fail_rollback=3;assert(set_ptrs(42,2,at,to,orig)==-2&&logs.find("rollback incomplete")!=std::string::npos);
 fixture();fail_call=1;assert(set_ptrs(42,2,at,to,nullptr)==-1&&writes==2&&get64(at[1])==to[1]);
 fixture();assert(set_ptrs(42,0,at,to,orig)==-1&&set_ptrs(42,3,at,to,orig)==-1&&!stop_calls);
 world_fixture();assert(wait_for_world(42,base)==1);assert(get64(base+VA_APPLY_SLOT)==base+VA_APPLY_ORIG&&get64(base+VA_APPLY_SLOT_PSSR)==base+VA_APPLY_ORIG_PSSR);
 for(uintptr_t a: {base+VA_STUB,base+VA_STUB_PSSR}){
  assert(mem[a]==0xf0&&mem[a+8]==0x49&&mem[a+9]==0xbb&&mem[a+20]==0xe3);
  int32_t rel;assert(rd(42,a+4,&rel,4)==0);assert(uintptr_t(int64_t(a+8)+rel)==base+VA_COUNT);
 }
 world_fixture();world=false;assert(wait_for_world(42,base)==0);assert(get64(base+VA_APPLY_SLOT)==base+VA_APPLY_ORIG&&get64(base+VA_APPLY_SLOT_PSSR)==base+VA_APPLY_ORIG_PSSR);
 world_fixture();put64(base+VA_APPLY_SLOT,123);assert(wait_for_world(42,base)==1&&get64(base+VA_APPLY_SLOT)==123);
 world_fixture();put64(base+VA_APPLY_SLOT_PSSR,123);assert(wait_for_world(42,base)==1&&get64(base+VA_APPLY_SLOT_PSSR)==123);
 world_fixture();put64(base+VA_APPLY_SLOT,123);put64(base+VA_APPLY_SLOT_PSSR,456);assert(wait_for_world(42,base)==0&&get64(base+VA_APPLY_SLOT)==123&&get64(base+VA_APPLY_SLOT_PSSR)==456);
 world_fixture();mem[base+VA_STUB+1]=0x90;assert(wait_for_world(42,base)==0&&!stop_calls);
 world_fixture();stop_delayed=true;assert(wait_for_world(42,base)==0&&get64(base+VA_APPLY_SLOT)==base+VA_APPLY_ORIG);
 puts("Real hook transaction/world-wait: stop gating, preflight, partial-write rollback, fallback/PSSR, timeout restoration: PASS.");
}
'''
module = r'''
#include <cassert>
#include <cstdint>
#include <cstddef>
#include <initializer_list>
#include <cstdio>
static uint64_t active_cell=0,fbslot=0,pslot=0,obj=0,g_mv_orig=0;
static bool g_mv_pssr=false;
static int protect_calls=0,fail_protect=0;
#define MV_ACTIVE_ADDR (uintptr_t(&active_cell))
#define MV_VT_FALLBACK 0x11110000ull
#define MV_VT_PSSR 0x22220000ull
#define MV_APPLY_SLOT (uintptr_t(&fbslot))
#define MV_APPLY_SLOT_PSSR (uintptr_t(&pslot))
#define MV_APPLY_ORIG 0x33330000ull
#define MV_APPLY_ORIG_PSSR 0x44440000ull
static void flog(const char *,const char *,...){}
static uint64_t mv_apply_hook(){return 0;}
static int mprotect(void *,size_t,int){return ++protect_calls==fail_protect?-1:0;}
''' + function(mv,'mv_plausible')+'\n'+function(mv,'mv_install_hook') + r'''
static void reset(){active_cell=uintptr_t(&obj);obj=MV_VT_FALLBACK;fbslot=MV_APPLY_ORIG;pslot=MV_APPLY_ORIG_PSSR;g_mv_orig=0;protect_calls=fail_protect=0;}
int main(){
 reset();assert(mv_install_hook()&&fbslot==uintptr_t(&mv_apply_hook)&&pslot==MV_APPLY_ORIG_PSSR&&g_mv_orig==MV_APPLY_ORIG&&protect_calls==2);
 reset();obj=MV_VT_PSSR;assert(mv_install_hook()&&pslot==uintptr_t(&mv_apply_hook)&&fbslot==MV_APPLY_ORIG&&g_mv_orig==MV_APPLY_ORIG_PSSR);
 for(uint64_t a: {uint64_t(0),uint64_t(7),uint64_t(0xffffffffffffffffull)}){reset();active_cell=a;assert(!mv_install_hook()&&!protect_calls&&fbslot==MV_APPLY_ORIG);}
 reset();obj=0x5555;assert(!mv_install_hook()&&!protect_calls);
 reset();fbslot=777;assert(!mv_install_hook()&&!protect_calls&&fbslot==777);
 reset();obj=MV_VT_PSSR;pslot=777;assert(!mv_install_hook()&&!protect_calls&&pslot==777);
 reset();fail_protect=1;assert(!mv_install_hook()&&fbslot==MV_APPLY_ORIG);
 puts("Real module hook: active-upscaler validation, unknown-pointer refusal, original-slot checks and protection failure: PASS.");
}
'''
with tempfile.TemporaryDirectory(prefix='hook-reliability-') as d:
    for name,text in [('transaction',program),('module',module)]:
        p=Path(d)/(name+'.cpp');p.write_text(text);exe=p.with_suffix('')
        subprocess.run(['c++','-std=c++17','-O1','-g','-Wall','-Wextra','-Werror',str(p),'-o',str(exe)],check=True)
        subprocess.run([str(exe)],check=True)
