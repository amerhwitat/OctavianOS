# OctavianOS native display driver boundary (freestanding Koronos)

Status: **source/contract boundary only**. Not physical-hardware display/GPU acceptance.

## What exists now

- The vendored freestanding Koronos kernel registers a firmware-framebuffer VGA fallback descriptor (`kernel/drivers/builtin/pc-display.cpp`, class `CHM_DRV_DISPLAY`, name `firmware-framebuffer-vga`) with a probe that binds only to a validated bootloader-handoff RGB 24/32-bpp framebuffer.
- The kernel build compiles/links the display driver and `koronos.cpp` registers it during init.
- The CI gate `tools/validate_display_driver_boundary.py` checks this wiring and fails if the generic registration/build hook disappears.

## What this does NOT claim

- No native DRM/KMS driver stack.
- No accelerated GPU support (Intel/AMD/NVIDIA/VirtIO GPU) on physical hardware.
- No validated mode-setting beyond the existing boot/framebuffer path evidence tracked elsewhere.
- No Linux `.ko`/Xorg/Wayland driver reuse inside the freestanding Koronos kernel.

## Generic fallback boundary

The generic VGA descriptor is the minimum honest fallback boundary. Hardware-specific native display/GPU drivers require source/license review, Koronos ABI/HAL adaptation, mode-setting/scanout bring-up, and emulator+physical hardware evidence before being marked supported.
