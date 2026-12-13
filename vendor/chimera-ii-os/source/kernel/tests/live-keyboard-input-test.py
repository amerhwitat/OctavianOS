#!/usr/bin/env python3
"""Static contract test for the vendored native PS/2/COM1 console input path."""
from pathlib import Path

ROOT = next(parent for parent in Path(__file__).resolve().parents
            if (parent / "kernel/build-koronos.sh").is_file())
input_cpp = (ROOT / "kernel/core/console_input.cpp").read_text(encoding="utf-8")
input_h = (ROOT / "kernel/include/chimera/console_input.h").read_text(encoding="utf-8")
interrupt = (ROOT / "kernel/core/interrupt.cpp").read_text(encoding="utf-8")
entry = (ROOT / "kernel/arch/x86_64/interrupts.asm").read_text(encoding="utf-8")
target = (ROOT / "kernel/core/target_launch.cpp").read_text(encoding="utf-8")
syscall = (ROOT / "kernel/core/syscall.cpp").read_text(encoding="utf-8")
builder = (ROOT / "kernel/build-koronos.sh").read_text(encoding="utf-8")
kbuild = (ROOT / "kernel/core/Kbuild").read_text(encoding="utf-8")

checks = {
    "PS/2 set-1 keyboard handler": "koronos_keyboard_input_irq" in input_cpp and "translate_scancode" in input_cpp,
    "Shift and Caps Lock translation": "shift_down" in input_cpp and "caps_lock" in input_cpp,
    "IRQ1 vector dispatch": "vector == 0x21u" in interrupt and "koronos_keyboard_input_irq()" in interrupt,
    "COM1 RX IRQ4 retained": "vector == 0x24u" in interrupt and "koronos_console_input_irq()" in interrupt,
    "PIC IRQ1 and IRQ4 unmasked": "out8(0x21u, 0xECu)" in input_cpp,
    "timeout disarm is followed by console IRQ restore": "koronos_user_timeout_disarm();" in target and "koronos_console_start();" in target and target.index("koronos_user_timeout_disarm();") < target.index("koronos_console_start();"),
    "IDT vector 0x21 remains a normal hardware vector": "%if v = 32" in entry and "v = 33" not in entry,
    "console started after PID1 readiness": "ready_seen=1;" in target and "koronos_console_start();" in target,
    "ring3 stdin reads use console input": "frame->rdi == 0u" in syscall and "koronos_console_read_user" in syscall,
    "input source compiled by manual builder": "compat interrupt console_input syscall" in builder,
    "input source linked by Kbuild": "obj-y += console_input.o" in kbuild,
    "console input API declared": "koronos_console_read_user" in input_h and "koronos_keyboard_input_irq" in input_h,
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(("PASS" if ok else "FAIL") + ": " + name)
if failed:
    raise SystemExit("native keyboard input contract failed: " + ", ".join(failed))
print("NATIVE_KEYBOARD_INPUT_OK")
