# Koronos AP startup overlay

This directory contains a deliberately small, version-pinned kernel overlay for
the native AP startup and CPU-local DPC bring-up. It is separate from
`vendor/chimera-ii-os/source` so the strict upstream path/SHA parity audit
continues to describe the upstream snapshot without local modifications.

Source revision: `257d6ec6993fc8d4d262c73bb48556933ec9a8a2`

Apply it before a native kernel, ISO, or QEMU acceptance build:

```sh
bash tools/migration/apply-koronos-smp-overlay.sh
```

The overlay currently replaces:
- `kernel/core/smp.cpp`: INIT/SIPI delivery, two-CPU overlap gate, AP C-entry, CPU-local registration, and AP-targeted DPC proof.
- `kernel/arch/x86_64/ap_trampoline.asm`: SIPI real-mode to long-mode transition and AP C-entry call.
- `kernel/core/cpu_local.cpp` and `kernel/include/chimera/cpu_local.h`: CPU-local state and GS-base binding.
- `kernel/core/dpc.cpp` and `kernel/include/chimera/dpc.h`: per-CPU DPC queues.
- `kernel/core/Kbuild` and `kernel/build-koronos.sh`: object inclusion and link-symbol checks.

The overlay is not an SMP scheduler, per-CPU IRQL, full interrupt lifecycle,
FPU/XSAVE context switching, or production hardware support. CI must still
prove AP online, 256 overlap rounds, AP C-entry/DPC completion, and ring-3
userspace readiness under two-vCPU QEMU before those claims are made.
