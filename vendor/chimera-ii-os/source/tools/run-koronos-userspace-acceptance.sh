#!/usr/bin/env bash
# Run the native Koronos userspace acceptance test with a real disk reboot.
# QEMU is restarted between the persistence write and read phases so the
# second boot starts with fresh virtual CPU/APIC state (including under OVMF).
set -euo pipefail

TARGET="${1:?target required: live|installer|recovery}"
FIRMWARE="${2:?firmware required: bios|uefi}"
case "$TARGET" in live|installer|recovery) ;; *) echo "invalid target: $TARGET" >&2; exit 2;; esac
case "$FIRMWARE" in bios|uefi) ;; *) echo "invalid firmware: $FIRMWARE" >&2; exit 2;; esac

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/build/userspace-acceptance/$TARGET"
ISO="$OUT/koronos-$TARGET.iso"
DISK="$OUT/acceptance-disk.raw"
FIRST_LOG="$OUT/qemu-$FIRMWARE-first-boot.log"
SECOND_LOG="$OUT/qemu-$FIRMWARE-second-boot.log"
LOG="$OUT/qemu-$FIRMWARE.log"

test -s "$ISO"
truncate -s 64M "$DISK"
QEMU=(qemu-system-x86_64 -smp 2 -m 512M -cdrom "$ISO"
  -drive "file=$DISK,format=raw,if=none,id=koronosdisk"
  -device virtio-blk-pci,drive=koronosdisk,disable-modern=on
  -boot d -display none -serial none -monitor none -no-shutdown
  -debugcon "file:$FIRST_LOG" -global isa-debugcon.iobase=0xe9)

if [ "$FIRMWARE" = uefi ]; then
  OVMF_CODE=""
  OVMF_VARS=""
  for candidate in /usr/share/OVMF/OVMF_CODE_4M.fd /usr/share/OVMF/OVMF_CODE.fd /usr/share/edk2/ovmf/OVMF_CODE.fd; do
    if [ -f "$candidate" ]; then
      vars_candidate="${candidate/CODE/VARS}"
      if [ -f "$vars_candidate" ]; then OVMF_CODE="$candidate"; OVMF_VARS="$vars_candidate"; break; fi
    fi
  done
  if [ -z "$OVMF_CODE" ] || [ -z "$OVMF_VARS" ]; then
    echo "ERROR: matching OVMF code/vars images were not installed" >&2
    find /usr/share -iname 'OVMF_*.fd' -print >&2 || true
    exit 1
  fi
  cp "$OVMF_VARS" "$OUT/OVMF_VARS.fd"
  QEMU+=(-drive "if=pflash,format=raw,unit=0,readonly=on,file=$OVMF_CODE"
         -drive "if=pflash,format=raw,unit=1,file=$OUT/OVMF_VARS.fd")
fi

# The native persistence self-test intentionally resets the machine after
# writing its marker. -no-reboot makes QEMU exit at that boundary instead of
# retaining a warm-reset APIC state. We then boot a fresh QEMU process against
# the same disk and require the on-disk marker to be read back successfully.
set +e
timeout 120s "${QEMU[@]}" -no-reboot
first_rc=$?
set -e
if ! grep -Fq "[NST ] PERSIST WRITE PASS" "$FIRST_LOG" ||
   ! grep -Fq "[NST ] REBOOTING FOR PERSISTENCE CHECK" "$FIRST_LOG"; then
  cat "$FIRST_LOG" 2>/dev/null || true
  echo "ERROR: first boot did not reach the verified persistence reboot boundary (qemu exit=$first_rc)" >&2
  exit 1
fi

SECOND_QEMU=("${QEMU[@]}")
for i in "${!SECOND_QEMU[@]}"; do
  if [[ "${SECOND_QEMU[$i]}" == "file:$FIRST_LOG" ]]; then SECOND_QEMU[$i]="file:$SECOND_LOG"; fi
done
set +e
timeout 120s "${SECOND_QEMU[@]}" -no-reboot
second_rc=$?
set -e
cat "$FIRST_LOG" "$SECOND_LOG" > "$LOG"
cat "$LOG"

grep -Fq "[NST ] SELFTEST PASS" "$SECOND_LOG"
grep -Fq "[NST ] PERSIST READ PASS" "$SECOND_LOG"
python3 "$ROOT/tests/boot/verify-userspace-handoff.py" "$TARGET" "$LOG"
grep -Fq "USERSPACE SYSCALL RETURNED TO RING3" "$SECOND_LOG"
grep -Fq "USER INIT SYSCALL: target=$TARGET init_pid=" "$SECOND_LOG"
grep -Fq "KORONOS PID1 ACTIVE: target=$TARGET init_pid=" "$SECOND_LOG"
echo "Candidate ring-3 launch and disk persistence passed target=$TARGET firmware=$FIRMWARE first_qemu_exit=$first_rc second_qemu_exit=$second_rc (production payload acceptance remains separate)"
