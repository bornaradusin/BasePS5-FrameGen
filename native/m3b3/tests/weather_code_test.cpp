// SPDX-License-Identifier: GPL-3.0-or-later
// Execute the exact, independently checked XML bytes with synthetic game data.
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <sys/mman.h>
#include "../visual_patch_data.h"

extern "C" void invoke_weather(void (*entry)(), uint64_t *result);
__asm__(".text\n.global invoke_weather\ninvoke_weather:\n"
        "push %r15\nmov %rsi,%r15\ncall *%rdi\npop %r15\nret\n");

int main() {
    constexpr size_t length=0x0e000000;
    auto *base=(uint8_t*)mmap(nullptr,length,PROT_READ|PROT_WRITE,
                            MAP_PRIVATE|MAP_ANONYMOUS|MAP_NORESERVE,-1,0);
    assert(base!=MAP_FAILED);
    for (auto site:vp_weather) memcpy(base+site.rva,site.disabled,site.len);
    base[0x014e7410]=0xc3; // return from the displaced block to this test
    assert(mprotect(base+0x08f69000,4096,PROT_READ|PROT_EXEC)==0);
    assert(mprotect(base+0x014e7000,4096,PROT_READ|PROT_EXEC)==0);
    unsigned tested=0;
    for(uint32_t month=0;month<15;++month) for(uint16_t count=0;count<=4;++count) {
        uint64_t pair=0x1234567800000007ull;
        memcpy(base+0x0d7970c8,&pair,8);
        memcpy(base+0x0d7970c0,&count,2);
        memcpy(base+0x0dcec6d8,&month,4);
        uint64_t output=0;
        invoke_weather((void(*)())(base+0x014e7406),&output);
        const uint32_t season=(((month+1)%12)*171)>>9;
        uint64_t expected=pair;
        if(month<=11 && season<count)expected=(pair&0xffffffff00000000ull)|season;
        assert(output==expected);++tested;
    }
    assert(munmap(base,length)==0);
    printf("Exact v2 weather machine code: %u month/count cases, invalid-month fallback and upper weather-index preservation: PASS.\n",tested);
}
