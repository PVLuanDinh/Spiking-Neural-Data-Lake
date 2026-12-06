# Shared-weights testbed, amendment 1 (freeze versus carry): RESULT (2026-12-05)

> **Status: a diagnostic dev read. It fills no rung and makes no claim; no cell is a change to the brain.**
> Plan amendment 1 r1 (committed at ef31c10 before the block was used; cells built on fixtures at 6640224).
> Dev seeds 48250-48257 (SEEDS.md line 74), one read, now SPENT. Fresh rows and margins committed at 363655f
> before any carried row existed. No crash. `plant.swap` lost items on every seed (15 to 20 on A), so the end
> read was able to fail. Rows: `g10-shared-weights-testbed-a1/`. UNCERTIFIED; full suite and battery owed.

## Table

d = carried minus fresh on the second half of the stream, presentations; lost = earlier items wrong at the
end, summed over eight seeds. Each problem has 4 items, so 4 presentations is the floor of the cost.

| stream | cell | fresh mean | carried, 2nd half | d | 2 SE | m | seeds slower | line 1 | lost | solved | accepted |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | a | 19.4 | 35.1 | +14.6 | 3.6 | 4.4 | 8/8 | FAIL | 103 | 1.000 | no |
| A | protect.full | 19.4 | 4.9 | -15.6 | 1.5 | 4.4 | 0/8 | PASS | 0 (build check) | 1.000 | YES |
| A | fillfreeze | 19.4 | 5.3 | -15.2 | 2.0 | 4.4 | 0/8 | PASS | 0 (a real read) | 1.000 | YES |
| A | combined | 8.7 | 12.4 | +3.5 | 1.5 | 0.2 | 7/8 | FAIL | 0 | 1.000 | no |
| A | frozenfill | 8.8 | 33.7 | +24.8 | 5.0 | 0.0 | 8/8 | FAIL | 320 | 1.000 | no |
| B | a | 19.0 | 39.7 | +20.9 | 6.2 | 1.9 | 8/8 | FAIL | 198 | 1.000 | no |
| B | protect.full | 19.0 | 122.4 | +103.7 | 34.9 | 1.9 | 8/8 | FAIL | 20 | 0.912 | no |
| B | fillfreeze | 19.0 | 11.9 | -6.8 | 3.3 | 1.9 | 1/8 | PASS | 156 (reported, not judged) | 1.000 | no |
| B | combined | 9.0 | 70.6 | +61.9 | 7.0 | 0.3 | 8/8 | FAIL | 0 | 1.000 | no |
| B | frozenfill | 9.0 | 46.2 | +37.4 | 6.2 | 0.4 | 8/8 | FAIL | 499 | 1.000 | no |

## The contrast and its two companions (rules written before the read)

- **C = carried `protect.full` minus FRESH `frozenfill`, stream A: -4.0, two paired SE 2.1, m 0.0 (the fresh
  `frozenfill` learner cost the same under both episode orders on every seed). Verdict: TRANSFERS** (below
  -m and the whole interval below zero). In words allowed by the plan: a learned label-set bias transfers.
  What the first problem left on the filler lines, kept frozen, makes later all-new problems cost 4.9
  presentations, against 8.8 for a fresh learner whose filler lines are frozen untrained and 19.4 for a fresh
  learner as found. NOT compounding of content: no word is shared.
- **`fillfreeze` carried minus fresh: -15.2 (expected below minus its margin: MET)**, with nothing lost on A
  although its word lines are not held.
- **`frozenfill` carried minus fresh: +24.8 (expected within its margin: NOT met; it is slower)** and it
  loses 320 items. By the line written beforehand this means row rewrites on word lines still interfere when
  nothing confines them, and that C may overstate the bias. The author's note on that caveat: C's fresh side
  is a single-problem learner, on which those rewrites have nothing earlier to disturb, so the caveat bears
  on the carried `frozenfill` run, not on C's two sides; both reviewers to rule.
- "Cleanest evidence = `fillfreeze` faster together with `frozenfill` not faster": both hold.
- On stream B, C is +113.7 (ABOVE): with met context words the full freeze is far worse than a fresh
  learner, as in the first read.

## What else it shows (the author's reading; for both reviewers)

1. `fillfreeze` reproduces `protect.full`'s gain on A (5.3 against 4.9) WITHOUT holding any word line, and
   loses nothing there: the gain is the frozen learned filler bias plus row rewrites confined to the text's
   own lines, not the per-synapse hold of old words.
2. `fillfreeze` is the first cell in which the carried learner is FASTER than fresh on stream B (-6.8, 7 of
   8 seeds), where every earlier cell failed. It pays in forgetting there (156 items lost: met context words
   are re-taught and their old votes move). So on B speed and retention pull apart: the full freeze keeps
   everything and is 104 slower; no freeze of words is fast and forgets. That is the case for growth on
   reused words (a new unit reading a met word together with a new one), as both reviewers already said.
