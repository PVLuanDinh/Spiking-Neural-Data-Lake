# G10 `cap4d`: long-stream block rule, stream worlds, and the shift (DESIGN r2, 2026-12-14, PRE-DATA; lens A rounds 1-2 and lens B round 1 folded)

Code: PR 86 at 9076b1ab (table regenerated, goldens filled; lens A 2 rounds and lens B 2 rounds confirmed with folds,
all folded; settled under the owner's rule of 2026-12-11).

Discharges, as far as construction can, amendment N30's owed items 18d 1 (long-stream block rule), 2 (fresh
`cap4d` stream worlds), 4 (the shift's construction and check) and 5 (positions past 99 reachable through a role
map). Item 3 (the `cap4d` pilot) gets its own amendment once this is confirmed. Code: branch
`claude/project-thread-47j6si-cap` (PR 86). Nothing here has run on a learner, and no seed is claimed or read. Every
count below is a construction count. All of them were read with the proof and witness as committed, before any
learner existed.

## 1. The long-stream block rule (`capacity_family.dense_roles`)

Amendment 5's exhaustive search (`block_roles`) does not scale past G = 3. The `cap4d` rule is greedy and is built
generation by generation in draw order, so a shorter stream is a prefix of a longer one (red):

- TRAIN(0) is the first served position.
- For each g, EXAM(g) is the smallest unused position whose context codes are all taught by TRAIN 0..g. This is
  REQUIRED, as in amendment 5. Under `cap4d`, a code counts as taught when any of its holders is a taught TRAIN.
  If there is no such position, the stream ends at g generations.
- TRAIN(g + 1) is the first unused qualifying position after TRAIN(g), so the home meets its TRAIN ids in draw
  order.
- KEEP(g) and REDRAW(g) take the smallest unused qualifying positions, dealt KEEP, REDRAW alternately (slots 1, 4,
  2, 5, 3, 6), as amendment 5 does.
- If there is no TRAIN(g + 1), or too few decision ids, generation g is the last.
- The rule keeps one role per served id and reads no learner output. Its role map is GENERATED into
  `capacity_table.json` `roles.cap4d`, out to each world's own end. Each world's G is that map's length
  (`pg.generations("cap4d", world)`), printed by the self-check.

Measured on dev worlds 0 and 1 and on four of the new worlds before the table was written: without a shift the
rule reaches G = 25 on every world. That is E4's bound at K = 3 with REDRAW: 8G - 6 = 194 of 195 to 198 served.

## 2. The worlds

- 200-223 are the `cap4d` pilot block: 24 seeds, world = 200 + the seed's position, as cap4r's 100 + position.
  Seeds are claimed through the coordinator (the board), not here.
- 300-307 are the shift check's dev worlds (section 4), one per dev seed.
- Never 0, 1 or 100-123. Each world prints its own G bound. A world that serves fewer than the stream needs (G <
  DENSE_G) fails the self-check by name and goes back to A and B. No world is swapped.
- These are new stream worlds, so the table regen grows from about 9 minutes to about 30 (`warm` now builds the
  layouts in one process per CPU; the result is byte-identical).

## 3. The shift's construction (what moves at s)

**What the plan asks.** Section 5 says that on the claim stream the best value of a writable setting moves at a
pinned generation. 8c item 7 closed v1's candidates as "items per problem; share already met; both". v1's conveyor
could vary only the item count. On v1 the dev read found NO crossover, and the readout learning rate was
one-sided (0.02 cheapest at both item counts; result 2026-12-05). `cap4d` has a fixed item count (4, XOR), so the
item count cannot shift. That leaves **share already met**, which `cap4d` is the first family able to vary,
because its labelled codes may be any codes.

8c item 7 closed its list for v1; applying "share already met" to `cap4d` is an EXTENSION of that list, named
as one here. On `cap4d` a problem's context codes are always met, so its share of met codes is 2/4 before the
shift and at least 3/4 after.

**Lever (recommended, L-MET).** Before the shift (generations 0..s), no labelled code of a problem is met on the
home it meets. From s + 1 on, at least one is. Each problem is judged on its own home:
- EXAM(g) and TRAIN(g + 1) on TRAIN 0..g;
- KEEP(g) and REDRAW(g) on the fork (TRAIN 0..g + 1).

