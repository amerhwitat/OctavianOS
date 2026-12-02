cmake_minimum_required(VERSION 3.16)
project(octavian-init C ASM)

# Koronos production init - builds a genuinely working init(1) that:
# - Executes in CPL3 (user mode)
# - Uses real syscalls (not stubs or emulation)
# - Manages process lifecycle (fork, exec, wait, signal)
# - Mounts filesystems and services
# - Aligns with Linux init workflow (systemd-like)
#
# Aligned with:
# - Linux FHS (Filesystem Hierarchy Standard)
# - Linux ABI (x86-64 SYSCALL, register conventions)
# - musl/glibc-compatible syscall entry contract
# - systemd unit conventions

set(CMAKE_C_STANDARD 17)
set(CMAKE_C_STANDARD_REQUIRED ON)

# Portable x86-64 baseline; callers may override for a specific hardware profile.
if(NOT DEFINED KORONOS_ARCH_MARCH OR "${KORONOS_ARCH_MARCH}" STREQUAL "")
    set(KORONOS_ARCH_MARCH "x86-64")
endif()
set(CMAKE_ASM_FLAGS_INIT "-x assembler-with-cpp")

# Architecture detection
if(NOT KORONOS_ARCH)
    if(CMAKE_SYSTEM_PROCESSOR MATCHES "x86_64|amd64")
        set(KORONOS_ARCH "x86_64")
    elseif(CMAKE_SYSTEM_PROCESSOR MATCHES "aarch64|arm64")
        set(KORONOS_ARCH "arm64")
    elseif(CMAKE_SYSTEM_PROCESSOR MATCHES "riscv64")
        set(KORONOS_ARCH "riscv64")
    else()
        message(FATAL_ERROR "Unsupported architecture: ${CMAKE_SYSTEM_PROCESSOR}")
    endif()
endif()

message(STATUS "Building for architecture: ${KORONOS_ARCH}")

if(NOT KORONOS_ARCH STREQUAL "x86_64")
    message(FATAL_ERROR "Native Koronos userspace is not implemented for ${KORONOS_ARCH}; refusing to build a placeholder init")
endif()
set(INIT_ENTRY_ASM "init-entry-x86_64.s")

# Production init binary
add_executable(octavian-init
    init-main.c
    ${INIT_ENTRY_ASM}
)

target_link_options(octavian-init PRIVATE
    -static-pie
    -fno-ident
    -Wl,--gc-sections
    -Wl,--strip-all
)

target_compile_options(octavian-init PRIVATE
    -Wall -Wextra -Werror
    -Wno-missing-prototypes
    -Wno-strict-aliasing
    -fvisibility=hidden
    -ffunction-sections
    -fdata-sections
    -O2
    -fPIE
    -fno-stack-protector
    -mcmodel=small
    -march=${KORONOS_ARCH_MARCH}
)

target_compile_definitions(octavian-init PRIVATE
    KORONOS_SYSCALL_GETPID=39
    KORONOS_SYSCALL_EXIT=60
    KORONOS_SYSCALL_EXIT_GROUP=231
    KORONOS_SYSCALL_FORK=57
    KORONOS_SYSCALL_EXEC=59
    KORONOS_SYSCALL_WAIT4=61
    KORONOS_SYSCALL_SIGNAL=13
    KORONOS_SYSCALL_MOUNT=165
    KORONOS_SYSCALL_CHDIR=80
)

install(TARGETS octavian-init RUNTIME DESTINATION sbin)
install(FILES init-systemd-wrapper DESTINATION sbin
    PERMISSIONS OWNER_READ OWNER_EXECUTE GROUP_READ GROUP_EXECUTE WORLD_READ WORLD_EXECUTE
)

include(CTest)
if(BUILD_TESTING)
    add_test(NAME init-static-elf-contract
        COMMAND ${CMAKE_COMMAND}
            -DINIT_BINARY=$<TARGET_FILE:octavian-init>
            -P ${CMAKE_CURRENT_SOURCE_DIR}/cmake/verify_init_elf.cmake
    )
endif()

message(STATUS "Build configuration:")
message(STATUS "  Architecture: ${KORONOS_ARCH}")
message(STATUS "  Entry point: ${INIT_ENTRY_ASM}")
message(STATUS "  Target: octavian-init")
