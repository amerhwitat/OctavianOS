#!/usr/bin/env bash
# OctavianOS native ISO builder — Live / Installer / Recovery on Koronos.
#
#   boot/iso/build-iso.sh [output.iso]
#
# Produces a BIOS+UEFI hybrid ISO whose GRUB menu boots the Koronos microkernel
# (Multiboot2) and hands each target its own ring-3 init payload:
#   * chimera-user-init-elf target=live|installer|recovery
# The target init is the production payload from kernel/targets/, not a probe.
#
# Requirements: nasm gcc g++ binutils grub-mkrescue xorriso mtools cpio gzip.
set -Eeuo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
VENDOR="$ROOT/vendor/chimera-ii-os/source"
OUT_ISO="${1:-$ROOT/build/native-iso/octavian-os-native-amd64.iso}"
WORK="$ROOT/build/native-iso"
ISO_ROOT="$WORK/iso"
KVER="$(git -C "$ROOT" rev-parse --short HEAD 2>/dev/null || echo snapshot)"

log() { printf '[native-iso] %s\n' "$*"; }

mkdir -p "$WORK"

for tool in grub-mkrescue xorriso nasm gcc ld cpio ffmpeg python3; do
  command -v "$tool" >/dev/null || { echo "ERROR: missing build tool: $tool" >&2; exit 2; }
done

log "1/6 building Koronos + ring-3 target payloads"
bash "$VENDOR/kernel/build-koronos.sh" >"$WORK/kernel-build.log" 2>&1 || {
  echo "ERROR: kernel build failed; see $WORK/kernel-build.log" >&2; exit 2; }
KELF="$VENDOR/build/koronos/x86_64/koronos.elf"
test -s "$KELF"
grub-file --is-x86-multiboot2 "$KELF" || { echo "ERROR: koronos.elf is not Multiboot2" >&2; exit 2; }
for t in live installer recovery; do
  test -s "$VENDOR/build/koronos/x86_64/target-init-$t.elf" || {
    echo "ERROR: production init for $t was not built" >&2; exit 2; }
done

log "2/6 building live/recovery initramfs"
bash "$VENDOR/tools/build-live-boot-binaries.sh" >"$WORK/live-boot-build.log" 2>&1 || {
  echo "ERROR: initramfs build failed; see $WORK/live-boot-build.log" >&2; exit 2; }
LB="$VENDOR/build/live-boot"

log "3/6 assembling ISO tree"
rm -rf "$ISO_ROOT"
mkdir -p "$ISO_ROOT/boot/grub" "$ISO_ROOT/boot/koronos" "$ISO_ROOT/boot/targets" \
         "$ISO_ROOT/boot/live" "$ISO_ROOT/boot/recovery" "$ISO_ROOT/boot/visual" \
         "$ISO_ROOT/install/installer" "$ISO_ROOT/payload/usr/lib/chimera/server-stack" "$ISO_ROOT/payload/usr/bin" "$ISO_ROOT/payload/usr/share/chimera/server-stack"
if [[ -d "$ROOT/rootfs/usr/lib/chimera/server-stack" ]]; then
  install -m 0644 "$ROOT/rootfs/usr/lib/chimera/server-stack/server-profiles.json" "$ISO_ROOT/payload/usr/lib/chimera/server-stack/server-profiles.json"
  install -m 0755 "$ROOT/rootfs/usr/lib/chimera/server-stack/chimera-server-stack" "$ISO_ROOT/payload/usr/lib/chimera/server-stack/chimera-server-stack"
  install -m 0755 "$ROOT/rootfs/usr/bin/chimera-server-stack" "$ISO_ROOT/payload/usr/bin/chimera-server-stack"
  python3 -m json.tool "$ISO_ROOT/payload/usr/lib/chimera/server-stack/server-profiles.json" >/dev/null
  bash -n "$ISO_ROOT/payload/usr/lib/chimera/server-stack/chimera-server-stack"
  if [[ -d "$ROOT/rootfs/usr/share/chimera/server-stack/examples" ]]; then cp -a "$ROOT/rootfs/usr/share/chimera/server-stack/examples/." "$ISO_ROOT/payload/usr/share/chimera/server-stack/"; fi
  log "Optional web/mail server management payload staged; services remain opt-in."
