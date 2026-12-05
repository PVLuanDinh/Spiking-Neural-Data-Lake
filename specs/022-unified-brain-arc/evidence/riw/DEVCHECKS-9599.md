# Pre-freeze dev-seed checks (seed 9599 only; PREREG-RIW a5 s2 "a4 FINDING"; disclosed only, change no bar, arm or REF)
1. Probe-draw spread (reading A): INPUT-ONLY at (64, 256) under probe sub-seeds 1-4: RS 0.4765, 0.4435, 0.5181, 0.4333
   (pilot/out_s1/probe_*). Range 0.085, SD about 0.038. The a4 gaps (-0.057 to -0.112) lie inside this spread, so they
   are consistent with probe-draw variance; reading B (a width penalty) is not supported by them.
2. Norm-matched tile vs rotation (reading B): identity_gain at (64, 256), paired on one probe draw, -0.0102 (all four amp
   runs share it; pilot/out_s1/amp_*/selfcheck_9599_64_256.json). Spread after pairing and norm matching: 0.010.
3. Leak sweep at (64, 256), gain vs REF: amp 0.01 +0.031, 0.02 +0.019, 0.03 +0.035, 0.05 +0.030 (non-monotone: the
   paired difference itself carries online-trajectory noise of about 0.01-0.02). Rule: amp whose gain is closest to
   DELTA_POOL + 0.02 = 0.04 -- STRUCK 2026-12-05: the sweep sat below where the leak registers at the wider cells
   ((700, 256) reads ~0 at every amp 0.01-0.05; (64, 2048) mixed-sign); a6 adds a written selection rule and an upward sweep.
Disclosure: R4's Dec 2 contrast compared two widths (two probe draws), so it carried this spread; R4 is not re-read.
