#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Run the actual launcher loop with simulated sessions and stale guard files."""
from pathlib import Path
import subprocess, tempfile
source=(Path(__file__).resolve().parents[1]/'ps5fg_auto.c').read_text()
main=source[source.index('int main(void)'):].replace('int main(void)', 'int launcher_main(void)', 1)
defines='\n'.join(line for line in source.splitlines() if line.startswith('#define ') and any(
    line.startswith('#define '+name+' ') for name in ('LOG_PATH','ARMED_LOCK','AUTOARM_FLAG','LOADER_LOG','LOADER_PREV','LEGACY_GUARD','NOAUTO')))
disabled=main[main.index('        if (exists(NOAUTO))'):main.index('        const pid_t armed',main.index('        if (exists(NOAUTO))'))]
program=r'''
#include <cassert>
#include <cerrno>
#include <cstdint>
#include <cstdio>
#include <csignal>
#include <cstdarg>
#include <csetjmp>
#include <cstring>
#include <string>
#include <vector>
#include <sys/types.h>
#define signal mock_signal
#define mkdir mock_mkdir
#define unlink mock_unlink
#define rmdir mock_rmdir
#define getpid mock_getpid
#define pthread_create mock_pthread_create
#define pthread_detach mock_pthread_detach
''' + defines + r'''
#define AUTO_PROC_NAME "BasePS5-Auto"
static void proc_set_name(const char *p){assert(!strcmp(p,AUTO_PROC_NAME));}
static int mock_rename(const char *a,const char *b){assert(!strcmp(a,LOADER_LOG)&&!strcmp(b,LOADER_PREV));return 0;}
#define rename mock_rename
static unsigned char fake_payload[16];
#define g_payload fake_payload
#define g_payload_end (fake_payload+16)
static std::jmp_buf stop_loop;
static int phase=0,sends=0,successful=0,closed=0,legacy_deletes=0,retries=0;
static bool auto_off=false;
static bool guard_present=false,guard_denied=false,fail_first_send=false;
static bool loader_reports_success=true,already_armed=false;
static std::vector<std::string> messages,log_lines,touches;
static void mock_signal(int,void(*)(int)){}
static int mock_mkdir(const char *,int){return 0;}
static pid_t mock_getpid(){return 7;}
static void raise_rights(){}
static void take_auto_lock(){}
static int mock_pthread_create(pthread_t *,const void *,void *(*)(void *),void *){return -1;}
static int mock_pthread_detach(pthread_t){return 0;}
static void *sensors_thread(void *){return nullptr;}
static int mock_unlink(const char *p){
 if(!strcmp(p,LEGACY_GUARD)){
  ++legacy_deletes;
  if(guard_denied){errno=EACCES;return -1;}
  if(!guard_present){errno=ENOENT;return -1;}
  guard_present=false;
 }
 return 0;
}
static int mock_rmdir(const char *){return -1;}
static bool exists(const char *p){assert(!strcmp(p,NOAUTO));return auto_off;}
static void logf_(const char *fmt,...){
 char b[1024];va_list ap;va_start(ap,fmt);vsnprintf(b,sizeof(b),fmt,ap);va_end(ap);log_lines.emplace_back(b);
}
static void notify(const char *p){messages.emplace_back(p);}
static void touch(const char *p){touches.emplace_back(p);}
static pid_t lock_owner(const char *,void *){if(already_armed){already_armed=false;phase=1;return 99;}return 0;}
static int send_payload(){
 ++sends;
 if(fail_first_send&&sends==1)return -5;
 if(++successful==3)std::longjmp(stop_loop,1);
 phase=1;return 0;
}
static pid_t find_game(){return phase==2?42:0;}
static bool file_has(const char *,const char *needle){
 return !strcmp(needle,"module loader returned 0")&&loader_reports_success;
}
static void nap(int n){
 if(n==10){++retries;return;}
 if(phase==1){phase=2;return;}
 if(phase==2){phase=3;++closed;return;}
 if(phase==3)phase=0;
}
''' + main + '\nstatic void disabled_cycle(){for(unsigned cycle=1;cycle<2;++cycle){\n'+disabled+'}}\n'+r'''
static void reset(){
 phase=sends=successful=closed=legacy_deletes=retries=0;
 guard_present=guard_denied=fail_first_send=already_armed=false;
 loader_reports_success=true;messages.clear();log_lines.clear();touches.clear();
}
static void run(){
 if(!setjmp(stop_loop))launcher_main();
 assert(successful==3&&closed>=2&&legacy_deletes==1);
 assert(messages.size()==1);  // only the normal startup notification
 for(const auto &m:messages)assert(m.find("last time")==std::string::npos);
 for(const auto &p:touches)assert(p==AUTOARM_FLAG);
 for(const auto &line:log_lines)assert(line.find("runs without it")==std::string::npos);
}
int main(){
 reset();run();
 reset();guard_present=true;run();assert(!guard_present);
 reset();guard_present=guard_denied=true;run();assert(guard_present);
 reset();loader_reports_success=false;run();
 reset();fail_first_send=true;run();assert(retries==1&&sends==4);
 reset();already_armed=true;run();  // existing armed payload handles its launch
 reset();phase=2;run();  // waits for a running game to close before sending
 reset();auto_off=true;phase=1;disabled_cycle();assert(!sends&&closed==1&&messages.size()==1);
 assert(messages[0].find("Auto-launch is OFF")!=std::string::npos);auto_off=false;
 puts("Actual automatic-launch loop: normal/stale/undeletable guard, repeated sessions, missing load verdict, send retry and running-game wait: PASS.");
}
'''
with tempfile.TemporaryDirectory(prefix='launcher-retry-') as d:
    p=Path(d)/'test.cpp';exe=Path(d)/'test';p.write_text(program)
    subprocess.run(['c++','-std=c++17','-Wall','-Wextra','-Werror','-O1',str(p),'-o',str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
