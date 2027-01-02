# The posed reader event.v2/ticks2 is deleted (2027-01-01)

Status: **text SIGNED by A and B (2027-01-01 22:53Z, with the corrections they named, which are in), code CONFIRMED by C and D
(23:14Z and 22:59Z, at 3020a46a2; D's test for raw after a join came in later).** Written by the T131 thread.
Decision: A + B, 2027-01-01 22:07Z.
It lands in batch 33 as the last commit of its build, so it can come out alone. Nothing is turned on.

## Why now
- It failed its own release check: NOT RELEASED on 50452-50459 (`order-code-1215/run-50452/RESULT-1215.md`; 50452 gave one label on ii.xor at
  every read). P2 can't keep an unreleased form.
- The benchmark's signed text (`POSED-READER-BENCHMARK-PREREG-1225.md`, section 2) lets it leave for that reason alone, with a decision due by 2027-02-28.
- Its successor ticks4 is gone since 2026-12-29 (`TICKS4-OUT-1229.md`). Word order is read by `event.v3/vrls160`.

## What it costs
- ticks2 itself: no released ability is lost, and no caller in `src/` bound it by default.
- vrls160, which stays, has costs of its own. The largest: 6 of 34 used brains needed 1,254 to 6,833 lessons on D2's two parts
  (`TICKS4-OUT-1229.md` lists them; the other 28 needed about 30 or fewer). It also learns f16 more slowly (46 against 86 of 96 seeds after 200 lessons) and, below 400 lessons, ii.xor.
  On 2 of 29 practice seeds old lessons outvoted 200 epochs of contradicting new ones. Nothing here is never-forget evidence.

## What goes
- `TickCodeLearner`, the per-tick reading (`tick_lines`, `_scratch_ticks`, `ticks`) and the stamp field `ticks`, which only the two order codes had.
- `ORDER_CODES` and its teach-rule branch in `instruments/g5_part_d2.py`.
- One commit earlier in the same build: `held_digest(old=True)` and `held_digest_check` in `posed_problem.py`, which only tests called. It rides here
  because that file is in the receipt, so saved solved problems refuse only once for both.
- **Not in this build:** `composite_dev` in `instruments/g5_part_d2.py`. G5, A and B agreed to delete it; it goes with the first batch after 33, by
  2027-03-31 (branch `claude/t131-composite-dev-out-0101`). Until then no number from it counts.

## What happens to a brain saved with ticks2
It is **refused by name** when it is opened, and its journal is not touched:
> reader_code: only ['event.v1/raw', 'event.v3/vrls160'], got event.v2/ticks2 (deleted; open this home with the build that saved it: its lessons stay
> in its journal)

- One such row stops the replay of that home's whole learner, as with ticks4. Use the build that saved the home, not just any older one.
- **Every other saved solved problem is refused once.** This build changes `event_code.py`, `posed_problem.py` and `online_ridge.py`, which are in the save's
  receipt. A solved posed problem saved by an older build, with ANY reader, answers `G9_CODE_CHANGED` at the next opening; its lessons are kept. A start
  with `posed_code_crossing=True` takes it back if the reader answers the probe as saved.
- **To be told before the landing:** the G10 thread, the thread of the 25 problems, and the keeper of the PC. Batch 32 makes the same refusal once;
  batch 33 makes it a second time.

## Saved homes that name ticks2
The search of 2026-12-29 (`TICKS4-OUT-1229.md`, last table) printed every reader code it met: **no ticks2** in 45 cloud lakes or 3,631 brains on the PC.
Its limits hold here too: 148 PC files could not be read, a few folders were not opened, and no home saved after that day was looked at.
The sealed 20-brain test is not opened. Its code names ticks2, so its homes open with the build that saved them.

## Where the old results can still be run
| result | commit |
|---|---|
| ticks2's release check, 50452-50459 | 7935d367a (`src/` unchanged through fda0117ca) |
| D2 practice rows with ticks2 (`specs/022-unified-brain-arc/evidence/g5-d2-es1-dev-1215`) | the commits their own records name |
| newest build on main that has the reader | the last main before batch 33 (fill in at the landing; today f9fccb6de) |

## Tests
- `test_posed_order_code.py` now holds only the refusals, for both deleted codes: a bind, and a home saved by a stand-in of the old build.
- Tests that used ticks2 only as an example moved to raw or vrls160: capacity certificate, gate-10 key read, the solved stamp's restore and restage, the
  wider pool, two answers, the caller census.
- `test_posed_order_code_door.py` is deleted: it ran the door tests a second time under ticks2. They run under raw and vrls160.
- Gone with their subject: the scratch ticks, the fork check, the observer guard, the per-tick layout of `widen_lines`.
- The two gaps that 2026-12-15 left open are closed two commits before: a cold read drops carried arrivals (raw and vrls160), and a unit admitted later
  whose return row has a delay of 2 steps is refused (raw). Delay 0 is what the reader needs and goes through.

## What still names ticks2
- `readout/posed_problem.py`: the list of deleted codes. `readout/interaction_learning.py`: the dead names `TickCodeLearner` and `Tick4CodeLearner`, and the
  refusal of `widen_lines` for `event.v2/` codes. That file is left alone: an edit makes the capacity table stale, about 5 CPU-hours to rebuild.
- `tests/test_order_code_read_bar.py` and `test_order_code_read_bar_k4.py` test the finished judges on rows of text and never load a reader.
- Records, unchanged: this folder, `R2-CODED-READER-WIDENING-1228.md`, `G5-LEAK-MASK-OWED-1224.md` and the D1, D2 and leak evidence in spec 022.

## Battery owed
Every test file of the posed readers, `test_grower` and `test_multi_problem_port` (both red in the cloud on main too).

## Sample size (P1)
No new counted run. The figures above are quoted from the signed results they name.
