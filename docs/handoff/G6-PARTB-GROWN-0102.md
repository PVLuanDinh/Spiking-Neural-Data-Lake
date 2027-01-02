# G6 part (b) on a grown brain with one shared population: text r1, 2027-01-02

**For reviewers A and B, before the rehearsal. Nothing counted is read here; seeds 12101-12138 stay unread, and `gc.m1`, `gc.u`, `gc.m1x6` aren't used.**
It adds to `specs/022-unified-brain-arc/evidence/g6-sleep-durable-memory.md` (2.4, A3, A4, A13, A14) and `G6-AMENDMENTS-1205.md`. No registered rule changes.

**In short.** The repair is small and the search then runs on a grown brain in about four minutes. But by the registered rules its end is already fixed: **no pruner can pass**, because one wake
period is far too short to pay for a search. I ask for three things: yes to how a shared population is masked (1), yes to the counted brain (2), and a ruling on what to do with a test whose end is known (4).

## 1. How a mask works when every reader hears one population
Since port step 2d-i all problems of a brain share one population. Three places still expected one population for each problem:
- `carrier` refused a unit that stands in two actors. Now each unit is listed once, under the problem it was born for (the actor's own segment). Two owners, or none, is refused by name.
- The staged copies had a population each. Now the staged actors of a brain share one staged population, as the real ones do, and the mask is written into it once.
- A solved reader takes no lesson (`G9_SOLVED_FROZEN`), so the refit that Luan ruled on December 5 was refused. Now the solved mark is taken off on the staged copy of that one problem. The brain's own reader keeps it.

What follows from it:
- **Who may be masked.** In the solved-problem arm: the units whose birth row names the solved problem, with their feed and return synapses, and nobody else's. This doesn't depend on who hears them. A unit placed by hand has no birth row and is never masked.
- **A unit with a scope** (every grown unit today) is silenced for the whole brain, but only its own reader ever heard it. So the other problems' retention reads can't move through it.
- **A unit without a scope** is heard by every reader. It still belongs to the problem it was born for. When it is masked, every old problem's retention read meets the loss, because all of them read the one staged population. So it is judged, not protected.
  If it was born for another problem it isn't masked, although the solved problem hears it. A unit given to a second reader by a grant is treated in the same way.
- **Frozen return rows stay frozen in the refit,** as in the brain: a solved problem's own return weights don't learn again. Here the return rows come from a label that nobody teaches (`EXPLORE`), so all of them are dead weight and any search drops them.
- **Memory units** aren't covered: the engine refuses them here by name (`MEMORY_ROW`).
- The second arm ("eligible and judged") masks the born units of every problem and the chat learner's units, as registered. It needs taught pairs that are answered right: the four `TEACH` pairs, in rounds until all are (two rounds on the practice brain).

## 2. The counted brain, fixed before the growth verdict is read
- **One brain for each seed of 12111-12118,** a throwaway home with amendment (r)'s mark, holding two solved problems in this order: **c1d**, then **ii.xor**. Both are in `tp.PROBLEMS`, both grow units of their own, and both have the reader `RSTDP_BRAIN` on `event.v1/raw` with `label_margin_v1`.
- **Posed as the growth confirmation's `learned` arm:** `column.v1`, `join_law_ordinal.v3`, `start_weights.v1`, batches of nine, each unit heard by its own problem. c1d with `four_refits.v1`. ii.xor can't have that check (it is for word combinations only), and passes by its taught texts, as registered for (ii).
- **The masked problem is c1d,** A4's primary problem. ii.xor is the old problem: its validation split selects, its future split judges.
- **Not `gc.m1`.** It is the verdict's own problem and may take 135 units, which makes the second arm ten times as large. What the verdict gives this test is the licence of the unit source, and that is the same here.
- **If the verdict fails,** this read doesn't take place. If on a seed either problem isn't solved, the read is refused (S = 8, 2.2's rule); it isn't filled up from the reserve.

## 3. What the practice brains showed (used seeds 9900 and 9901, in scratch, not a result)
| | 9900, c1d + ii.xor | 9901, c1d + gc.easy |
|---|---|---|
| mask elements (9 units, feed, returns) | 96 | 102 |
| one evaluation | 0.5 s, 9,728 kernel operations | 0.5 s, 9,242 |
| evaluations for each pruner (B) | 98 | 113 |
| whole search with its judgments | 219 core-s | 261 core-s |
| what the four pruners kept | 0 to 1 elements of 96 | 3 to 14 of 102 |
| unpruned brain on c1d's three future combinations | right | **wrong** |
| pruned brains on them | **wrong, all four** | wrong, all four |
| retention of the old problem | kept, all | kept, all |
| a wake period needed to pay for the search (H*) | over 200,000 ticks | never |

I also ran both brains with every grown unit of c1d off. The units are needed for the future combinations on 9900 (36 of 48 right without them, 48 with them), but the two validation combinations don't show it (32 of 32 both ways after the refit).

## 4. The end of the counted read is known beforehand
- **Gate (iii), savings after costs, can't be passed by anybody.** H is one measured wake period, as Luan decided on October 4, 2026. That is 12 ticks (median of a 300-tick run of the practice brain). A mask that saved everything would save 61 operations a tick, so at most about 730.
  One single evaluation costs more than 9,000, and each pruner needs about a hundred. More units don't help: the cost grows with the number of elements times the work, the saving only with the work.
- **Gate (i), future, would fail too.** It asks all eight seeds, and a grown c1d isn't always right on its future combinations even unpruned (9901). And the search removes what validation doesn't see.
- So `decide_b` gives **UNBUILT**: simulated annealing is deleted, greedy isn't adopted, and grown neurons have no prune step. The question put to Luan in October said it in advance: "H decides whether any pruning at today's scale can pay for its search."

**The ways on:**
| | For | Against |
|---|---|---|
| **K. Run the registered read once, unchanged, after the verdict (recommended)** | Part (b) closes by its own rule, with the prediction written down first. About 2 core-hours. Nothing is tuned after a look | Eight seeds are spent on a known end |
| R. Close it now by the arithmetic, without the counted seeds | Cheapest. The sum is exact and holds for every seed | A registered read is replaced by a calculation on two practice brains |
| N. Change the rules first: feasible only if c1d's four refits pass too, and a longer H | Could find a pruner worth having | New gates after I have seen how the old ones fail. H is Luan's decision. 11 s more for each evaluation, about 30 core-hours. And no need: nobody asks today for fewer grown units |

**What the end would say, and no more:** "this search, with these checks, doesn't pay within a wake period and takes away neurons that new questions need; grown neurons are kept". It would not say that pruning grown neurons can never work.
**Two questions to A and B with it:** does (d), which saves (b)'s winner, then save the unpruned network? I propose yes, for otherwise (d) has nothing to read. And is a later pruner a new row, with a text of its own that starts from the two reasons above? I propose yes.

## 5. The rehearsal
One brain on used seed 9902, made as in section 2. Saved, closed, opened. `controls_b`, then both arms from start to end through `campaign_b`, each with a judgment log of its own in a throwaway file, so the brain's lake isn't written. With one seed `decide_b` refuses (S = 8), so there is no verdict by construction.
- **Shown:** every control fires; no unit of ii.xor is in the first arm's domain, and all its units are active in every mask; population, actors, chat learner, every older population and the lake file are the same bytes afterwards.
- **Prices:** H by ticking the brain afterwards, one evaluation and one refit in kernel operations, core-seconds for each part. The page then names the counted read's cost. My estimate: 2 core-hours for eight seeds with both arms; this rehearsal about 20 core-minutes.
- No number of it is a result.

## 6. The LEFT_OUT list, read again on batch 37's head (7ba673e52)
The census is consistent there. On a grown practice brain the seven listed populations hold: attractor 24 elements, episode consolidator 256, the other five none. All seven stay out for the reasons written there: no old task reads them, and neither the attractor's nor the percept network's read has changed since December 26.
`Brain._grid_held` is empty and stays unlisted: a brain that holds grid readers is refused by name. No population that learns has come since. The date stays February 28 and lapses on purpose, as signed; the new one goes in with part (b)'s pin.

## Build
Branch `claude/g6-partb-shared-0102` on batch 37's head. `g6_posed_binding.py` only, and six tests that fail on the old code. No change to the brain, the search or its rules.
