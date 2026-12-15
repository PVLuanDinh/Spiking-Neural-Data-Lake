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
