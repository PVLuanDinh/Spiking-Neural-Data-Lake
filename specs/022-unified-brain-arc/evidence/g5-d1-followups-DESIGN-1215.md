# G5 D1 follow-up rows: scoring the carried state, and harder cells (DESIGN DRAFT r0, 2026-12-15)

Status: design only. No seed is claimed and nothing runs from this text. It follows the signed D1 confirmatory RESULT
(`g5-readout-variants.md`, "RESULT 2026-12-15 (G5 D1 confirmatory, AMD-6.11)", PR 25 f49a8dfc). The coordinator
relayed the instruction to start both rows at 2026-12-15 20:10Z, saying row A matters most. Both rows use fresh seeds.
Nothing here re-reads 11410-11425 or 11510-11525.

## 0. What D1 left open (facts from the signed rows)

- S1C0/S1C1, on every seed of the dev block and of the confirmatory block: RSTDP_D (carry) 1.000; @reset,
  @neuter_reset and EXPANSION_H exactly 0.500 (the construction's exact bound: delayed_cue 2.3); @neuter_carry
  1.000.
- D.4's statistic refuses a constant paired gap (ruling 9, `g5_readout_cells.reading`: degenerate = NOT MET). So the
  largest possible effect reads NOT MET.
- @neuter_carry zeroes the recurrent weights but keeps the leak (`v = v*lam + injected`, note (e)). At span 1 the
  leak alone carries the cue across one filler turn. So even a scored carry-vs-reset gap would credit "carried
  state", not "recurrent state".
- S0C1 and PD-R3 sit at ceiling: carry, neuter_carry, DELTA and SOM all read 1.000 through E.S1.

Two separate claims therefore stay open:
- (S) carried state matters: carry beats reset on a state cell;
- (R) recurrence adds beyond the leak: carry beats neuter_carry.

Row A scores (S). Only row B's span cell can reach (R).

## 1. Row A: a reading that can score a constant gap (D1-CG)

**Problem.** Ruling 9 is a board-wide convention for superiority contrasts. Its stated purpose is "one convention for
every G/R row in one integration" (record 2.4). Under it, t is undefined at zero variance and a degenerate contrast
reads NOT MET, even when every seed moves the same, maximal way. Ruling 9a already reads NON-INFERIORITY bars by
their common value, so the board has accepted a common-value reading in one direction.

**Proposal (r0).** A row-local reading `reading_sign` for this row's superiority contrasts only. Ruling 9 stays as it
is for every other row, D1 included.
- Count non-tied seeds (|d| > TIE_TOL): k positive and m negative.
- MET iff m = 0, k >= 7 of 8 (one-sided exact sign test: P(>= 7 of 8 | p = 1/2) = 9/256 = 0.035; 8 of 8 = 0.0039),
  AND mean d >= DELTA_CG = 0.25 (half of the exact-bound gap 0.5 on a two-label state cell; set before data).
- Degenerate gaps are allowed: a constant +0.5 on 8 of 8 reads MET; a constant 0 reads NOT MET (k = 0).
- The paired t is printed beside, never gating. Using two tests OR-ed would inflate the false-positive rate, so the
  sign rule REPLACES t for this row.
- Constructed tests: constant +0.5 MET; 6 of 8 positive and 2 tied NOT MET; 7 positive and 1 negative NOT MET; a
  constant +0.05 NOT MET (floor); the D1 confirmatory S1 rows would read MET (named as the motivating data, never
  re-read).

**Why this is not fishing (to be judged).** The rule is prompted by D1's rows, so it is data-motivated. It is decided
only on fresh seeds, for a pre-named contrast. The floor and the sign threshold are fixed here, and the motivating
block is never re-read.

**Cells and contrasts.**
- (S) bar: S1C0 and S1C1, RSTDP_D - RSTDP_D@reset, by `reading_sign`. Both cells must be MET (no majority rule).
- Reported beside: carry - neuter_carry and carry - neuter_reset on both S1 cells, by the same reading.
- Instrument as D1: E.S1 reader, PD_POOL_CONFIG, the brain factory pool, win32 CAMPAIGN_ENV (or a fresh dated env
  binding).
- Its claim sentence is fixed in advance: "carried state (leak included) is needed for the state cells", never
  "the reservoir's recurrence".

**Seeds.** 8 dev (diagnostic, AMD-4 form) + 8 confirmatory + 8 reserve, fresh, inside G5's 11000-11999 and outside
every spent or exposed range. The coordinator claims them.

**Board question.** Ruling 9 is the board's. Row-local use needs the board's line (coordinator) and both reviewers.
If the board would rather amend ruling 9 itself (for example "9b: a degenerate superiority contrast is read by
`reading_sign`"), that would be a separate dated ruling and would not reopen any past row.

## 2. Row B: harder cells

### B1. A harder state-free capacity cell (owed by AMD-6.11)

- Need: an S0-type cell (no state needed) where E.S1 through neuter_carry does NOT reach 1.000, so a carry-vs-other
  contrast has room.
- Candidate: G2's C1-d (one turn "P Q R1 R2", label p XOR q, splits are disjoint distractor combinations, so
  held-out means novel combinations). It is state-free and held-out. T131 measured R at 0 of 10 solved there; E.S1
  through the pool is unmeasured. Alternates: ac1d, aii.
- Selection rule, fixed before any screen: on fixture seeds 261003-261018 only, the first candidate in the order
  [c1d, ac1d, aii] whose E.S1 RSTDP_D@neuter_carry mean held-out accuracy is <= 0.85 AND whose RSTDP_D is >= 0.60.
  None qualifying = row B1 NOT BUILT (reported).
- Bar: the D.4 PD-R2 S0C1 shape (carry - neuter_carry) and the PD-R3 shape, by D.4's t reading (these gaps are not
  expected to be constant). The H64 certificate rule is carried by name.

### B2. A span cell that can separate recurrence from the leak (serves claim R)

- Need: a state cell whose cue must survive more filler turns than the leak alone can carry.
- Construction: G2's delayed-cue S1C0 with F filler turns (today F = 1): CUE -> FILLER x F -> probe. The exact 0.5
  bound for stateless readers holds for every F (the probe text does not depend on the cue).
- This needs G2 problem code (a filler-count parameter plus its construction tests B1-B3 for each F). It is asked of
  the G2 owner, as the cq problems were.
- Selection rule, fixed before any screen: on fixture seeds only, the smallest F in {2, 4, 8, 16} at which
  RSTDP_D@neuter_carry mean <= 0.60 while RSTDP_D >= 0.80. None qualifying = recurrence does not out-carry the leak at
  these spans on fixtures; reported, B2 NOT BUILT.
- Bar: carry - neuter_carry on the chosen F, by row A's `reading_sign` (the gap may be constant), with carry - reset
  reported beside.
- Its sentence is fixed in advance: "recurrent weights carry the cue across F turns where the leak alone does not".

## 3. Order and cost

1. Row A first, because it needs no new problem code: rule + tests, a dated pre-data amendment, two reads, then the
   board line, dev (diagnostic), confirmatory. About 5 minutes per block on the PC.
2. B1 screen on fixtures (cloud), then its amendment.
3. B2 waits on G2's filler-count code. Then the fixture screen, amendment, and blocks.

## 4. Open questions for the reviewers

Q1. Is row-local `reading_sign` (replacing t for row A) acceptable under ruling 9, or must the board amend 9?
Q2. Are DELTA_CG = 0.25 and "7 of 8 with no negative" right?
Q3. Does row A add anything for the goal if (R) stays unreached, or should B2 come first?
Q4. B1/B2 selection thresholds and candidate orders: are they pre-data enough, given that the D1 rows were seen?

## 5. r1: two fresh reads folded (2026-12-15). Where this section and sections 0-4 differ, this section wins.

Reads of r0 (0c9793d1). Statistics/plan lens: CONFIRM WITH CHANGES. Mechanism lens: CONFIRM WITH CHANGES, with two
BLOCKING findings on row B. The mechanism lens measured on fixture seeds 261003-261005 in a throwaway home.

### 5.1 Measured facts that change section 0

