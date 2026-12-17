# R2 in the live path: widening an open posed reader when a join commits (design DRAFT r0, 2026-12-17)

Status: design only, pre-build. Base main b4480db3f. Branch claude/project-thread-0m8ks7. For reviewers A and B
via the coordinator. Nothing here changes a pinned number.

Sources read on main: docs/handoff/READOUT-WIDENING-LAW-DESIGN-1205.md (r2 law, R2.1 build result, R7 rulings);
specs/022-unified-brain-arc/evidence/p9e-one-reader-one-growth/P9E-UNBUILT-PARTS-DESIGN-DRAFT-1214.md (section 4
GF-W, fold B9); specs/022-unified-brain-arc/evidence/LIFTING-AMENDMENT-1214.md section 1 (R1.21);
growth/feed_readout.py `join_in_transaction` and `GUARDED_SITES`; readout/interaction_learning.py `widen_lines`;
readout/block_rank.py; readout/posed_problem.py `lines`, `line_stamp`, restore at the open-learner check.

## 0. The question and why it matters

Today `join_in_transaction` raises `JoinWaits` whenever any unsolved posed reader is bound to the pool, because an
open learner on a wider pool refuses `G9_POOL_WIDTH_CHANGED` (posed_problem.py `lines` and the restore check:
"an open learner, R2 is held"). So while any posed problem is open, the reservoir cannot grow by a join. R2 is the
rule that lets an open reader follow the pool's width.

