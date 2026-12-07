# Correction to PR 55's BYTE-DIFF-1207.md (dated 2026-12-07 ~23:15Z; A+B confirmed the reading)

For: `specs/022-unified-brain-arc/evidence/r2-dev-1206/machine-15000-diff/BYTE-DIFF-1207.md` (PR 55,
ff89c35d) and the owed row "GROWER REFIT CROSS-PLATFORM DIVERGENCE". This file holds the text. The
edit on PR 55's branch is for that branch's owner to make.

- Owed-row title becomes: "R2 seed 15000 cross-platform divergence: refit not implicated (trace
  f3bedaee); sources = libm exp + perception tier".
- Sources (design r1 sec 5, this directory):
  1. One glibc-vs-UCRT `math.exp` rounding (a 0.502-ulp near-halfway case) in session 1's only grower
     percept (PopulationEncoder.activations, feature 57).
  2. The perception tier. The machine boot found e-prop perception checkpoints and perceived real
     frames from the second wake tick. The cloud found none and ran the synthetic "stdlib" tier.
     (Confirmed on the machine by the `--all` run's asset record and P-c, pending.)
- The 15000 reading "no criterion flips" compared two DIFFERENT perception tiers. It shows that the
  R2 criteria hold on two tiers. It does not show one input replaying alike on two platforms.
- The counted cloud P1-P3 claim (T103 MET) names its tier: synthetic (stdlib; no e-prop checkpoint,
  packs present).
- The owed machine counted run records the perception tier and asset shas. It is not a replication
  of the cloud run unless the tiers and shas match.
- C4 (A+B): comparisons refuse rows with unequal or unnamed tiers/asset shas. Built for this trace:
  `compare_dir` refusal + red `test_refit_xplat_compare_refusal.py`. For R2 rows it is owed by the
  R2 instrument owner (rows do not yet record tier or shas). R2-c7 scope = same platform (glibc vs
  UCRT, named). Replaying Luan's lake in the cloud is not bit-guaranteed.
- A portable pin, if chosen later, is its own row with its cost measured at Luan's scale. It covers
  every wake-path transcendental, including numpy SIMD (np.exp, tanh, ...). Switching it on live goes
  in the restart ask.
- A's separate finding (P3-type): the asset fallback is silent. The tier and asset shas should be
  named at boot and recorded on rows, and a live boot that expects real-frame assets and does not
  find them must be named, never silent. Site: brain.py:895-965 (perception setup) with
  `_model_asset` (brain.py:338). Routed to the perception owner.
