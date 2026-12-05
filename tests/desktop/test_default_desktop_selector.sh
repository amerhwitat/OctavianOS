#!/usr/bin/env bash
set -Eeuo pipefail
root="$(mktemp -d)"
trap 'rm -rf "$root"' EXIT
export HOME="$root/home"
export XDG_CONFIG_HOME="$root/config"
mkdir -p "$HOME" "$XDG_CONFIG_HOME"
bash vendor/chimera-ii-os/source/tools/desktop/set-default-desktop.sh freewin11
grep -qx 'default_desktop=freewin11' "$XDG_CONFIG_HOME/chimera/desktop.conf"
bash vendor/chimera-ii-os/source/tools/desktop/set-default-desktop.sh freexp
grep -qx 'default_desktop=freexp' "$XDG_CONFIG_HOME/chimera/desktop.conf"
if bash vendor/chimera-ii-os/source/tools/desktop/set-default-desktop.sh invalid; then exit 1; fi
echo "OctavianOS default desktop selector tests passed"
