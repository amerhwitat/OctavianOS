# Koronos Live console input regression and upstream fix

The native Koronos Live target displays `koronos:/#` after its ring-3 readiness handshake. That prompt is a resident PID 1 console, not a kernel panic. The apparent freeze occurs when the user expects PS/2 keyboard input but the current native input path only consumes COM1 serial bytes.

The upstream ChimeraIIOS fix is tracked in [PR #408](https://github.com/amerhwitat/ChimeraIIOS/pull/408). It addresses a concrete interrupt-vector collision:

- The legacy PIC maps keyboard IRQ1 to IDT vector `0x21` (decimal 33).
- The scheduler's software-yield gate was also assigned vector 33, so hardware keyboard IRQ1 could be misrouted as a scheduler yield.
- Scheduler yield is moved to reserved software vector `0xF1`.
- The native console adds PS/2 set-1 scancode input, modifier handling, line editing, and unmasks IRQ1 alongside PIT IRQ0 and COM1 IRQ4.

This repository's vendored kernel snapshot is not yet a complete mirror of the upstream native console-input implementation. This note records the dependency; it does **not** claim that Octavian's generated ISO has the keyboard fix. The native session manifest also remains prototype-only: no compositor readiness or graphical desktop boot is claimed.

## Required integration and acceptance

1. Sync the exact upstream interrupt, scheduler, console-input and syscall changes into the vendored kernel source.
2. Rebuild the native Koronos ELF and target init ELFs.
3. Boot Live BIOS and UEFI under QEMU with PS/2 keyboard input; type `help`, `pid`, and `echo keyboard-ok` at the prompt.
4. Verify the command echo and response in the serial/debug trace, and confirm PID 1 remains resident.
5. Separately prove a native compositor/session becomes ready before changing the desktop-session status from prototype.

A passing host build or readiness marker alone is not sufficient for keyboard or graphical-session acceptance.
