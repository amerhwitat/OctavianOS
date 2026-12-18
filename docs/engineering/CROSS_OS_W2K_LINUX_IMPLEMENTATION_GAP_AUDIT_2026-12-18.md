# Cross-OS W2K-ASM and Linux implementation gap audit

The canonical audit is vendored at [`vendor/chimera-ii-os/source/docs/engineering/CROSS_OS_W2K_LINUX_IMPLEMENTATION_GAP_AUDIT_2026-12-18.md`](../vendor/chimera-ii-os/source/docs/engineering/CROSS_OS_W2K_LINUX_IMPLEMENTATION_GAP_AUDIT_2026-12-18.md).

OctavianOS integrates the canonical Chimera/Koronos source; it does not independently implement a second native kernel. The audit distinguishes the freestanding Chimera/Octavian kernel from LinuxKoronos, which delegates scheduling, VFS, networking and hardware drivers to Linux.

The current P0–P2 backlog and source availability matrix are in the vendored document. A source mirror, ISO build, or metadata descriptor is not proof of native driver or runtime acceptance.