fi
# Open-source desktop mail catalog, launcher and Windows 2000 shell icon-role map.
mkdir -p "$ISO_ROOT/payload/usr/bin" "$ISO_ROOT/payload/usr/share/chimera/mail" "$ISO_ROOT/payload/usr/share/chimera/desktop" "$ISO_ROOT/payload/usr/share/applications"
install -m 0755 "$ROOT/tools/mail/koronos-mail" "$ISO_ROOT/payload/usr/bin/koronos-mail"
install -m 0644 "$ROOT/apps/mail-clients.json" "$ISO_ROOT/payload/usr/share/chimera/mail/mail-clients.json"
install -m 0644 "$ROOT/desktop/applications/w2k-shell-icon-map.json" "$ISO_ROOT/payload/usr/share/chimera/desktop/w2k-shell-icon-map.json"
install -m 0644 "$ROOT/desktop/optional_apps_catalog.json" "$ISO_ROOT/payload/usr/share/chimera/desktop/optional_apps_catalog.json"
install -m 0644 "$ROOT/apps/desktop-application-catalog.json" "$ISO_ROOT/payload/usr/share/chimera/desktop/desktop-app-catalog.json"
install -m 0644 "$ROOT/desktop/applications/koronos-mail.desktop" "$ISO_ROOT/payload/usr/share/applications/koronos-mail.desktop"
install -m 0644 "$ROOT/desktop/applications/outlook-express-compat.desktop" "$ISO_ROOT/payload/usr/share/applications/outlook-express-compat.desktop"
for app in thunderbird evolution geary claws-mail kmail; do install -m 0644 "$ROOT/desktop/applications/$app.desktop" "$ISO_ROOT/payload/usr/share/applications/$app.desktop"; done
python3 -m json.tool "$ISO_ROOT/payload/usr/share/chimera/mail/mail-clients.json" >/dev/null
python3 -m json.tool "$ISO_ROOT/payload/usr/share/chimera/desktop/w2k-shell-icon-map.json" >/dev/null
bash -n "$ISO_ROOT/payload/usr/bin/koronos-mail"
log "Open-source mail client catalog and W2K shell icon roles staged; clients remain user-installed."
cp -f "$KELF" "$ISO_ROOT/boot/koronos/koronos.elf"
for t in live installer recovery; do
  cp -f "$VENDOR/build/koronos/x86_64/target-init-$t.elf" "$ISO_ROOT/boot/targets/target-init-$t.elf"
done
if [ -d "$LB/boot/live" ]; then cp -f "$LB/boot/live/"* "$ISO_ROOT/boot/live/" 2>/dev/null || true; fi
if [ -d "$LB/boot/recovery" ]; then cp -f "$LB/boot/recovery/"* "$ISO_ROOT/boot/recovery/" 2>/dev/null || true; fi
[ -f "$ROOT/boot/live/desktop-sessions.json" ] && cp -f "$ROOT/boot/live/desktop-sessions.json" "$ISO_ROOT/boot/live/"
for f in installation.img installation-manifest.json installer-contract.json installation_phases.json installer_profiles.json; do
  src="$ROOT/build/live-boot/boot/install/$f"
  [ -f "$src" ] || src="$LB/boot/install/$f"
  [ -f "$src" ] && cp -f "$src" "$ISO_ROOT/install/installer/$f"
done

log "3b/6 staging the AI knowledge database"
KB="$ROOT/config/ai/knowledge-db.json"
test -s "$KB" || { echo "ERROR: knowledge database missing: $KB" >&2; exit 2; }
mkdir -p "$ISO_ROOT/boot/ai"
cp -f "$KB" "$ISO_ROOT/boot/ai/knowledge-db.json"
python3 "$ROOT/tools/ai/knowledge_db.py" validate --db "$ISO_ROOT/boot/ai/knowledge-db.json" >/dev/null || {
  echo "ERROR: staged knowledge database failed validation" >&2; exit 2; }

