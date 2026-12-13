#include "init_common.h"

/* Native Live target: a ring-3 text console with blocking stdin reads.
 * PS/2/serial input is read through the kernel console-input path; the kernel
 * line discipline echoes bytes before returning a completed line to PID 1. */
__attribute__((noreturn, used)) void _start(void) {
    init_int80();

    const long pid = init_getpid();
    if (pid <= 0) init_exit(1);

    init_emit_readiness(pid);

    init_writestr("LIVE: native console session banner\n");
    init_writestr("LIVE: ring-3 text console active (PS/2 input enabled)\n");
    init_writestr("LIVE: awaiting keyboard input\n");

    char line[128];
    for (;;) {
        const long count = init_read(0, line, (long)sizeof(line));
        if (count > 0) init_writestr("LIVE: keyboard input line received\n");
        else init_yield();
    }
}
