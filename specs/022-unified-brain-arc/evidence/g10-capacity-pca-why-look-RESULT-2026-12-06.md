# G10 capacity family, PC-A why-look: RESULT (2026-12-06, report only, for A+B's signed reading)

Status: report only; the builder's reading, not signed. Nothing goes to the owner before A+B sign. UNCERTIFIED.
Ran once, cleared by A+B at 02:15Z: criteria r1 (PR 28 ef5e10ee), build PR 44 397de402 plus the one fold A+B
asked for before the run (e4278f84: A4 rows carry the bound and the one-sided tolerance; the check was already
one-sided). Pairs (7, w0) then (8900, w1), command `whylook`. Rows: g10-capacity-pca-why-look/rows.jsonl (64
rows, five arms each). Every count below is recomputed from the rows.

## Per seed and family: solved / flipped items

| seed | family | ids | A0 static | A1 as run | A2 full cover | A3 learning off | A4 margin 0.1 |
|---|---|---|---|---|---|---|---|
| 7 | cap4r | 21 | 21 / 0 | 21 / 0 | 21 / 0 | 21 / 0 | 21 / 0 |
| 7 | cap4 | 11 | 11 / 0 | 11 / 0 | 11 / 0 | 11 / 0 | 11 / 0 |
| 8900 | cap4r | 21 | 21 / 0 | 11 / 11 | 11 / 11 | 21 / 0 | 21 / 0 |
| 8900 | cap4 | 11 | 11 / 0 | 5 / 7 | 5 / 7 | 11 / 0 | 11 / 0 |

A1's 16 failing seed-8900 ids are exactly the bare-fails run's 16 BLIND ids (same set).

## What the rows show

- **A0: the witness works on the testbed reader statically:** 64 of 64 solved with no pass. No witness was
  missing.
- **A1: the flips.** 18 items flip on seed 8900. 11 of them are covered items whose admitted margin is about
  1.24e-6, i.e. the planting rule's 1e-6 x the largest drive; the pass takes them to about -0.005 to -0.016. The
  other 7 are uncovered items the fresh learner read right with small margins (0.0005 to 0.013). Each item's
  margin change over the pass on seed 8900 runs from -0.031 to +0.031 (median +0.008). On seed 7 every change
  is positive (+0.023 to +0.031), so nothing flips. That fits the pre-written expectation 1: seed 7 passing is
  the direction of the pass, not a better witness.
- **A2: full cover changes nothing:** the same 16 / 18 as A1. 58 of A2's 256 units carry all-zero outputs, as
  the pre-written caveat 2 said (the smallest outputs that make an already-right item right are zero).
- **A3 equals A0:** solved flags equal on all 64 rows, and every item's margin after the learning-off pass
  equals its margin after admission exactly (64 of 64 rows). The learner digest moved on 6 of the 32 seed-8900
  rows. The cause is in the code, not the read: the `combined` cell's encode wrapper (`track_active`) rewrites
  `_fixture_active` and `_fixture_filler` on every encode, and `learner_digest` includes both, so the digest
  records which text was encoded last. No weight moved. This is reported, not interpreted, for A+B to rule
  (criteria: "A3 differs from A0 = instrument fault"; here the reads and weights agree and only the digest's
  scope differs).
- **A4: the 0.1 margin rule passes everywhere:** 64 of 64 solved, no flips, the bound met on every item (the
  rows carry the bound and the 1e-6 one-sided tolerance). On seed 8900 the pass moves A4's margins by -0.0045 to
  +0.031, well inside the ~0.12 planted margin.
- Mismatch note: no row has a solved flag that disagrees with its margins' signs (A0: 0 of 64).

## Builder's reading (for A+B; nothing decided here)

The criteria's second pattern holds: A0 clean, A1 and A2 both fail, flips on covered items with tiny margins.
The planted margin (1e-6 x drive) is the cause for 11 of 18 flips, and small fresh margins on uncovered items
for the other 7. A4 (one unit per item, margin 0.1 x drive) removes both. For the PC-A amendment, the rows give
the deposit sizes the rule must beat: one learning-on pass moved an item's margin by at most 0.031 in size on
these seeds, against A4's 0.1 x drive (about 0.12 here). The amendment's rule, and whether it keeps the
learning-on pass, are A+B's; it runs once on fresh fixture seeds.

## May not be said

That the amendment will pass, that growth works, anything about the engine, or anything that re-reads PC-A
from these rows (the BLIND reading stands).

## SIGNED by A+B (relayed 02:19Z; both recomputed from rows.jsonl, every count matches)

The criteria's second pattern: covered items planted at about 1e-6 and uncovered items right by small fresh
margins, both inside one pass's deposit of up to +/-0.031; A4 removes it. B: seed 7 passed because every move
there was upward, not because its witness was better. A: the smallest A4 margin after the pass is 0.116.

A3 is NOT an instrument fault: a digest-scope note with owed work. Owed: find out whether `_fixture_active` /
`_fixture_filler` (rewritten by `track_active` on every encode) feed any later computation; if not, purity checks
use a digest of weights and learning state only, with the full digest kept beside it and a red that a
learning-off read on the combined cell leaves the purity digest equal; if they do, that is a finding for every
byte-identical read check (B12), reported before anything changes. A also asked whether G3's held_digest
includes those fields (with the G3 author).

**Platform key (dated line, 2026-12-06, A's condition relayed 05:34Z):** computed on the cloud key: Linux 6.18.44 x86_64, glibc 2.39, CPython 3.14.6 free-threaded; native module `_native.cpython-314t-x86_64-linux-gnu.so` sha256 62bb43d42ca5bbae2835287e47037b72b280f66e7c3816ffc12e007ed847d601; numpy 2.5.5 / scipy 1.18.1 with scipy-openblas 0.3.34.237.2. The latency why-look replay ran on a worktree with no native module present (not loaded) and reproduced the spent rows byte for byte. If a cross-platform check finds a discrete difference (a crossing or latency flipped by a last-bit float), these results do not transfer automatically to the live brain.
