# OctavianOS — Integration and Mobile Production Acceptance
Date: 2026-12-12
Status: acceptance plan; not a declaration of completed implementation.

## Native integration
- Track the freestanding Koronos boot chain separately from hosted runtime success.
- Validate bootloader-to-kernel handoff, native init, VFS, process lifecycle, drivers, compositor and desktop session without hosted Linux services.
- Every integration must identify the exact upstream ChimeraIIOS commit and preserve source-sync manifests.

## Desktop
- Integrate native desktop profiles through a stable session/window/input ABI.
- Browser previews and asset builds are not desktop-session acceptance.
- Exit: each claimed profile launches as a native session, with window/input tests, logs and target screenshots.

## Mobile delivery
- Maintain separate Android and iOS build, signing, installation, upgrade, backup, restore and recovery gates.
- APK/IPA build success is not physical-device acceptance.
- Execute physical-device upgrade/backup/restore tests on supported devices with user-authorized developer/OEM procedures.
- Firmware flashing is strictly OEM-authorized. Do not bypass bootloader locks, Verified Boot, FRP, anti-rollback, signature checks or device-owner restrictions. Do not generate or flash firmware without explicit device-specific authorization and verified recovery path.
- Exit: documented device model/build, OS version, signing identity, backup integrity, restore verification, rollback and user consent evidence. An iOS IPA build does not imply permission or capability to sideload/flash.

## VoiceConnect integration
- Consume the same authenticated discovery, room directory, peer identity and transport protocol as VoiceConnect-P2P.
- Test permission prompts, background lifecycle, network transitions, NAT traversal and TURN-only fallback.
- Exit: two physical devices on independent external networks complete authenticated discovery, explicit approval, ICE nomination, bidirectional media/data, relay-only test, disconnect and reconnect.

## Cross-repo synchronization
- Record source repository, branch, commit, file manifest and generated artifacts for every sync.
- Never report byte-for-byte parity without a generated comparison manifest.

## Definition of done
Reviewed code, reproducible build, target-specific tests, signed/verified artifacts where applicable, SHA-256, installation/rollback evidence and a reviewer-reproducible report.
