// SPDX-License-Identifier: GPL-3.0-or-later
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <thread>
#include <atomic>
#include <sys/mman.h>
extern "C" {
void *lsfg_malloc(size_t); void lsfg_free(void *); void *lsfg_calloc(size_t,size_t);
void *lsfg_realloc(void *,size_t); int lsfg_posix_memalign(void **,size_t,size_t);
void lsfg_heap_init(void *(*)(size_t),void (*)(void *),void *(*)(size_t,size_t),void *(*)(void *,size_t),int (*)(void **,size_t,size_t));
void lsfg_heap_arena(void *,size_t);void lsfg_heap_scope(int);
void lsfg_heap_arena_stats(size_t *,size_t *,size_t *,size_t *,unsigned long long *,unsigned long long *);
int64_t sceKernelGetDirectMemorySize(){return INT64_C(0x355600000);}
int32_t sceKernelAllocateDirectMemory(int64_t,int64_t,size_t,size_t,int,int64_t *p){*p=0x1000;return 0;}
int32_t sceKernelMapDirectMemory(void **p,size_t n,int,int,int64_t,size_t){
 void *a=mmap(nullptr,n+0x400000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_NORESERVE,-1,0);
 if(a==MAP_FAILED)return -1;*p=(void *)(((uintptr_t)a+0x1fffff)&~uintptr_t(0x1fffff));return 0;
}
}
static std::atomic<unsigned> sys_calls{0},sys_frees{0};
static void *no_malloc(size_t){++sys_calls;return nullptr;}
static void no_free(void *){++sys_frees;assert(false&&"arena/direct pointer reached system free");}
static void *no_calloc(size_t,size_t){++sys_calls;return nullptr;}
static void *no_realloc(void *,size_t){++sys_calls;return nullptr;}
static int no_pm(void **,size_t,size_t){++sys_calls;return 12;}
static bool in_arena(void *p,void *base,size_t n){return (uintptr_t)p>(uintptr_t)base&&(uintptr_t)p<(uintptr_t)base+n;}
int main(){
 lsfg_heap_init(no_malloc,no_free,no_calloc,no_realloc,no_pm);
 assert(lsfg_malloc(48)==nullptr); // simulate nearly-full game heap
 void *base=lsfg_malloc(32u<<20);assert(base);lsfg_heap_arena(base,32u<<20);lsfg_heap_scope(1);
 unsigned before=sys_calls;
 std::vector<void *> blocks;
 for(size_t n:{0u,1u,15u,16u,17u,1023u,1024u,1025u,1280u,2048u,65535u,131073u,262143u}){
  void *p=lsfg_malloc(n);assert(p&&in_arena(p,base,32u<<20)&&((uintptr_t)p&15)==0);
  memset(p,0x65,n);blocks.push_back(p);
 }
 assert(sys_calls==before);
 lsfg_heap_scope(-1);for(void *p:blocks)lsfg_free(p);assert(sys_frees==0);
 assert(lsfg_malloc(48)==nullptr); // normal requests still follow normal policy outside compile scope
 lsfg_heap_scope(1);
 unsigned char *p=(unsigned char *)lsfg_malloc(37);assert(p);memset(p,0x72,37);
 unsigned char *q=(unsigned char *)lsfg_realloc(p,8192);assert(q);for(int i=0;i<37;++i)assert(q[i]==0x72);lsfg_free(q);
 void *z=lsfg_calloc(53,19);assert(z);for(int i=0;i<53*19;++i)assert(((unsigned char *)z)[i]==0);lsfg_free(z);
 assert(lsfg_calloc(SIZE_MAX,2)==nullptr);
 void *a=nullptr;assert(lsfg_posix_memalign(&a,16,3101)==0&&((uintptr_t)a&15)==0);lsfg_free(a);
 assert(lsfg_posix_memalign(&a,24,128)==22);
 // Four compiler-like callers share the arena without giving out a live block twice.
 std::vector<std::thread> threads;
 for(unsigned k=1;k<=4;++k)threads.emplace_back([=]{for(int j=0;j<1000;++j){
  size_t n=64+k*17;unsigned char *v=(unsigned char *)lsfg_malloc(n);assert(v);memset(v,k,n);
  std::this_thread::yield();for(size_t i=0;i<n;++i)assert(v[i]==k);lsfg_free(v);
 }});
 for(auto &th:threads)th.join();
 // Exhaustion returns failure cleanly; freed blocks are reusable afterwards.
 blocks.clear();for(int i=0;i<200;++i){void *v=lsfg_malloc(262143);if(!v)break;blocks.push_back(v);}
 assert(!blocks.empty()&&blocks.size()<200);void *reuse=blocks.back();lsfg_free(reuse);blocks.pop_back();
 assert(lsfg_malloc(262143)==reuse);lsfg_free(reuse);for(void *v:blocks)lsfg_free(v);
 // After exhausting the top, a freed larger-class block also services a smaller request.
 // Consume the free lists/top with small requests, then free one intentionally larger block.
 void *large=lsfg_malloc(262143);assert(large);
 std::vector<void *> fill;
 for(int i=0;i<100000;++i){void *v=lsfg_malloc(131071);if(!v)break;fill.push_back(v);}
 unsigned calls=sys_calls;lsfg_free(large);
 void *small=lsfg_malloc(131071);assert(small && in_arena(small,base,32u<<20) && sys_calls==calls);
 lsfg_free(small);for(void *v:fill)lsfg_free(v);
 lsfg_heap_scope(-1);
 size_t size,used,live,peak;unsigned long long allocs,full;
 lsfg_heap_arena_stats(&size,&used,&live,&peak,&allocs,&full);
 assert(size==(32u<<20)&&used<=size&&live==0&&allocs>4000&&full>0&&sys_frees==0);
 puts("Compiler arena: exhausted game heap, size classes/alignment, calloc/realloc, cross-scope free, concurrent reuse and bounded exhaustion: PASS.");
}
