#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
DESTDIR="${DESTDIR:-}"
install -D -m 0644 "$ROOT/voice/voiceconnect.json" \
  "$DESTDIR/etc/voiceconnect/voiceconnect.json"
install -D -m 0644 "$ROOT/packaging/voiceconnect/voiceconnect-p2p.desktop" \
  "$DESTDIR/usr/share/applications/voiceconnect-p2p.desktop"
printf 'Installed credential-free VoiceConnect profile and optional launcher under %s\n' "${DESTDIR:-/}"