- **One-turn cells cannot separate the pool modes.** PD_POOL_CONFIG is TUNED {k 8, w 0.25, lambda 0.9, g 4,
  T_in 1}, and each episode starts from a reset pool. On c1d, ac1d and aii (one turn), carry, reset, neuter_carry
  and neuter_reset give byte-identical probe vectors. On i.S0C1 they differ, so D1's S0C1 "capacity" gap comes
  from the 3-turn history (CUE, FILLER, probe), not from capacity within one turn.
- **neuter_carry keeps the cue by more than the leak.** Under a constant filler ("box"), hard reset after
  threshold turns units into periodic firers, and their phase holds the cue. neuter_carry probe vectors still
  differ by cue in 8-22 of 256 units at every F up to 128, and 2-7 single units code c perfectly up to F = 64. The
  leak bound alone (0.9^F) would predict decay. With fillers that vary per episode and do not depend on the cue,
  neuter_carry's single-unit codes fall to 0-1 by F = 8-64, while carry keeps 1-8. Section 0's "leak" is
  re-worded: what neuter_carry keeps is **leak + threshold-reset phase**. Note (e) gets the same correction by a
  dated line when row A's amendment is written.
- **The exact 0.5 bound holds for every F** (confirmed): the probe text depends only on (p, q), and each probe text
  appears once with c = 0 and once with c = 1.

### 5.2 Row A (D1-CG), changes

