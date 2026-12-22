# Shared-weights testbed on generated problems: RESULT (2026-12-05)

> **Status: a diagnostic dev read. It fills no rung and makes no claim; no cell is a change to the brain.**
> Plan r2 (`g10-shared-weights-testbed-PLAN-2026-12-05.md`, committed at 3b914c8 before any seed). Dev seeds
> 48242-48249 (SEEDS.md line 71), one read, now SPENT. Bare incumbent learner in one process: no Brain, no
> lake, no home. UNCERTIFIED; no battery and no full test suite run (owed, final battery). Rows:
> `g10-shared-weights-testbed/` (`fresh.jsonl`, `margins.json`, `carried.jsonl`, `reading.json`).

## Order kept, and two things that happened on the way

1. Fresh rows (both episode orders) and the margins were committed at ab91eaf before any carried row existed.
2. The first carried pass stopped on four seeds with an `OverflowError` inside the stack's intrinsic rule,
   in cell `norescale`. No carried row had been read (only the name of the last cell written was looked
   at). The instrument was changed at 3c7f22b so that an overflow is a CRASHED row for that cell and seed
   (never accepted), and the report-only reads the reviewers asked for at 16:51Z were added in the same
   commit (answers per label, lost items by name, worst loss at any epoch). All eight seeds were then run
   again from nothing; the first pass's files are not used. Disclosed as a post-start change to the harness.
3. The planted arm `plant.swap` lost items on every seed (A: 12 to 20 per seed; B: 23 to 32), so "zero items
   lost" was able to fail and is readable.

## Table

d = carried minus fresh, presentations, mean over seeds on the second half of the stream (the judged part);
m = the filed margin; lost = earlier items right when taught and wrong at the end, summed over eight seeds
(A holds 44 items per seed, B 68); worst = the same at the worst epoch end of any later problem.

| stream | cell | d | 2 SE | m | seeds slower | line 1 | lost at end | worst at any epoch | solved | crashed seeds | accepted |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | a | +10.4 | 5.5 | 3.1 | 7/8 | FAIL | 105 | 160 | 1.000 | 0 | no |
| A | nofill | +105.0 | 8.8 | 0.3 | 8/8 | FAIL | 302 | 302 | 0.818 | 0 | no |
| A | norescale | -1.5 | 2.2 | 3.2 | 2/6 | PASS | 0 | 0 | 1.000 | 2 | no (crashed) |
| A | noconsol | -2.8 | 1.8 | 3.2 | 0/8 | PASS | 134 | 150 | 1.000 | 0 | no |
| A | rest | +9.0 | 7.0 | 3.1 | 7/8 | FAIL | 130 | 160 | 1.000 | 0 | no |
| A | replay | +260.0 | 27.0 | 3.1 | 8/8 | FAIL | 132 | 169 | 0.511 | 0 | no |
| A | protect.full | -16.0 | 2.8 | 3.1 | 0/8 | PASS | 0 (build check) | 0 | 1.000 | 0 | YES |
| A | protect.words | +10.4 | 5.5 | 3.1 | 7/8 | FAIL | 0 | 96 | 1.000 | 0 | no |
| A | combined | +7.1 | 3.4 | 0.4 | 8/8 | FAIL | 0 (build check) | 0 | 1.000 | 0 | no |
| B | a | +15.2 | 5.3 | 4.1 | 8/8 | FAIL | 194 | 255 | 1.000 | 0 | no |
| B | nofill | +88.5 | 2.7 | 0.3 | 8/8 | FAIL | 490 | 490 | 0.875 | 0 | no |
| B | norescale | +76.8 | 5.9 | 3.4 | 6/6 | FAIL | 4 | 78 | 1.000 | 2 | no |
| B | noconsol | +7.9 | 2.9 | 3.3 | 8/8 | FAIL | 236 | 256 | 1.000 | 0 | no |
| B | rest | +9.3 | 6.7 | 4.1 | 7/8 | FAIL | 177 | 260 | 1.000 | 0 | no |
| B | replay | +293.7 | 4.7 | 4.1 | 8/8 | FAIL | 196 | 265 | 0.279 | 0 | no |
| B | protect.full | +85.5 | 30.7 | 4.1 | 8/8 | FAIL | 2 | 2 | 0.993 | 0 | no |
| B | protect.words | +183.0 | 10.6 | 4.1 | 8/8 | FAIL | 64 | 125 | 0.640 | 0 | no |
| B | combined | +61.8 | 4.8 | 0.5 | 8/8 | FAIL | 0 (build check) | 0 | 1.000 | 0 | no |

Beside it:
- Every fresh learner solved every problem in every cell (the new problem alone is always learnable). Fresh
  mean cost: `a` 19.8 (A) and 20.4 (B); `nofill` 10.9; `combined` 10.6; `norescale` 15.1.
- `rest`: rest alone lost 25 items on A before the next problem was taught; on B the count after rest was 51
  LOWER than before it (rest brought items back there).
- `replay`: 19,432 (A) and 36,916 (B) replayed presentations on top of the problem's own; the new problem was
  solved in the cap on only 51% (A) and 28% (B) of sittings, so replay kept nothing and stopped the new
  problem being learned.
