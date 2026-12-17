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


## Verified update — 2026-12-17

The corrected acceptance run [50016031053](https://github.com/amerhwitat/OctavianOS/actions/runs/50016031053) completed successfully. All six BIOS/UEFI × Live/Installer/Recovery jobs passed the actual target-specific CPL3-originated syscall, userspace readiness, persistent PID 1, and syscall-return checks. The hostile no-syscall timeout-abort probe passed in three jobs (Live/BIOS, Installer/BIOS, Recovery/BIOS); it was skipped in the three UEFI jobs by the workflow's current matrix condition, so do not claim six timeout-abort executions.

The change making the smoke init remain resident after readiness is in commit `82339fdc2f003b8da14d001f474d7546d145f077`; the workflow's explanatory comment is in `39f0bcbbd22b02e773b8f8f02e7d3670bdec20c2`. The source-level failure triage is in `docs/KORONOS_CPL3_FAILURE_TRIAGE_2026-12-17.md` at commit `e7c63b0c7d7ae1949ebd68fe8528c30a7b529d48`.

This is verified kernel smoke-init acceptance, not proof of a complete graphical desktop, a functional installer transaction, a recovery/repair environment, general process scheduling, or SMP. The kernel still explicitly initializes one scheduler CPU and reports AP startup as not implemented. Full ISO candidate and release publication remain separate gates.
