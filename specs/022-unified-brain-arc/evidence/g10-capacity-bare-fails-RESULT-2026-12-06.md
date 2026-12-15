# G10 capacity family, testbed "bare fails" half: RESULT (2026-12-06, author's label, for A+B's signed reading)

Status: author's label only. Nothing here is a signed reading, and none of it goes to the owner before A+B
sign. UNCERTIFIED. Run once, cleared by A+B at 02:03Z, on the pinned driver PR 44 `083484d1` (run note
g10-capacity-bare-fails-RUN-NOTE-2026-12-06.md, PR 28 fe796e42), fixture pairs (7, w0) then (8900, w1), with
the commands as written. Rows: g10-capacity-bare-fails/rows.jsonl (64 rows, every (seed, id)). Reading:
g10-capacity-bare-fails/reading.json (`readbarefails`, run once).

## Author's label, by the written rule: BLIND

One failing (seed, id) is enough for BLIND (criteria r1, A's condition 2). 16 of 64 (seed, id) pairs fail PC-A,
all on seed 8900 / world 1: cap4r ids i60, i70, i90, i100, i120, i150, i160, i180, i190, i200 (10 of 21) and cap4
ids i0, i10, i20, i30, i60, i70 (6 of 11). No seed is claimed and the rung can only read "blind" (A).

## What the rows show (reported, not judged)

- FLOOR: unsolved on all 64 rows. Every row ran the full 80 epochs (cap 320) and its best epoch-end read was
  0.75 (3 of 4 items). No floor_fault, no stop. This half agrees with the per-id proof on both seeds.
- PC-A, seed 7 / world 0: solved at one read on all 32 ids (21 cap4r, 11 cap4). Each witness used 4 units
  (k = 9).
- PC-A, seed 8900 / world 1: solved on 16 of 32. Witnesses used 1 to 3 units: the fresh 8900 learner already
  reads more items right, so fewer units are built. A witness existed for every id (no "no witness" row). In
  the 16 failing reads, 14 have exactly 4 of 16 presentations wrong (one item wrong on every pass) and 2 have 8
  wrong (two items).
- Units firing on the problem's own texts: (1,1,1,1) on 32 rows, (0,0,1,1) on 20, (0,1,1,1) on 9, (0,0,0,1) on
  3. A text with no firing unit is one the fresh learner already read right.
- The learner digest after the one pass differs from the digest right after admission on every row: the pass
  with learning on moved the learner, as the criteria set it (outputs held, so only the frozen-code weights
  move).

## Why: NOT MEASURED

The rows do not say why one item ends wrong on seed 8900. One possible reading, untested: the one teaching pass
moves weights on the item the fresh learner already got right (no unit covers it) or on the planted margin, so
that item flips. A fixture look happens only if A+B ask for one, and only with its criteria written first.

## May not be said

"Growth fails", "the family is unusable", "the witness is wrong" (it passes its own exact check on the
incumbent at construction), or anything about the engine. The FLOOR half is shown on both seeds. PC-A is not.

## SIGNED by A+B (relayed 02:06Z; both recomputed every count from rows.jsonl at PR 28 ca3de0a6)

Label BLIND stands. Contract 3a.2's two halves are NOT SHOWN; PC-B, the port screen and every judged seed stay
closed; under criteria r1's futility line the family goes back to A+B; no judged seed may be claimed. It does
not say "witness wrong" (the static check passed at construction; a witness existed for every id), "growth
fails", "family unusable", "the proof is wrong" (FLOOR agrees with it on all 64 rows), or anything about the
engine. FLOOR agreeing with the proof is a clean half, reported, not a pass of 3a.2.

Construction: within r1, not a deviation (the 1-3 unit witness is the confirmed rule, one unit per item the
fresh learner reads wrong). Both name it a weakness of how the control was built (A: r1 combined a static
witness with a learning-on pass, which A confirmed; B: partial cover leaves PC-A testing whether the frozen
code survives one learning pass, not whether the witness works). Disclosed: the witness was rebuilt per seed
rather than taken from the construction's incumbent (needed: the planted outputs depend on that seed's
weights).

Next (both): (a) a why-look, criteria written first, report only, on the exposed pairs (7, w0) and (8900, w1);
(b) a dated amendment to PC-A's construction decided on what it shows, run ONCE on FRESH fixture pairs (7 and
8900 are spent for the judged read; these rows are never re-read); (c) stopping is not warranted.

**Platform key (dated line, 2026-12-06, A's condition relayed 05:34Z):** computed on the cloud key: Linux 6.18.44 x86_64, glibc 2.39, CPython 3.14.6 free-threaded; native module `_native.cpython-314t-x86_64-linux-gnu.so` sha256 62bb43d42ca5bbae2835287e47037b72b280f66e7c3816ffc12e007ed847d601; numpy 2.5.5 / scipy 1.18.1 with scipy-openblas 0.3.34.237.2. The latency why-look replay ran on a worktree with no native module present (not loaded) and reproduced the spent rows byte for byte. If a cross-platform check finds a discrete difference (a crossing or latency flipped by a last-bit float), these results do not transfer automatically to the live brain.