- `protect.full` on B lost 2 items on one seed: both belong to a problem that was NOT solved in the cap, so it
  was never held (a problem's lines are held when it is solved). Not a failure of the freeze.
- `norescale` crashed on seeds 48244 and 48249 (A, at problems 9 and 10) and 48242 and 48245 (B, at problems
  6 and 7): without the three row rewrites the drive runs away until the intrinsic rule overflows.
- Lost items by label, cell `a`: A 70 GREET and 35 GOAL, and on 7 of the 8 seeds every lost item of the seed
  carries ONE label; B 134 and 60, one label on 4 of 8 seeds. `noconsol`: one label on 8 of 8 seeds, both
  streams.
- By problem index, `protect.full` on A is 10 to 18 presentations FASTER than fresh from the second problem
  on, and stays there as the held set grows; on B it is 52 to 134 slower throughout.

## What it says (the author's reading; for both reviewers)

1. **On all-new words (stream A) the cost and the forgetting both go through the shared always-on filler
   lines and the row rewrites, and a hard freeze of everything a held text reads removes both.** With
   `protect.full` the carried learner loses nothing, solves everything, and is about 16 presentations faster
   than a fresh learner. This is the only accepted cell. **Corrected after both reviewers' read (17:03Z,
   reviewer B's challenge): this does NOT yet show that carrying helps.** On stream A every word is new, so
   nothing earlier can be reused by construction; the carried `protect.full` learner differs from its fresh
   partner by having its filler lines frozen, and a fresh learner with no filler deposits already costs 10.9
   against 19.8 as found. So the wording that stands is: frozen held knowledge cost nothing and the frozen
   learner was faster; whether that is carried learning (reviewer A: a frozen "these seven answers are never
   right" bias, real transfer) or only the effect of fixed filler lines is NOT separated. The control that
   separates them (a fresh learner with filler lines frozen from the start, beside `protect.full` carried)
   needs a new dev block by dated amendment.
2. **The loss is one label swinging**, as on the PR 23 fixture: in `a` and `noconsol` nearly every seed's
   lost items carry a single label.
   Reviewer A adds: with all three row rewrites off nothing is lost on A although filler deposits are on, so
   it is the rewrites acting on rows with always-on lines that swing the label.
3. **It is not the consolidation step and not rest.** `noconsol` still loses (134, 236) and `rest` loses
   more, agreeing with the PR 23 finding. With all three row rewrites off (`norescale`) nothing is lost on A
   and the carried learner is as fast as fresh, but the learner is numerically unstable (4 crashes of 16
   runs), so the row rewrites are both what carries the forgetting and what keeps the learner bounded.
4. **Freezing the word lines alone is not enough during teaching** (`protect.words` on A: zero lost at the
   end but 96 at the worst epoch, and the same cost as `a`): the transient goes through the filler lines.
5. **`nofill` did the opposite of the expectation written before the read.** Taking the deposit off the
   filler lines before the stabilizers run made the carried learner far slower (+105, +89) and lose almost
   everything, and its unsolved sittings answer with labels outside the problem's two. NOT explained here;
   it disagrees in direction with the expectation and should not be read as "fillers do not matter" (points 1
   and 4 say they do). It needs its own look before the "no new unit reads a filler line" fix is costed.
6. **Met context words (stream B) are a separate and larger cost that no cell here removes.** Every cell
   fails on B; under the freeze the stale vote of a met context word is permanent and the carried learner is
   62 to 86 presentations slower than fresh. Nothing is lost under `combined`, at that price.

Pre-written expectations, scored: `a` fails and loses items (yes); `nofill` helps on A (NO, the opposite);
`norescale` helps on A (yes, with crashes); `rest` alone loses items (yes on A; on B it restored some);
`protect.words` still loses through fillers (at the worst epoch yes, at the end no); `combined` passes on A
(NO: zero lost but +7.1 against a margin of 0.4, because its fresh learner is twice as fast as `a`'s);
B worse than A in `a` (yes).

## Limits

Eight dev seeds, one read, no test between cells; the bare learner with no growth, at one rate (0.06, the
fresh learner's best; the carried learner's best in the earlier read was 0.02). Every switch is installed on
the instrument's own learner instance. `protect.*` and `combined` put back weights with their consolidation
state, so on held lines they freeze that step's diffusion as well as deposits. A second look is a new seed
block by dated amendment.

## Sample size (P1)

Eight seeds, the block's cap; one look, no spending; not sized for power. The measured SD is the fresh
learner's paired repeat-to-repeat spread, which set each margin (target: carried minus fresh within two
standard errors; smallest effect 4 presentations). Futility: a cell failing any line is not accepted and
nothing further is tried on these seeds.

## Owed

Full test suite and the final battery over `problem_generator.py` (family `new4`, `testbed_only`),
`sealed_exam.py` (refusal) and `g10_shared_weights.py`; only their own suites and the doc gates were run.

**Platform key (dated line, 2026-12-06, A's condition relayed 05:34Z):** computed in a cloud container on 2026-12-05; that container's exact native sha and BLAS build were not recorded at the time. The current container key is: Linux 6.18.44 x86_64, glibc 2.39, CPython 3.14.6 free-threaded; native module `_native.cpython-314t-x86_64-linux-gnu.so` sha256 62bb43d42ca5bbae2835287e47037b72b280f66e7c3816ffc12e007ed847d601; numpy 2.5.5 / scipy 1.18.1 with scipy-openblas 0.3.34.237.2. If a cross-platform check finds a discrete difference (a crossing or latency flipped by a last-bit float), these results do not transfer automatically to the live brain.
