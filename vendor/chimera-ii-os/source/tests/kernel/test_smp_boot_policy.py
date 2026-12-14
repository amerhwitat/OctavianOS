#!/usr/bin/env python3
"""Guard single-CPU boot fallback and the independent SMP acceptance gate."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
source = (ROOT / "kernel/core/koronos.cpp").read_text(encoding="utf-8")
smp = (ROOT / "kernel/core/smp.cpp").read_text(encoding="utf-8")

# A missing/one-CPU AP configuration must not prevent uniprocessor boot.
assert "preempt_rc == 0 && f->logical_cpus > 1u" in source
assert "smp_rc = 0;" in source
assert "skipped: one logical CPU reported; continuing uniprocessor boot" in source
assert "BSP dispatch; AP overlap gate is separate" in source
assert "if (preempt_rc == 0 && smp_rc == 0)" in source

# The SMP self-test must require a real second CPU and prove repeated
# BSP/AP round acknowledgements, rather than relying on stale source spelling.
assert "if (((ebx >> 16u) & 0xFFu) < 2u)" in smp
assert "while ((state.ap_round < round || state.ap_saw_bsp < round)" in smp
assert "if (state.ap_round >= round && state.ap_saw_bsp >= round)" in smp
assert "state.overlap_samples = state.ap_round < state.ap_saw_bsp ? state.ap_round : state.ap_saw_bsp;" in smp
assert "state.overlap_samples == ROUNDS && state.ap_saw_bsp == ROUNDS" in smp
assert "state.ap_round < round" not in smp.split("for (uint32_t round", 1)[0]
print("single-CPU fallback and independent two-CPU round-trip SMP acceptance policy passed")
