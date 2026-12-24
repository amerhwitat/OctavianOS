#include "chimera/cpu_local.h"
namespace {
alignas(64) chimera_cpu_local cpu_blocks[CHIMERA_CPU_LOCAL_MAX_CPUS]{};
uint32_t configured_count = 0;
#if defined(CHIMERA_CPU_LOCAL_HOST_TEST)
thread_local chimera_cpu_local *host_current = nullptr;
#endif
static bool registered(uint32_t id) {
    return id < configured_count && cpu_blocks[id].self == &cpu_blocks[id];
}
}
extern "C" int chimera_cpu_local_init(uint32_t count, uint32_t bsp_apic_id) {
    if (!count || count > CHIMERA_CPU_LOCAL_MAX_CPUS) return -1;
    configured_count = 0;
    for (uint32_t i=0;i<CHIMERA_CPU_LOCAL_MAX_CPUS;++i) cpu_blocks[i] = {};
    configured_count = count;
    auto &bsp = cpu_blocks[0]; bsp.self=&bsp; bsp.logical_id=0;
    bsp.apic_id=bsp_apic_id; bsp.online=1; bsp.irql=CHIMERA_IRQL_PASSIVE;
    return 0;
}
extern "C" int chimera_cpu_local_register_ap(uint32_t id,uint32_t apic) {
    if (!id || id>=configured_count) return -1;
    for(uint32_t i=0;i<configured_count;++i)
        if(cpu_blocks[i].self==&cpu_blocks[i] && cpu_blocks[i].apic_id==apic) return -2;
    auto &cpu=cpu_blocks[id]; if(cpu.self==&cpu) return -3;
    cpu.self=&cpu; cpu.logical_id=id; cpu.apic_id=apic; cpu.online=0;
    cpu.interrupt_depth=0; cpu.dpc_pending=0; cpu.current_thread=nullptr;
    cpu.irql=CHIMERA_IRQL_PASSIVE; return 0;
}
extern "C" int chimera_cpu_local_bind(uint32_t id) {
    if(!registered(id)) return -1;
    auto *cpu=&cpu_blocks[id];
#if defined(CHIMERA_CPU_LOCAL_HOST_TEST)
    host_current=cpu;
#else
#if !defined(__x86_64__)
    (void)cpu; return -2;
#else
    const uint64_t base=reinterpret_cast<uint64_t>(cpu);
    __asm__ volatile("wrmsr"::"c"(0xC0000101u),"a"(static_cast<uint32_t>(base)),
                     "d"(static_cast<uint32_t>(base>>32)):"memory");
#endif
#endif
    cpu->online=1; return 0;
}
extern "C" chimera_cpu_local *chimera_cpu_local_current(void) {
#if defined(CHIMERA_CPU_LOCAL_HOST_TEST)
    return host_current;
#elif defined(__x86_64__)
    chimera_cpu_local *cpu=nullptr; __asm__ volatile("movq %%gs:0,%0":"=r"(cpu)); return cpu;
#else
    return nullptr;
#endif
}
extern "C" chimera_cpu_local *chimera_cpu_local_by_id(uint32_t id) { return registered(id)?&cpu_blocks[id]:nullptr; }
extern "C" int32_t chimera_cpu_local_id_from_apic(uint32_t apic) {
    for(uint32_t i=0;i<configured_count;++i) if(registered(i)&&cpu_blocks[i].apic_id==apic) return static_cast<int32_t>(i);
    return -1;
}
extern "C" uint32_t chimera_cpu_local_count(void) { return configured_count; }
extern "C" int chimera_irql_raise(uint32_t level,uint32_t *old) {
    auto *cpu=chimera_cpu_local_current(); if(!cpu||!old||level>CHIMERA_IRQL_MAX) return -1;
    uint32_t cur=__atomic_load_n(&cpu->irql,__ATOMIC_ACQUIRE); if(level<=cur) return -2;
    if(!__atomic_compare_exchange_n(&cpu->irql,&cur,level,false,__ATOMIC_ACQ_REL,__ATOMIC_ACQUIRE)) return -3;
    *old=cur; return 0;
}
extern "C" int chimera_irql_lower(uint32_t old) {
    auto *cpu=chimera_cpu_local_current(); if(!cpu||old>CHIMERA_IRQL_MAX) return -1;
    uint32_t cur=__atomic_load_n(&cpu->irql,__ATOMIC_ACQUIRE); if(old>cur) return -2;
    return __atomic_compare_exchange_n(&cpu->irql,&cur,old,false,__ATOMIC_ACQ_REL,__ATOMIC_ACQUIRE)?0:-3;
}
extern "C" uint32_t chimera_irql_current(void) {
    auto *cpu=chimera_cpu_local_current(); return cpu?__atomic_load_n(&cpu->irql,__ATOMIC_ACQUIRE):UINT32_MAX;
}
extern "C" int chimera_interrupt_enter(void) {
    auto *cpu=chimera_cpu_local_current(); if(!cpu) return -1;
    uint32_t old=__atomic_fetch_add(&cpu->interrupt_depth,1u,__ATOMIC_ACQ_REL);
    if(old==UINT32_MAX){__atomic_fetch_sub(&cpu->interrupt_depth,1u,__ATOMIC_RELEASE);return -2;} return 0;
}
extern "C" int chimera_interrupt_leave(void) {
    auto *cpu=chimera_cpu_local_current(); if(!cpu) return -1;
    uint32_t depth=__atomic_load_n(&cpu->interrupt_depth,__ATOMIC_ACQUIRE);
    for(;;){if(!depth)return -2;if(__atomic_compare_exchange_n(&cpu->interrupt_depth,&depth,depth-1u,false,__ATOMIC_ACQ_REL,__ATOMIC_ACQUIRE))return 0;}
}
extern "C" uint32_t chimera_interrupt_nesting(void) {
    auto *cpu=chimera_cpu_local_current(); return cpu?__atomic_load_n(&cpu->interrupt_depth,__ATOMIC_ACQUIRE):UINT32_MAX;
}
