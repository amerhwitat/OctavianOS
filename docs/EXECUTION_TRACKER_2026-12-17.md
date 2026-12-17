# Koronos execution tracker — 2026-12-17

## Immediate release blocker: genuine userspace boot

Latest inspected workflow run: [49989921258](https://github.com/amerhwitat/OctavianOS/actions/runs/49989921258).

The matrix successfully compiled Koronos, built target initramfs payloads, and created BIOS/UEFI target ISOs. The acceptance check failed because it did not observe a user-originated init syscall acknowledgement at CPL3 or a target-specific PID 1 readiness marker. The timeout-abort test was skipped because the preceding gate failed.

The captured trace shows kernel initialization, physical frame allocator self-test, process page-table self-test, architecture setup, hardware inventory, service registration and a timer-preemption context-switch self-test. It then reaches the SMP startup gate without proving the target init handshake.

## Trace and fix sequence

1. Reproduce the six target/firmware matrix jobs and retain all debugcon logs.
2. Trace the actual ELF selected by the workflow: `kernel/tests/user_init_smoke.c` compiled as `target-init-{live,installer,recovery}.elf`.
3. Trace Multiboot2 module classification, ELF validation/mapping, user CR3 construction, stack mapping, GDT/TSS, IDT DPL3 INT 0x80 gate, IRETQ entry, active PID ownership and syscall dispatch.
4. Determine whether the SMP startup gate blocks or corrupts the boot path before CPL3 entry; isolate with a one-CPU diagnostic job, then restore SMP coverage.
5. Fix the first reproducible defect. Do not synthesize acknowledgement/readiness output in kernel code or tests.
6. Add regression tests for invalid user pointers, page permissions, syscall return state, process exit, timeout abort and address-space reclamation.
7. Require Live, Installer and Recovery to pass on BIOS and UEFI before publishing a candidate.

## W2K-ASM source gate

The source inventory in ChimeraIIOS references `Library /code/W2K-ASM.txt`, but neither that source file nor `Notepad.txt.pdf` is present in the accessible conversation files or this repository tree. The import tool and documentation exist; the actual corpus must be made available before claiming complete inspection. Use historical material only within its provenance/licence constraints and implement clean-room equivalents.

## Remaining work

- SMP bring-up and per-CPU syscall/TSS state.
- Complete process lifecycle, VFS and target service supervision.
- Native compositor, input, window management and desktop profiles.
- Hardware enumeration and production NIC/display/audio/USB drivers with generic fallback and rollback.
- VoiceConnect P2P, System Manager controls/telemetry, compiler/toolchain integration.
- Arabic UTF-8 shaping, BiDi and RTL across compositor and applications.
- BIOS/UEFI release artifacts and Live/Installer/Recovery/Installed acceptance.

## Security boundary

Device service functionality is limited to OEM-authorized backup, restore, package construction and flashing. No bypass of bootloader authorization, Verified Boot, FRP or anti-theft controls.
