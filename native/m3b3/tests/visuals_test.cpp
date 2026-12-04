// SPDX-License-Identifier: GPL-3.0-or-later
#include <cassert>
#include <cstdio>
#include <cstring>
#include <map>
#include <vector>
#include <sys/stat.h>
#include "../visual_patch_core.h"

struct Memory {
    std::map<uint32_t,uint8_t> bytes;
    int writes = 0, fail_write = 0;
    bool corrupt = false;
};
static void put(Memory &m, uint32_t a, const uint8_t *b, size_t n) {
    for(size_t i=0;i<n;++i) m.bytes[a+i]=b[i];
}
static int read_mem(void *p,uint32_t a,void *dst,size_t n) {
    auto &m=*(Memory*)p;auto *b=(uint8_t*)dst;
    for(size_t i=0;i<n;++i) {auto it=m.bytes.find(a+i);if(it==m.bytes.end())return -1;b[i]=it->second;}
    return 0;
}
static int write_mem(void *p,uint32_t a,const void *src,size_t n) {
    auto &m=*(Memory*)p;++m.writes;
    if(m.writes==m.fail_write) {put(m,a,(const uint8_t*)src,n/2);return -1;}
    put(m,a,(const uint8_t*)src,n);
    if(m.corrupt) {m.bytes[a]^=1;m.corrupt=false;}
    return 0;
}
static void resolution_fixture(Memory &m) {
    put(m,vp_resolution[0].rva-32,vp_taa_context,64);
    put(m,vp_resolution[1].rva-32,vp_pssr_context,64);
}
static void match(Memory &m,const vp_site &s,const uint8_t *expected) {
    uint8_t b[64];assert(read_mem(&m,s.rva,b,s.len)==0 && !memcmp(b,expected,s.len));
}
static void effects(const vp_site *sites,size_t n) {
    Memory m;const uint8_t *target[3]={};
    for(size_t i=0;i<n;++i) {put(m,sites[i].rva,sites[i].orig,sites[i].len);target[i]=sites[i].disabled;}
    assert(vp_apply_group(&m,read_mem,write_mem,sites,target,n)==VP_APPLIED);
    for(size_t i=0;i<n;++i)match(m,sites[i],sites[i].disabled);
    const int writes=m.writes;
    assert(vp_apply_group(&m,read_mem,write_mem,sites,target,n)==VP_UNCHANGED && m.writes==writes);
    for(size_t i=0;i<n;++i)target[i]=sites[i].orig;
    assert(vp_apply_group(&m,read_mem,write_mem,sites,target,n)==VP_APPLIED);
    for(size_t i=0;i<n;++i)match(m,sites[i],sites[i].orig);
    for(size_t i=0;i<n;++i)target[i]=sites[i].disabled;
    m.bytes[sites[n-1].rva]^=0x5A;auto before=m.bytes;m.writes=0;
    assert(vp_apply_group(&m,read_mem,write_mem,sites,target,n)==VP_REFUSED);
    assert(m.writes==0 && m.bytes==before);
}
int main() {
    vs_config c;unlink(VS_CONFIG_PATH);unlink(VS_CONFIG_PATH ".tmp");
    assert(vs_load(&c)==0 && c.weather_fix==2 && c.resolution==60 && c.vignette==1 && c.motion_blur==1);
    for(int pct:VS_RESOLUTIONS) {
        c={pct,0,1,0,1,0,1};assert(vs_save(&c)==0);
        vs_config copy;assert(vs_load(&copy)==1 && copy.resolution==pct && !copy.vignette && copy.depth_of_field && !copy.lens_flare && copy.motion_blur);
        assert(access(VS_CONFIG_PATH ".tmp",F_OK)!=0);
        Memory m;resolution_fixture(m);uint8_t taa[21],pssr[11];vp_resolution_bytes(pct,taa,pssr);
        assert(vp_context_ok(&m,read_mem,&vp_resolution[0],vp_taa_context));
        assert(vp_context_ok(&m,read_mem,&vp_resolution[1],vp_pssr_context));
        const uint8_t *target[]={taa,pssr};
        auto result=vp_apply_group(&m,read_mem,write_mem,vp_resolution,target,2);
        assert(result==(pct && pct != 101 ?VP_APPLIED:VP_UNCHANGED));
        match(m,vp_resolution[0],taa);match(m,vp_resolution[1],pssr);
        assert(vp_apply_group(&m,read_mem,write_mem,vp_resolution,target,2)==VP_UNCHANGED);
        const uint8_t *stock[]={vp_taa_orig,vp_pssr_orig};
        assert(vp_apply_group(&m,read_mem,write_mem,vp_resolution,stock,2)==(pct && pct != 101 ?VP_APPLIED:VP_UNCHANGED));
    }
    c={75,1,1,1,1,0,1};assert(vs_save(&c)==-1);
    FILE *f=fopen(VS_CONFIG_PATH,"w");assert(f);fputs("version=1\nresolution=500\nvignette=9\nlens_flare=0\n",f);fclose(f);
    assert(vs_load(&c)==1 && c.resolution==60 && c.vignette==1 && c.lens_flare==0 && c.weather_fix==2);
    f=fopen(VS_CONFIG_PATH,"w");assert(f);fputs("version=99\nresolution=25\n",f);fclose(f);
    assert(vs_load(&c)==-1 && c.resolution==60);
    f=fopen(VS_CONFIG_PATH,"w");assert(f);fputs("version=1\nresolution=55 garbage\n",f);fclose(f);
    assert(vs_load(&c)==1 && c.resolution==60);
    // Existing ON migrates to DYNAMIC; OFF and a newly selected COMPACT remain explicit choices.
    f=fopen(VS_CONFIG_PATH,"w");assert(f);fputs("version=1\nresolution=55\nlod_scale=80\nweather_fix=1\n",f);fclose(f);
    assert(vs_load(&c)==1 && c.weather_fix==2 && c.resolution==55 && c.lod_scale==80);
    f=fopen(VS_CONFIG_PATH,"w");assert(f);fputs("version=1\nweather_fix=0\n",f);fclose(f);
    assert(vs_load(&c)==1 && c.weather_fix==0);
    c.weather_fix=1;assert(vs_save(&c)==0);assert(vs_load(&c)==1 && c.weather_fix==1);
    unlink(VS_CONFIG_PATH);assert(mkdir(VS_CONFIG_PATH ".tmp",0700)==0);
    c={60,1,1,1,1,0,1};assert(vs_save(&c)==-1);assert(rmdir(VS_CONFIG_PATH ".tmp")==0);
    for (int pct : VS_LOD_SCALES) {
        c={60,1,1,1,1,pct,1}; assert(vs_save(&c)==0);
        vs_config copy; assert(vs_load(&copy)==1 && copy.lod_scale==pct);
        Memory lodmem; put(lodmem,vp_draw_distance[0].rva-32,vp_lod_context,64);
        assert(vp_context_ok(&lodmem,read_mem,vp_draw_distance,vp_lod_context));
        uint8_t bytes[16]; vp_lod_bytes(pct,bytes); const uint8_t *t[]={bytes};
        assert(vp_apply_group(&lodmem,read_mem,write_mem,vp_draw_distance,t,1)==(pct && pct != 101 ?VP_APPLIED:VP_UNCHANGED));
        match(lodmem,vp_draw_distance[0],bytes);
        const uint8_t *orig[]={vp_lod_orig};
        assert(vp_apply_group(&lodmem,read_mem,write_mem,vp_draw_distance,orig,1)==(pct && pct != 101 ?VP_APPLIED:VP_UNCHANGED));
    }
    c={60,1,1,1,1,200,1}; assert(vs_save(&c)==-1);
    effects(vp_vignette,2);effects(vp_dof,1);effects(vp_flare,3);
    c={60,1,1,1,1,80,2};assert(vs_save(&c)==0);
    vs_config weather; assert(vs_load(&weather)==1 && weather.weather_fix==2);
    c.weather_fix=3;assert(vs_save(&c)==-1);
    effects(vp_dynamic_weather,3);
    Memory m;resolution_fixture(m);auto original=m.bytes;uint8_t taa[21],pssr[11];vp_resolution_bytes(60,taa,pssr);
    const uint8_t *target[]={taa,pssr};
    m.fail_write=2;
    assert(vp_apply_group(&m,read_mem,write_mem,vp_resolution,target,2)==VP_WRITE_ERROR);
    assert(m.bytes==original);
    m=Memory{};resolution_fixture(m);m.corrupt=true;
    assert(vp_apply_group(&m,read_mem,write_mem,vp_resolution,target,2)==VP_WRITE_ERROR && m.bytes==original);
    m=Memory{};resolution_fixture(m);m.bytes[vp_resolution[1].rva]^=0x5A;auto before=m.bytes;
    assert(vp_apply_group(&m,read_mem,write_mem,vp_resolution,target,2)==VP_REFUSED && !m.writes && m.bytes==before);
    m=Memory{};resolution_fixture(m);m.bytes[vp_resolution[0].rva-1]^=1;
    assert(!vp_context_ok(&m,read_mem,&vp_resolution[0],vp_taa_context));
    m=Memory{};resolution_fixture(m);put(m,vp_resolution[0].rva,vp_old_1080,21);
    assert(vp_apply_group(&m,read_mem,write_mem,vp_resolution,target,2)==VP_APPLIED);
    puts("Visual config, every preset, effect ON/OFF, legacy 1080p, unknown-byte refusal, readback and rollback: PASS.");
}
