# The posed reader event.v2/ticks4 is deleted (2026-12-29)

Status: **text SIGNED by A and B, code CONFIRMED by C and D** (2026-12-29, at 0496c3e23; A's, B's and C's last sentences are in since). Written by the T131 thread.

## Why now
The rule was: ticks4 goes only when `event.v3/vrls160` has passed both tests that ticks4 had passed. **Both halves hold:**
- **G2(ii), word order:** MET, 10 of 10 fresh seeds, signed by A and B 2026-12-29 (PR 274, `G2II-VRLS160-RESULT-1229.md`).
- **G5's return path (D2):** first run NOT READ (its shuffled-label control failed), the one repeat MET, 8 of 8, signed by A and B 2026-12-29
  (PR 273, `docs/handoff/g5-d2-vrls160-1228/RESULT-REPEAT-1229.md`).

By P2 one reader stays per job. ticks4 had already left the reader benchmark: it fails f16 (`POSED-READER-BENCHMARK-RESULT-1226.md`).
This commit turns nothing on. No live home has ever accepted a coded reader, and none does now.

## What it costs
- **vrls160 needs many more lessons on some brains.** For the lead of 0.05 that D2 asks for, 28 of 34 used seeds need about 30 lessons or fewer, and 6 need
  1,254 to 6,833 (9536 1,254; 9533 2,391; 9903 3,569; 9552 4,372; 9902 4,610; 9551 6,833). ticks4 needed 32 to 160.
- **None of the 16 fresh brains of D2's two runs was a hard one.** So the counted runs say nothing on whether 8,192 lessons are enough for a hard brain.
  Only the practice does: 3 of 3 MET, and the largest need, about 6,800, leaves about a sixth to spare.
- **Signed form of the lead** (an untaught label counts as 0): 0 of 16 parts under 0.05 in the repeat, 2 of 16 in the practice (9551, 9902).
  It is printed and judges nothing.
- vrls160 also learns f16 more slowly (46 against 86 of 96 seeds after 200 lessons) and, below 400 lessons, ii.xor.
- On 2 of 29 practice seeds old lessons outvoted 200 epochs of contradicting new ones. Nothing here is never-forget evidence.

## What happens to a brain saved with ticks4
It is **refused by name** when it is opened, and its journal is not touched. The error names the reader and says what to do:
> reader_code: only ['event.v1/raw', 'event.v2/ticks2', 'event.v3/vrls160'], got event.v2/ticks4 (deleted; open this home with the build that saved
> it: its lessons stay in its journal)

- One such row stops the replay of that home's whole learner, as every unknown reader code did before this commit. New is only that the error says
  why (it does not name the problem). Before, it said "R2 incomplete or mismatched same-pass receipt". Homes saved with the older `event.v3/vrls` get the same clear error.
- **Use the build that saved the home, not just any older one.** Tried on two real homes, each saved with one solved problem:

| home saved with | opened with this code | opened with main 2b8887865 | opened with its own build again |
|---|---|---|---|
| main 2b8887865 | refused by name | no fault, same answers, same drives | the same build |
| fe9b714c9 (December 15) | refused by name | **starts, but this one problem is refused** (`G9_CODE_CHANGED`: its files changed since the save), its lessons kept | no fault, same answers, same drives |

  The journal held the same 2 rows before and after every opening.
- **Why the December home loses its problem at 2b8887865.** By default a later build refuses a solved problem when one of the listed files changed since the
  save. A start with `posed_code_crossing=True` on the same machine takes it back if the behaviour probe is equal. **Tried:** with that option 2b8887865 opens the
  December home with its problem, "code changed, probe equal", same answers, same drives. This code can't do that: it no longer has the reader.
- **This landing changes two files of the save's receipt** (`event_code.py`, `posed_problem.py`). Every solved posed problem saved by an older build, with ANY reader, is
  therefore refused at the next opening (`G9_CODE_CHANGED`), with its lessons kept. This is not new: every landing that touches one of these files does it. A brain
  built with `posed_code_crossing=True` keeps the problem if the reader still answers the probe as saved.
- Tests: `test_posed_order_code.py`, the two tests with `ticks4` in their names. Both were red before the change.

## Where the old results can still be run
| result | commit |
|---|---|
| D2 with ticks4, signed 2026-12-15 (`g5-d2-cq-counted-1215`) | **fe9b714c92862f738816b4def84e9d5d8ad09ab6**, the head in its own record |
| ticks4's release check, 50460-50467 (`order-code-k4-1215/run-50460`) | 1b654637b |
| a saved home with ticks4 | **the build that saved it** (above) |
| newest build on main that has the reader | 6e7491058 (batch 27, 2026-12-30), the last main before batch 28; before it 29894fac9 (batches 22 to 26) and 2b8887865. A home saved by one of them is opened with that one |

The first two and 2b8887865 are on main, so they can't be lost. **Checked today on spent seed 9528:** at fe9b714c9 both arms give the signed record field by field except the wall
time; at 2b8887865 the same, except for one check-up field (`preflight`) that is newer than the record.

## Who taught ticks4, and who takes over
"Hard brain" = one of the slow ones above. No new counted run was made or is asked for.

| caller | lessons a part | lead it asks for | in a hard brain |
|---|---|---|---|
| D2 and its control: `compose_dev`, `cq_counted_seed`, `cq_ctl_seed` (`instruments/g5_part_d2.py`) | was 32 with ticks4; **now 8,192** by default, as signed | 0.05 | the practice says enough (3 of 3); if not, the part isn't released and the seed is NOT READ |
| the same functions, called with fewer epochs | the caller's | 0.05 | **not released**, so NOT READ; no verdict comes from it |
| `composite_dev`, `shuffled_twin_accuracy` (same file, development only) | 4, unless the caller says more | 0.05 (`composite_dev`) | they have no default coded reader. With vrls160 passed in: **not released**, the gate fails. `shuffled_twin_accuracy` is itself a control and lets nothing through |
| G2(ii)'s driver (`g2ii-vrls160-1228/g2ii.py.txt`) | up to 1,600 (400 epochs of 4); fresh seeds took 40 to 60 | none: 16 of 16 right, 10 reads in a row | **not solved** until the answers are right. A small lead can pass here, a wrong answer can't |
| exam X1 (`instruments/hx_exam.py`, rows `hx-b0-1215`) | none: its parts are planted stubs | none | does not apply. Its later steps B3b and B4 would call `compose_dev` and get 8,192 |
| benchmark, leak row, correction and start-value scripts under `docs/` and `specs/` | finished | - | not run again; with ticks4 only at the commits above |

Every other builder of posed problems reads through `event.v1/raw` and never named ticks4: G3's growth confirmation, `pairs_group`, `many_brains`.
`composite_dev` also passes a part at 12 of 16 right, for any reader. That is older than this change. No counted number may come from it; it goes with the next change of
that function or is looked at by 2027-02-28.
**2027-01-01 (A + B, G5): `composite_dev` is deleted with the first batch after 33, by 2027-03-31. ticks2 is deleted in batch 33 (`TICKS2-OUT-0101.md`).**

## What still names ticks4
- **Code:** the refusal text in `readout/posed_problem.py`; one comment in `instruments/g5_part_d2.py`; the name `Tick4CodeLearner` in a list in
  `readout/interaction_learning.py` (line 91). That last one is dead and stays for now: any edit of that file makes the capacity table stale, about 5 CPU-hours
  to rebuild. **It goes with the next real change of that file.**
- **Tests:** the two refusal tests, and `test_order_code_read_bar_k4.py`, which tests the finished judge on rows of text and never loads the reader.
- **Records, unchanged:** `docs/handoff/readout-encoding/` (order-code-k4-1215, g2ii-order-code-1222, posed-reader-benchmark-1225, vrls-c1d-look-1226,
  vrls160-1226 and their texts), `docs/handoff/g5-correction-1228`, `docs/handoff/g5-d2-vrls160-1228`, `docs/handoff/G5-LEAK-MASK-OWED-1224.md`,
  `docs/handoff/R2-CODED-READER-WIDENING-1228.md`, and in `specs/022-unified-brain-arc/`: PLAN-FINAL, `evidence/g5-d2-cq-counted-1215`, `g5-d2-cq-ctl-1215`,
  `g5-d2-es1-dev-1215`, `hx-b0-1215/rows`, `g5-d1-cg-1215/leak-live-pool-row`, `g5-readout-variants.md` and the two D2 and leak design drafts.
- **Status:** `docs/ENGINE_STATUS.json`, rows G2 and G5, now names vrls160 beside it.
- **PR 25** (never merged) froze `event_code.py` as a source of D1's record. That record stays on its own branch, so main may change the file.

## Saved homes that name ticks4
Lakes are compressed, so a text search doesn't find them. `/mnt/project-files/t131/ticks4-out-1229/find_homes.py.txt` copies each lake, reads the copy and prints
only the reader codes of its binds (it finds a home saved with ticks4 on purpose).

| where | result |
|---|---|
| the living home | none possible: READER_CODE_LIVE refuses every coded reader |
| cloud project folder: `t131`, `g5`, `g2`, `g9`, `reuse-1228`, `saved-check-1228`, `relearn-1228`, `solve-sleep-1228`, `connect-parts-1227`, `memory-units-1228`, `architecture-1226/practice-running` and `web-test` | **0 of 45 lakes** (44 hold `event.v1/raw`, 10 the rank reader) |
| the sealed 20-brain test (`architecture-1226/results`) | not opened; its code names `event.v1/raw`, `ticks2` and `vrls160`, never ticks4 |
| G3's growth confirmation | not opened; its owner says `event.v1/raw` only, from the frozen code |
| G6's counted run | not opened; its owner says it binds no posed problem |
| the PC, 108 small `lanes` folders | **0 of 2,582 brains**; no reader code of any kind |
| the PC, backups, `sndl-homes`, `spiking-neural-data-lake\0`, Temp | **0 of 997 brains** (11 name `event.v1/raw`, 13 the rank reader, 3 `event.v3/vrls160`, so the search does see codes) |
| the PC, six large `lanes` folders | **0 of 52 brains**; no reader code |
| the PC, not opened | the brain-copy trial's folder (copies of the living home), `growth-confirm-1225`, `growth-confirm-out-1225` and `g6-counted-1226` (see G3 and G6 above), `wt-survival-draw` (by its name a G3 row of December 10, five days older than ticks4; nobody looked) |

**The PC was searched by the keeper with the same script, ended 2026-12-29 20:41Z. 148 more files could not be read** ("not a SNDLBIN1 raw-binary log"). The ones the
keeper looked at are, by path, decoys made by safety tests; they are not counted as "none". Outside the listed folders the user folder and `D:` were searched
seven levels deep only. So this is no proof for the whole PC. If a home turns up later, nothing is lost: the build that saved it opens it.
The script opens folders, `.tar` and `.tgz` only; homes kept in a `.zip` are not looked at.

## Sample size (P1)
No new counted run. The figures above are quoted from the signed results they name.
