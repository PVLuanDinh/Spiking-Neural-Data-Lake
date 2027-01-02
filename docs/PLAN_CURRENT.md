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
beat starting big (Luan, 2026-12-23). It solves problems as they come, isn't trained for a benchmark, and looks up
answers live.

Two things are written about "done", and this page doesn't rank them. The plan's bar for "engine done" is a passed G9
(red G-R9; row G9, "What counts as done"), and G10 is the arc after it (row G10). Luan's goal names rows G0 to G11, so
it is more than passing G9. No counted run of G9 has started.

## What is left, in order

This is the order only. What is running or finished today is in the status file.

1. **G3, growth.** The second half of the growth confirmation on the PC, then the verdict by reviewers A and B. Nobody
   reads arm counts before that. T111a (one grower) is also open.
2. **The living brain's one start,** from D:, with growth off, after the growth run, a backup and a rehearsal. Any later
   restart, and opening growth, needs Luan's yes. Growth also needs the first-live-use guards of row G3 in place first.
3. **Landing batch 32** (PR 334), on `main` before 2027-02-01. No battery runs beside the living brain, so its battery
   runs in the gap after the brain's first clean stop. It runs before the start only if that moves the start by at most
   one battery and Luan is told.
4. **If G3 passes:** the G9 screen can be unlocked by its own signed steps, and the G10 exam (about 427 core-hours in
   the cloud) can start once its 101 seeds are claimed.
5. **If G3 does not pass:** items 4 and 7 wait. A and B recommend the next step from the result.
6. **G5 and G6.** G5: its confirmatory read D1 ended NOT MET (2026-12-15), and correcting a whole learned rule is built
   and off, not proven. G6: one sleep measure is owed by 2027-02-28, and sleep on a solved problem needs solved brains
   from G3.
7. **G9, then G10's campaign.** G10's campaign waits for a passed G9. T117a (the live join of new neurons to the
   reservoir) is open beside T117. Whether it gates G9's first pilot: `evidence/LIFTING-AMENDMENT-1214.md` in spec 022,
   section 3.
8. **G11, cost.** Time the faster join and restart at a million neurons on the PC.

G0, G1, G2, G4, G7 and G8 are ticked. G1, G2 and G4 still have parts parked or open; the status file names them.

## Dates

| By | What |
|---|---|
| due now | `Brain.consolidate_posed` (posed sleep install): due at the first live-restart decision, made 2026-12-31. Owner: the G3 thread. Turns nothing red |
| 2027-01-31 | batch 32 on `main`. From February 1 four places turn every battery red without it: `unit_label_gate` (two rows), `test_import_manifest_posed_counts`, `test_grown_output_band` and the newborn-window row of `sample_size_gate` |
| 2027-01-31 | T147 (G10 rung C reader; owner: the G10 thread) and the live retire in `brain.py` (owner: the G3 thread). These dates turn nothing red |
| 2027-02-15 | From February 16 these turn every battery red, and batch 32 touches none of them: `D4-A22-DRAFT.md` (owner: the Phase B thread) and `g4-part-d-amendment-DRAFT-1205.md` (owner: the G4 thread) in `sample_size_gate`, and the expiry in `test_ngsnn_eps_stop_many_classes.py` (owner: the one-grower thread; no second move), which guards the stop repair that the living brain needs before it can grow |
| 2027-02-28 | G6's owed sleep measure; G5's relational readouts come up again. Many more parts must be used by then or removed: search the source for the date |
| 2027-03-31 | the saved-growth migration row (moved there by PR 329, in batch 32) |

No date: G4's T2 on H01 and Part D are closed as "not answerable on this engine", neither passed nor failed (reviewers A
and B, 2027-01-02). The first thread that plans a brain with about 40 problems or 4,000 grown units, or a placement rule
with a use of its own, asks A and B about G4's T2 again.

## Reading the old plan

PLAN-FINAL is long and was written over four months. These parts are history or out of date. They stay unedited,
because signed texts and evidence point at them.

| Part of PLAN-FINAL | Read it as |
|---|---|
| A.3, safety rules | In force: the five brainstem files, the emergency stop, never writing to the living brain's data. |
| A.3, models and advisor | Out of date. Luan's list of 2027-01-01: Opus 5.6 for main work, lighter models for lighter work, high effort, not max. |
| A.3, "one full battery per pushed ARC" and A.4's full battery | Replaced by test-selection batteries (Luan, 2026-12-13). Only Luan orders a full run. |
| A.4 step 6 and Part I step 5, the daemon relaunching itself after a push | Out of date. Ask Luan before each restart of the living brain (2027-01-01). |
| Part D, Phase 1 row W1 | Retired 2026-09-04. |
| Part D, other phases | Partly done. `tasks.md` has each task's box and dated notes. |
| Part D, workstream N (T096-T100) and A (T105-T107) | Still open in `tasks.md`. The order of the G rows doesn't name them. |
| Part E, the critical path | The order of September 2026. For the engine, use the list above. |
| Part F, "PLANNED" beside a row | The state when it was written. Use the status file. |
| Part I, step 1 | For a session on the PC. A cloud session starts with `docs/AGENT_COLD_START.md`. |
