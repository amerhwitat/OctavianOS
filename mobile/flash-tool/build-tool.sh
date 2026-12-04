#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "$0")/../.." && pwd)"
OUT="${1:-$ROOT/dist/mobile-flash-tool}"
mkdir -p "$OUT"
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT
mkdir -p "$STAGE/chimera-mobile-flash-tool"
cp "$ROOT/mobile/flash-tool/chimera-mobile-flash.sh" "$ROOT/mobile/flash-tool/README.md" "$STAGE/chimera-mobile-flash-tool/"
tar -C "$STAGE" -czf "$OUT/chimera-mobile-flash-tool.tar.gz" chimera-mobile-flash-tool
sha256sum "$OUT/chimera-mobile-flash-tool.tar.gz" > "$OUT/chimera-mobile-flash-tool.tar.gz.sha256"
echo "Tool bundle created. This is not a firmware image and does not flash a device."
