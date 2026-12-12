# G10 rung C, (alpha) timing gate: RESULT (read once, 2026-12-06 ~20:50Z). Planted LP only, no build, no live change

Criteria: composition criterion draft, frozen 0ed08edf + A+B changes da07c60d + A+B lines a7c5c5fe. Script
`/mnt/project-files/g10/alpha-gate.py` (scipy linprog highs; theta 1.0, tau 8, window 12, w_max 4.0, floor
0.031/4.0 = 0.00775). Rows: `g10-composition-alpha-gate/grid.json` (204 cells, every cell reported).
SIGNED by A+B 20:41Z (correction folded). Nothing to Luan before.

## Form (ii), no clear at event start ("needs a reader-reset change", ruling-level): DEAD
- 60 cells: PASS 0, FRAGILE 12, BELOW FLOOR 48, NO WITNESS 0.
- Best exact normalised margin 0.0200 (t_post 13, delay 0, gap 0); best robust -0.0112 (no robust witness anywhere).
- The 12 FRAGILE cells are all at t_post 13-16. At the posed reader's default t_post 64, gap 0, exact margins are
  1.4e-5 to 3.7e-5 (A's packet arrives ~130 ticks before Q, so only B's tail is left).
- Against the recorded prediction (form (ii) only): "dead at gap 0" held; "passes, if any, only at t_post 13-16"
  held in the weaker form (only fragile cells there, no pass at any t_post or gap).

## Form (i), buffered delivery inside Q's window (the form alpha would build): PASSES, at offsets 1..10 only
- 144 cells: PASS 100, FRAGILE 21, BELOW FLOOR 0, NO WITNESS 23.
- PASS set = every ordered pair (a_A, a_B) in {1..10} x {1..10}, both orders and equal ticks.
  Robust normalised margin 0.0313 (1,10) to 0.0765 (1,1): 4.0x to 9.9x the floor.
- Shifts checked per passing cell (line 3): 9 on 81 cells, 6 on 18 (a row or column at offset 1), 4 on 1 (1,1).
- Witness at every passing cell (corrected by A+B, 20:41Z): any w_R in [-w_max, 0] gives the same margin; the
  witness is two-arrival coincidence on the GOAL row (one GOAL PSP stays below theta, two cross it); GREET must
  not excite Q's unit (w_R <= 0). The solver's w_R = -4.0 is a vertex, not the mechanism (A checked 100/100 cells
  at w_R = 0 and -0.5). w_G 0.79 to 0.99 at the solver's optimum.
- FRAGILE 21 = any offset 11 (exact passes, robust fails): the +1 shift moves the later arrival to 12, which acts
  only after the window's last step, so (G,G) cannot fire. NO WITNESS 23 = any offset 12, same reason. Window-edge
  arithmetic, not a port property.

## Consequences, by the frozen rules
- Alpha is not dead: it goes to G3 as a design row (scale line, restore-compatibility line, ruling-H amendment,
  return-weights retention answer, G3's owed line fe7020af).
- Line (1) (A): the row pins a delivery offset inside {1..10} x {1..10} and keeps the +/-1 margin.
- Line (2) (B): this pass shows only that the port's arithmetic allows an AND witness once packets are re-timed.
  It does not show the learner finds it. The G3 row must carry the learnability check (R-STDP on the return
  weights reaching the witness on fixture seeds) before any claim.
- Form (ii) stays dead, so alpha needs buffered delivery (a route change), not only a reset change.

## A+B signature (20:41Z) and design-row additions for G3
Signed on counts and verdicts (both recomputed cells). Correction folded above. G3's row also carries:
- (a) The learnability check targets the feasible w_G interval at m = floor for the pinned offset (B: about
  0.58-1.10 at (1,1)), every non-target row <= 0. R-STDP must land inside that interval.
- (b) Label count: with K answers, every non-target source row <= 0. The coincidence covers only the AND of one
  shared target label; OR, or a different label per part, needs its own gate row before any claim.
- (c) Code pins (PR 44 e1ba3a34, `growth/grown_code.py`): `_psp` returns 0 for dt <= 0 (lines 69-70), so an
  arrival at offset a adds nothing at step a; `_drive` adds afferents as w x psp(t - arrival) (line 78);
  `latency` fires at the first t in 1..window with drive >= threshold (lines 83-85). Hence firing at the step
  after the later arrival, and offset 12 gives no witness.

Platform key: Linux 6.18.44, py 3.14.6t, numpy 2.5.5/scipy 1.18.1 openblas 0.3.34.237.2.
