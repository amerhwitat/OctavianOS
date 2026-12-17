# Koronos CPL3 acceptance triage — 2026-12-17

## Evidence from workflow run 49989921258

The six BIOS/UEFI × Live/Installer/Recovery jobs all built the kernel, module classification probe, target initramfs payloads, and target ISO successfully. Each then failed at the QEMU step requiring a user-originated syscall acknowledgement and readiness marker.

The retained Installer/UEFI trace shows, in order:

- `[KRN ] KORONOS READY`
- scheduler initialization explicitly reports one online CPU and AP startup not implemented
- timer-preempted scheduler self-test passes
- `[SMP ] starting AP startup gate`
- `[SMP ] using xAPIC MMIO interface`
- no subsequent user-init dispatch, CPL3 syscall acknowledgement, or userspace-ready marker before QEMU timeout

This places the observed failure after early kernel readiness and before the first userspace syscall. It does **not** prove the exact xAPIC failure mechanism. The code path that emits the AP-startup-gate messages must be located and instrumented before changing APIC delivery, ICR waits, or firmware-table parsing. Do not paper over this by treating detected logical CPUs as online CPUs.

## Acceptance-test contract correction

The smoke init previously performed a successful readiness write and then issued `exit(0)`. The host verifier independently requires a kernel-verified, still-resident PID 1 and rejects a terminal/exit record after readiness. Those two expectations were contradictory.

The smoke init now remains in its ring-3 loop after writing the readiness marker and the syscall-return marker. The separate `CHIMERA_TEST_HANG` payload remains a no-syscall, non-returning probe for the kernel-enforced timeout/abort test. The verifier remains fail-closed and unchanged.

## Next implementation gates

1. Locate the AP-startup-gate emitter and establish why it runs despite the declared BSP-only scheduler mode. Capture the precise failing stage (ACPI MADT parse, local APIC enable, ICR delivery, SIPI acknowledgement, or timeout) without an unbounded wait.
2. Either complete AP startup with per-CPU stacks, GDT/TSS and interrupt state, startup acknowledgement, and concurrent worker proof, or explicitly gate AP startup off while validating the BSP-only CPL3 path. Do not call the latter SMP.
3. Re-run all six QEMU target/firmware jobs. Require ordered kernel-ready → CPL3 syscall → userspace-ready → persistent PID1 evidence with a single kernel-owned PID.
4. Only after these pass, run the separate timeout-abort probe and then production Live, Installer, and Recovery userspace tests. A smoke init is not a desktop, installer, or recovery implementation.

## Scope boundary

This document records the observed trace and test-contract correction. It does not claim that the CPL3 boot failure is fixed, that AP startup is implemented, or that any production userspace or ISO is accepted.


## Follow-up — acceptance recovered on updated branch (2026-12-17)

The diagnosis above describes the older failing revision/run 49989921258 and must not be read as the current result. On the updated execution branch, run [50016031053](https://github.com/amerhwitat/OctavianOS/actions/runs/50016031053) passed all six BIOS/UEFI × Live/Installer/Recovery smoke-init jobs. The logs show the ordered kernel-ready, CPL3-originated INT 0x80 acknowledgement, same nonzero PID readiness write, syscall return to ring 3, and kernel-verified persistent PID 1.

A test-contract defect was corrected: the acceptance init had previously exited after readiness while the verifier required a resident PID 1. The smoke init now stays in its ring-3 loop after the readiness and syscall-return writes. The separate no-syscall hang payload remains used for timeout-abort testing; that test passed in the three BIOS jobs and was skipped in the three UEFI jobs.

This run establishes that the current smoke-init handoff path is working on the six tested QEMU configurations. It does not prove that the historical xAPIC gate was the root cause of the earlier failure; the earlier trace and current branch are different revisions. The current kernel source still explicitly starts only the bootstrap processor and reports AP startup as not implemented. SMP therefore remains NOT IMPLEMENTED.

The remaining production gates are the real Live desktop/session and service supervision, installer disk-write/reboot behavior, recovery/repair operations, and independent hardware compatibility. The ISO candidate is build- and kernel-smoke-tested, not production release-certified.