- **False-positive rate, corrected.** With m = 0 and the tie pattern given, the null rate is 2^-n' for n' non-tied
  seeds under sign-symmetric differences: 1/128 at n' = 7, 1/256 at n' = 8. S1C0 and S1C1 share seeds, so the joint
  rate is <= 1/128, not the product. (r0's 9/256 counted one negative, which the rule forbids.)
- **Ruling 9 needs a prospective ruling 9b; row-local choice is not enough.** The 2026-10-03 lead read
  (g3-growth-loop.md, around line 372) judged a uniform win on all eight seeds reading NOT MET as "the cost of the
  convention, disclosed, not a reason to change it", and record 2.4's purpose is one convention for every row.
  Row A therefore asks for a dated, prospective **ruling 9b**: "a row may pre-register `reading_sign` in place of t
  for a superiority contrast; no past row is re-read". Without 9b, row A is NOT BUILT.
- **Claim sentence (replaces r0's).** "The pool's carried state (leak and threshold-reset phase included) lets E.S1
  read the cue on S1C0/S1C1, where the reset twin sits at the exact 0.5 bound." "Needed" is dropped, because any
  reader above 0.5 on S1 uses state by construction.
- **A red that can fire in the pipeline (P8).** Before the dev block, on fixtures: a cue-blind carry arm (cues
  shuffled within a seed, so the cue carries no label information) must read NOT MET against reset under
  `reading_sign`. If it reads MET, HALT.
- **Predicted outcome, stated now.** MET, at 16 of 16 cell-seeds at +0.5. Row A is a pre-registered replication
  that scores a known pattern, and its write-up says so.
- **Tests.** The motivating case is a synthetic vector of eight +0.5 values, never loaded from the 11410 records.
  Fewer than 8 seeds (a halted cell) reads NOT MET. `reading_sign` sits beside `reading` in g5_readout_cells
  (about 20 lines, TIE_TOL reused). `reading` and ruling 9 are untouched.

### 5.3 Row B, rebuilt

- **B1 (capacity) is NOT BUILDABLE as r0 wrote it.** On one-turn cells every mode gives the same vectors, so carry -
  neuter_carry is 0 whatever the screen returns. A B1 cell needs at least 2 turns: for example a fixed, label-free
  lead-in turn before the C1-d probe. It also needs build work: PD_CELLS entries, the DELTA/PC/SOM arms (today
  added on S0C1 only), and a real H64 certificate per new cell (cert_for and read_d1 know only S0C1). B1 waits on
  G2 for the lead-in form.
- **B2 (span), changes.**
  - Fillers vary per episode and are drawn independently of the cue (constant fillers let threshold-reset phase
    hold the cue).
  - Grid {4, 16, 64}.
  - Screen thresholds: RSTDP_D@neuter_carry mean <= 0.55 while RSTDP_D >= 0.85, so the gap the screen admits (at
    least 0.30) exceeds DELTA_CG.
- **B2 is G2 work, more than a parameter.** episode_i hard-codes one FILLER. delayed_cue.HISTORY_WINDOW = 3 and
  taught_campaign's ExplicitHistory controls would no longer contain the cue once F > 1, so the window (F + 2?)
  needs G2's ruling. The B1 bucket checks must cover the new filler words.
- **B1 screen notes.** AII already fails the screen: neuter_carry read 0.9688 in both D1 blocks. Fixture pools
  (261003-261018) are drawn independently of counted seeds, so screening on them costs power, not false positives.
  The carry floor is a "does it learn" floor.
- **Q3, settled.** Row A goes first: it is the only row that can produce a reading today. The G2 asks for B1's
  lead-in form and B2's varied-filler, F-turn cells go out now, in parallel.

### 5.4 Asks (to the coordinator)

1. Ruling 9b, as worded in 5.2: dated, prospective, through both reviewers, recorded where ruling 9 lives.
2. G2: (a) delayed-cue S1C0/S1C1 with F varied, cue-independent fillers (F in {4, 16, 64}), with construction
   tests B1-B3 per F and a HISTORY_WINDOW ruling; (b) a C1-d form with one fixed, label-free lead-in turn.
3. After 9b: a 24-seed board block (8 dev, 8 confirmatory, 8 reserve) inside 11000-11999 for row A.

### 5.5 Build placement (found while starting the build)

`instruments/g5_readout_cells.py` is a D1 BOUND_SOURCE. Editing it would make the signed D1 records fail
`record_citable`. So `reading_sign` will not go beside `reading`. It goes in row A's own new module (registered in
REGIONS and run_selfchecks, with a dormancy row until 9b), which imports TIE_TOL from g5_readout_cells. The build
waits for 9b, so that a module never ships whose only reader is not yet allowed.

### 6. Row B screen on G2 2.21 (dated 2026-12-15, fixtures 261003-261010 only; no counted seed)

Screen (`evidence/g5-d1-cg-1215/rowB-screen/`, script screen.py.txt, rows.jsonl; arms through `pd_cell` with
PD_CELLS and the arm list patched in-process, no bound source edited; ~2.5/7/25 s per cell at F 4/16/64). Means over
8 fixture seeds (carry / neuter_carry; reset and neuter_reset read 0.500 everywhere):

| cell | F=4 | F=16 | F=64 |
|---|---|---|---|
| i.S1C0.fF | 0.898 / 0.898 | 0.621 / 0.734 | 0.566 / 0.734 |
| i.S1C1.fF | 0.621 / 0.637 | 0.531 / 0.566 | 0.570 / 0.543 |

**No cell passes the 5.3 screen** (carry >= 0.85 with neuter_carry <= 0.55). Where carry learns (S1C0 F=4),
neuter_carry reads the same; at F >= 16 carry falls toward chance and neuter_carry is at or above it. The
single-unit fact of 5.1 (neuter_carry codes fade by F = 8-64 under varied fillers, carry keeps 1-8 units) does not
become reader accuracy for E.S1 at PD_EPOCHS 30. **Row B2 is HELD as designed**: no pre-registration is written and
no block is asked. Open causes (not tested): E.S1 drops order/state too thinly at long F; 4 filler sequences per epoch
let the reader key on filler identity; 30 epochs too few. B1 (c1d.lead) is unaffected by this screen.

### 7. Row B1 screen on c1d.lead (dated 2026-12-21, fixtures 261003-261010 only; no counted seed)

`evidence/g5-d1-cg-1215/rowB1-screen/` (b1.py.txt, rows.jsonl; pd_cell with the cell registered in-process, no
bound source edited). Means over 8 fixture seeds, carry / reset / neuter_carry / neuter_reset (RSTDP_BRAIN beside):
c1d.lead 0.833 / 0.844 / 0.875 / 0.844 (0.812); plain c1d 0.844 / 0.844 / 0.844 / 0.844 (0.875).

**c1d.lead fails the screen**: the lead-in turn makes the modes differ, but carry is not above reset or
neuter_carry (neuter_carry is the highest). The pool's recurrence adds no within-episode capacity here that E.S1
can read. **Row B1 is HELD** with B2: no pre-registration, no block. Both rows of "harder cells" now say the
same thing at fixture level: on these readers, carried state helps only when the cue is the last thing seen.

### 8. Reader or pool? An exact-readout diagnostic (dated 2026-12-21, fixtures 261003-261010; dev only)

Prompted by two research rounds (Hayes & Kanan 2020 SLDA as a no-forgetting challenger; reservoir-memory review,
which said "test the reader first"). `exact-readout-diag/` (diag.py.txt, rows.jsonl): on the same probe-time pool
vectors E.S1 reads, an exact batch ridge (lambda 1) and an SLDA (shared covariance, shrink 0.1) fit on the teach
stream and score the future split. Means over 8 fixtures, carry / neuter_carry:

| cell | ridge | SLDA | E.S1 (section 6) |
|---|---|---|---|
| S1C0 F=4 | 0.930 / 0.965 | 0.938 / 0.945 | 0.898 / 0.898 |
| S1C0 F=16 | 0.707 / 0.785 | 0.727 / 0.773 | 0.621 / 0.734 |
| S1C0 F=64 | 0.609 / 0.781 | 0.613 / 0.762 | 0.566 / 0.734 |
| S1C1 F=4 | 0.777 / 0.785 | 0.770 / 0.797 | 0.621 / 0.637 |
| S1C1 F=16 | 0.582 / 0.637 | 0.566 / 0.609 | 0.531 / 0.566 |
| S1C1 F=64 | 0.594 / 0.613 | 0.590 / 0.613 | 0.570 / 0.543 |

**Reading (dev, no claim).** E.S1 leaves 0.03-0.16 on the table (most on S1C1 F=4), so the reader costs something.
But an exact, optimal linear reader sees the same ordering: neuter_carry >= carry everywhere, and carried state
is near chance by F=16-64. **The pool, not the reader, loses the cue**; recurrence at TUNED gain scrambles what
leak + reset phase keep. SLDA is therefore not the fix for rows B1/B2. As a readout challenger it is admissible
(order-free, no forgetting; Luan's 2026-12-11 rule allows lambda = 1), but its O(N^2) covariance does not scale to
the brain's target size; any arm needs a dated pre-data amendment and an owner call under P4d.
**Next, from the research round (ranked):** (1) sparse input (25% of units) with near-critical gain; (2) a
turn-clocked chain; (3) gated latch units; (4) adaptive thresholds on ~30% of units (log-uniform tau); (5)
facilitation on recurrent synapses. Each has a falsifiable prediction on carry - neuter_carry at F=16/64; all are
pool changes (D1 bound sources), so each is a new row on a scratch pool, never a D1 edit.

### 9. Pool change (1), sparse input + lower recurrent gain: prediction BEFORE the run (dated 2026-12-21; EXPLORATORY)

Dev sweep on a scratch pool (`pool-sweep1/sweep.py.txt`), fixtures 261003-261010 only, no board seeds, no D1
bound source edited (the script wraps `pd_pool` at run time). Pool = the TUNED reservoir with recurrent weights
x `wscale` and input weights kept on a seeded `infrac` share of units (rest zeroed); neuter_carry uses the same
input mask with recurrent weights 0. Reader = the exact ridge of section 8. Grid: wscale {0.25, 0.5, 0.75, 1.0}
x infrac {0.25, 0.5, 1.0} (12 points; 1.0/1.0 = section 8's baseline) on cells i.S1C0 and i.S1C1 at F=16 and 64.

**Prediction (written before any grid row except two smoke rows on 261003):** at one or more grid points, the
8-fixture mean on i.S1C0 F=16 has carry >= 0.785 (section 8's ridge neuter_carry) AND carry - neuter_carry >=
+0.05, with |carry - neuter_carry| <= 0.05 on i.S1C0 F=64. **Falsified** if no grid point gives
carry - neuter_carry >= +0.05 on i.S1C0 F=16. S1C1 is report-only. With 12 points a hit is a lead for a
pre-registered row (fresh seeds, one named point), not evidence; every point is reported.

### 10. Pool change (1): result (dated 2026-12-21; EXPLORATORY, fixtures 261003-261010; dev only)

384 rows, `pool-sweep1/rows.jsonl` (no crash). 8-fixture means, carry / neuter_carry (carry - neuter_carry), ridge:

| i.S1C0 F=16 | infrac 0.25 | infrac 0.5 | infrac 1.0 |
|---|---|---|---|
| wscale 0.25 | 0.645 / 0.703 (-0.059) | 0.660 / 0.707 (-0.047) | 0.680 / 0.785 (-0.105) |
| wscale 0.5 | 0.660 / 0.703 (-0.043) | 0.707 / 0.707 (+0.000) | 0.660 / 0.785 (-0.125) |
| wscale 0.75 | 0.578 / 0.703 (-0.125) | 0.664 / 0.707 (-0.043) | 0.645 / 0.785 (-0.141) |
| wscale 1.0 | 0.602 / 0.703 (-0.102) | 0.699 / 0.707 (-0.008) | 0.707 / 0.785 (-0.078) |

i.S1C0 F=64: carry - neuter_carry is -0.08 to -0.22 at every point. S1C1 (report): -0.10 to +0.05 everywhere,
largest +0.047 (F=64, 0.25/0.5), carry never above 0.62. The 1.0/1.0 point reproduces section 8 (0.707 / 0.785).

**PREDICTION FALSIFIED.** No grid point gives carry - neuter_carry >= +0.05 on i.S1C0 F=16 (best +0.000), and
carry never reaches 0.785. Change (1) is **not supported on this grid** (wscale 0.25-1.0, infrac 0.25-1.0; 8
fixtures; ridge reader) and is not pursued further. This is weak evidence: per-fixture deltas are wide (at
0.25 / 1.0 they run -0.625 to +0.19, SE of the mean about 0.09; fixture 261008 has carry above neuter at every
point), so a true +0.05 effect could be missed, and gains below 0.25 or other sparsities were not tried. No
mechanism is claimed: the gap does not shrink steadily with gain, and at wscale 0.25 only 0-5.5% of probe-time
spikes differ from neuter while accuracy moves by steps of 1/32, so reader/test-set brittleness may carry as
much of the gap as recurrence. Changes (2)-(3) (a turn-clocked chain, gated latch units) hold the cue by
construction rather than by tuned dynamics and are the next candidates.
Reads (two fresh lenses, 2026-12-21): method CONFIRM WITH CHANGES (means recomputed, order a11d188a0 before
6c02d0099 verified; wording + duplicate script copy folded), code-as-built CONFIRM WITH CHANGES (patch reaches
both modes; wscale is the only recurrent gain, g scales input drive only; w_in rows = units; no leak; mechanism
sentence and power line folded).

### 11. Pool change (4), adaptive thresholds (ALIF): prediction BEFORE the run (dated 2026-12-21; EXPLORATORY)

Ranked 4th by the research round, run next because (2)-(3) need a turn signal or a cue-selective gate the
pool does not have, while (4) is the LSNN memory mechanism (Bellec et al. 2018; Salaj et al. 2021) and needs
only per-unit state. Scratch pool `pool-alif/alif.py.txt`, wrapping `pd_pool` at run time (no D1 bound source
edited): on a seeded 30% of units the kernel's per-unit threshold is 1.0 + a, a decays each tick by exp(-1/tau)
(tau log-uniform 4-256 ticks; one tick per turn at T_in 1) and jumps by beta on a spike. Both carried modes
(carry, neuter_carry) get the same adaptation; beta 0 is today's pool (smoke: reproduces section 9's 261003 row).
Grid beta {0, 0.1, 0.2, 0.5}; cells i.S1C0 / i.S1C1 at F=16 and 64; **16 fixtures 261003-261018** (section 10
showed 8 are underpowered); exact ridge reader.

**Prediction (written before any grid row except two smoke rows on 261003, beta 0 and 0.2):** for one or more
beta > 0, in either mode, the 16-fixture mean on i.S1C0 F=16 is at least +0.05 above the larger beta-0 mean
of the two modes, and the same arm is at least +0.03 above it on i.S1C0 F=64. **Falsified** if no beta > 0
in either mode reaches +0.05 on i.S1C0 F=16. S1C1 report-only. A hit is a lead for a pre-registered row, not
evidence (8 arm-points tried).

### 12. Pool change (4) ALIF: result (dated 2026-12-21; EXPLORATORY, fixtures 261003-261018; dev only)

256 rows, `pool-alif/rows.jsonl` (no crash). 16-fixture means, carry / neuter_carry; in brackets the paired
change from beta 0 in the same mode (SE of the paired mean):

| cell | beta 0 | beta 0.1 | beta 0.2 | beta 0.5 |
|---|---|---|---|---|
| S1C0 F=16 | 0.715 / 0.807 | 0.623 (-0.092, 0.039) / 0.789 (-0.018, 0.026) | 0.645 (-0.070, 0.049) / 0.783 (-0.023, 0.037) | 0.627 (-0.088, 0.037) / 0.766 (-0.041, 0.016) |
| S1C0 F=64 | 0.613 / 0.818 | 0.561 (-0.053, 0.045) / 0.725 (-0.094, 0.027) | 0.574 (-0.039, 0.047) / 0.787 (-0.031, 0.033) | 0.553 (-0.061, 0.038) / 0.746 (-0.072, 0.020) |
| S1C1 F=16 | 0.588 / 0.652 | 0.545 / 0.592 | 0.547 / 0.617 | 0.551 / 0.613 |
| S1C1 F=64 | 0.617 / 0.641 | 0.553 / 0.576 | 0.551 / 0.604 | 0.564 / 0.570 |

**PREDICTION FALSIFIED for the arm as built.** The bar was +0.05 over the larger beta-0 mode on S1C0 F=16
(0.807); the best beta > 0 arm reaches 0.789 (-0.018). All 24 *mean* paired changes are negative (the three betas
share one beta-0 baseline per cell and mode, so they are not independent; per fixture, 1-8 of 16 are positive
in each arm; several are within about 1 SE of zero). **Scope (code-as-built read, HIGH):** `_Drive.walk` resets
the membrane after every episode, but the script never reset `a`, so the adaptation carried across episodes
and from teach into held. With tau up to 256 turns it filled with past episodes' activity (label noise) and
built to a steady state of about beta x rate x tau (silencing slow units). This null is about **ALIF with `a`
carried across episodes**, not ALIF as LSNN uses it; section 13 re-runs the corrected arm.

**Control added after the data (report-only):** reset and neuter_reset (`pool-alif/reset-control.py.txt`, beta 0
= today's pool; `reset-control-rows.jsonl`) score exactly 0.500 on all four cells. With form reset, each turn
starts from zero, so features are a fixed function of the probe text, and 0.500 on every seed means the label is
balanced given the probe: everything above chance comes from within-episode carried state. On these cells the
best carried state is neuter_carry (no recurrence, no adaptation), at 0.81-0.82 even at F=64. A hypothesis, not
tested here and to be reconciled with section 5 r1 (which found the threshold-reset phase helps neuter_carry hold
the cue): the cue survives in sub-threshold charge of units that stay below threshold (0.9^17 ~ 0.17 is kept), and
a spike's reset to 0 discards it.
Reads (two fresh lenses, 2026-12-21): method CONFIRM WITH CHANGES (numbers recomputed; order verified; wording of
the 24-count, the "stronger null" and the reset lead folded), code-as-built CONFIRM WITH CHANGES (threshold write
reaches the kernel; update correct; `a` not reset per episode = HIGH, folded as the scope line + section 13).

### 13. Pool change (4) r2: ALIF with `a` reset at each episode end (dated 2026-12-21; EXPLORATORY; before the run)

Same script and grid as section 11, plus one change (`pool-alif/alif_r2.py.txt`): `a` is zeroed whenever the pool's
carriers are reset (the episode end in `_Drive.walk`), so adaptation is within-episode state like the membrane.
Same 16 fixtures (they are dev fixtures; their section 11/12 rows are known, disclosed). **Same prediction and
falsifier as section 11**, against the same beta-0 rows (beta 0 is unchanged by the fix): some beta > 0 arm on
i.S1C0 F=16 reaches 0.807 + 0.05 = 0.857 in either mode, and +0.03 on F=64 in that arm; falsified if none does.

### 14. Pool change (4) r2: result (dated 2026-12-21; EXPLORATORY, fixtures 261003-261018; dev only)

192 rows, `pool-alif/rows_r2.jsonl` (no crash); beta-0 rows are section 12's (unchanged by the fix). 16-fixture
means; paired change from beta 0 in the same mode (SE); fixtures with a positive change:

| cell | mode | beta 0.1 | beta 0.2 | beta 0.5 |
|---|---|---|---|---|
| S1C0 F=16 | carry (b0 0.715) | 0.635 (-0.080, 0.040; 5/16) | 0.678 (-0.037, 0.042; 8/16) | 0.678 (-0.037, 0.033; 5/16) |
| S1C0 F=16 | neuter_carry (b0 0.807) | 0.781 (-0.025, 0.039; 3/16) | 0.812 (+0.006, 0.037; 5/16) | 0.826 (+0.020, 0.021; 8/16) |
| S1C0 F=64 | carry (b0 0.613) | 0.551 (-0.062) | 0.566 (-0.047) | 0.588 (-0.025) |
| S1C0 F=64 | neuter_carry (b0 0.818) | 0.762 (-0.057) | 0.783 (-0.035) | 0.762 (-0.057) |

S1C1 (report): paired changes -0.066 to +0.002 in every arm.

**PREDICTION FALSIFIED (r2).** The best beta > 0 arm on i.S1C0 F=16 is neuter_carry at beta 0.5, 0.826, which is
below the 0.857 bar (+0.020 over beta 0, about 1 SE). That same arm loses 0.057 at F=64. With adaptation scoped
to the episode, the mean changes sit nearer zero than in section 12, but none is a gain at the size predicted.
Per-fixture swings are large: on 261003, neuter_carry at beta 0.1 moves from 0.5625 to 1.0.
Reads (two fresh lenses, 2026-12-21): method CONFIRM WITH CHANGES (order verified; table recomputed; 0.5625 fixed);
mechanism CONFIRM WITH CHANGES, folded below.
**Scope, folded from the mechanism read (HIGH).** This is a null **for the spike readout at T_in 1 on this grid**
(beta <= 0.5 against threshold 1.0; tau 4-256, so about a third of adaptive units forget within F=16). It is not a
null for ALIF: the reader sees one binary spike per unit, so `a` shows only where probe drive lands between 1 and
1 + a. The fair ALIF test is beta of about 1 or more, tau 32-512, frac 0.4-0.5, judged also on an `a` read.
**Variance caveat (MED).** Each fixture has 32 held probes and outcomes are near all-or-nothing (1.0 or about
0.5), so a fixture flips on one threshold crossing. At 16 fixtures with SE about 0.04, effects under about
+-0.08 are not resolved.
**Section 8 needs a qualifier (HIGH).** The mechanism reviewer's scratch check (exploratory, not evidence; 8
fixtures 261003-261010, i.S1C0, beta 0) read the membrane `v` after the probe tick with a standardized ridge.
It scored **1.000 in both carry and neuter_carry on every fixture at F=16** (spikes: 0.695 / 0.773), and at F=64
it scored 0.566 carry / 0.844 neuter_carry. So at F=16 the cue is still in the pool: what loses it is reading
one binary spike per unit at the probe. Section 8's "the pool, not the reader, loses the cue" holds only for
readers of spike features. At F=64, recurrence does scramble the cue.

### 15. Reader-feature lead: graded membrane read at the probe (dated 2026-12-21; EXPLORATORY; before the run)

Script `pool-vread/vread.py.txt`: the mechanism reviewer's scratch check, byte for byte (TUNED pool, beta 0 = no
adaptation). For each episode it snapshots the membrane `v` at the episode-end reset (after the probe tick) and
reads it with a standardized ridge, next to the spike ridge. Cells i.S1C0 / i.S1C1 at F=16 and 64, modes carry
and neuter_carry, fixtures 261003-261018.
**Seen data:** the reviewer's rows on 261003-261010 (i.S1C0) are already known. **The prediction is judged ONLY on
the unseen fixtures 261011-261018**; all 16 are reported.
**Prediction:** on 261011-261018, i.S1C0 F=16 v-read means are >= 0.95 in both carry and neuter_carry, and the
neuter_carry v-read beats its spike read by >= +0.10. **Falsified** if either v-read mean is < 0.95. F=64 and
S1C1 are report-only.
What a pass would mean: a graded read of state the pool already holds recovers the cue that the one-tick spike
read drops. It is NOT a G5 arm. A v read is a reader-encoding change (owner: the T131 readout-encoding row;
Luan's no-forgetting rule applies), and it scales as N features like E.S1. Any use needs a dated pre-registration.

### 16. Graded membrane read: result (dated 2026-12-21; EXPLORATORY, fixtures 261003-261018; dev only)

64 rows, `pool-vread/rows.jsonl` (no crash). Means: spike ridge / v ridge / spike+v ridge (standardized ridge,
so the spike column differs slightly from sections 12-14's plain ridge):

| cell | fixtures | carry | neuter_carry |
|---|---|---|---|
| S1C0 F=16 | unseen 8 (judged) | 0.707 / **1.000** / 0.973 | 0.832 / **1.000** / 1.000 |
| S1C0 F=16 | all 16 | 0.701 / 1.000 / 0.984 | 0.803 / 1.000 / 1.000 |
| S1C0 F=64 | all 16 | 0.602 / 0.613 / 0.641 | 0.797 / 0.807 / 0.838 |
| S1C1 F=16 | all 16 | 0.586 / 0.625 / 0.631 | 0.646 / 0.729 / 0.705 |
| S1C1 F=64 | all 16 | 0.609 / 0.566 / 0.572 | 0.623 / 0.654 / 0.627 |

**PREDICTION MET (exploratory).** On the 8 unseen fixtures, the i.S1C0 F=16 v-read is 1.000 on every fixture in
both modes (bar 0.95). The neuter_carry gain over its spike read is +0.168 (bar +0.10).
**Scope (reads folded):** the gain is specific to this cell. At F=64 no linear read recovers the cue fully:
neuter_carry holds about 0.80 by any read (0.797 / 0.807 / 0.838) and carry about 0.60. The trace is consistent
with decay (0.9^65 is about 1e-3). On S1C1 the label is c XOR p, which a linear read cannot take unless the pool
mixes cue and probe nonlinearly. So S1C1's low scores are mostly a limit of linear readout and do not show the cue
is gone (at F=64 carry the v read is even below spikes, 0.566 vs 0.609). Held episodes re-present the same 8
items with fresh fillers. Within the held set, each c=0/c=1 pair has identical fillers and probe, so only the
cue's trace differs. That paired design is why a linear read can reach 1.000. For one fixture, 1.000 on 32
probes has a binomial 95% lower bound of about 0.89. The all-16 result is the strong part. The cue is held in
**membrane charge**; this script reads all of `v` after the probe tick, so sub-threshold charge and reset phase
are not separated (section 5 r1 credits the reset phase too).
Leakage read: no artefact. Snapshots align 1:1 with the 240 teach + 32 held episodes in order. The pool never
sees a label (shuffled teach labels -> 0.51 / 0.56). The cue word is not in the probe. Constant `v` columns get
zero weight.
Reads (two fresh lenses, 2026-12-21): method CONFIRM WITH CHANGES (order + unseen-only judging verified; table
recomputed; F=64 / sub-threshold wording folded), leakage CONFIRM WITH CHANGES (all minor, folded).
**What follows (no claim; owner rows):** (i) T131's readout-encoding row owns any graded or multi-tick read of the
pool (E.S1 reads spikes). A v read, or a longer T_in at the probe, is a candidate for its pre-registration, with
no forgetting (lambda = 1) and N features. (ii) Holding a cue past about 64 turns needs a slower state. Candidates:
a longer membrane tau on some units, or ALIF at beta of about 1 or more and tau 32-512 read through its state.
That is a pool change, so it needs a new scratch row. (iii) G5 rows B1/B2 stay HELD: no D1 arm changes.

### 17. Pool change: slower membrane leak on a share of units (dated 2026-12-21; EXPLORATORY; before the run)

Section 16 left the F=64 cue unrecovered (best about 0.80). The trace decays as 0.9^t. Change: a seeded share
`frac` of units leaks by `lam_slow` per tick instead of the pool's 0.9. There is no other change: same weights,
threshold, reset, and both carried modes. Script `pool-slowleak/slow.py.txt` (wraps `pd_pool` at run time; the
kernel's decay becomes a per-unit array; asserts a single partition covering all units). Smoke on 261003 F=16:
frac 0 reproduces section 16, and frac 1 / lam 0 falls to chance, so the override reaches the kernel. Grid: frac
{0.25, 0.5} x lam_slow {0.97, 0.99} (0.97^65 ~ 0.14, 0.99^65 ~ 0.52); cells i.S1C0 / i.S1C1 F=16 / 64; 16
fixtures 261003-261018; spike ridge and v ridge (standardized), as in section 16.
**Prediction:** for at least one grid point, on i.S1C0 F=64, the neuter_carry v-read mean is >= 0.95, or the
neuter_carry spike-read mean is >= 0.897 (section 16's 0.797 + 0.10). The same point keeps i.S1C0 F=16
neuter_carry v-read >= 0.95. **Falsified** if no point meets the F=64 bar. S1C1 and carry are report-only. 4
points were tried, so a hit is a lead.

### 18. Slower leak: result r1 -- VOID (script bug; dated 2026-12-21)

**VOID.** The code-as-built reader found that `slow.py.txt` re-read the base leak from `kt.decay.flat[0]` on
every tick. After the first tick of an episode that is unit 0's decay, so whenever unit 0 was a slow unit the
whole pool ran at `lam_slow` until the next reset. That happened on 3 of 16 fixtures at frac 0.25 and 10 of 16
at frac 0.5; 261006's rows are byte-identical across fracs. The r1 rows are kept as `rows_r1_VOID.jsonl`, and no
reading is taken from them. Other findings from the reads:
- No cross-episode leak: reset rebuilds the state with v = 0.
- An ablation on 261003 at f64 / 0.25 / 0.99, with the fixed script, puts the cue in the slow units. Dropping the
  slow columns falls to chance (carry 0.5625, neuter_carry 0.469); slow columns alone give 1.0.
- Wording to carry into r2: "the slow units' integrated charge at the probe", not "a cue trace". Scope is
  i.S1C0, dev fixtures, and the paired held design.
- These 16 fixtures are now used up for this line of work. Any pre-registered row needs fresh seeds.

### 19. Slower leak r2: fixed script, same prediction (dated 2026-12-21; EXPLORATORY; before the run)

`pool-slowleak/slow_r2.py.txt` makes one change: the fast units' leak is the pool's own `p.lam` (0.9), computed
from the pool and never from the array. Same grid, cells and fixtures, plus **frac 0 rows from the same
script**, so the baseline no longer crosses scripts. **The prediction and falsifier are section 17's, unchanged.**
The r1 rows were seen, which is disclosed. The fixed reader's spot check on 3 fixtures moved spike reads but not
v reads.

### 20. Slower leak r2: result (dated 2026-12-21; EXPLORATORY, fixtures 261003-261018; dev only)

320 rows, `pool-slowleak/rows_r2.jsonl` (no crash; frac-0 rows come from the same script). 16-fixture means,
spike read / v read, with the lowest fixture's v read in brackets:

| i.S1C0 | frac, lam_slow | carry | neuter_carry (v >= 0.95 fixtures) |
|---|---|---|---|
| F=64 | 0 (baseline) | 0.602 / 0.613 (0.312) | 0.797 / 0.807 (0.531; 5/16) |
| F=64 | 0.25, 0.97 | 0.611 / 0.791 (0.500) | 0.803 / **0.994** (0.938; 15/16) |
| F=64 | 0.25, 0.99 | 0.578 / 0.967 (0.906) | 0.791 / **1.000** (1.000; 16/16) |
| F=64 | 0.5, 0.97 | 0.613 / 0.863 (0.594) | 0.811 / **1.000** (1.000; 16/16) |
| F=64 | 0.5, 0.99 | 0.652 / 0.996 (0.938) | 0.789 / **1.000** (1.000; 16/16) |
| F=16 | all five | 0.701-0.740 / 1.000 | 0.803-0.846 / 1.000 (16/16) |

S1C1 (c XOR p, report-only): the v read moves little, neuter_carry 0.73-0.77 at F=16 and 0.65-0.72 at F=64.

**PREDICTION MET (exploratory), through the v-read branch, at every grid point.** On i.S1C0 F=64 the neuter_carry
v read is 0.994-1.000 (bar 0.95) against 0.807 at frac 0, and F=16 stays at 1.000. The spike read does not move
(0.789-0.811, bar 0.897). No reading is taken from the r1 VOID rows. Fixed-code looks taken before this run,
disclosed: the reviewer's 3-fixture spot check and section 18's one-fixture ablation.
**Scope (carried from the r1 reads):** what is read is the slow units' integrated charge at the probe, not
"a cue trace". In the reviewer's ablation (one fixture, fixed code), dropping the slow units' columns falls to
chance. The claim holds for i.S1C0 only, on dev fixtures that are now used up for this line of work, under the
paired held design (identical fillers within each c=0/c=1 pair). Carry mode recovers most at lam 0.99 (0.967 /
0.996), less at 0.97 (0.791 / 0.863). The slower leak does not help a spike reader, and it does not help S1C1's
XOR under a linear read.
**What follows (no claim):** a candidate pool row ("leak heterogeneity") paired with a graded reader. Note that
T131's online rule on v missed its 0.95 gate at F=16 in carry (0.885; neuter_carry 0.961 passed; its draft PR
147). Its thread guesses, untested, that ridge's inverse covariance decorrelates and the online rule does not. So a usable graded reader is the gating item, not the
pool. Any row needs fresh seeds and a pre-registration; G5 B1/B2 stay HELD.
Reads (two fresh lenses, 2026-12-21): method CONFIRM WITH CHANGES (order verified; the diff is exactly the
base-leak fix; table recomputed; lowest values, VOID-row sentence, pre-run looks and T131 wording folded); code
CONFIRM (decay array correct on all 9,792 ticks, including 544 first ticks after a reset; frac 0 byte-identical
to the plain pool; no leak). Note from the code read: the v arm is at ceiling at F=16, so it cannot separate fracs
there.

### 21. Leak-heterogeneity row, PRE-REGISTRATION DRAFT r0 (dated 2026-12-21; nothing run on its seeds)

**Why now.** Section 20 found (exploratory) that slow units hold the i.S1C0 cue for 64 turns for a graded
read. T131's online graded reader `event.v3/vrls` then MET its gate on fresh fixtures 261019-261034 (PR 147
c03274f82, RESULT-VRLS-GATE-1221.md). This row asks one confirmatory question: on fresh seeds, does one named
slow-leak point let that reader read the F=64 cue that the TUNED pool loses?

**Arms (one named point, no grid).** base = the TUNED pool (pd_pool, every unit at lam 0.9). slow = the same
pool with a seeded 25% of units (rng 3000+seed) at lam_slow 0.99. Fast units use the pool's own `p.lam`. That is
section 19's fixed code; frac 0.25 / 0.99 is the smaller of the two points that met on dev.
**Reader.** `rls()` from T131's `vrls_gate.py.txt` (PR 147 c03274f82), run offline from a byte copy in
`leak-het-row/`. The runner refuses unless its sha256 is e0a62adc...727b. Per T131's terms: no src copy before
its r1 lands, full teach streams (240), stream order, final statistics for held reads. Batch ridge is reported as
a ceiling only.
**Runner** `leak-het-row/lh.py.txt` (one json per cell x seed; both arms, both modes; rls, ridge, and rls on teach
labels shuffled by a fixed permutation, rng 4000+seed). Dev smoke on exposed 261003 i.S1C0.f64: base rls 0.469 /
0.438, slow rls 0.969 / 1.000 (carry / neuter_carry), shuffled 0.50 / 0.53.

**Seeds.** 16 fresh fixture seeds from a board block (asked of the coordinator; not 261003-261034). Cells:
i.S1C0.f64 (judged), i.S1C0.f16 (no-harm), i.S1C1.f16 / f64 (report). 64 jobs, about 40 min in the cloud.

**Rules (judged on i.S1C0.f64, paired by seed, slow minus base, rls):**
- **R1 (neuter_carry):** slow mean >= 0.95, mean paired gain >= +0.10, and one-sided 95% t lower bound (df 15)
  > 0.
- **R2 (carry):** slow mean >= 0.90, mean paired gain >= +0.10, and the same lower bound > 0.
- **No harm:** i.S1C0.f16 slow-arm rls mean >= 0.95 in both modes.
- **MET** = R1 and R2 and no harm. **NOT MET** otherwise. One verdict, one read.
- **VOID** (no verdict) if:
  - any job crashes or a row is missing;
  - the runner's vrls sha check fails;
  - the shuffled control's slow-arm mean on the judged cell is > 0.625 in either mode.
  Nothing is re-run under a VOID without a dated line.

**Sizing (P1).** The dev paired SD of the ridge v-read gain at F=64 (section 20, 0.25/0.99) is 0.174 in carry
and 0.162 in neuter_carry. T131's lenses add a paired rls-minus-ridge SD of 0.034-0.061 off the ceiling (we do not
borrow the SD of 0 seen at the ceiling). Planning SD 0.25 gives SE 0.0625 at n=16. The minimum detectable effect
at one-sided 0.05 and power 0.8 is 2.49 x 0.0625 = 0.156. The dev mean gains were +0.19 (neuter_carry) and +0.35
(carry).

**Claim if MET (wording fixed now):** "On fixture-factory pools at 16 fresh seeds, giving a quarter of units a
0.99 leak lets T131's offline online-ridge read recover the i.S1C0 cue after 64 filler turns (neuter_carry and
carry), without loss at 16. This is one cell, with the paired held design and dev-chosen parameters. It is not
a benefit claim for spike readers, not live use, and not a G5 arm."
**Owner limits.** The slow leak is a pool change. Any adoption is a separate pre-registered row: P4d, D1 bound
sources unchanged until then. G5 B1/B2 stay HELD whatever this row reads.

#### 21.1 r1: lens C + D folds (dated 2026-12-21). Where 21.1 and 21 differ, 21.1 wins.

**Block.** Fixture seeds **261035-261050** (16), SEEDS.md **line 204**, claimed through the coordinator on
2026-12-21. Single use; nothing has been run on it. The runner refuses any other seed without `--dev`, and
refuses the block with `--dev`.
**Pinned blobs (sha256).**
- runner `leak-het-row/lh.py.txt`: dd80149ab86074cac0d17d853acef220839406b74e7ad149779d6f2535e30502
- reader copy `leak-het-row/vrls_gate.py.txt`: e0a62adc362c3dae6d935942fa970203bb65df3c3aaa46ac76f6220b6c0d727b
  (PR 147 c03274f82)
- the leak code it reproduces, `pool-slowleak/slow_r2.py.txt`: e94304e4fe07036aa0c049d28882c57d64026c7dce8dc8faafc0a0c6ea1d9937

**Runner folds (lens D).**
- It asserts 240 teach and 32 held episodes.
- It execs the exact bytes it hashed.
- It restores `pd_pool` in a finally block.
- It records the realized slow share.
- It checks that the base arm's spikes are byte-identical to the plain pool's.

**Rules r1 (judged on i.S1C0.f64; paired by seed; gain = slow minus base; reader rls):**
- **UNINFORMATIVE (lens C, ceiling).** If the base rls mean is >= 0.90 in a mode, that mode is UNINFORMATIVE and
  the row reads UNINFORMATIVE. That is not NOT MET, and no claim follows. On dev, neuter_carry base was already
  1.0 on 4 of 16 seeds.
- **R1 (neuter_carry):**
  - slow mean >= 0.95;
  - mean gain >= +0.10;
  - an exact one-sided sign test over the non-tied seeds gives p < 0.05, with at least 6 non-tied seeds. This
    replaces the t bound, because scores are k/32 and slow sits at the ceiling.
- **R2 (carry):** the same rules, with slow mean >= 0.90.
- **No harm (relative):** on i.S1C0.f16, slow rls mean >= min(0.95, base rls mean - 0.03) in both modes.
- **MET** = R1 and R2 and no harm.
- **R1 or R2 alone** reads NOT MET and gives no claim for either mode alone.
- **VOID** if any of these happens:
  - a job crashes or a row is missing;
  - the vrls sha check fails;
  - on the judged cell, the shuffled control's mean is > 0.625 in either arm or mode;
  - any fixture's realized slow share is outside 0.1875-0.3125;
  - any base arm is not byte-identical to the plain pool.
- One read. Nothing is re-run under a VOID without a dated line.

**Dev reference (exposed 261003-261018, ridge v-read, section 20 rows).** Sign test: carry 16+/0-, neuter_carry
12+/0- with 4 ties. Both pass on dev.
**Claim if MET (r1 wording):** "On fixture-factory pools at 16 fresh seeds (261035-261050), giving a quarter of
units a 0.99 leak lets T131's vrls reader, run offline, read the i.S1C0 cue from the slow units' integrated charge
after 64 filler turns, in neuter_carry and carry, with no loss at 16 beyond 0.03. The scope is one cell, the
paired held design, and a parameter point chosen on dev after all 4 grid points met. It is not a benefit claim for
spike readers, not live use, and not a G5 arm."

#### 21.2 r2: lens B folds, run binding (dated 2026-12-21; nothing run on the block). Where 21.2 and 21.1 differ, 21.2 wins.

**Run binding (B M1).** The run is `bash leak-het-row/run.sh.txt OUT` from the root of a clean PR 25 worktree at
the commit that carries this section (the go line names it). The runner writes `OUT/ENV.txt` (HEAD, the count of
`git status --porcelain` lines, `python -VV`, numpy version, and the git blob sha of every pinned file). The
reading is `python leak-het-row/read.py.txt OUT`; it reads VOID unless all of these hold:
- the tree was clean (0 status lines);
- python is 3.15.0b4 free-threading and numpy is 2.5.5;
- every pinned blob matches `PINS` in read.py: lh.py.txt 3328fa4b, vrls_gate.py.txt 0a520557, g5_readout_cells
  28c88669, g5_part_d_cells a801cc2f, taught_problems 40c1109e, recurrent_pool bc565bfe, kernel_tick 8c9df83c,
  kernel_state 73204f14, brain.py 38e1f8f6 (full shas in read.py);
- **canary:** before any block job, the runner repeats `lh.py.txt CELL 261003 --dev` for the four cells and
  stops (exit 3, no block job) unless each output is byte-identical to the committed `leak-het-row/canary/`. The
  committed canary's i.S1C0.f64 ridge values (base 0.5 / 0.53125, slow 0.9375 / 1.0) equal the section 20
  rows_r2 values for 261003, so the runner reproduces the dev measurement. read.py checks the canary again;
- **redump:** after the block, the runner re-runs i.S1C0.f64 at 261035 once; it must be byte-identical to that
  row.
**Pinned files (sha256).** run.sh.txt 134327694919eb100f1dbe4d96b7c3f192b26b2356b12e90ec5cd495e425e492;
read.py.txt 89092d1bd756fb124db628c9271e886ad74fa54c4f2026e114a18d6508008d10; lh.py.txt unchanged
(dd80149a...); canary i.S1C0.f16 fe81293e..., i.S1C0.f64 12fd7d50..., i.S1C1.f16 91371377..., i.S1C1.f64
88808f50.... read.py's `--selftest` plants rows for every verdict and every VOID check (no data read).

**Order (B L3).** VOID, then UNINFORMATIVE (base mean >= 0.90 in a mode, or fewer than 6 non-tied seeds in a
mode), then MET / NOT MET.

**NOT MET wording (B L3).** The reading names the failing rules (R1, R2, no-harm by mode) and reads "not shown for
this point with this reader". A NULL-RECORD is owed only for a failing mode whose paired mean gain has a one-sided
95% upper bound (t, df 15) below +0.10; otherwise the reading is a non-result, not a null.

**Claim if MET (B M2; replaces the 21.1 wording).** "On fixture-factory pools at 16 fresh seeds (261035-261050),
giving a seeded quarter of units (realized 0.21-0.27 on dev) a 0.99 leak lets T131's vrls reader, run offline,
read the i.S1C0 cue after 64 filler turns, in neuter_carry and carry; at 16 filler turns the slow pools score at
least min(0.95, base - 0.03). The scope is one cell, the paired held design, and a parameter point chosen on dev
after all 4 grid points met. It is not a benefit claim for spike readers, not live use, and not a G5 arm." The
mechanism ("from the slow units' integrated charge") is a dev note, not part of the claim.

**Sign-test sizing (B low).** With 16 non-tied seeds, 12 positive are needed (p 0.038; power 0.98 if the true
positive share is 0.9, 0.80 at 0.8). With 12 non-tied, 10 are needed (p 0.019; power 0.89 / 0.56).

**Wording (B lows).** The VOID base check compares **probe-tick spikes** of the base arm with the plain pool's.
Ridge numbers are printed as a **reference** reader, not a ceiling; they judge nothing.

#### 21.3 r3: lens A folds and the joint outcome order (dated 2026-12-21; nothing run on the block). Where 21.3 and 21.2 or 21.1 differ, 21.3 wins.

**Outcome order (A item 1, agreed by B; replaces 21.2's order).** VOID, then NOT MET, then UNINFORMATIVE, then
MET. All mode rules are read on the judged cell (i.S1C0.f64), per mode:
- the slow-mean bar (0.95 neuter_carry, 0.90 carry) always applies;
- at the ceiling (base rls mean >= 0.90) the gain and sign rules are suspended;
- with fewer than 6 non-tied seeds the sign rule is suspended for that mode only (A item 2); the gain and
  slow-mean bars still apply;
- the no-harm rule on i.S1C0.f16 always applies.
NOT MET if any rule that applies fails; the reading names each failing mode and rule and reads "not shown for
this point with this reader". Otherwise UNINFORMATIVE if either suspension fired in a mode. Otherwise MET.
**NULL-RECORD (B's condition).** Owed only for a failing mode whose base is below the ceiling and whose paired
mean gain has a one-sided 95% upper bound (t, df 15) below +0.10. No NULL-RECORD comes from a mode at the
ceiling.

**Slow share as an equality (A item 5; replaces the 0.1875-0.3125 range).** The read script holds the counts the
pinned rule (`default_rng(3000 + seed).random(256) < 0.25`) gives, computed before the run: 261035..261050 =
70 68 67 65 56 68 67 59 56 62 57 70 69 69 69 53 (equal to A's values). Any slow-arm row whose realized share x 256
differs is VOID. Base rows carry 0.0 and are not checked.

**Cells (A item 7).** Without `--dev` the runner refuses any cell other than i.S1C0.f64, i.S1C0.f16, i.S1C1.f16,
i.S1C1.f64.

**Claim if MET (A item 3; replaces 21.2's wording).** "On fixture-factory pools at 16 fresh seeds (261035-261050),
giving a seeded random quarter of units (each with p 0.25; 53-70 of 256 on this block) a leak of 0.99, against
the TUNED pool (every unit at 0.9), lets T131's vrls reader, run offline, read the i.S1C0 cue from the pool's
membrane potential at the probe after 64 filler turns, in neuter_carry and carry; at 16 filler turns the slow
pools' mean scores were at least min(0.95, base mean - 0.03) in both modes (a point check of means). The scope is
one cell, the paired held design, and a parameter point chosen on dev: the smaller fraction of the two grid
points (0.25 and 0.5 at 0.99) that met both modes' bars there. It is not a benefit claim for spike readers, not
live use, not an adopted pool change, and not a G5 arm."

**Sizing (A item 4; replaces earlier sizing text).** Exact one-sided sign test at alpha 0.05, power at a true
positive share of 0.8 / 0.9:
| non-tied seeds | positives needed | power 0.8 | power 0.9 |
|---|---|---|---|
| 16 | 12 | 0.80 | 0.98 |
| 12 | 10 | 0.56 | 0.89 |
| 8 | 7 | 0.50 | 0.81 |
| 6-7 | all | 0.26-0.21 | 0.53-0.48 |
The likeliest NOT MET is R2's carry slow-mean bar (>= 0.90). Dev reference for the reader gap, measured with the
pinned runner on the exposed fixtures 261003-261018 (`leak-het-row/dev-rls/`, report-only, i.S1C0.f64): carry
base rls 0.594 vs ridge 0.613 (rls minus ridge -0.020), carry slow 0.959 vs 0.967 (-0.008); neuter_carry base
0.793 vs 0.807 (-0.014), slow 1.000 vs 1.000. The ridge values equal section 20's v-read means, so the runner
reproduces the dev measurement.

**Lows (A).** The base VOID check is worded as probe-tick spikes (21.2). No per-seed fixture files exist for the
block: pools and streams are built in-process from the seed, and no file for 261035-261050 is in the tree or was
opened before the run.

**Pins r3.** lh.py.txt sha256 f3d7db4e0e6c8625130e3aac0f36ffad1db7083dc26c20a1ce4b3385dd20130f (git blob
be2bd93a; output unchanged: the four canary files re-ran byte-identical); read.py.txt sha256
0f0fd8c1540dc499fb40ad140f620652f1569050411c7c180f44c6e7f0359687 (`--selftest` adds reds: ceiling with a carry
slow-mean fail -> NOT MET and no NULL-RECORD; no-harm fail not hidden; NOT MET before UNINFORMATIVE; fewer than 6
non-tied with a gain fail -> NOT MET; slow-count mismatch -> VOID); run.sh.txt unchanged
(134327694919eb100f1dbe4d96b7c3f192b26b2356b12e90ec5cd495e425e492); canary unchanged.

#### 21.4 r4: lens B run-script folds (dated 2026-12-21; nothing run on the block). Where 21.4 differs from earlier lines, 21.4 wins.

**run.sh.txt.**
- **Clean tree first.** The runner counts `git status --porcelain` lines as its first command, before anything
  is written. If the count is not 0 it exits 2 and runs no job.
- **No silent resume.** It refuses an OUT that already exists, and an OUT inside the worktree (exit 2). Every
  block job and the redump write their exit code beside the row (`.rc`). Finished rows are never skipped. A
  re-run uses a new OUT under a dated line.
- ENV.txt also records `SRC_TREE` (`git rev-parse HEAD:src`) and the runner's own blob.

**read.py.txt.**
- VOID on any nonzero exit code, on a missing code (fewer than 64 block codes or no redump code), and on a
  missing ENV.txt. It does not crash.
- SRC_TREE pinned: a6fae72da596ff9acf753c6ff19d6676f2286499 (unchanged since 01dcbd4f). run.sh.txt blob pinned:
  7508ff63.
- Selftest reds added:
  - few non-tied (base 11 x 1.0 + 5 x 0.62, slow 11 x 1.0 + 5 x 0.90): the gain bar is the only failure;
  - sign rule only (10 up, 6 down, mean gain +0.145, slow 0.989): the sign rule is the only failure;
  - exit-code VOID, missing-code VOID, and missing-ENV VOID.

**What read.py cannot check.** It cannot check its own bytes or HEAD. The run note names the run commit and the
blobs of read.py.txt and run.sh.txt, taken from ENV.txt.

**Pins r4 (sha256).** run.sh.txt 574146dd54e800f830caeca81a59ddf30826d09d1d0d4b7c33ba74fe454ad65d (blob 7508ff63);
read.py.txt 9f09b81ee940eae466589e48cff70da2d487c103fab56ea4649c5527e2dcaabb (blob 7df1edd6). lh.py.txt, vrls,
the canary and SRC_TREE are unchanged from r3.

### 22. Leak-heterogeneity row: RESULT (dated 2026-12-21; pre-registered sections 21-21.4; seeds 261035-261050 SPENT)

**Verdict: MET** (one read, `leak-het-row/block-1221/READ.txt`).
**Run binding.** Go commit 11962f58 (both lenses confirmed by sha). ENV.txt HEAD = 11962f5883c494e233d21147100053afa3f40a24, equal to the go commit. Tree clean (0 status lines). SRC_TREE a6fae72d. read.py.txt blob 7df1edd6 and run.sh.txt blob 7508ff63, from ENV.txt. Run 11:59-12:04Z on the cloud box with PROCS=4 (an env var, not a pinned value; rows are deterministic and the redump matched). All 64 block jobs and the redump exited 0, the canary repeat was byte-identical, and the redump of i.S1C0.f64 at 261035 was byte-identical to its row. No stop or restart happened. The whole OUT was copied to /mnt/project-files/g5/lh-block-1221/ before the read, and is committed as `leak-het-row/block-1221/`.
**Pre-run environment check (lens A), at 11962f58 in a scratch folder.** env_reasons listed only the two lines that must fail before any row exists ("exit codes recorded for 0 block jobs ..." and "redump ... not byte-identical"). It is committed as `block-1221/PRE-RUN-ENV-CHECK.txt`. How the scratch folder was built: the ENV block of run.sh.txt (the lines between `{` and `> "$OUT/ENV.txt"`) was extracted with sed and sourced with OUT=/tmp/envcheck-1221, PY = the pinned venv and STATUS from `git status --porcelain`; the committed canary was copied in; empty rows/ and redump/ folders; no lh.py.txt job ran there. No block-seed job ran anywhere outside block-1221: the only other calls naming a block seed were the two refusal checks of section 21.3 (`--dev` on 261035 and an unregistered cell on 261035), which exited at the guard before any pool was built.

**Rules (judged cell i.S1C0.f64, reader rls, 16 seeds):**

| mode | base | slow | gain | sign | result |
|---|---|---|---|---|---|
| R1 neuter_carry | 0.768 | 1.000 (bar 0.95) | +0.232 | 12+/0-, 4 tied, p 0.00024 | pass |
| R2 carry | 0.541 | 0.949 (bar 0.90) | +0.408 | 16+/0-, p 0.00002 | pass |

- Neither base is at the ceiling (0.90), so no rule was suspended.
- **No harm** (i.S1C0.f16): neuter_carry 1.000 to 1.000, carry 0.996 to 1.000 (bar 0.950). Pass.
- **Controls.** Shuffled-label rls means on the judged cell were 0.50-0.53 in both arms and modes (VOID bar 0.625). Slow counts equal the pinned list. Base probe-tick spikes equal the plain pool's on every row.
- **Report-only.** The lowest carry slow seed scored 0.875; 2 of 16 seeds were below 0.90. The ridge reference was 0.564 / 0.977 (carry) and 0.760 / 1.000 (neuter_carry). On i.S1C1 (c XOR p), the slow arm moved only 0.02-0.05 (0.566-0.668), as on dev.

**Claim (21.3 wording, now earned).** "On fixture-factory pools at 16 fresh seeds (261035-261050), giving a seeded random quarter of units (each with p 0.25; 53-70 of 256 on this block) a leak of 0.99, against the TUNED pool (every unit at 0.9), lets T131's vrls reader, run offline, read the i.S1C0 cue from the pool's membrane potential at the probe after 64 filler turns, in neuter_carry and carry. At 16 filler turns the slow pools' mean scores were at least min(0.95, base mean - 0.03) in both modes (a point check of means). The scope is one cell, the paired held design, and a parameter point chosen on dev: the smaller fraction of the two grid points (0.25 and 0.5 at 0.99) that met both modes' bars there. It is not a benefit claim for spike readers, not live use, not an adopted pool change, and not a G5 arm."

**What follows (no claim).** Any adoption is a separate pool row with its own pre-registration. It would cover the brain's live pool, not the fixture factory, and a reader that runs on the posed path (T131's vrls r1 design). On the XOR cell (report-only, not tested) the slow arm moved +0.02 to +0.05 and stays far below any bar in both arms (0.545 to 0.668); this row says nothing about XOR either way.
