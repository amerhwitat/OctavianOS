# Agile implementation backlog — OctavianOS

**Loop:** Plan → Do → Check → Act. This repository consumes a pinned ChimeraIIOS source revision; source synchronization and Octavian-specific runtime acceptance are separate gates.

## Sprint 0 — source integrity (P0)
- Pin exact 40-character Chimera upstream revision in `vendor/chimera-ii-os/UPSTREAM_REVISION`.
- Verify vendored source files against that commit, including generated manifests and subtrees.
- CI must check out the pinned revision, never a moving `main`.
- Report missing files, modified files and intentional Octavian patches separately.

**Exit:** reproducible source-parity report with upstream SHA and per-file hashes.

## Sprint 1 — boot and initramfs (P0)
- Validate Spit Fire/Jasper/GRUB chain, menu visibility, explicit target selection and timeout behavior.
- Verify NEWC initramfs parser bounds, file types, checksums, path traversal rejection and archive termination.
- Verify Koronos ELF and Live/Installer/Recovery init payloads; do not substitute host binaries or test ELFs.
- Keep verbose boot logs and SVGA 800×600 target surfaces; use 12-frame Init fallback when MP4 is unavailable.

**Exit:** same-source boot traces and immutable artifact hashes.

## Sprint 2 — native Koronos integration (P0)
- Verify kernel/HAL/userspace ABI, syscall origin, PID1, scheduler, process lifecycle and VFS.
- Test AP startup and measured multi-CPU overlap; host scheduler tests are not SMP acceptance.
- Validate RAM-root fallback for Live/Installer/Recovery without silent disk formatting.
- Build native Aurora/Marine session handoff; no hosted browser preview as a native-session claim.

**Exit:** native runtime traces for Live, Installer, Recovery and Installed targets.

## Sprint 3 — desktop, localization and applications (P1)
- Synchronize desktop shell, profile manifests, icon assets and interaction contracts.
- Test scrollable windows/workspaces, taskbar variants, icon size modes, drag/drop and triple-click.
- UTF-8, Arabic shaping, BiDi and RTL across menus, terminal and installer.
- Integrate VoiceConnect as an optional real client, with explicit dependency and network permissions.

**Exit:** native compositor acceptance separated from web-preview tests; app launch smoke tests.

## Sprint 4 — command/driver/toolchain integration (P1)
- Sync canonical command catalog and verify actual providers and binaries.
- Driver inventory and safe signed-driver install/rollback.
- Optional compiler packages and per-language smoke builds.
- Import W2K-ASM as routine-level compatibility work, not an unqualified bulk source copy.

## Sprint 5 — installer/recovery and release (P0)
- Disk inventory, user-confirmed transactional writes, rollback, boot-manager preservation.
- BIOS/UEFI matrix and six-target identical-ISO evidence.
- Publish only immutable, checksummed release artifacts after all native gates pass.

Each PR records source SHA, workflow job links, artifact hashes, exact test results and blockers. Never report a vendored file match as proof of runtime integration.
