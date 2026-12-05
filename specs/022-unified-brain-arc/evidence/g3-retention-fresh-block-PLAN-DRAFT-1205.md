# DRAFT plan: does a candidate rule keep a held problem while a second one is learned? (fresh seed block)

**Status: DRAFT r1, 2026-12-05, PRE-DATA. Not in force. No seed is claimed, nothing has run.** It goes to
reviewers A and B through the coordinator; nothing here runs until they sign and the block is on the board.
Author: the G3 runners thread (PR 23). Background: one-grower-t6-fold-1205.md sections 18 to 24 and the
diagnostic fixture on exposed seeds 9100-9105 (`retention_forgetting_fixture_1205.py`, 186 rows). Those
seeds have been read three times and carry nothing further. This plan makes no claim about the Brain's
posed path.

## 1. Question

On ONE shared learner that holds a solved problem, does a named candidate rule let a second problem be
grown and taught with (R) zero held items lost at every signed read point and (L) learning of the second
problem no worse than when it is taught alone?

Protection is not under test: fork-and-commit (section 24) is the binding safety line in every cell. The
candidates are fixes to be adopted or not. A candidate is adopted only if BOTH halves are met on this
block; otherwise it is not a fix (P8: no second look on the same block, no loosened line).

## 2. What must exist before any run (blocking)

1. G2's repaired plasticity stack landed, and C16 re-run on it (the fixture's fresh control did not learn
   c1d on three of six seeds with the stack as found; a positive control that cannot pass decides nothing).
2. The admission assertion built with its pins (section 24): before any birth row; a batch is exactly nine
   passing units; every candidate drawn is an evaluation on the spend row; cap of four draws of nine (36
   candidates) per batch, a batch that cannot reach nine admits nothing and pays its evaluations.
3. The readout-side rule as a FIXTURE-side switch only, in its paired form (a row rewrite touches only the
   lines the deposit touched; never "no filler deposits" alone). Nothing in the incumbent learner changes
   on the branch for this plan.
4. The two source variants of section 5, built as sources, each with a red.
5. `run_arm` (or a named runner beside it) passing `held=` and `report=`, so every cell runs through the
   real gated loop: diagnosis each turn, batch 9, up to 400 epochs per attempt with the stable-10 early
   end, first budget 52, fork-and-commit at the signed read points.
6. A board claim for the block (through the coordinator), entered before the first row.

## 3. Seeds

A freshly claimed block of 16 consecutive seeds inside G3's 9000-9999 range that is on no board line and
was never read: 8 for the read, 8 held as reserve for the one case of section 7 (sizing), never for a
retry. Suggested 9500-9515; the coordinator names the block from the board. Dev seeds 9000-9015
(amendment (h)) and 9100-9115 are not used.

## 4. Problems

- Held: i.S0C0 (solved by the frozen code, 8 taught items = 4 texts twice).
- Second: c1d (32 taught items; shares no word with i.S0C0).
- **Reuse pair (a second problem sharing a word with the first): NO registered pair fits today.** Checked by
  construction only (no learner): every registered problem either shares no word with another (c1d, ac1d,
  aii) or shares the WHOLE vocabulary and the same probe texts with different labels (the i.* family, U,
  U_S among themselves; ii.xor with ii.twin), which a probe-only reader cannot hold together at all. A
  reuse cell needs a new registered problem (for example a c1d-shaped problem in which one of four word
  slots draws from i.S0C0's words). That registration is G2's file; this plan asks A and B whether to
  request it or to run the reuse cell later under its own plan. Until then section 5's cell (b) cannot be
  exercised by anything but shared filler lines.

## 5. Cells (all through the gated loop with fork-and-commit, same seeds, paired)

| cell | what |
|---|---|
| C0 fresh control | c1d alone on a fresh learner, registered budget. The POSITIVE CONTROL. |
| C1 as found | i.S0C0 held, c1d grown, no candidate rule. Expected "blocked by retention". |
| F firing form | paired own-lines readout rule + admission assertion (every new unit silent on every held text), plain trace-trained source |
| (a) firing + masked source | F, and the source trains candidates with their INPUT weights masked off the always-on filler lines (the only lines on which a c1d candidate can fire on an i.S0C0 text) |
| (b) firing + negatives | F, and the source is given the held TEXTS (never their labels) as negatives |
| L lines form | paired own-lines readout rule + units confined to the second problem's own word lines (the fixture's cell A), as the comparator the firing form replaced |
| P posed-door learner | cell (a) on the stack-free class the posed door builds, 52 wide; REPORT ONLY (it did not solve i.S0C0 on the text code in the fixture; if it does not solve it here the row is unread) |

