# DRAFT, pre-data -- G4 designs that run after G2's stack repair: stop-when-right (SWR) and the segment-size grid (G4 Part D thread, 2026-12-05)

Status: DRAFT for reviewers A and B, written now so it is reviewed before the repair lands. No seed is claimed or
read. No engine code. Both designs run on the canonical incumbent with G2's REPAIRED stack ON, with stack-off cells
reported beside it. The third post-repair design, O2 (earned credit gate), is design-complete in
docs/handoff/g4-o2-credit-gate-DRAFT-1205.md (sections 5-7.7) and is not repeated here.

Evidence these follow from: the O1 contest (selective-readout note section 9) and the PL contest (pairwise-lookahead
note sections 7-7.1, UNREAD). P8 dispositions carried: the 5 % stop is MEASURED HARM and is not used here; the pair
step is INCONCLUSIVE and is not used here; stop-when-right is a hypothesis only, and this note is its own design.
CEIL was not a ceiling: every "informative" test below keys on a control that cannot be beaten, P0 (the witnesses
alone).

## A. SWR -- stop admitting once the learner already reads right

**Hypothesis (from the PL block, which was UNREAD, so not evidence):** admitting units in the incumbent's own order
and stopping as soon as a copy of the learner reads every validation presentation right leaves the readout with few
units to share credit, so it solves under crowding where filling to m does not.

**Rule (SWR).** Per problem segment, before adoption:
- Order: the incumbent pick's own ranking (G3's Eq. 6 score against the learner's current residual; ties to the lower
  unit_id). No new score, no pairs, no gain threshold.
- One running detached copy (sinks removed, its own stream). Install the next unit in order, teach the copy
  E_step = 80 epochs (stable-10 early end; 40 was short in both contests), and read validation through the real
  reader. Stop when every validation presentation reads right, or at m = 9.
- The kept set is the units installed when the rule stopped. Spend counts units admitted (all kept). Evaluations
  count every candidate scored plus the copy's presentations.

