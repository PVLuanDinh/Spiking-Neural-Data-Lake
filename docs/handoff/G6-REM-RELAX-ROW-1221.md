# G6 (e) row draft: which rows REM relaxes (2026-12-21, for reviewers A+B)

Finding (G2 E5 dev probe, /mnt/project-files/g2/e5-dev-probe-1221/E5-DEV-PROBE-1221.md, reviewers A+B):
the staged bout's `rem` relaxes only the argmax row of each recombination, so a row pushed down by
conflicting teaching is never relaxed, and its consolidated old memory cannot re-emerge through sleep.

## Checked on the code (owner of the runner: this thread, G6 part (e))

- REAL in the runner: `engine/staged_sleep_bout.py::_run_bout`, rem branch: `li = ixn._argmax_label(...)`
  then `stack.relax(li, 1)`; no other row is ever relaxed. The new `noise` / `noise_uniform` stages inherit it.
- NOT on the live tick: no Brain path calls the runner automatically. Its callers are `Brain._r2_run_bout`
  (persistent bouts, invoked by instruments), R3's F5 campaign (`sleep_plasticity_ab`), `replay_hydration`,
  and the E5 probe (`learner_bout`). `Brain._sleep_tick` does not call `relax`. So the gap is in every staged
  bout's REM, not in today's nightly tick; it would become live the moment a scheduler runs staged bouts.
- The probe's night 2 (every row relaxed) at the REGISTERED budget (7 x 64 = 448 rem presentations): A
  recovered on 4/4 seeds (1.0, 0.75, 1.0, 1.0) and B_priv equal to the argmax runner on every seed (0.25,
  0.5, 0.5, 0.5). B_priv eroded only on the 20x longer night (8862 steps), with deposits OFF (the probe's
  isolation; the staged bout's nrem stages re-deposit B in a real bout).

## Proposed row

- **Rule:** each REM / drive presentation relaxes EVERY row that has a cascade, one diffusion step each
  (parameter-free; reads no label; the forward argmax is still computed and reported, never used to pick
  the relaxed row). Recommendation over the alternatives below.
- **Versioning (needed, not optional):** R2 redoes persisted bouts by re-running the plan. A pending
  `staged-bout.v1` bout redone under a new rule would mismatch its digests and refuse a restart. So the rule
  is a new profile `staged-bout.v2`; v1 plans keep the argmax rule forever (redo-exact), new bouts write v2.
  F5's post-data records stay v1 and are not re-read.
- **Compute disclosed:** relax steps per presentation become n_rows (today 1). Presentations are unchanged,
  so C19 (staged vs flat equal presentations) is unaffected; relax steps are reported per stage and per row
  in the participation census.

## Reds

1. After A then conflicting B teaching, a rem-only v2 bout relaxes A's row at least once (v1: zero; the
   probe measured 0 of 643).
2. On the E5 fixture, deposits OFF, 448 rem presentations: v2's A score >= v1's on every dev seed and
   B_priv >= v1's on every dev seed (the probe's numbers as the expectation, read on fresh dev seeds).
3. A v1 plan redoes exactly under the new code (crash before checkpoint, fresh process); a v2 plan likewise.
4. Row choice reads no label: the guard refuses a labelled drive item before any relax (existing red kept).
5. Per-row relax counts in the census equal presentations x 1 for every cascaded row.

## Alternatives weighed

- Winner + runner-up (the competing pair): fixes the two-task case, but with three or more conflicting
  tasks the oldest can still sit at rank 3 forever. Loses to "every row" on P4b.
- Rows within a fixed fraction of the winner's drive: needs a new constant tuned on data (P8 risk).
- Relax rows round-robin, one step per presentation (equal compute to today): every row eventually relaxes,
  but n_rows times slower; the registered budget would no longer reach the old row on a large readout.