Order of adoption tests: (a), then (b), then F. L and P are reported, never adopted from this plan.

## 6. Reads and lines (written before any row)

Signed read points in every held cell: straight after each admit (report-only on the trial), at each
attempt's end = commit (binding), and at the run's end. Report-only beside them: per item and per epoch
end, which held items read wrong; the second problem's answer shares; refused-candidate counts and draws
per batch; every commit row's three reads; units born, retired and kept.

- **Positive control line.** C0 solves c1d (the arm's registered solve: stable-10 on validation, then the
  one future read) on at least 6 of the 8 seeds. If not, the block is UNREAD for the learning half: no
  candidate is adopted or rejected on learning, and the retention half is reported alone.
- **Retention half (R), per candidate cell.** Zero held items lost in every COMMITTED state is the
  protection's guarantee and holds by construction, so it cannot be the candidate's test. The author's
  proposal: R is MET iff the number of retention-refused trials is 0 on all 8 seeds (a candidate that
  leans on the fork to stay safe is not a fix), AND no held item reads wrong at any report-only epoch-end
  read inside a trial. Open point 1 asks A and B to confirm or change this.
- **Learning half (L), per candidate cell, paired with C0 on the same seed.** Primary statistic, written
  now: S = number of seeds on which the cell solves c1d (same registered solve) minus the number on which
  C0 does. Secondary, report only: units kept at solve, epochs to solve, taught items right at the end.
  Line: L is MET iff the cell solves on every seed C0 solves on, with at most ONE exception among the 8
  (S >= -1), and that exception is listed by seed. This is a counts line on 8 seeds; it supports "no worse
  on this block", not a rate. No refusal rate or solve rate is quoted from it.
- **Adoption.** A candidate is adopted as the provisional admission rule iff R and L are both MET and the
  positive control line holds. An adopted note states its limits (52 input lines; no reuse of a held
  problem's lines shown; cannot be the last rule; shown on one pair of problems).

## 7. Sizing (the one use of the reserve)

Eight seeds give a counts line only. If A and B want an interval on the paired difference in taught items
right at the end, the author proposes: read C0 alone first on the 8 seeds; from its between-seed spread
alone (no candidate row read) fix the number of seeds needed for a one-sided 95 percent bound at a margin
of 2 items of 32 with power 0.8, capped at 16; if more than 8 are needed, the reserve joins BEFORE any
candidate row is run. If more than 16 are needed, the interval is not attempted and the counts line
stands. Sizing never looks at a candidate cell.

## 8. What is not decided here

- No progress gate at commit (A+B, 17:11Z). Any gate is its own dated G3 amendment.
- The multi-problem port and its solved-problem freeze are written by the steps 6-8 thread; when they
  land, the readout-side fixture switch here is replaced by the port's own rule and this plan is re-read.
- Cost: the fork copies the whole learner per commit (owed scale row); every held item is read at every
  commit (sampling rule owed). Neither is measured by this plan.

## 9. Open points for A and B

1. Section 6's R line: must retention-refused trials be zero for a candidate, as proposed?
2. Section 6's L line: S >= -1 on 8 seeds as the counts line; or the sized interval of section 7.
3. Section 4: request a registered reuse problem from G2 now, or a later plan.
4. The draw cap (36 candidates per batch).
5. Whether L (lines form) stays as a comparator or is dropped.
