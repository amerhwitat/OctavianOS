# Release acceptance status — 2026-12-07

This ledger separates OctavianOS host/desktop CI from native Koronos production acceptance.

## Source and build evidence

- Inspected source commit: `36465ea1cb5151b5e1f6731af8229aa8d2d4b0df`.
- Native desktop suite workflow run [47877398562](https://github.com/amerhwitat/OctavianOS/actions/runs/47877398562): completed successfully; artifact `octavian-native-desktop-components` was published. This artifact is not a complete installable OS image.
- Desktop artwork/layout contracts passed on the inspected commit.
- Open PR #278 contains SVGA intro fallback and desktop icon controls; it remains unmerged and must pass its own full checks before integration.
- Open source-sync PRs must be reconciled against their exact source snapshots; do not treat a vendored snapshot as proof of runtime parity.
- The documentation-only acceptance update does not change kernel, init, driver or installer implementation.

## Acceptance blockers — not accepted

- Native Koronos PID 1, production scheduler/context switching and process lifecycle.
- Native VFS and persistent storage.
- BIOS/UEFI boot and verified Live, Installer, Recovery and installed-OS handoff.
- Native graphical-session screenshot from the target OS, not a browser preview.
- Native Arabic/English font, shaping, bidi and taskbar language switching.
- Physical NIC, display and audio driver acceptance.
- Complete Java, C/C++, Perl, Python and .NET runtime/compiler integration.
- System-manager KPI/process-tree controls, shared RNN/LLM node exchange and full application integration.
- Transactional dual-/multi-boot preservation and rollback.
- Physical VoiceConnect peer and TURN-only tests.

## Release gate

Keep desktop preview and hosted/native-component CI results labelled accurately. A browser shell, hosted Linux process, source sync, or component artifact does not certify an independently bootable OctavianOS/Koronos system. Require immutable hashes, full-image BIOS/UEFI logs, installation/recovery traces, and hardware evidence before acceptance.
