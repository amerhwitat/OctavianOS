#include <stddef.h>

#if defined(CHIMERA_TARGET_LIVE)
#define CHIMERA_TARGET_NAME "live"
#elif defined(CHIMERA_TARGET_INSTALLER)
#define CHIMERA_TARGET_NAME "installer"
#elif defined(CHIMERA_TARGET_RECOVERY)
#define CHIMERA_TARGET_NAME "recovery"
#else
#error "Select a Koronos target"
#endif

static long linux_syscall3(long number, long a1, long a2, long a3) {
    register long rax __asm__("rax") = number;
    register long rdi __asm__("rdi") = a1;
    register long rsi __asm__("rsi") = a2;
    register long rdx __asm__("rdx") = a3;
    __asm__ volatile("syscall"
                     : "+a"(rax)
                     : "D"(rdi), "S"(rsi), "d"(rdx)
                     : "rcx", "r11", "memory");
    return rax;
}

static __attribute__((noreturn)) void fail(void) {
    static const char message[] = "KORONOS VFS INITRAMFS+TMPFS SMOKE FAIL\n";
    (void)linux_syscall3(1, 1, (long)message, (long)(sizeof(message) - 1u));
    (void)linux_syscall3(60, 1, 0, 0);
    for (;;) __asm__ volatile("pause" ::: "memory");
}

static int bytes_equal(const char *a, const char *b, size_t length) {
    for (size_t i = 0; i < length; ++i) if (a[i] != b[i]) return 0;
    return 1;
}

static int contains(const char *text, size_t length, const char *needle, size_t needle_length) {
    if (needle_length > length) return 0;
    for (size_t i = 0; i + needle_length <= length; ++i) {
        size_t j = 0;
        while (j < needle_length && text[i + j] == needle[j]) ++j;
        if (j == needle_length) return 1;
    }
    return 0;
}

/* Test-only one-shot probe: it exercises initramfs/tmpfs syscalls, then exits.
 * It is not persistent PID 1; separate kernel selftests cover raw block and
 * installer/recovery journal phases, and the strict production verifier must
 * continue to reject this probe as a production handoff. */
__attribute__((noreturn, used)) void _start(void) {
    /* Kernel acknowledgement is emitted only by the DPL3 INT 0x80 gate. */
    __asm__ volatile("int $0x80" ::: "memory");

    const long pid = linux_syscall3(39, 0, 0, 0); /* getpid */
    if (pid <= 0) fail();

    static const char os_release_path[] = "/etc/os-release";
    char os_release[128];
    const long os_fd = linux_syscall3(2, (long)os_release_path, 0, 0); /* open O_RDONLY */
    if (os_fd < 3) fail();
    const long os_bytes = linux_syscall3(0, os_fd, (long)os_release, (long)sizeof(os_release));
    if (os_bytes <= 0 || linux_syscall3(3, os_fd, 0, 0) != 0) fail(); /* read + close */
    static const char expected_os[] = "NAME=Koronos";
    if (!contains(os_release, (size_t)os_bytes, expected_os, sizeof(expected_os) - 1u)) fail();

    static const char tmp_path[] = "/tmp/koronos-acceptance";
    static const char tmp_payload[] = "koronos-tmpfs-roundtrip";
    const long write_fd = linux_syscall3(2, (long)tmp_path, 1 | 0x40 | 0x80, 0); /* O_WRONLY|O_CREAT|O_EXCL */
    if (write_fd < 3) fail();
    const long written = linux_syscall3(1, write_fd, (long)tmp_payload, (long)(sizeof(tmp_payload) - 1u));
    if (written != (long)(sizeof(tmp_payload) - 1u) || linux_syscall3(3, write_fd, 0, 0) != 0) fail();

    const long read_fd = linux_syscall3(2, (long)tmp_path, 0, 0); /* reopen O_RDONLY */
    if (read_fd < 3) fail();
    char roundtrip[64];
    const long read_bytes = linux_syscall3(0, read_fd, (long)roundtrip, (long)sizeof(roundtrip));
    if (read_bytes != (long)(sizeof(tmp_payload) - 1u) ||
        !bytes_equal(roundtrip, tmp_payload, sizeof(tmp_payload) - 1u) ||
        linux_syscall3(3, read_fd, 0, 0) != 0) fail();

    static const char vfs_pass[] = "KORONOS VFS INITRAMFS+TMPFS SMOKE PASS\n";
    if (linux_syscall3(1, 1, (long)vfs_pass, (long)(sizeof(vfs_pass) - 1u)) !=
        (long)(sizeof(vfs_pass) - 1u)) fail();

    char ready[96];
    static const char prefix[] = "USERSPACE READY: target=" CHIMERA_TARGET_NAME " init_pid=";
    size_t used = 0;
    for (size_t i = 0; i < sizeof(prefix) - 1u; ++i) ready[used++] = prefix[i];
    char reversed[16];
    size_t digits = 0;
    unsigned long value = (unsigned long)pid;
    while (value && digits < sizeof(reversed)) {
        reversed[digits++] = (char)('0' + value % 10u);
        value /= 10u;
    }
    if (!digits || used + digits + 2u > sizeof(ready)) fail();
    while (digits) ready[used++] = reversed[--digits];
    ready[used++] = '\n';
    if (linux_syscall3(1, 1, (long)ready, (long)used) != (long)used) fail();

    static const char returned[] = "USERSPACE SYSCALL RETURNED TO RING3\n";
    if (linux_syscall3(1, 1, (long)returned, (long)(sizeof(returned) - 1u)) !=
        (long)(sizeof(returned) - 1u)) fail();

    (void)linux_syscall3(60, 0, 0, 0); /* exit(0) */
    for (;;) __asm__ volatile("pause" ::: "memory");
}
