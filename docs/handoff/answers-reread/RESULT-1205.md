# Answers re-read: result (stage 1), 2026-12-06

Text: `docs/handoff/recurrence-reach/ANSWERS-REREAD-PREDATA-DRAFT-1205.md` (confirmed by C+D, folds at
bdf220d9 / 0b834215 / fa499eb3). Run under the C+D GO at PR 48 `9ca30081` (src tree `8d7c3636`, the
pinned READER_SRC). UNCERTIFIED draft branch; nothing here touches the live brain.

## What ran

- Driver/reader: detached checkout of PR 48 at `9ca30081`, `docs/handoff/read-length-reset/`
  (sha256 drive.py `98fdbd57...0805`, read.py `ff876037...1b53`, reach_run.py `c9b7a4ad...3f73`,
  checked before launch and again before the read).
- Brain seeds 48745-48752 (SEEDS.md line 98), learner seeds 0-3, 11 problems, stage 1 = four cells
  R1/R2/K1/K2 on every unit plus ENC0 on learner seed 0: 187 unit files per seed, 1,496 in all.
  0 error rows; 0 void units; 0 void seeds; not_bound 0.
- Wall time 2026-12-05 20:30Z to 2026-12-06 14:30Z, four seeds at a time on 4 cloud cores
  (about 1 min per unit on one-turn ii.*/aii, about 5 min on c1d/ac1d).
- Harness cuts: every cut and its single re-run is in `CUTS.md` (environment restarts, idle stops and the
  6,900 s launch cap kept under the cloud's 2 h limit). No unit was cut twice, so no unit is void.
- Disclosure (C+D 23:00Z): unit-level solve/epoch counts (counts only, no answer rows) were seen mid-run
  at 22:59Z, before the read. Nothing changed because of them: same seeds, same code, same order.

## Read (`python read.py /tmp/rl/out --stage1`, output verbatim in `READ-STAGE1-OUTPUT.json`)

Answers (this text's labels, per problem):

| problem | counted cells | brain seeds with a counted cell | NEG rate | label |
|---|---|---|---|---|
| ii.xor, aii, c1d, i.S0C0, i.S0C1, i.S1C1, U, U_S | 0 | 0 | - | answers NOT READ |
| ii.twin | 1 | 1 (48749) | 0.0 | answers NOT READ |
| ac1d | 7 | 2 (48750: 4, 48752: 3) | 0.0 | answers NOT READ |
| i.S1C0 | 8 | 2 (48748: 4, 48749: 4) | 1.0 | answers NOT READ |

Every problem is **answers NOT READ** (the text needs 8 counted cells from at least 4 brain seeds; no
problem has more than 2 seeds). The rates are reported only and count toward nothing.
One-turn **HELD BY STRUCTURE stands** on all five (ii.xor, ii.twin, aii, c1d, ac1d).

So REACH_CENSUS["answers"] takes no problem, no posed held read counts as judged, and joins stay off the
live brain, as the text says for this outcome.

The same output carries the read-length text's labels (PR 48, the steps 6-8 thread's text, not this
one's): enc0_vs_r1 CANDIDATE HARM (0 gain / 5 loss / 83 ties); read_length one-turn K1 and K2 CANDIDATE
HARM, one-turn R2 MIXED, three-turn K1 "MIXED (2 brain seeds)", three-turn K2 and R2 MIXED. Copied as
printed; that text's owner reads them.

## Stage 2

The reader printed `stage2_only: ["K1", "K2"]`. Stage 2 (cause suffix only, same seeds, no new label:
taught zeroed twins and order-shuffled carried reruns) ran as
`drive.py run <seed> /tmp/rl/out --stage 2 --only K1,K2` from 2026-12-06 14:29:49Z (first launch; an
earlier line here said 14:35Z) to 2026-12-07 05:56Z: 176 units per seed, 1,408 in all, 0 error rows,
same pinned checkout and hashes. Every cap cut and its single re-run is in `CUTS.md`; no unit was cut
twice, so no unit is void.

Second read (`python read.py /tmp/rl/out`, all 2,904 files, output verbatim in
`READ-FULL-OUTPUT.json`): identical to the stage-1 output except `stage2_units: 1408`. The answers block
is byte-identical, so every label above stands. read.py tabulates no stage-2 cause table; the stage-2
records are here for the read-length text's owner (PR 48).

## Files

- `READ-STAGE1-OUTPUT.json`: reader output, verbatim.
- `stage1-records.tar.gz`: the 1,496 stage-1 unit files (sha256 `45eaf1c9...3ada`).
- `stage2-records.tar.gz`: the 1,408 stage-2 unit files (sha256 `e29473ec...a8ed`).
- `READ-FULL-OUTPUT.json`: second read over both stages, verbatim.
- `CUTS.md`: the cut log.

## Signed (C+D, 2026-12-06 14:34Z)

C and D each re-ran `read.py --stage1` at `9ca30081` and got output identical to
`READ-STAGE1-OUTPUT.json` (their check ran with NORD_ALLOW_GIL=1, read-only; disclose if cited). Labels
stand: all 11 problems answers NOT READ; HELD BY STRUCTURE on all five one-turn problems; REACH_CENSUS
answers takes nothing; joins stay off. D: no later text may cite the NEG rates above as a direction.
