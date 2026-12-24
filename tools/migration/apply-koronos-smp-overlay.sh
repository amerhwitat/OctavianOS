#!/usr/bin/env bash
# Apply the explicitly versioned AP startup/CPU-local overlay to the vendored
# source tree before native kernel, ISO, or QEMU acceptance builds.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
VENDOR="$ROOT/vendor/chimera-ii-os/source"
OVERLAY="$ROOT/kernel/overlays/chimera-smp"
EXPECTED_REVISION="95cfa496b1e8f642f9987d60b41dd9b20dc2b686"

test -d "$VENDOR/kernel"
test "$(tr -d '\r\n' < "$OVERLAY/UPSTREAM_REVISION")" = "$EXPECTED_REVISION" || {
  echo "ERROR: AP startup overlay revision mismatch" >&2
  exit 1
}
files=(
  kernel/core/smp.cpp
  kernel/core/interrupt.cpp
  kernel/include/chimera/interrupt.h
  kernel/arch/x86_64/ap_trampoline.asm
  kernel/core/cpu_local.cpp
  kernel/include/chimera/cpu_local.h
  kernel/core/dpc.cpp
  kernel/include/chimera/dpc.h
  kernel/core/Kbuild
  kernel/build-koronos.sh
)
for path in "${files[@]}"; do
  test -s "$OVERLAY/$path"
  install -D "$OVERLAY/$path" "$VENDOR/$path"
  cmp -s "$OVERLAY/$path" "$VENDOR/$path"
done
echo "Applied Chimera AP startup/CPU-local overlay from $EXPECTED_REVISION"