3. `combined` differs from `fillfreeze` on A only in never letting the first problem train the filler
   lines, and is 7 presentations slower in the carried run (12.4 against 5.3): the same bias, seen a second
   way.
4. Anchors agree with the first read on new seeds: `a` +14.6 and 103 lost; `protect.full` -15.6.

## Corrections after both reviewers' read (17:25Z; both CONFIRM the read and the TRANSFERS verdict)

These lines govern wherever the text above says more. Reviewer A recomputed C from the committed rows: -4.0,
two SE 2.07, seven of eight seeds negative and one at zero; with fresh `combined` as the fresh side, -3.95.

1. **The margin was blind.** m was 0.0 because a fresh single-problem learner does not depend on episode
   order (and costs come in whole epochs of four), so the repeat spread could not size anything. The
   interval alone carried the verdict (P8 item 4), and C sits AT the plan's smallest effect of 4.
2. **The `frozenfill` pre-written line is NOT MET, and stands as not met beside the verdict.** Carried
   `frozenfill` was expected within its margin and was +24.8 slower. The author's argument (C's fresh side is
   a one-problem learner with nothing earlier to disturb) is recorded next to it and is not a ruling.
3. **The split is the main result.** Of the apparent gain of about 16 presentations, about 11 to 12 is the
   effect of fixed filler lines and about 4 (range roughly 2 to 6; the cost floor is 4) is carried. The gain
   is complete at the second problem and flat afterwards: a ONE-TIME effect, not compounding.
4. **"A bias about which answers are in play" is a reading, not a measured fact.** Every problem here uses
   GOAL and GREET; no cell offers a later problem with a different answer, and no cell shuffles the carried
   filler values across answer rows. Untested with different answers.
5. **"Nothing is forgotten" holds only on all-new words.** On reused words `fillfreeze` lost 156 items.
   `protect.full`'s 20 lost items on stream B all sit inside the 12 sittings it never solved (counted from the
   committed rows: 20 lost in unsolved problems, 0 in solved ones): unsolved, not forgetting.
6. **`fillfreeze`'s -6.8 on stream B is against the as-found fresh learner**, the confound amendment 1
   removed on stream A. Against fresh `frozenfill` it is +3.2 slower (two SE 1.9, from the committed rows) and
   it forgets. On reused words carrying did not help in any cell. Point 2 of "What else
   it shows" is withdrawn in that form; "the case for growth" reads "a reason to test growth": nothing here
   grew.
7. **As built, carrying is still slower (+14.6) and forgets (103 items).** The gain appears only with two
   changes that are not in the brain.

The sentence both reviewers sign for the owner: "As built, a learner that carries earlier problems is still
slower on the next one and forgets. In a test setup with two changes that are not in the brain (the always-on
bias frozen after the first problem, and stabilizing confined to the lines being taught), on problems with
all-new words and the same two answers, it forgot nothing and learned later problems one pass sooner than a
fair fresh learner, about 5 presentations against 9. Most of the earlier apparent gain was an effect of fixed
lines, not learning, and the carried part is a one-time effect that does not compound. What carries is not
content, and it is untested with different answers. On problems that reuse known words, carrying did not help
in any cell, and the one cell that kept up forgot earlier items. Growth is the untested next candidate. This
is a development read that fills no rung, and nothing is adopted into the brain."

## A reading of the amendment's text that the builder had to choose (disclosed)

The amendment described `frozenfill`'s filler lines as "every line that carries no word of the text being
taught" and also said "word lines learn as found and nothing is held". On stream A those two cannot both
hold (the first makes the cell equal to `combined`). `frozenfill` was built on the second: only the
always-on lines (no word, spike in time) are frozen. The fresh `frozenfill` learner, which is all C uses, is
the same under either reading, and `combined` (the other reading's carried run on A) is in the table.

## Limits

Eight dev seeds, one read, no test between cells; the bare learner, no growth, one rate (0.06). Every switch
is on the instrument's own learner instance. The transfer shown is of a bias over which labels are in play,
on problems that share no word; it is not evidence about rung 1's sentence on reused content.

## Sample size (P1)

Eight seeds, the block's cap; one look, no spending; not sized for power. SD = the fresh learner's paired
repeat-to-repeat spread, which set each margin (target two standard errors; smallest effect 4
presentations). Futility: a cell failing a judged line is not accepted; nothing further is tried on these
seeds.

**Platform key (dated line, 2026-12-06, A's condition relayed 05:34Z):** computed in a cloud container on 2026-12-05; that container's exact native sha and BLAS build were not recorded at the time. The current container key is: Linux 6.18.44 x86_64, glibc 2.39, CPython 3.14.6 free-threaded; native module `_native.cpython-314t-x86_64-linux-gnu.so` sha256 62bb43d42ca5bbae2835287e47037b72b280f66e7c3816ffc12e007ed847d601; numpy 2.5.5 / scipy 1.18.1 with scipy-openblas 0.3.34.237.2. If a cross-platform check finds a discrete difference (a crossing or latency flipped by a last-bit float), these results do not transfer automatically to the live brain.
