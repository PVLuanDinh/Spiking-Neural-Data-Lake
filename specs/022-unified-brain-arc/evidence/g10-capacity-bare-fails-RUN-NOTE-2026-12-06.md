# G10 capacity family, testbed "bare fails" half: RUN NOTE (pinned before launch, 2026-12-06)

Status: NOT RUN. The run waits for A+B to confirm the driver sha below (PR 19 bf7c5b2c's scope; criteria r1,
g10-capacity-bare-fails-CRITERIA-2026-12-06.md, confirmed at PR 28 fd587198). UNCERTIFIED.

- Build sha (PR 44, branch claude/g10-engine-binder-1205): `083484d1` (A's two fixes on top of the first driver 84868505). Driver: `g10_shared_weights`
  `floor_row`, `pca_row`, `pca_solved`, `bare_fails_rows`, `bare_fails_reading`, `run_bare_fails`; reds in
  tests/test_capacity_bare_fails.py (written first).
- Fixture pairs: (seed 7, world 0) and (seed 8900, world 1). Not board seeds; they claim nothing. The command
  refuses any other pair.
- Learner `build(seed, "combined")`; cap 320; PC-A learning on during its one pass, outputs held, one
  epoch-end validation read, solved only if every presentation is right.
- Commands (run once each, then the read once):

      PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.g10_shared_weights barefails ROWS 7 0
      PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.g10_shared_weights barefails ROWS 8900 1
      PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.g10_shared_weights readbarefails ROWS

  ROWS = specs/022-unified-brain-arc/evidence/g10-capacity-bare-fails/rows.jsonl. Every (seed, id) row is
  written. Any FLOOR solve OR any all-right FLOOR read (max accuracy 1.0) is an INSTRUMENT FAULT: it stops that
  seed's rows at once, and a fault row in ROWS refuses every later pair. A pair already in ROWS is never run
  again (A's fixes, 02:01Z).

## Served set and refused counts, as the self-check printed them at 083484d1 (pasted, never typed)

The last two lines show the committed table equals the rebuild byte for byte (the equality red passes).

```
cap4r w0: served 21, refused 34 {'proof': 34}, end-refused 0, digest 69eb2460e15f
  code bands ((8, 19), (19, 30), (30, 41), (41, 52)): served [21, 19, 22, 22], refused [33, 48, 25, 30]
cap4r w1: served 21, refused 85 {'proof': 85}, end-refused 0, digest a87ebf729ab9
  code bands ((8, 19), (19, 30), (30, 41), (41, 52)): served [22, 20, 20, 22], refused [79, 93, 101, 67]
cap4 w0: served 11, refused 18 {'proof': 18}, end-refused 0, digest 3ab41bee0478
  code bands ((8, 19), (19, 30), (30, 41), (41, 52)): served [11, 11, 11, 11], refused [11, 14, 30, 17]
cap4 w1: served 11, refused 13 {'proof': 13}, end-refused 0, digest c543454865ac
  code bands ((8, 19), (19, 30), (30, 41), (41, 52)): served [11, 11, 11, 11], refused [19, 7, 14, 12]
  committed table equals the rebuild byte for byte; B1 holds on every served id
capacity_family self-check OK (construction only; out of the registered set; no learner taught)
```