A decision's KEEP and REDRAW take their own generation's phase. This is 8c item 15: decision s's KEEP problems
keep the old shape, and the gap is counted from decision s + 1. The phase is a construction property and needs no
learner.

**Why this lever and not others (construction counts, worlds 0, 1 and 200-203, the draw-order rule above):**

| lever (before / after) | generations reached (G = 25, s = 6; then G = 20, s = 5) |
|---|---|
| L-MET: none met / at least one met | 25, 25, 25, 25, 24, 25; 25, 25, 25, 24, 25, 25 |
| both new / both met | 18, 24, 21, 17, 22, 22; 14, 24, 18, 18, 24, 17 |
| at most one met / both met | 15, 14, 19, 14, 15, 19; 9, 16, 14, 7, 9, 21 |
| context codes each held by one taught TRAIN / by at least two | ends at g = 1 to 3 on every world |
| L-MET, s = 7, with REDRAW (K = 3) | 8 on every world (the "none met" supply runs out) |
| L-MET, s = 6, no REDRAW: K = 3 / 5 / 8 | 39-40 / 28-29 / 7-20 |
| L-MET, s = 8 and 9, no REDRAW, K = 3 | 9 on one world at s = 8; 9-10 on three at s = 9 |

Every lever tried is listed, including the ones that starved. Ranking levers by how many generations a world
serves is a feasibility screen on construction counts. No learner was involved.

The strict "both met" forms starve because a home whose post-shift TRAINs add no new labelled code stops growing.
The holder-count form starves at once because few early problems have their context codes on a small home. L-MET
is the only form tried that serves every measured world at the pilot's length.

**Expected direction, written before any read (low confidence).** After the shift each problem asks the carried
learner to re-use a code that already sits in other answers. That is more interference, and it should push the
best fixed readout learning rate DOWN, where v1's carried learner already sat. **The honest risk is that v1's
one-sided result repeats: 0.02 best in both phases, no crossover.** By section 5's rule, a shift that moves no best
value is no shift: the stream is rebuilt by amendment, or TUNED-FIXED reads INCONCLUSIVE as on v1. Neither is
worked around.

**Not adopted.**
- A setting-side shift (for example, halving the teaching budget at s). This changes the scorer's environment,
  not the problems, and B is a pilot-pinned number.
- Flipping the label words at s. XOR already gives every code both labels, so the flip moves no bias.
- A home-aware redraw of the family. That would be a new version; L-MET reaches the length without one.

## 4. The check (section 5's generator check; 8d's form)

`g10_generator_dev capshift OUT SEED x8` walks dev seed i on world 300 + i for DENSE_G = 20 generations, at the
three rates (0.02, 0.06, 0.20), on the bare incumbent learner. It uses the same walk as v1's dev read:
- TRAIN goes to the carried learner;
- EXAM is sat on a copy;
- KEEP and REDRAW are sat on copies of a fork taught TRAIN g + 1;
- every problem is also sat on a fresh learner.

There is no Brain, no lake and no home. `readcapshift OUT` prints two pass lines:
- **Shift.** 8d's crossover with the shift at generation s + 1 = 7 (one family read). Best rate before and after on the carried
  arm's EXAM cost. It passes only when the best rates differ AND the paired difference is beyond 2 SE in both
  phases, in opposite directions.
- **Positive control.** 8c item 7: at least 7 of 8 KEEP and EXAM problems solved inside the cap at some rate,
  with the rate picked by 8d amendment item 7's rule.
