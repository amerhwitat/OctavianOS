# Mobile Flash Tool — safe Android OTA helper

Device inventory and signed Android OTA sideload helper; not a universal firmware flasher.

## Commands
```bash
bash mobile/flash-tool/build-tool.sh
bash mobile/flash-tool/chimera-mobile-flash.sh devices
bash mobile/flash-tool/chimera-mobile-flash.sh inspect SERIAL
bash mobile/flash-tool/chimera-mobile-flash.sh verify OTA.zip PROFILE.json PUBLIC_KEY
bash mobile/flash-tool/chimera-mobile-flash.sh sideload SERIAL OTA.zip PROFILE.json PUBLIC_KEY SERIAL:MODEL
```

The profile schema is `CHIMERA-ANDROID-OTA-PROFILE-1` and requires exact product/model, `adb-sideload`, `ota-zip`, `allow_sideload=true`, and `data_policy=preserve`. The OTA must have a detached signature at `OTA.zip.sig`; the supplied trusted public key verifies it with SHA-256. Android recovery must independently accept the manufacturer's package signature and anti-rollback policy.

Back up contacts and files first using supported device/vendor tools. A preserve-data OTA does not guarantee migration of third-party app data. Apple devices and vendor-specific firmware restore flows are outside this helper.

No OEM authorization, bootloader-lock, FRP, Verified Boot, secure-boot, or signing bypass; no raw partition writes or generic fastboot flashing. Unsupported or locked devices must use the owner's official vendor authorization process. The build output is a helper-tool archive, not a mobile firmware image.
