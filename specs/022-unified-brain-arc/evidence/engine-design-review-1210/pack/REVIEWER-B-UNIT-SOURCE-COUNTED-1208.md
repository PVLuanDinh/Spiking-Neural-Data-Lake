# Reviewer B: unit-source re-cut counted run, seeds 50190-50197 (PR 23 c63353fcb)

Signed by reviewer B, 2026-12-08 ~11:00Z. Read: README.md, READ.json and all 24 per-job json files at
c63353fcb; per-seed counts and the paired table recomputed from the per-job files (they match READ.json).

## Signed reading: INCONCLUSIVE (as the frozen script reads it)

- counted_solve: GROWTH 8/8, SHAM 5/8, BARE 0/8. No fault, no VOID, precondition met on all 8 (n = 8).
- vs BARE: 8 for, 0 against = GROWTH beats BARE. vs SHAM: 3 for (50191, 50194, 50197), 0 against, fewer
  than 6 discordant = INCONCLUSIVE. SHAM 5/8 > 2, so no "selected units beat random units" claim.
- Route differs by arm: all 8 GROWTH solves are certificate INSTALLS on night 1 (ablation robust
  CAPACITY_IN_BAND on every seed: the admitted units were necessary); 0 GROWTH seeds solved by learning.
  SHAM's 5 are 1 install (50190) and 4 LEARNED online in the teach phase (epochs 50-100) after an admit.

## Sentence for Luan

"On one small test problem, over 8 fresh seeds, growing new neurons let the brain solve a problem it
could not solve without them (8 of 8 against 0 of 8). In every one of those 8 the answer weights were
installed at sleep from the brain's own proof that a solution exists, not learned step by step. Adding
random neurons instead also worked on 5 of 8, 4 of them by ordinary learning, so this run does not show
that choosing the neurons beats adding them at random."

## Notes (B)

- Scope: one fixture (i.S1C0, posed dev fixture with staged a2 units), 8 seeds, cloud, dormant code. No
  live claim; the install's first live use is Luan's (CONSOLIDATE_LIVE).
- Over-growth harm: GROWTH admits - k* = 0 on 6 seeds, 1 on 50191 and 50194; SHAM 0 to 3.
- Observation, unexplained and not part of the reading: the selected units lift capacity only to the
  certificate's band edge (install needed every time), while random units made the problem learnable
  online on 4 seeds. If a learned route matters, the next look is a pre-registered learned-only
  comparison of GROWTH vs SHAM units (margin each set of units gives under the reader's own rule),
  not a re-read of these seeds.
- Guard label as recorded: GUARD_OTHERS proves ii.xor's and c1d's held_out against planted answers;
  ii.twin's is learned.

## Dated line (reviewer B, 2026-12-08 16:38Z)

The counted run bound P without `teach_key: cold_v1` (tests/unit_source_recut.py at 89d6019ee, `_bind_p`,
lines 211-216), so every teach took the warm path. After an admit, the warm teach context carries the admitted
unit's arrivals and traces while the held read clears them; the learnability replay on 50193 (de6716133) shows
the stuck item taught on an input that differs from its read key. So the online-learning half of this run
(SHAM 4 learned, GROWTH 0 learned) was taught on warm keys and says nothing yet about which units are learnable;
the "Notes (B)" observation that selected units only lift to the band edge while random units made the problem
learnable is withdrawn as a reading until a cold-key replay answers it. The INCONCLUSIVE reading and the install
counts (installs read cold keys) are unaffected. In the sentence for Luan, "4 of them by ordinary learning" is
taught-on-warm-keys learning. Author's matching line: d90ee1c3e.
