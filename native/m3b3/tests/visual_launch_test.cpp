// SPDX-License-Identifier: GPL-3.0-or-later
#include <cassert>
#include <cstdio>
#include <cstring>
#include <cstdint>
#include <cstdarg>
#include <string>
#include <map>
#include <sys/types.h>
#include "../visual_patch_core.h"
static std::map<uint32_t,uint8_t> memory;
static constexpr uintptr_t base_address=0x100000000ull;
static int stopped=1,writes=0,fail_write=0;
static std::string log_text;
static const struct {uint32_t va,len;} FP_REGIONS[]={{0x1000,16},{0x2000,16}};
static uint64_t expected_hash;
#define FP_HASH expected_hash
static int rd(pid_t,uintptr_t a,void *data,size_t n) {
 auto *p=(uint8_t*)data;
 for(size_t i=0;i<n;++i){auto it=memory.find(uint32_t(a-base_address+i));if(it==memory.end())return -1;p[i]=it->second;}
 return 0;
}
static int wr(pid_t,uintptr_t a,const void *data,size_t n) {
 ++writes;assert(n<=64);const auto *p=(const uint8_t*)data;
 if(writes==fail_write){for(size_t i=0;i<n/2;++i)memory[uint32_t(a-base_address+i)]=p[i];return -1;}
 for(size_t i=0;i<n;++i)memory[uint32_t(a-base_address+i)]=p[i];
 return 0;
}
static int proc_stopped(pid_t){return stopped;}
static void out(const char *fmt,...) {
 char b[512];va_list ap;va_start(ap,fmt);vsnprintf(b,sizeof(b),fmt,ap);va_end(ap);log_text+=b;
}
#include "../../one/visual_patches.inc"
static void put(uint32_t a,const uint8_t *b,size_t n){for(size_t i=0;i<n;++i)memory[a+i]=b[i];}
static void fixture() {
 memory.clear();writes=0;fail_write=0;log_text.clear();stopped=1;expected_hash=0xcbf29ce484222325ull;
 for(auto reg:FP_REGIONS)for(uint32_t i=0;i<reg.len;++i){const uint8_t v=(i*17+reg.va/16)&255;memory[reg.va+i]=v;expected_hash=(expected_hash^v)*0x100000001b3ull;}
 put(vp_resolution[0].rva-32,vp_taa_context,64);put(vp_resolution[1].rva-32,vp_pssr_context,64);
 put(vp_draw_distance[0].rva-32,vp_lod_context,64);
 for(auto s:vp_vignette)put(s.rva,s.orig,s.len);
 for(auto s:vp_dof)put(s.rva,s.orig,s.len);
 for(auto s:vp_flare)put(s.rva,s.orig,s.len);
 for(auto s:vp_weather)put(s.rva,s.orig,s.len);
 for(auto s:vp_dynamic_weather)put(s.rva,s.orig,s.len);
}
static void match(const vp_site &site,const uint8_t *target){uint8_t b[64];assert(rd(1,base_address+site.rva,b,site.len)==0 && !memcmp(b,target,site.len));}
int main() {
 vs_config cfg={60,0,0,0,0,75,1};fixture();stopped=0;
 one_patch_visuals(1,base_address,&cfg);assert(!writes && log_text.find("SKIPPED")!=std::string::npos);
 fixture();memory[FP_REGIONS[0].va]^=1;
 one_patch_visuals(1,base_address,&cfg);assert(!writes && log_text.find("fingerprint")!=std::string::npos);
 fixture();memory.erase(FP_REGIONS[1].va);
 one_patch_visuals(1,base_address,&cfg);assert(!writes);
 fixture();one_patch_visuals(1,base_address,&cfg);assert(writes==12);
 uint8_t taa[21],pssr[11],lod[16];vp_resolution_bytes(60,taa,pssr);vp_lod_bytes(75,lod);
 match(vp_resolution[0],taa);match(vp_resolution[1],pssr);match(vp_draw_distance[0],lod);
 for(auto s:vp_vignette)match(s,s.disabled);
 for(auto s:vp_dof)match(s,s.disabled);
 for(auto s:vp_flare)match(s,s.disabled);
 for(auto s:vp_weather)match(s,s.disabled);
 const int first=writes;one_patch_visuals(1,base_address,&cfg);assert(writes==first);
 cfg={0,1,1,1,1,0,0};one_patch_visuals(1,base_address,&cfg);assert(writes==first+12);
 for(auto s:vp_resolution)match(s,s.orig);
 for(auto s:vp_vignette)match(s,s.orig);
 for(auto s:vp_dof)match(s,s.orig);
 for(auto s:vp_flare)match(s,s.orig);
 for(auto s:vp_draw_distance)match(s,s.orig);
 for(auto s:vp_weather)match(s,s.orig);
 cfg={0,1,1,1,1,0,1};fixture();auto original=memory;fail_write=2;
 one_patch_visuals(1,base_address,&cfg);assert(memory==original&&log_text.find("original bytes restored")!=std::string::npos);
 fixture();memory[vp_weather[0].rva]=0xcc;original=memory;
 one_patch_visuals(1,base_address,&cfg);assert(memory==original&&!writes&&log_text.find("unrecognised")!=std::string::npos);
 // The two weather methods replace one another and OFF restores both.
 fixture();cfg={0,1,1,1,1,0,1};one_patch_visuals(1,base_address,&cfg);
 cfg.weather_fix=2;one_patch_visuals(1,base_address,&cfg);
 for(auto s:vp_weather)match(s,s.orig);
 for(auto site:vp_dynamic_weather)match(site,site.disabled);
 cfg.weather_fix=0;one_patch_visuals(1,base_address,&cfg);
 for(auto site:vp_dynamic_weather)match(site,site.orig);
 // Refuse the entire expanded DYNAMIC transaction on an unknown new cycle site.
 fixture();cfg.weather_fix=2;memory[vp_dynamic_weather[2].rva]^=1;original=memory;
 one_patch_visuals(1,base_address,&cfg);assert(memory==original&&!writes);
 // Failed/partial writes to each DYNAMIC site restore the whole prior state.
 for(int fail=1;fail<=3;++fail){fixture();cfg.weather_fix=2;original=memory;fail_write=fail;
  one_patch_visuals(1,base_address,&cfg);assert(memory==original&&log_text.find("original bytes restored")!=std::string::npos);}
 // An unknown inactive COMPACT hook prevents enabling DYNAMIC.
 fixture();cfg.weather_fix=2;memory[vp_weather[0].rva]=0xcc;original=memory;
 one_patch_visuals(1,base_address,&cfg);assert(memory==original&&!writes);
 // Every new named launch profile uses the same guarded two-site transaction.
 for(int res=101;res<=104;++res){fixture();cfg={res,1,1,1,1,0,0};one_patch_visuals(1,base_address,&cfg);
  vp_resolution_bytes(res,taa,pssr);match(vp_resolution[0],taa);match(vp_resolution[1],pssr);
 }
 puts("Real launch integration: stopped-process/fingerprint gates, all 12 writes, weather rollback/refusal, idempotency and stock restoration: PASS.");
}
