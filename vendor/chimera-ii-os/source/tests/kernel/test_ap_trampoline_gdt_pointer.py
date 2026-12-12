#!/usr/bin/env python3
"""Guard the 32-bit AP trampoline's GDTR address patch encoding."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
source = (ROOT / "kernel/arch/x86_64/ap_trampoline.asm").read_text(encoding="utf-8")
protected_mode = source.split("koronos_ap_trampoline_pm_entry:", 1)[1].split("BITS 64", 1)[0]
assert "db 0xB8\nkoronos_ap_trampoline_gdtr_ptr_patch: dd 0" in protected_mode
assert "db 0xA1" not in protected_mode
assert "db 0x0F, 0x01, 0x18" in protected_mode
print("KORONOS_AP_TRAMPOLINE_GDTR_POINTER_ENCODING_OK")