- **Floor and cost to lose, per phase (8d's P2 and P3).** At the control's rate, fewer than half of the sittings
  may be solved at the first read: the fresh arm's KEEP and EXAM for P2, the carried arm's for P3. A phase whose
  problems are free cannot carry a crossover.

**What the result licenses (lens A folds 3, 4).**
- **A PASS is a candidate only.** Its two best rates are fixed. The repeat is 2b (d)'s read on the pilot's
  worlds 200-223 at those rates. If the pilot disagrees, TUNED-FIXED reads INCONCLUSIVE.
- **On a FAIL, the stream may be rebuilt at most once.** The new lever is named before any re-run, and the
  re-run uses fresh seeds and fresh worlds. The number of checks run is reported.
- **A positive-control fail** returns the stream to A and B.
- **A crossover against the written direction** still counts, and is reported as against it.
- **The result carries to the claim stream** only if that stream has the same lever (L-MET) and the same
  s = 6. Otherwise the check is re-run on fresh dev seeds and worlds by dated amendment. The check stream has
  REDRAW and the claim stream does not, so their role maps differ. The carry rests on the same lever and the
  same s only, and the claim amendment says so.
- **Goldens.** `GOLDEN_STREAM_TABLE` and `GOLDEN_ROLES` in `tests/test_capacity_dense_stream.py` are filled at
  the dated table commit, before any dev seed is claimed.

**The co-primary after s (lens A fold 6; 8c items 3, 9, 12 (c)).** Before s, every item is a new-code item, as
on v1. After s, a problem's items whose labelled code is met on the home are not new-code items (8c item 9). So
"cost on new codes" reads at most half of a post-shift problem's items, and "overall cost" reads all of them. A
problem with no new-code item counts only in overall cost. The order "new codes first, then overall" stands.
This is disclosed here, and the claim amendment restates it beside rung 2's sentence.

It is read once. Seeds: 8 fresh dev seeds from the board, outside 53000-53023 and the cap4d pilot block. It runs
on Luan's PC, with scratch NORD_HOME and SNDL_LIVE_HOME_GUARD=1 even though it touches no home. A fail goes to A and
B with no re-read on the same seeds. Section 2b (d)'s live-knob gate stays with the pilot (it reads KEEP cost
across the range on the campaign's own stream).

## 5. Pilot length and shift: construction numbers, not N30 18b's claim numbers (lens A folds 1, 2)

- **The pilot: DENSE_G = 20, K = 3 with REDRAW, s = 6.** s = 6 is the largest s at which every measured world
  serves the pilot with REDRAW (s = 7 starves at 8). The pilot is not a claim. With G = 20 the gap before its
  last 10 generations is 3, and at N = 3 N30 18b's rate grid is empty (1/3 > 0.2). So the pilot reports
  `lock_in` at 0.15 and 0.2 descriptively, and pins no rate.
- **The claim stream keeps L-MET and s = 6.** Without REDRAW, L-MET at s = 6 serves 39-40 generations at K = 3
  and 28-29 at K = 5 (construction counts above). Under 18b with s fixed at 6, N <= s gives N = 6 and G = 27
  (s + 1 + N = 13 = floor(27 / 2)), so r >= 1/6 at K = 3. N30's G = 39, s = 9 is NOT servable under L-MET: s = 9
  starves on half the worlds. This restates 18b's K = 3 row and goes into the claim amendment, not here. The
  claim amendment restates 18b's K = 3 AND K = 5 rows at s = 6. 18b's K = 5 row (G = 28, s = 7) breaks the carry
  rule, so at s = 6 both K = 3 and K = 5 take G = 26 or 27 (floor(G / 2) = 13), N = 6 and r >= 1/6. With s fixed,
  G is set by 18b's formula, not by the world's reach.
- **K = 5 and K = 8 cannot be read with REDRAW on this id grammar.** Slots 1-8 hold 2K ids only for K <= 4. N30
  18d item 3's "reversal rate at K = 3, 5, 8 (now servable)" is servable by count but not by grammar. K = 5 without
  REDRAW fits the slots but is not built: `CAP_ROLES` has 3 KEEP slots.
- **Dated edit of 18d item 3 (proposed):** the `cap4d` pilot reads the reversal rate at K = 3 only, as the cap4r
  pilot does. cap4r's E6.5 rider applies: if the reversal rate is above 0.2, the KEEP count goes back to A and B
  and is not raised by rule.

## 6. Questions for A and B (round 1 answers, lens A: Q1 yes with folds 5 and 6; Q2 yes with fold 1, K = 3 only;
Q3 separate check first, the pilot as the repeat)

1. L-MET as the lever, and its phase judged per role on the home each problem meets?
2. DENSE_G = 20, s = 6 for the pilot (r1); and K = 3 only (the grammar finding)?
3. The check as a separate dev read on worlds 300-307 before the pilot, or folded into the pilot (E6) on the pilot's
   own seeds? I recommend separate: a failed shift rebuilds the stream before the pilot spends its seeds.