This note is narrow on purpose. R2 alone does NOT make the join live. Three other blockers stay (named for Luan
on 2026-12-17): no sleep review keeps a taught or fed unit (the join's decided trigger), no taught problem solves,
so the NOCOIN contrast is unread (C+D: no live join before it), and taught growth is refused on the live home until
one-grower T6c's guard routing.

## 1. What is already on main

| piece | where | state |
|---|---|---|
| Law r2 R1: a solved learner keeps its born line set; restore checks it by name | posed_problem.py `line_stamp`, restore `READOUT_LINE_MAP_MISMATCH` | built, live |
| Law r2 R2: block rank rule (born among born, joined block from zero, `t_post` pinned at the born width) | readout/block_rank.py `BlockRankLearner` | built, dormant (dormancy row "block_rank", expires when the readout-encoding row decides) |
| GF-W: `widen_lines(learner, k)` on the posed reader class, `t_post` held | interaction_learning.py | built, dormant; `GUARDED_SITES["widen"]` is None; W-R2 (save, widen, load) owed |
| Join through `trial_on_copy` (zero scope), JoinWaits on open readers | feed_readout.py | built, no src caller |

## 2. A finding: GF-W's `widen_lines` is neutral only while the joined unit is silent

`widen_lines` keeps the incumbent `rank_code`. Its reds pad old percepts with a silent (0.0) line, and under that pad
every old drive is unchanged. But a joined unit that FIRES has a value above the silent born lines, so `rank_code`
ranks it ahead of them and every lower born line moves one rank later. This is law r2's R0 finding again.

Measured today on main (32-line learner, 200 teaching turns, 50 test percepts, 2 labels, seed 3; a throwaway script,
not a test yet): drives that change after widening by one line:

| learner | joined line silent (0.0) | joined line fires (1.0) |
|---|---|---|
| incumbent + `widen_lines` | 0 of 100 | 100 of 100 |
| `BlockRankLearner.widen` | 0 of 100 | 0 of 100 |

So `widen_lines` cannot be the live widening as built: on the first tick the joined unit fires, every open reader's
old answers can move. The block rule is the neutral one. Proposed red W-R5: drives on old percepts are byte-identical
after widening for the joined line's value in {0.0, 0.5, 1.0, a large value}.

## 3. What still holds R2 (recorded rulings, not mine to lift)

- R7 (C+D, 2026-12-05): "HELD: the widened learner (R2) and R5", until the readout-encoding row decides.
- R2.1: the reachable red FAILS. A joined block ranked from zero sits at the earliest ranks, where the PSP is about
  1e-14, so an open learner can never earn weight on a joined line. The law reads: "W1 is not neutral; every join is
  judged by the transaction alone."
- R1.21: the readout-encoding row decides through the P9e stage-1 adoption line (a reader named by commit). The reader
  row (P9b) is held for a fix, with a dated end: "if no fix is pinned by 2026-12-31, part B runs on E.S1 as built".

So any widening built now widens a reader that cannot use the new line. That is honest only as structure: the pool
grows and old answers stay put, but the joined unit adds nothing to any open reader until the encoding row adopts a
reader that can reach it.

## 4. Options

- **(A) Build the live wiring now, neutral and inert, behind the one recorded hold. RECOMMENDED.**
  The open reader widens with the BLOCK rule inside the join's trial. One constant names the hold,
  `R2_LIVE = False`, with a dated dormancy row that expires on the P9e adoption line. While False, `JoinWaits`
  stands exactly as today, so this build changes no live behaviour. Flipping it is the reviewers' call once the
  encoding row decides, or earlier if they rule that a neutral, inert widening is enough to let joins proceed
  (question Q1).
- (B) Lift R7 for neutral widening now, on the incumbent reader. Losing as a default: it overrides a recorded C+D
  hold, and the reader may change at adoption (R1.22 fold 3: "Any change to the reader ... reopens them").
  Offered as Q1.
- (C) Wait for the encoding row and build nothing. Losing: the wiring and its reds are the same under any rank rule
  that keeps a born block, and building them now removes a step from the critical path.

## 5. Build list for (A)

1. **Learner.** An open posed reader that may widen is a `BlockRankLearner`. With no joined line it equals the
   incumbent byte for byte (R2.1 k = 0 check, PASS), so no pinned number moves. `RANK_RULE` gains a second value,
   `"block_rank v1"`, stamped only once a learner holds a joined line. Folding `widen_lines` (GF-W) and
   `BlockRankLearner.widen` into one operation: OWED to the GF-W owner. This build calls the block form only and
   leaves `widen_lines` untouched.
2. **Join.** In `join_in_transaction`, when `R2_LIVE` is True: the staged trial widens every OPEN reader bound to the
   pool by one line, in the same copy, before the transaction read. Solved readers are untouched (R1). The join row
   records `widened: [problem_id, ...]`. `GUARDED_SITES["widen"]` names this site. When `R2_LIVE` is False, nothing
   changes (JoinWaits).
3. **Line map.** `line_stamp` and `line_map` carry `joined: [[unit_id, "live" | "left"], ...]` in join order for a
   widened open reader. The owner mask (R3: a problem's learner gets no line for its own units) is applied at widen
   time, with a red.
4. **Carrier and restore (W-R2).** The posed carrier records `born` and `joined`. On restore onto a pool of n + k
   with k journaled joins after the flush: widen by the joins in journal order, then check the line-map digest.
   Any other gap refuses by name, as today. A carrier never restores onto a narrower pool.
5. **Reds.** W-R5 (section 2); W-R2 (save at n, restore onto n + k, drives unchanged); join with an open reader
   commits and every old answer is byte-identical (fires and silent); owner mask; `R2_LIVE = False` keeps
   JoinWaits (pins today's behaviour); the R2.1 reachable red stays a strict xfail citing this note.

Size: about 150 lines of src and 200 of tests. No pinned number moves; no brainstem file is touched.

## 6. Questions for the reviewers

- Q1. May joins proceed with a neutral, inert widening (option B's reading, `R2_LIVE = True`) before the encoding
  row decides, given that every join is already "judged by the transaction alone"? Recommended: no, keep R7's hold.
  It would not make joins live anyway (section 0).
- Q2. Section 2: is `widen_lines` (GF-W) withdrawn for live use in favour of the block rule, or does GF-W's owner
  fold the block rule into it?
- Q3. Is `RANK_RULE "block_rank v1"` the right stamp, or does a widened learner need its own rule version even at
  k = 0?
