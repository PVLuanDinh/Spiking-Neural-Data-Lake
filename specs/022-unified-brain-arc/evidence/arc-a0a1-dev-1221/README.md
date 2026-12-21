# A0/A1 DEVELOPMENT read, 2026-12-21 (never counted)

Cloud container, CPython 3.13 GIL build (`NORD_ALLOW_GIL=1`; `Brain()` refuses there, so the DEVELOPMENT form ran:
`make_reservoir(0)` copies through `grid_answer.answer_grid_task`, not `Brain.answer_grid_task`). Runner
`instruments/arc_alevel_run.py` from a worktree of PR 106 merged with the grid branch c8697d1d (`grid_answer.py`
blob 06547927 = the pinned blob). Native module built locally with maturin for cp313. Scratch `NORD_HOME`,
`SNDL_LIVE_HOME_GUARD=1`; no lake written.

| Read | Arm | exact pass@2 | pass@1 | k | baselines (echo, constant, fill, random) | demo colour map ceiling |
|---|---|---|---|---|---|---|
| A0 fixtures (8) | reservoir | 2 / 8 | 1 | - | 0, 0, 0, 0 | 8 |
| A0 fixtures (8) | percept | 4 / 8 | 3 | - | 0, 0, 0, 0 | 8 |
| A1 scored stream seed 0 (20) | reservoir | 5 / 20 | 4 | 10 | 0, 0, 0, 0 | 20 |
| A1 scored stream seed 0 (20) | percept | 8 / 20 | 5 | 10 | 0, 0, 0, 0 | 20 |

Planted controls on pool seed 0, A0 fixtures: percept planted reader 8/8 exact (pass); reservoir plumbing control
ridge 8/8, teach (2000-pass cap) 8/8 -> plumbing OK (the reservoir CAN represent each map; the failure is few-shot
reading from 3 demos, as the grid thread's pilot predicted).

Reading (DEV, not a result): neither arm reaches k = 10 on A1 seed 0. The percept arm failing too means a counted
reservoir FAIL would read "uninformative" under prereg section 4. Exposure: A1 scored stream seed 0 and pool seed 0
are DEV-EXPOSED and never a counted seed (reads ledger in this folder). Under N-8 this read starts no change by
itself; any interface change needs an engine reason (an L-track red turning green), not these numbers.

## Fold check 2026-12-21 (after the R3 lens folds; DEV, never counted)

`fold-check/`: pool seed 0 (already DEV-EXPOSED), A1 drawn from the new "dev" stream seed 0, controls run inside
each read. A0: reservoir 2/8, percept 4/8, planted percept 8/8, reservoir plumbing ridge 8/8 + teach 8/8 (OK), A0.4
two-process determinism true on both arms. A1 (dev stream): reservoir 6/20 FAIL (k = 10), percept 12/20 PASS, both
controls OK (plumbing 20/20 both fits). Every summary reads `GATE_UNMET` (gate check not built). These DEV rows are
NOT in the repo ledger's counted count (dev reads are counted apart); a first draft of the plumbing call VOIDed on a
wrong argument (fixed) and is not kept.

## Fold check 2 (after lens round 2; DEV, never counted)

`fold-check-2/`: same seeds. A0 reservoir 2/8 and percept 4/8, both `GATE_UNMET:L0` (score verdict PASS: both
controls OK on each read, A0.4 true). A1 dev stream: reservoir 6/20 FAIL; percept 12/20 `GATE_UNMET:L0,L1` (score
PASS). Correction to fold check 1's note: its two VOID reads (wrong plumbing argument) ARE in the repo ledger
(`arc-reads-ledger.jsonl`) with their cause; their output files were not kept.
