# The first use of memory neurons: one brain that learns different kinds of problems, counted (r3, 2027-01-02)
Owner: thread "Grow neurons that have memory", with "Mix different kinds of problems in one brain", whose run this is and who agreed to this text (20:06Z). **Signed by A (20:09Z) and B (20:09Z) on r2 (a5fd3fe02040) with the joint list that r3 holds;** the line in `src` waits for E or F. It names the first use that RESULT-COUNT.md asks for by 2027-03-31.
**Nothing here has run on a fresh seed and no seed is claimed.** It is the plan of its own that amendment (r), point 10, asks for before a counted run.

## Two dated lines for amendment (r), signed with this text
> **2027-01-02, to point 5.** Memory units come from `memory.alif.v2`, in place of `memory.alif.v1`. Why: a word drives a v1 unit to exactly its threshold, so any noise decides; v2 gets a tenth more, and v2 passed the counted run. The practice of RESULT-r5.md stands as v1's.
>
> **2027-01-02, to points 1, 2 and 4.** `i.S1C0.mixed` joins the kinds, with f64's terms word for word: 52 once, no baseline, no further draw. It has thirty turn texts, not ten: two cues, 24 fillers, four questions. The first 60 epochs hold all thirty, and both judges hold them.
> Its exam for new words asks twelve fillers that no lesson holds. No judge reads those, so nothing says that a plain unit without a scope would stay silent on them. Here every unit has its own problem's scope, and the never-taught questions are compared too.
> Beside `i.S1C0.mixed` every other unit has a scope that leaves it out.

With the first line `memory.alif.v1` has no user left and goes by a pull request of its own, by 2027-04-30 as agreed. With the second, one line of `MIXED_TERMS` changes, and the two tests that spell the list out.

## Why not f64, as the practice had it
Practice on the used seeds 9900 and 9901, batch 37's code, (r)'s pose: one attempt without units, then up to five batches of nine, 480 lessons each. In each cell: passed or not, attempts, units.

| Problem | Seed | alif v2 | cut partner `memory.lif.v2` | shuffled twin |
|---|---|---|---|---|
| f64 | 9900 | passed, 2, 9 | no, 6, 45 | no, 6, 45 |
| f64 | 9901 | passed, 2, 9 | **passed, 3, 18** | **passed, 4, 27** |
| `i.S1C0.mixed` | 9900 | passed, 2, 9 | no, 6, 45 | not run |
| `i.S1C0.mixed` | 9901 | passed, 2, 9 | no, 6, 45 | no, 6, 45 |
| f256 | 9901 | passed, 2, 9 | no, 6, 45 | not run |

So with more lessons f64 can be solved without memory units, and a pass there wouldn't show that they were needed. On `i.S1C0.mixed` they were. The counted run on that problem had the controls at 0 of 28, but after one batch; here the partner gets all five.
This doesn't touch RESULT-r5.md: it says that memory units solve f64, not that f64 needs them.

## What runs
- **14 fresh brains, throwaway homes, four problems each.** The first seven take `gs.t0.p3.0`, c1d, `i.S1C0.mixed`, `gs.t1.q3.1` (9900's order). The last seven take `i.S1C0.mixed`, `gs.t0.p3.0`, c1d, `gs.t1.q3.1` (9901's).
- Settings as in (r)'s practice: `gs.` under `exam.v2`, `column.v2`, `floor99.v1`, `many_brains.v3`; c1d as the growth confirmation's `learned` arm. No new setting.
- **Each problem in a process of its own,** so the brain is saved, closed and opened again between any two.
- **If one problem fails, the later ones are still posed.** The brain then counts as not passed. Its older answers still count for mark 2.
- **Compared, bit for bit:** every solved problem's answer and every drive, on every distinct lesson it was taught and on its never-taught questions, memory problem included. After the restart before each later problem, after that problem, and once more from the closed home at the end.
- **One control per brain, the partner:** from the closed home before the memory problem, the same pose with `memory.lif.v2`: same search, same drive, same lessons and budget, no memory. It runs in a copy and never touches the brain.
  No shuffled twin: that growth picks the right units was the counted run's question and is answered there.

## Pass marks (14 brains)
1. **At least 11 of 14 brains pass the memory problem and both `gs.` problems.** At a true rate of 50% that happens with p .029. If the true rate is 92% it holds with .979, at 90% .956, at 85% .853.
2. **No changed answer or drive in any brain,** whether it passed or not. An older answer that can't be asked any more is a changed answer. If a comparison is missing for another reason, mark 2 is not shown, and A and B decide.
   The reader prints for each brain how many comparisons were made and how many were due: 20 and 16 when all four problems pass, the partner's look included.
3. **The memory units were needed,** two parts. (a) Brains where only the memory units solved the memory problem against brains where only the partner did: exact one-sided sign test, p below 0.05.
   (b) The partner fails in at least 11 of the 14; if it truly solved half, that happens with p .029. (a) alone would hold at five to none even if the partner solved the other nine.

c1d is taught, held and compared, but its passes are only reported. **They are no evidence for or against the growth confirmation,** which owns that question.

| Outcome | What is said and done |
|---|---|
| all three hold | "Brains grew memory units for a problem that needed their memory, within the same 45 units and lessons, and learned and held two rules over words beside it, and c1d in N of 14. Held side by side, not combined." Alif has its use; what it is kept for next goes to A and B by 2027-06-30 |
| 1, 2 and 3a hold, 3b doesn't | "It solved the problem more often with memory than without." A and B decide whether that is a use |
| 1 and 2 hold, 3a doesn't | "Held side by side", and "nothing shows that the memory units were needed here". It isn't the first use. A and B decide on alif by 2027-06-30, and Luan is asked before the units go |
| 2 fails | The page leads with it: which brain, which answer, after which problem. That is a fault of holding, whatever 1 and 3 say. Nothing mixed goes further until it is explained |
| 1 fails | The page says which problem failed and in how many brains, never "growth cannot solve this". If the memory problem passed in at least 11 and mark 3 holds, that is said beside it. No second order, seed or setting for the same claim |
| 1 and 2 both fail | Row "2 fails" leads, row "1 fails" is said beside it |
| anything else | A and B, before any further run |

