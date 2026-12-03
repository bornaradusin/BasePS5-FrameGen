#!/usr/bin/env python3
from pathlib import Path
import subprocess,tempfile
m=Path(__file__).resolve().parents[1];t=(m/'loop_label_inline.inc').read_text();a=t.index('static void *volatile g_worker_job');b=t.index('static void *frame_worker',a)
p=r'''
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <chrono>
#include <thread>
#include <atomic>
#include <unistd.h>
static uint64_t tsc(){return std::chrono::steady_clock::now().time_since_epoch().count();}
#define TSC_NS(a,b) ((b)-(a))
'''+t[a:b]+r'''
struct Job{std::atomic<int> calls{0};unsigned delay=0;};
static void fn(void *arg){auto *j=(Job *)arg;++j->calls;if(j->delay)usleep(j->delay);}
int main(){
 Job timed_out;assert(!worker_run(fn,&timed_out,1));worker_take_job();assert(timed_out.calls==0);
 std::atomic<bool> stop{false};std::thread worker([&]{while(!stop){worker_take_job();std::this_thread::yield();}});
 Job fast;assert(worker_run(fn,&fast,1000)&&fast.calls==1);
 Job slow;slow.delay=20000;assert(worker_run(fn,&slow,1)&&slow.calls==1); // once taken, wait for completion
 for(int i=0;i<100;++i){Job j;assert(worker_run(fn,&j,1000)&&j.calls==1);}
 stop=true;worker.join();
 puts("Actual compiler-job handoff: timeout withdrawal, exactly-once execution, slow taken job and repeated jobs: PASS.");
}
'''
with tempfile.TemporaryDirectory(prefix='fg-jobs-') as d:
 f=Path(d)/'t.cpp';e=Path(d)/'t';f.write_text(p)
 subprocess.run(['c++','-std=c++17','-pthread','-O2','-Wall','-Wextra','-Werror',str(f),'-o',str(e)],check=True);subprocess.run([str(e)],check=True)
