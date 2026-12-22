# G10 (a) re-cut: killed run, "part moved" why-look (2026-12-07, report-only)

## Killed run (seeds 50158-50165, now SPENT; A+B 06:59Z)
Driver f77fedef + wording 61883f17, started 06:34Z. A container restart at about 06:38Z killed it after 7 of
16 runs. No result file was written and nothing was read. `killed-run-50158-partial-log.txt` holds the
printed lines. They are disclosed partial output and are never pooled with anything.
- Refused at bind (4 runs): 50158 both arms, 50160 i.S0C1, 50161 i.S0C0.
- Joined (3 runs): 50159 both arms and 50160 i.S0C0. In all three, every forced admit was refused by the door rule
  "admit on a shared population waits for its own step". That shared-admit step is not built, so T1 via forced
  admits cannot be exercised on the port Brain.
- These 3 runs printed RETAINED with the finding "part moved".
- My report said P's held read was "x4 right but admits were still offered". That was a misreading on my side:
  i.S0C0 and i.S0C1 have 8 items each, so 4 of 8 were right and the offer was correct. The driver now records
  `p_items`. The p_outcome rule had the same "== 4" slip and now compares against the item count.

## Why-look (driver tests/alpha_retention_partmoved_whylook.py at 62de126f; replays of the spent runs)
The replays reproduce the driver's verdict on every run (RETAINED + "part moved"). For each part, held_digest was
split into its components, the held answer was read on every taught item (read_held, learning off, rolled back),
and Q's compose_held_read was taken on all four combos, before and after phase 2.

| run | answers changed (xor / twin) | Q compose before == after | components moved (both parts) |
|---|---|---|---|
| 50159 i.S0C0 | 0 / 0 | yes | feed_other, port_other_rows (36 -> 45), units_all_n (5 -> 6) |
| 50159 i.S0C1 | 0 / 0 | yes | same |
| 50160 i.S0C0 | 0 / 0 | yes | same |

The part's OWN components did not move on any run: learner weights, solved stamp, port rows targeting its own
units, its own units, its own feed columns, and the reservoir fork. Plain teaching on both parts was refused all
160 times per part (G9_SOLVED_FROZEN).

CAUSE = (c), a DETECTOR DEFECT. `PosedActor.held_digest` digests `self.units`, `self.feed` and the return
port's full weights. On a shared population those cover EVERY actor's units, feed columns and rows. P's join
adds one unit, its feed column and 9 port rows, so every part's held_digest moves even though no answer moves.
Cause (a), P's unit firing on twin's held items, is guarded by join silence and did not occur: 0 answers moved.
Cause (b), new feed lines changing twin's reader input, did not occur either: the pool fingerprint and the
part's own feed are unchanged.

A's question: Q's composite read (`Brain.compose_held_read`, brain.py) uses the parts' CURRENT answers. It calls
`read_held` on each part at read time; no answer is cached.

FIX (driver + reds; tests/test_alpha_retention_port_driver.py, 4 reds, each fails on its mutant):
- The part check is `_part_mark` (own state only) plus per-item answers.
- The population held_digest is reported as a finding, never as a verdict.
- B's rule: a moved answer reads NOT RETAINED (part moved), with item detail and Q's compose before/after.
- Offers are made only while P's held read is not all right.
- One jsonl line is written per finished run.
- The P key is renamed (it overwrote the arm name).

SRC FINDING (not fixed; A+B to rule): the same population-wide digest feeds `Brain.composite_held_digest`, the
composite `part_reads` digest and the grower's solve-snapshot comparisons. On a port Brain, any later join
moves them with no answer moved.

## Recorded for other rows (A+B 06:31Z)
- Unit-source row (A): on a shared population, non-selective units, even grower-shaped ones, cannot be admitted
  near a solved composite. Never-forget is bought with starvation. This is a second reason selective units are
  on the critical path.
- Owed design line (B): the composite cue should carry no tokens that other actors use (an empty or
  reserved-token cue), so new units are silent on it by construction. Re-check it against the (a) result.
- Owed row: the shared-admit step (y). (a) re-runs with forced admits after it lands.
