# Cross-OS implementation roadmap and PDCA gates — 2026-12-15

## Platform role

OctavianOS is a separate native OS candidate. Reuse reviewed ChimeraIIOS contracts and source snapshots only where ABI, boot, driver and runtime assumptions match; do not assume a copied source tree is a working Octavian implementation. LinuxKoronos remains a separate Linux-hosted runtime.

## Phase 1 — Boot, display, artwork, recovery

- Verify Octavian's own boot chain and target manifest for BIOS/UEFI, supported framebuffer modes and explicit Live/Installer/Recovery/Installed targets.
- Prefer SVGA 800x600 only when firmware exposes a compatible mode; log the selected mode and fallback.
- Use Init.mp4 in graphical userspace only; provide a tested sequential-frame fallback when video decode is unavailable.
- Recovery terminal must work independently of the desktop compositor. Keep verified wallpapers in a manifest and make desktop defaults selectable.
- Gate: native BIOS/UEFI QEMU traces reach the selected Octavian target; browser previews are not boot evidence.

## Phase 2 — Desktop, input, launchers

- Port/test scrollbars, viewport handling, click/double/triple-click, drag/drop, keyboard focus and icon scaling against Octavian's own window/session APIs.
- Keep desktop profiles data-driven and clearly label compatibility-inspired looks. Include taskbar variants, vertical taskbar, opacity, gadgets, shell selection, open-source browser launchers and VoiceConnect only when native dependencies are present.
- Gate: native session claim, compositor startup, input and interaction regression tests.

## Phase 3 — Kernel/userspace, W2K-ASM, drivers/toolchains

- Audit available W2K-ASM extracted text by routine, architecture, calling convention and provenance. The specific Notepad.txt.pdf source is not present in the repository audit; do not claim it has been fully ported until obtained.
- Port only verified routines with ABI tests and license review. Prefer portable rewrites for legacy 16-bit/architecture-specific code.
- Synchronize Linux-hosted NIC bootstrap contracts only as a reference; Octavian native device support needs its own detection, driver binding, fallback and rollback tests.
- Add optional versioned compilers/runtimes and real shell command providers; test UTF-8, Arabic shaping, BiDi and RTL.
- System Manager must report actual process and hardware capabilities; do not expose fake process controls or pretend bit-width switching is available.

## Phase 4 — Node mesh and mobile maintenance

- Opt-in authenticated peer mesh with user connect/disconnect controls, identity/trust state, model/driver metadata provenance and versioned JSON storage.
- Mobile tooling must verify exact device profiles, signed images, compatibility, backups and explicit write confirmation. No OEM authorization, bootloader, Verified Boot or FRP bypass.
- Gate: simulated-device and authorized-device validation with recoverable failure tests.

## Phase 5 — PDCA and release evidence

For every change record plan, commit SHA, workflow run, test evidence, artifact hash and remaining gaps. Test BIOS/UEFI boot, Live, Recovery terminal/GUI, Installer and Installed targets independently. Installer tests must use disposable disks and prove partitioning, filesystem creation, installation, reboot and persistence. Recovery must perform a real repair/verification operation.

A successful source sync, compile or shared browser preview is not native acceptance. Do not claim production-ready ISO status without target-specific runtime evidence.

## Current audit snapshot

- Main head at audit: 0a9f72227a4128a961575f896cf3c08e7ad504c5.
- Open PRs include #314 (Linux-hosted NIC bootstrap contracts) and #315 (RNN training provenance).
- Latest OctavianOS boot-target, native ISO and source-integration runs reported action_required; earlier runs on the same candidate branch succeeded. Resolve the required GitHub Actions approval before treating the latest candidate as validated.
- Keep Octavian-specific native boot and session acceptance distinct from ChimeraIIOS and LinuxKoronos evidence.

## Change control

Use isolated reviewable PRs. Do not merge unrelated/protected work or invent boot screenshots, hardware tests, ISO artifacts or driver support.


## CI evidence update — 2026-12-15

- The earlier native candidate workflow [49401260735](https://github.com/amerhwitat/OctavianOS/actions/runs/49401260735) completed successfully. The newer candidate runs previously inspected were marked `action_required`; the documentation-only roadmap branch did not trigger a new native candidate build.
- A fresh OctavianOS candidate build remains blocked until the repository's required GitHub Actions approval is granted. Do not treat the earlier candidate result as validation of later source changes or this roadmap commit.
