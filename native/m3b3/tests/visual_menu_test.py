#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Run actual menu, presets, config persistence and switch-cache code on host."""
from pathlib import Path
import subprocess,tempfile,re
m=Path(__file__).resolve().parents[1]
s=(m/'menu.inc').read_text();loop=(m/'loop_label_inline.inc').read_text()
cache=loop[loop.index('#define SW_MAX'):loop.index('alignas(0x4000) static uint8_t g_hk_stack')]
cache=cache.replace('    for (;;)', '    for (int turn=0; turn<1; ++turn)')
menu=s[s.index('#define MB_OPTIONS'):s.index('/* ---- 120 Hz output')]
input=s[s.index('static uint64_t g_mbtn_seen'):s.index('/* this handle\'s buttons in')]
hk=s[s.index('/* Background persistence;'):]
program=r'''
#include <cassert>
#include <cstdint>
#include <cstring>
#include <cstdio>
#include <cstdarg>
#include <cstdlib>
#include <cerrno>
#include <fcntl.h>
#include <sys/stat.h>
#include <unistd.h>
#include <string>
#include <vector>
#include "menu_draw.h"
#include "visual_settings.h"
#define G6_MVFG 1
#define FG_ERROR_LOG TEST_DIR "/lsfg-err.txt"
#define NS_TO_TSC(n) (n)
#define TSC_NS(a,b) ((b)-(a))
static uint64_t ticks=10000000000ull,g_tsc_hz=1000000000ull,g_vblank_ticks=16666667;
static bool g_fg_hdr=false;
static uint64_t tsc(){return ticks;}
static void write_counters(const char *){}
static unsigned errors=0;
static void flog(const char *,const char *fmt,...){if(strstr(fmt,"WARNING"))++errors;}
''' + cache + menu + input + hk + r'''
static void press(uint32_t b){
 ticks+=60000000;g_menu_last_show=ticks;menu_input(0,ticks);
 ticks+=10000000;g_menu_last_show=ticks;menu_input(b,ticks);
}
static void flush(){hk_thread(nullptr);}
int main(){
 menu_read_switches(); menu_refresh();
 assert(g_ival[IT_GEN]==GEN_LSFG && g_ival[IT_RESOLUTION]==8 && g_ival[IT_WEATHER]==2);
 assert(g_ival[IT_GUARD]==GUARD_OFF);
 for(int page=0;page<MD_PAGES;++page){int n=0;md_page_items(page,&n);assert(n>0&&n<=8);}
 // Real pad navigation: main -> patches -> visuals -> advanced and Circle back.
 g_menu_open=true;g_menu_page=0;g_menu_sel=md_row_of(0,IT_PATCHES);press(MB_CROSS);
 assert(g_menu_page==2);g_menu_sel=md_row_of(2,IT_VISUALS);press(MB_CROSS);assert(g_menu_page==3);
 g_menu_sel=md_row_of(3,IT_RESOLUTION);press(MB_RIGHT);assert(g_ival[IT_RESOLUTION]==9);
 g_ival[IT_RESOLUTION]=VS_RESOLUTION_COUNT-1;press(MB_RIGHT);assert(g_ival[IT_RESOLUTION]==0);press(MB_LEFT);assert(g_ival[IT_RESOLUTION]==VS_RESOLUTION_COUNT-1);
 g_menu_sel=md_row_of(3,IT_ADVANCED);press(MB_CROSS);assert(g_menu_page==4);
 press(MB_CIRCLE);assert(g_menu_page==3);press(MB_CIRCLE);assert(g_menu_page==2);
 press(MB_CIRCLE);assert(g_menu_page==0);
 // Live-upscaling page is reachable alongside all existing visual pages.
 g_menu_sel=md_row_of(0,IT_UPSCALE);press(MB_CROSS);assert(g_menu_page==5);
 press(MB_CIRCLE);assert(g_menu_page==0);
 // Named launch profiles and the percentage row represent one setting.
 g_menu_page=2;g_menu_sel=md_row_of(2,IT_RES);g_ival[IT_RES]=0;press(MB_RIGHT);
 assert(g_ival[IT_RES]==1 && g_ival[IT_RESOLUTION]==10);
 g_menu_page=3;g_menu_sel=md_row_of(3,IT_RESOLUTION);press(MB_LEFT);
 assert(g_ival[IT_RESOLUTION]==9 && g_ival[IT_RES]==0);
 // Built-in stable preset is LSFG, 60% resolution, 80% distance, guard/sharpening off.
 mp_apply(0);assert(g_ival[IT_GEN]==GEN_LSFG && g_ival[IT_RESOLUTION]==8 && g_ival[IT_DISTANCE]==5);
 assert(g_ival[IT_GUARD]==GUARD_OFF && g_ival[IT_RCAS]==0);
 mp_apply(1);assert(g_ival[IT_GEN]==GEN_MOTION && g_ival[IT_RCAS]>0);
 mp_apply(2);assert(g_ival[IT_GEN]==GEN_FSR3 && g_ival[IT_RCAS]==0);
 mp_apply(3);assert(g_ival[IT_GEN]==GEN_LSFG && g_ival[IT_FLOW]==1);
 // Every resolution/LOD combination round-trips with weather and effects through the actual background writer.
 for(int ri=0;ri<VS_RESOLUTION_COUNT;++ri)for(int lod=0;lod<VS_LOD_COUNT;++lod){
  g_ival[IT_RESOLUTION]=ri;g_ival[IT_DISTANCE]=lod;g_ival[IT_WEATHER]=(ri+lod)%3;
  g_ival[IT_DOF]=1;g_ival[IT_VIGNETTE]=1;g_ival[IT_FLARE]=0;
  menu_write_switches();flush();
  struct vs_config c;assert(vs_load(&c)==1);assert(c.resolution==VS_RESOLUTIONS[ri]&&c.lod_scale==VS_LOD_SCALES[lod]);
  assert(c.weather_fix==((ri+lod)%3==2 ? 2 : !((ri+lod)%3))&&!c.depth_of_field&&!c.vignette&&c.lens_flare);
 }
 assert(!errors);
 // Generator/guard flags use regular empty files and survive a settings reload.
 for(int gen=0;gen<3;++gen){
  g_ival[IT_GEN]=gen;g_ival[IT_GUARD]=GUARD_ON;menu_write_switches();flush();
  struct stat st;assert(stat(TEST_DIR "/guard-on",&st)==0&&S_ISREG(st.st_mode)&&st.st_size==0);
  assert(flag_on("fsr3")==bool(gen==GEN_FSR3));
  assert(flag_on("hybrid")==false);
  menu_read_switches();assert(g_ival[IT_GEN]==gen);
 }
 // Presets include resolution, draw distance and weather, in flat .cfg files.
 g_ival[IT_RESOLUTION]=9;g_ival[IT_DISTANCE]=5;g_ival[IT_WEATHER]=1;
 mp_save();assert(g_mp_n==MP_BUILTIN+1);
 mp_preset p;assert(mp_parse("preset-my-preset-1.cfg",p));
 assert(p.v[IT_RESOLUTION]==9&&p.v[IT_DISTANCE]==5&&p.v[IT_WEATHER]==1);
 assert(!strcmp(g_mp[MP_BUILTIN].file,"preset-my-preset-1.cfg"));
 // A failed atomic config save preserves the previous file and reports an error.
 struct vs_config before,after;assert(vs_load(&before)==1);
 assert(mkdir(VS_CONFIG_PATH ".tmp",0700)==0);
 g_ival[IT_RESOLUTION]=0;menu_save_visuals();flush();assert(errors==1);
 assert(vs_load(&after)==1&&!memcmp(&before,&after,sizeof(before)));assert(rmdir(VS_CONFIG_PATH ".tmp")==0);
 puts("Actual compact menu/navigation, 112 resolution/LOD/weather combinations, three generators, flat preset round-trip, background writes and save-failure preservation: PASS.");
}
'''
with tempfile.TemporaryDirectory(prefix='fg-menu-') as d:
 program=program.replace('/data/ps5-lsfg',d)
 src=Path(d)/'test.cpp';exe=Path(d)/'test';src.write_text(program)
 subprocess.run(['c++','-std=c++17','-O2','-Wall','-Wextra','-Wno-comment','-Wno-unused-function','-Wno-unused-variable','-DTEST_DIR="'+d+'"','-DVS_CONFIG_PATH="'+d+'/visuals.cfg"','-I'+str(m),str(src),'-o',str(exe)],check=True)
 subprocess.run([str(exe)],check=True)
