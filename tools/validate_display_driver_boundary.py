#!/usr/bin/env python3
"""Validate the OctavianOS native display/generic-fallback boundary.

This is a source/contract gate, not a hardware acceptance test. It ensures the
vendored freestanding Koronos kernel keeps an explicit generic display driver
registration (fallback boundary) and that we do not claim unsupported native GPU
acceleration/Wi-Fi-class display stacks.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "vendor/chimera-ii-os/source"
BUILD = SOURCE / "kernel/build-koronos.sh"
KORONOS = SOURCE / "kernel/core/koronos.cpp"
DISPLAY_BACKEND = SOURCE / "kernel/core/display.cpp"
DISPLAY = SOURCE / "kernel/drivers/builtin/pc-display.cpp"
DRIVER_HEADER = SOURCE / "kernel/include/chimera/driver.h"
DOC = ROOT / "docs/NIC_DRIVER_SUPPORT.md"
DISPLAY_DOC = SOURCE / "docs/CHIMERA_DISPLAY_GPU.md"
LOCAL_DOC = ROOT / "docs/DISPLAY_DRIVER_BOUNDARY.md"


def must(condition: bool, msg: str) -> None:
    if not condition:
        raise SystemExit(msg)


def main() -> int:
    for p in (BUILD, KORONOS, DISPLAY_BACKEND, DISPLAY, DRIVER_HEADER, DOC, LOCAL_DOC):
        must(p.is_file(), f"missing required file: {p.relative_to(ROOT)}")

    build = BUILD.read_text(encoding="utf-8", errors="replace")
    koronos = KORONOS.read_text(encoding="utf-8", errors="replace")
    display = DISPLAY.read_text(encoding="utf-8", errors="replace")
    header = DRIVER_HEADER.read_text(encoding="utf-8", errors="replace")
    framebuffer = DISPLAY_BACKEND.read_text(encoding="utf-8", errors="replace")
    doc = DOC.read_text(encoding="utf-8", errors="replace")

    # Generic display boundary: builtin generic VGA descriptor registered.
    must("CHM_DRV_DISPLAY" in header, "driver class CHM_DRV_DISPLAY missing")
    must("chimera_register_display_drivers" in display, "display driver registration function missing")
    must(
        "firmware-framebuffer-vga" in display or "generic-vga" in display or "generic_vga" in display,
        "generic/firmware-framebuffer VGA fallback descriptor missing",
    )
    must("probe_firmware_framebuffer" in display, "firmware framebuffer probe missing")
    must("chimera_framebuffer_get_info" in display, "validated framebuffer handoff missing")
    must("CHM_DRV_DISPLAY" in display, "display descriptor not marked as display class")

    # Wired into kernel init/build.
    must("chimera_register_display_drivers" in koronos, "kernel does not register display drivers")
    must("pc-display.cpp" in build or "display-driver.o" in build, "kernel build does not compile pc-display driver")

    # The firmware framebuffer probe is useful only if the kernel initializes,
    # presents to, and registers the same validated surface. Keep this source
    # contract separate from QEMU/VMware pixel-level acceptance.
    must("koronos_display_init" in koronos and "koronos_display_get_info" in koronos,
         "kernel boot path does not initialize and validate the Multiboot2 framebuffer")
    must("koronos_display_init" in framebuffer and "koronos_display_get_info" in framebuffer,
         "Multiboot2 framebuffer backend or validation API missing")
    must("koronos_display_present_xrgb8888" in framebuffer and "koronos_display_fill_rect" in framebuffer,
         "framebuffer presentation/fill operations missing")
    must("type==8u" in framebuffer and "info.pitch<row_bytes" in framebuffer,
         "framebuffer tag parsing or pitch validation missing")
    must("display" in build and "framebuffer" not in build,
         "kernel build does not compile the current display backend")

    # A target-specific ring-3 probe must reach CPL3 before the expensive SMP
    # startup gate; otherwise a stalled AP can hide a userspace handoff defect.
    must("koronos_launch_selected_userspace" in koronos and "find_target_init" in koronos,
         "kernel target-init launch path is not wired into the bootstrap task")
    must("Target init ELF selected; deferring CPU/SMP/storage selftests to dedicated kernel-only gates" in koronos,
         "target-init boots must defer long SMP/storage diagnostics until after ring-3 acceptance")

    # Honest boundary: no claim that Linux DRM/KMS modules are loaded by Koronos.
    lower_doc = doc.lower()
    must("linux `.ko` modules" in doc.lower() or "linux .ko modules" in lower_doc,
         "NIC/display boundary doc must keep Linux .ko incompatibility statement")
    must("not" in lower_doc and "copied into or loaded" in lower_doc,
         "NIC/display boundary doc must state Linux modules are not loaded by native kernel")

    # Optional display doc exists in vendored source; do not require Linux-hosted claims.
    if DISPLAY_DOC.is_file():
        d = DISPLAY_DOC.read_text(encoding="utf-8", errors="replace").lower()
        # This vendored doc describes Linux-hosted Aurora userspace tools; make sure we don't
        # confuse it with native Koronos GPU acceleration.
        must("xorg" in d or "wayland" in d or "aurora" in d, "vendored display doc unexpected shape")

    local = LOCAL_DOC.read_text(encoding="utf-8", errors="replace").lower()
    must("generic" in local and "fallback" in local, "local display boundary doc must describe generic fallback boundary")
    must("not physical-hardware" in local or "not physical hardware" in local, "local display boundary doc must disclaim physical-hardware acceptance")
    print("OctavianOS display boundary: PASS (generic VGA registration + build/init wiring present; no native GPU acceleration claim)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
