#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/run" "$tmp/etc"
export AURORA_RUNTIME_PROFILE_FILE="$tmp/run/profile"
export AURORA_SYSTEM_PROFILE_FILE="$tmp/etc/profile"
export AURORA_CMDLINE_FILE="$tmp/cmdline"
export AURORA_PROFILE_RESOLVER="$ROOT/userspace/bin/aurora-profile-resolve"
: > "$AURORA_CMDLINE_FILE"
resolve() { sh "$AURORA_PROFILE_RESOLVER"; }
[[ "$(resolve)" == aurora ]]
printf '%s\n' marine > "$AURORA_SYSTEM_PROFILE_FILE"
[[ "$(resolve)" == marine ]]
printf '%s\n' freexp > "$AURORA_RUNTIME_PROFILE_FILE"
[[ "$(resolve)" == freexp ]]
export CHIMERA_DEFAULT_DESKTOP=freewin11
[[ "$(resolve)" == freewin11 ]]
printf '%s\n' 'quiet aurora.profile=marine' > "$AURORA_CMDLINE_FILE"
[[ "$(resolve)" == marine ]]
printf '%s\n' invalid > "$AURORA_CMDLINE_FILE"
[[ "$(resolve)" == freewin11 ]]
unset CHIMERA_DEFAULT_DESKTOP
"$ROOT/userspace/bin/aurora-profile-set" aurora
[[ "$(cat "$AURORA_RUNTIME_PROFILE_FILE")" == aurora ]]
[[ "$(cat "$AURORA_SYSTEM_PROFILE_FILE")" == aurora ]]
if "$ROOT/userspace/bin/aurora-profile-set" invalid; then
  echo "invalid profile was accepted" >&2
  exit 1
fi
echo "Aurora four-profile resolution tests passed"

# The live image installs the resolver beside the session scripts and
# sources the generated session.conf under nounset-safe defaults.
grep -q 'bin/aurora-profile-resolve' "$ROOT/userspace/Makefile"
grep -q 'SESSION_CONF=.*AURORA_SESSION_CONF' "$ROOT/userspace/bin/aurora-session"