**Void, not failed, and named:** a fault of the training core (`CORE_VOID`), or a brain that asks for a batch past its seed's 64 numbers. It isn't replaced and the mark stays 11, so a void brain can't help. The comparisons it did make still count for mark 2. With more than three void there is no verdict and A and B decide.
By the budgets no brain can reach 64: 15 batches for each `gs.` problem, five each for c1d and the memory problem, at most 40.

## Said with any result
- **It shows that memory units have a place in a brain with other kinds of problems. It doesn't show that a problem from outside our tests needs them.**
- The memory problem was chosen because the partner failed on it on both used seeds, while it passed f64 on one.
- **"Held side by side, not combined."** No problem hears another one's units, so Luan's rule of existing neurons first isn't tested. The `gs.` units are a learned source, not compared with random units here.
- One word over 16 to 64 turns, without noise, and always the same two cue words (jar and pen). So 14 brains are not 14 memory problems.
- Known beforehand: both used seeds passed all four problems in these orders, and the partner failed the memory problem on both. The fresh part is the 14 brains.
- Who did the teaching: `taught_by` and `read_by` of every `gs.` attempt stand in the rows, and a fall back from the training core to the engine is named, per brain. Nothing is turned on, and a pass is no precedent for the living brain.

## Seeds, cost, order
- **Seeds, not claimed:** 869504, 869568, 869632, 869696, 869760, 869824, 869888 (first order); 870080, 870144, 870208, 870272, 870336, 870400, 870464 (second). They are the last 14 clean numbers of G3's share in `seed-lists-1228.txt` (f198cd8bb2d2).
  Their owner, "Build the G3 growth runners", gave them on 2027-01-02, 19:01Z, and keeps 832064 to 869440. Board line 283 has to name the new split. They are searched again, each with its next 63, before the keeper claims.
- **Cost:** about 11.6 core-hours with the engine alone, partner and comparisons included: 2,417 core-seconds on 9900 and 3,564 on 9901, measured with this program. Nothing new starts once 18 core-hours are used, so it ends below 24 (four brains at a time; a brain with every budget spent might take 1.5).
  If that stop comes before all 14 are finished, nobody reads. The coordinator decides on more hours from the number of finished brains alone; without a yes the run ends unread, with no verdict.
- **Starts only after all of this:** A and B have read the growth confirmation's verdict; if it changes `column.v2` or the feed, the practice is repeated first ((r) 10). PR 306, which opens the seed block, is on the frozen head. So are the two lines above.
  The program gives the practice's rows for 9900 and 9901 on that head. The keeper's claim stands in `CLAIMED`.
- **The faster training core** of the mixing thread is used if A, B, E and F have confirmed it by the freeze, and both used seeds then give the same attempts, units and answers with it. Otherwise the run goes without it. It is decided at the freeze, never during the run.
  A `gs.` attempt that falls back to the engine with it is named and is no reason to stop. The limited check of saved answers (`saved`) stays off: it isn't needed here and wasn't measured with this problem.
- **Dates:** start by 2027-03-15, read by 2027-03-31, last day 2027-04-30, (r)'s own. If the growth verdict isn't in by 2027-03-15, this thread tells A and B that day, and they set the date or end it.
- **Stops.** Stopped from outside: the brain starts again from nothing, and the rows it had must come out the same; if they differ, A and B see it before any verdict. Ended by the program's own error: not started again, counts as not passed, and goes to A and B without scores. Nothing is read before `DONE`, and `read.py.txt` runs once.

## Checked on used seeds
`run.py.txt` ran whole on 9900 and 9901, on batch 37's code (0fb9d5bf6) plus the one line of `MIXED_TERMS`; rows in `practice/`.
- **All eight problems passed, and in both brains every one of the 36 comparisons is equal** (20 and 16, the partner's look at its two older problems included). Every lesson and never-taught question was answered right but for c1d's one on 9901, which is wrong alone too.
- An earlier version of the program gave the same attempts, units, answers and drives for all eight.
- The `gs.` rules and c1d have the same answers and drives beside `i.S1C0.mixed` as beside f64: the memory problem next door changes nothing in them.
- The training core refused every `gs.` attempt after the memory problem (`MEMORY_ROW`, `UNITS`), as in RESULT-r5.md, and taught all of 9900's first `gs.` problem. So the engine's price above is the real one.
- **The thirty turn texts:** on twelve used seeds the first 60 epochs hold all that 360 hold, the exam adds none, and the never-taught questions add exactly the twelve new fillers.
- The start script and the reader were tried with a stand-in program: a problem that failed, a changed answer, an error of the program, a brain that can't be opened any more, a missing comparison, a void brain, a partner that solves ten, a brain killed twice, a stop before the first row, the core-hour limit, no claim, homes inside the tree.
- **The problem was changed after this practice and before any counted seed.** The table above is the reason.

## Pins
run.py eb3d760263f6, run.sh 35814e0bad50, read.py 02e56e547689. `run.sh.txt` needs PY = the Python to use. If `src/` changes before the start, both used seeds run again on the frozen head and must give the rows of `practice/`, times and who taught (`by`) aside.