log "3d/6 staging media, apps, docs and workflow payload"
python3 "$ROOT/tools/iso/stage_payload.py" --root "$ROOT" --iso "$ISO_ROOT" --limit-mb 200
test -s "$ISO_ROOT/payload/MANIFEST.json" || { echo "ERROR: payload manifest missing" >&2; exit 2; }

log "4/6 staging boot artwork, all wallpapers and SVGA Init animation"
# Preserve every checked-in wallpaper/artwork source, not just the single GRUB
# fallback image. Keep source directories separate and retain relative names.
mkdir -p "$ISO_ROOT/boot/visual/backgrounds/live-image" "$ISO_ROOT/boot/visual/backgrounds/aurora" "$ISO_ROOT/boot/visual/backgrounds/splash"
while IFS= read -r -d '' artwork; do
  rel="${artwork#"$ROOT/live-image/artwork"/}"
  cp -f -- "$artwork" "$ISO_ROOT/boot/visual/backgrounds/live-image/$rel"
done < <(find "$ROOT/live-image/artwork" -type f \( -iname '*.png' -o -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.webp' -o -iname '*.svg' \) -print0 | sort -z)
if [[ -d "$ROOT/desktop/aurora/assets" ]]; then
  while IFS= read -r -d '' artwork; do
    rel="${artwork#"$ROOT/desktop/aurora/assets"/}"
    cp -f -- "$artwork" "$ISO_ROOT/boot/visual/backgrounds/aurora/$rel"
  done < <(find "$ROOT/desktop/aurora/assets" -type f \( -iname '*.png' -o -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.webp' -o -iname '*.svg' \) -print0 | sort -z)
fi
if [[ -d "$ROOT/boot/splash" ]]; then
  while IFS= read -r -d '' artwork; do
    rel="${artwork#"$ROOT/boot/splash"/}"
    cp -f -- "$artwork" "$ISO_ROOT/boot/visual/backgrounds/splash/$rel"
  done < <(find "$ROOT/boot/splash" -type f \( -iname '*.png' -o -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.webp' -o -iname '*.svg' \) -print0 | sort -z)
fi
test "$(find "$ISO_ROOT/boot/visual/backgrounds" -type f | wc -l)" -ge 30
# Stage the same Init.mp4 used by the desktop and a deterministic 800x600
# numbered PNG sequence for systems without a working MP4 decoder.
VIDEO="$ROOT/desktop/aurora/assets/Init.mp4"
test -s "$VIDEO" || { echo "ERROR: Init.mp4 source missing: $VIDEO" >&2; exit 2; }
mkdir -p "$ISO_ROOT/boot/visual/init-frames"
cp -f "$VIDEO" "$ISO_ROOT/boot/visual/Init.mp4"
bash "$ROOT/tools/artwork/extract-init-frames.sh" "$VIDEO" "$WORK/init-frames" 800x600
bash "$ROOT/tools/artwork/verify-init-frames.sh" "$WORK/init-frames"
cp -a "$WORK/init-frames/." "$ISO_ROOT/boot/visual/init-frames/"
cp -f "$ROOT/tools/boot/octavian-boot-visual.sh" "$ISO_ROOT/boot/visual/play-init-media.sh"
chmod 0755 "$ISO_ROOT/boot/visual/play-init-media.sh"
test -s "$ISO_ROOT/boot/visual/Init.mp4"
test -s "$ISO_ROOT/boot/visual/init-frames/manifest.json"
test -s "$ISO_ROOT/boot/visual/init-frames/frame-00001.png"
cat > "$ISO_ROOT/boot/visual/visual-manifest.json" <<'EOF'
{"schema":"OCTAVIAN-BOOT-VISUAL-1","preferred_mode":"800x600","video":"Init.mp4","frame_fallback":"init-frames","frame_size":"800x600","frame_rate":12,"backgrounds":"backgrounds/","verbose_log":"chm.log=verbose"}
EOF
python3 - "$ROOT" "$ISO_ROOT" <<'PY' || true
import os, subprocess, sys
root, iso = sys.argv[1], sys.argv[2]
assets = [
    ("desktop/aurora/assets/octavian-octopus-background.svg", "boot/grub/octavian-octopus-background.png"),
    ("boot/splash/octavian-octopus-background.svg", "boot/grub/octavian-octopus-background.png"),
]
for src, dst in assets:
    s = os.path.join(root, src)
    d = os.path.join(iso, dst)
    if os.path.exists(s):
        os.makedirs(os.path.dirname(d), exist_ok=True)
        try:
            subprocess.run([sys.executable, "-c", "import cairosvg,sys;cairosvg.svg2png(url=sys.argv[1],write_to=sys.argv[2],output_width=1920)", s, d], check=True)
            break
        except Exception:
            continue
PY
if [ ! -f "$ISO_ROOT/boot/grub/octavian-octopus-background.png" ]; then
  # Fall back to the repository wallpaper so the GRUB menu always has art.
  if command -v convert >/dev/null; then
    convert "$ROOT/live-image/artwork/wp01.jpg" -resize 1920x1080^ -gravity center -extent 1920x1080 -strip \
      "$ISO_ROOT/boot/grub/octavian-octopus-background.png" 2>/dev/null || true
  fi
fi

cp -f "$ROOT/boot/iso/grub.cfg" "$ISO_ROOT/boot/grub/grub.cfg"
for cfg in boot/jasper/live.cfg boot/jasper/install.cfg boot/jasper/recovery.cfg boot/jasper/diagnostics.cfg \
           boot/jasper/safe.cfg boot/jasper/retro.cfg boot/jasper/jasper.cfg boot/installation/menu.cfg \
           boot/spitfire/spitfire-menu.cfg; do
  [ -f "$ROOT/$cfg" ] || continue
  mkdir -p "$ISO_ROOT/$(dirname "$cfg")"
  cp -f "$ROOT/$cfg" "$ISO_ROOT/$cfg"
done

log "5/6 validating menu contract"
grep -q "ai-knowledge-db" "$ISO_ROOT/boot/grub/grub.cfg" || { echo "ERROR: no knowledge-db module in menu" >&2; exit 2; }
for t in live installer recovery; do
  grep -q "target-init-$t.elf chimera-user-init-elf target=$t" "$ISO_ROOT/boot/grub/grub.cfg" \
    || grep -rq "target-init-$t.elf chimera-user-init-elf target=$t" "$ISO_ROOT/boot/jasper" "$ISO_ROOT/boot/installation" 2>/dev/null || {
      echo "ERROR: no ring-3 init module staged in the menu graph for target=$t" >&2; exit 2; }
done
test -s "$ISO_ROOT/boot/live/chimera-live-initramfs.img" || { echo "ERROR: live initramfs missing" >&2; exit 2; }
test -s "$ISO_ROOT/boot/recovery/chimera-recovery-initramfs.img" || { echo "ERROR: recovery initramfs missing" >&2; exit 2; }

log "6/6 building hybrid BIOS+UEFI ISO"
mkdir -p "$(dirname "$OUT_ISO")"
rm -f "$OUT_ISO"
grub-mkrescue -o "$OUT_ISO" "$ISO_ROOT" >"$WORK/grub-mkrescue.log" 2>&1 || {
  echo "ERROR: grub-mkrescue failed; see $WORK/grub-mkrescue.log" >&2; exit 2; }
sha256sum "$OUT_ISO" | tee "$OUT_ISO.sha256"
xorriso -indev "$OUT_ISO" -report_el_torito plain -report_system_area plain > "$OUT_ISO.boot-report.txt" 2>&1 || true
printf 'ISO      : %s\nCommit   : %s\nKernel   : %s\nTargets  : live installer recovery (ring 3)\n' \
  "$OUT_ISO" "$KVER" "$KELF"