**Cells, paired by seed:**
- c1d: P0 (positive control), INC (top 9, the incumbent), SWR, and **SWR-SHAM** (the same NUMBER of units SWR kept on
  that seed, drawn uniformly from the candidates on the seed's own stream). SWR-SHAM tells "fewer units" apart from
  "the right few in the right order".
- i.S0C1 (random units only): N0, INC, SWR, ALL.
- D = 26, 52, 104; 16 seeds a cell; one attempt of E = 400; bars on the ONE future read; total presentations
  reported beside every solve count.

**Informative sizes:** a D where P0 solves fewer than 14 of 16 is not informative (the repaired stack broke the
positive control at that size). If fewer than two D are informative, the contest is UNREAD.

**Outcomes (c1d), paired tests pooled over informative D only:**
- PASS: SWR >= 14 of 16 at every informative D, AND SWR beats INC (exact one-sided paired, 0.05).
- IMPROVES, BELOW THE BAR: beats INC, misses 14. Not adopted.
- AT THE BAR, NOT BEATING INC: not a pass, not adopted.
- FAIL: does not beat INC. Stop-when-right is closed at these sizes on this learner.
- Mechanism read, reported, not a bar: SWR vs SWR-SHAM (same test). If SWR passes but does not beat SWR-SHAM, the
  claim is worded "fewer admitted units", not "SWR's order".
- S0C1: SWR loses no more seeds than it wins against INC, pooled; a D where every cell solves <= 2 of 16 is NOT
  INFORMATIVE; all three NOT INFORMATIVE means the requirement is unmet. A PASS on c1d with S0C1 unmet reads
  "fitted to c1d": not adopted.
- Whatever the outcome: never re-run with changed values. A pass reads "candidate" and needs the loop-produced read
  (reserve 10950-10997, its own bar first) before any G3 amendment.

**Cost at millions of neurons:** at most m copy teaches of <= 80 epochs per selection (<= 720 epochs, about 1.8
attempts), per problem segment; independent of brain size. Fan-in to a label = units kept (<= m).

**Never forget:** admission time only (pruning before adoption is allowed). No deposit change, no PR 43 amendment,
no new G10 setting (E_step and m are frozen values).

**Seeds:** 96 (c1d 48, S0C1 48), claimed when the repair lands, from what G4's 10000-10999 block still has free or a
new G4 block named then. None now.

## B. The segment-size grid (decided item 8 of the selective-readout note, section 7)

**What it sets:** the size S of a segment of the TAUGHT readout. When a segment is full, a new one opens (growth is
never capped). It binds nothing on the percept path until that path's own dilution is measured and labels read
segments selectively.

**Cells:** c1d, witnesses + D unselected random expressible units (r6 rule), D in {0, 8, 9, 18, 26, 52, 104} (item 8
added 9 and 18 to the old grid). D = 0 is P0. 16 seeds a cell, paired by seed across D (the decoys of a smaller D are
the first D of the larger D's draw). One attempt of E = 400, bars on the future read. Stack ON (repaired), with
stack OFF reported beside it.

**Rule:** S = the largest grid D such that D AND every smaller grid D solve >= 14 of 16. Monotone on purpose, so one
lucky large D cannot set S. Each D's rate is reported with its 95 % Wilson interval. If D = 0 (P0) solves fewer than
14, the grid is UNREAD (the repaired stack broke the positive control).
- Item 8 says "at least" the largest such D, so S is a floor, not a target. A segment of size S still dilutes up to
  S; S is only the size at which unselected crowding was measured not to break the witnesses.
- Stated limit: c1d's witnesses are one jointly useful pair. S measured on c1d is a floor for that structure only. A
  second problem joins the grid only by a dated line (S0C1 barely dilutes, so it cannot set S).
- If S < 8, today's batch size (m = 9) overfills a segment in one batch. The record says so, and the batch-size
  question goes to the G3 thread. It is not decided here.

**Cost at millions of neurons:** none at run time. S is a frozen value; reading a segment costs its S units.

**Never forget:** a full segment opens a new one; nothing is removed.

**Seeds:** 112 (7 D x 16), claimed when the repair lands. None now.

## C. Order after the repair (proposed)

1. Segment grid first: it is the simplest, and it re-measures the dilution floor on the repaired stack. Every
   stack-off number in these notes is provisional until then.
2. SWR and O2 (with its SEG arm, which uses S) next, on separate seed blocks.
3. The loop-produced read on the reserve 10950-10997, only for a candidate that passed, and only after its own bar is
   confirmed.

## D. DECIDED by A and B (three rounds, sides swapped in round 2; relayed 2026-12-05 18:30Z) -- folded, pre-data

Losing positions recorded: an absolute 14-of-16 chain as the grid rule (A); top S only below 9 (B); top 3 as a
mechanism read only (A). Where this section differs from A-C, it wins. No seed until G2's repair.

**Order (C): confirmed, grid first.** If S comes out below 8, SWR and O2 wait for G3's batch-size ruling. That
question goes to G3 with per-size losses and intervals, not a bare number.

### B (segment grid), as decided

- **Precondition:** P0 solves >= 14 of 16 on stack ON at D = 0. Otherwise the grid is REFUSED as an instrument
  fault and no S is read.
- **Rule:** S = the largest D where that D and every smaller D lose AT MOST ONE of the seeds P0 solves (paired seeds,
  nested decoys). This still reads low: a true 5 % loss rate loses two or more of 16 about 19 % of the time, which is
  acceptable for a floor. The decoys are random units, so S is a floor for a RANDOM crowd.
- **Pins:** stack ON sets S; stack OFF is reported only. A pass above a fail is reported and changes nothing. No extra
  seeds. Epochs to solve are reported per D, so "slow at 400" can be told apart from "broken".

### A (SWR), as decided

- **Order pinned (A, high): RE-SCORED.** After each accepted unit is taught on the running copy, every remaining
  candidate is re-scored by the incumbent's Eq. 6 score against the COPY's current residual, and the next unit is the
  top of that new ranking (ties to the lower unit_id). The scored-once fixed order is NOT this design.
  - Why: from the exposed blocks, both witnesses sat in the incumbent's top nine on 15 of 40 seeds at D = 26 and on
    0 of 40 at D = 52 and 0 of 40 at D = 104 (O1-contest INC 4/16, 0/16, 0/16; PL-contest INC 8/16, 0/16, 0/16;
    selection RS 3/8, 0/8, 0/8). At least one witness sat in the top nine on 40/40, 36/40 and 12/40. PL's c1d solves
    kept one witness on 38 of 40, so PL's result does not support a fixed-order SWR, and a fixed order would rarely
    reach the second witness at D >= 52. Re-scoring lets the partner rise once the first witness's drive is in the
    copy's read; whether it does is what the contest measures.
- **Comparators** (added to INC, P0 and SWR-SHAM):
  - **top S**: the incumbent's pick with batch size S, defined for every S (S = 0 is P0; at S = 9 it is INC, and the
    two tests are one).
  - **top 3**: the incumbent's top 3, with no copy. The value 3 is pinned now from PL's c1d stops and never tuned.
- **Adoption:** SWR must beat INC, top S and top 3, each on its own exact one-sided paired test at 0.05. All three are
  required, with no multiplicity correction; the sizing line states that the cost is power. A tie goes to the cheaper
  cell and reads NO ROOM. "SWR is not adopted" whenever it does not beat top 3, including when fewer than 5 pairs
  differ.
  - "9 is too many" is a separate finding, stated only if top 3 itself beats INC (top 9) on the same paired test at
    0.05. Otherwise the record says only that SWR was not shown better than a constant.
  - "Top S stands" is a reading, not an automatic change. Moving the batch from 9 to S or 3 is its own dated row
    under G3's batch-size ruling.
- **When SWR does not beat INC:**
  - NO ROOM: the incumbent already makes 14 at every informative D.
  - INCONCLUSIVE: fewer than 5 seed pairs differ.
  - FAIL otherwise, with a NULL-RECORD naming its scale.
- **Reported per seed:** the stop index (2 of the 39 "reads right" stops in PL solved validation, then missed the
  future read). Stop-when-right never fired on S0C1, so its safety there is untested. The S0C1 gate as drafted
  stands.
- **Kept as drafted:** P0 as the control that cannot be beaten, SWR-SHAM, no pairs, no 5 % stop, never re-run, a pass
  is a candidate only.

### D.1 A and B CONFIRM section D at 273a2f96 (relayed 18:32Z); three lows folded

- **Cost (supersedes A's cost line):** with re-scoring, each selection scores the remaining candidates up to 9 times
  (once per accepted unit) plus at most 9 copy teaches of <= 80 epochs. Cost grows with the candidate count and m,
  not with brain size.
- **S above 9:** a top S cell with S > 9 is a batch LARGER than the incumbent's, so it is a different cell from INC
  and is tested on its own.
- **SWR-SHAM (re-stated for the re-scored order):** the sham runs the same running-copy teaching and the same stop
  rule, but takes a uniformly random next unit (on the seed's own stream) instead of the re-scored top. It isolates
  the re-scoring and nothing else.
