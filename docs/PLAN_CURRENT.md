# The current plan, in one page (2027-01-01)

Start here to see what is left. This page is a map: it decides nothing and replaces no rule, gate or signed text.
Where it disagrees with the documents it names, they win.

- **Plan of record:** `specs/022-unified-brain-arc/PLAN-FINAL-2026-09-02.md`, rows G0-G11, with the engine design d2.8
  in `specs/022-unified-brain-arc/evidence/engine-design-review-1210/engine-design-2026-12-10.md`.
- **Where each row stands, with evidence:** `docs/ENGINE_STATUS.json`. Update it there, not here.
- **How a change is tested and landed:** `docs/POLICIES.md`.

## The goal

Finish the SNDL engine by rows G0-G11. The brain grows, improves itself, reasons with itself and never forgets. For a
new problem it uses existing neurons first and grows new ones only when those can't solve it. Growing doesn't have to
beat starting big (Luan, 2026-12-23). No single bar for "the engine is done" is written in the plan; G9, the whole
engine end to end, is the nearest thing to one, and no counted run of it has started.

## What is left, in order

1. **G3, growth.** The second half of the growth confirmation is running on the PC (started 2026-12-31). Reviewers A
   and B read it, then give the verdict. Nobody reads arm counts before that. T111a (one grower) is also open.
2. **Landing batch 32** (PR 334). Needs its PC battery before 2027-02-01: three dated checks turn every battery red
   from that day.
3. **The living brain's one start,** from D:, with growth off, after a backup and a rehearsal. It comes after the growth
   run, and no battery runs beside it. Any later restart, and opening growth, needs Luan's yes.
4. **If G3 passes:** the G9 screen can be unlocked by its own signed steps, and the G10 exam (about 427 core-hours in
   the cloud) can start once its 101 seeds are claimed.
5. **If G3 does not pass:** items 4 and 7 wait. A and B recommend the next step from the result.
6. **G5 and G6.** G5: correcting a whole learned rule is built and off, not proven. G6: one sleep measure is owed by
   2027-02-28, and sleep on a solved problem needs solved brains from G3.
7. **G9, then G10's campaign.** G10's campaign waits for a passed G9.
8. **G11, cost.** Time the faster join and restart at a million neurons on the PC.

G0, G1, G2, G4, G7 and G8 are ticked. G1, G2 and G4 still have parts parked or open; the status file names them.

## Dates

| By | What |
|---|---|
| 2027-01-31 | batch 32 on `main`; T147 (G10 rung C reader) |
| 2027-02-28 | G6's owed sleep measure; G4's T2 on H01 and G5's relational readouts come up again |
| 2027-03-31 | the saved-growth migration row (moved there by PR 329, in batch 32) |

## Reading the old plan

PLAN-FINAL is long and was written over four months. These parts are history or out of date. They stay unedited,
because signed texts and evidence point at them.

| Part of PLAN-FINAL | Read it as |
|---|---|
| A.3, models and advisor | Out of date. Luan's rule since 2026-12-22: Opus 5.6 for main work, lighter models for lighter work, high effort. |
| A.3, "one full battery per pushed ARC" and A.4's full battery | Replaced by test-selection batteries (Luan, 2026-12-13). Only Luan orders a full run. |
| Part D, Phase 1 row W1 | Retired 2026-09-04. |
| Part D, other phases | Partly done. `tasks.md` has each task's box and dated notes. |
| Part D, workstream N (T096-T100) and A (T105-T107) | Still open in `tasks.md`. The order of the G rows doesn't name them. |
| Part E, the critical path | The order of September 2026. For the engine, use the list above. |
| Part F, "PLANNED" beside a row | The state when it was written. Use the status file. |
| Part I, step 1 | For a session on the PC. A cloud session starts with `docs/AGENT_COLD_START.md`. |
