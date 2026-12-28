# G10: seeds for 84 exam starts (r1, 2026-12-28, for A and B)
Owed by `g10-grown-set-practice-PLAN-1224.md`, section 6: the exam needs about 85 to 101 brains, but growth places neurons only from seeds 9000 to 9999, 15 in a row for each run, so at most 66 runs fit. Text only; read from the code of 4f9157675, nothing run.

## 1. In short
**Give each start its own run seed from G10's block 880000 to 880999, and let all starts place their neurons from the same 15 used seeds.** The run seed decides everything a brain hears, learns and answers. The placing seed decides only where a neuron is drawn on the map.

## 2. What a placing seed does today
- `make_admission` draws a label for each new unit: its place, its layer, its region. The unit's sign is not drawn; it comes from the unit. The label goes into the birth row of the record.
- **No answer can see it.** What a reader and a trial copy hold of a unit is its input weights, threshold, window, sign, outputs and links. There is no place among them. Wiring from the pool (`join_law_ordinal.v3`), the word places a unit hears (`column.v2`) and the lesson orders use the run seed.
- The code that does read a place is not in these runs: links between grown units (none in this family), the brain map's own drawing, and the percept grower's labels.
- **The five earlier problems of one brain already share their placing seeds.** `make_admission` counts the batches of the problem, not of the brain, so each problem begins again at the first seed, and `place_labeled` draws from the seed and the signs alone, not from the problem. Eleven batches at first and up to four later use at most 15 seeds.
- The engine already knows the split: a run seed from 880000 to 880999 beside a placing seed from 9000 to 9999 is what `g10_engine_binder.py` does. `shared_home.py` still takes one seed for both.

## 3. The proposal
1. **A new optional setting of the shared home,** `place_seed`, off by default (then the run seed is used, byte for byte as today). It is written into the pose, stays the same for a whole home, and is refused outside 9000 to 9999.
2. **Exam and practice starts use 9000 for it,** the 15 seeds 9000 to 9014, used many times already. Nothing fresh is spent on places.
3. **Run seeds from 880000 on,** claimed by the keeper before the first start and never opened before. Which numbers are still unused there is the keeper's to say; this text claims none.
4. **Nothing is judged by place.** A row that compares places between starts would be empty, and the exam has none.

## 4. What must be shown first (A: "on this family and with grown sets")
**One brain grown twice.** Seed 9030 with its second problem, on main's head, once as it is (this run is owed anyway) and once with `place_seed` 9000.
- **It passes if** every recorded number, every weight and every unit is the same, and the places in the birth rows are the only difference. The places must differ, or the test is empty.
- **If anything else differs,** places do reach an answer. Then this proposal falls and the way left is a wider placing block of G10's own.
- **Cost:** about 2.8 core-hours more on this machine. It fits under the owner's 120 only if the cost round ends below 32. Otherwise it is asked for together with the exam's budget.
- **A limit:** one brain, two problems. The argument of section 2 carries the rest, and a test in the build pins it: a reader's saved state holds no field of the label.

## 5. How many
| Solved per try | Starts to claim for 84 full ones, chance .99 (nine tries) |
|---|---|
| .70 | 101 |
| .90 | 85 |

Ten of ten first tries were good on the ten practice seeds, a result that is still held, so no number is chosen from it here. Claim 101, open them in order, and stop at 84 full starts. The rest stay unopened and are given back.

## 6. Independent starts
Two starts that share places share nothing that decides an answer. Their texts, reader, wiring and lesson orders come from the run seed. So they count as independent, as B's condition in section 6 of the plan asks. If the test of section 4 fails, they don't.

## 7. Questions
- Do A and B sign this as text? The setting is a few lines in `shared_home.py`, which G3's thread owns, and it can ride with the grant's draft PR.
- Is one brain enough for section 4, given the pinned test?
