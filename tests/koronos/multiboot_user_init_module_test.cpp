#include <cassert>
#include <cstdint>
#include <cstring>
#include "chimera/multiboot_modules.h"

namespace {
alignas(8) uint8_t info[256];
uint32_t align8(uint32_t n) { return (n + 7u) & ~7u; }
uint32_t append_module(uint32_t off, uint32_t start, uint32_t end, const char *cmd) {
    const uint32_t size = 16u + static_cast<uint32_t>(std::strlen(cmd)) + 1u;
    const uint32_t type = 3u;
    std::memcpy(info + off, &type, 4);
    std::memcpy(info + off + 4, &size, 4);
    std::memcpy(info + off + 8, &start, 4);
    std::memcpy(info + off + 12, &end, 4);
    std::memcpy(info + off + 16, cmd, std::strlen(cmd) + 1u);
    return off + align8(size);
}
}

int main() {
    std::memset(info, 0, sizeof(info));
    uint32_t total = 0, reserved = 0;
    std::memcpy(info, &total, 4);
    std::memcpy(info + 4, &reserved, 4);
    uint32_t off = 8;
    off = append_module(off, 0x100000, 0x101000, "chimera-user-init-elf target=live");
    const uint32_t end_type = 0, end_size = 8;
    std::memcpy(info + off, &end_type, 4);
    std::memcpy(info + off + 4, &end_size, 4);
    off += 8;
    total = off;
    std::memcpy(info, &total, 4);

    assert(chimera_multiboot_scan(reinterpret_cast<uint64_t>(info)) == 1);
    const chimera_boot_module *module = chimera_multiboot_module(0);
    assert(module != nullptr);
    assert(module->kind == CHIMERA_MODULE_USER_INIT_ELF);
    assert(chimera_multiboot_find(CHIMERA_MODULE_USER_INIT_ELF) == module);
    return 0;
}
