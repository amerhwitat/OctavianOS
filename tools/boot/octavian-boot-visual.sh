#!/usr/bin/env bash
# Runtime hook for the Octavian live/desktop init to show the startup animation.
set -Eeuo pipefail
VISUAL_DIR="${OCTAVIAN_BOOT_VISUAL_DIR:-/boot/visual}"
RUN_DIR="${OCTAVIAN_RUNTIME_DIR:-/run/octavian}"
LOG="${OCTAVIAN_BOOT_LOG:-$RUN_DIR/boot-visual.log}"
VIDEO="$VISUAL_DIR/Init.mp4"
FRAMES="$VISUAL_DIR/init-frames"
mkdir -p "$RUN_DIR"
log(){ printf '[%s] %s\n' "$(date +%H:%M:%S)" "$*" | tee -a "$LOG"; }
log "Octavian boot visual hook started; preferred display mode is SVGA 800x600"
if [[ -s "$VIDEO" ]] && command -v mpv >/dev/null 2>&1; then
  if mpv --fs --no-terminal --loop-file=no --keep-open=no "$VIDEO" >>"$LOG" 2>&1; then
    log "Init.mp4 played successfully"
    exit 0
  fi
  log "mpv could not decode/render Init.mp4; trying frame sequence"
fi
if [[ -s "$VIDEO" ]] && command -v gst-launch-1.0 >/dev/null 2>&1; then
  if gst-launch-1.0 -q filesrc location="$VIDEO" ! decodebin ! videoconvert ! autovideosink sync=false >>"$LOG" 2>&1; then
    log "Init.mp4 played successfully through GStreamer"
    exit 0
  fi
  log "GStreamer could not decode/render Init.mp4; trying frame sequence"
fi
if [[ -s "$FRAMES/manifest.json" ]] && command -v feh >/dev/null 2>&1; then
  feh --fullscreen --auto-zoom --cycle-once --slideshow-delay 0.083333 --hide-pointer "$FRAMES"/frame-*.png >>"$LOG" 2>&1
  log "SVGA frame sequence completed"
  exit 0
fi
log "No usable video decoder or SVGA image viewer; startup animation unavailable"
exit 1
