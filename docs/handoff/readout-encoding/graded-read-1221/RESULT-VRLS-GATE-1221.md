# Online ridge read (`event.v3/vrls`): fresh gate result, 2026-12-21

**Verdict: MET (fixtures 261019-261034).** All six pre-registered endpoints pass. The rule, the gate and the run
script were frozen with `../ONLINE-RIDGE-READ-DESIGN-R0-1221.md` at 503bac424, before any fresh row. The block was
dumped once (10:56:40-11:01:26Z, 4 min 46 s) and the gate ran once, with no void. Nothing is built in `src/`, and
no live default or G5 arm changes.

Lens read: pending.

## The judged numbers
Cell i.S1C0.f16, 16 fresh fixtures, mean held accuracy over the 32 held episodes of each:

| mode | (a) RLS, bar >= 0.95 | (b) G5's ridge; RLS at most 0.03 below | (c) worst fixture, RLS minus ridge; at most 0.125 below | paired SD (ddof 1) / mde |
|---|---|---|---|---|
| carry | **0.998** pass | 0.998 pass | +0.000 pass | 0 / 0 |
| neuter_carry | **1.000** pass | 1.000 pass | +0.000 pass | 0 / 0 |

- RLS and the ridge give the same score on every fixture in both modes: 1.0 everywhere, except 261032 in carry,
  where both score 0.969 (31 of 32).
- The fresh SD is 0 in both modes. The P1 section said 16 fixtures are enough while it stays at or below 0.048.
  The dev SD was 0.008 in carry.
- Both readers sit at their ceiling on this cell. So the gate shows that the online form, with running statistics
  and one pass, loses nothing to the batch ridge here. It cannot show how the two compare where the ridge itself
  fails; the report-only cells below speak to that, unjudged.

## The run was the pre-registered run
- `HEAD.txt` is 8e4005910dc23346f6fdbec7bb040325357b6d78 (PR 25, the pool vgraded used). `STATUS.txt` is empty.
- 81 dumps: 64 (4 cells x 16 fixtures), 16 redumps of the judged cell and 1 canary. No dump wrote to stderr.
- Every void check passed:
  - each json names its own cell and seed, with beta 0;
  - the shapes are 240 teach, 32 held, 256 units and 2 labels, with float reads, integer labels and no non-finite
    value;
  - G5's ridge recomputed from each npz equals its json;
  - each redump's npz and json are byte-identical to the first dump;
  - the canary (i.S1C0.f16 261003) equals G5's committed row, and its npz sha256 is the dev record's `1c926ca0...`,
    so the machine, venv and zlib are the smoke's.
- sha256, as printed by the gate: `vrls_gate.py.txt` e0a62adc..., `vdump.py.txt` 6e288ee2.... The committed rows are
  ec673228... and the stdout f52a2305....
- In `vrls-gate-261019/`: `gate-stdout.txt`, `rows.jsonl` (each row carries its npz's sha256), `HEAD.txt` and
  `STATUS.txt`, stored verbatim (`-text`). The npz files (about 39 MB) are not committed.

## Reported, not judged
Means over the 16 fixtures, from `gate-stdout.txt`:

| cell | mode | ridge v | RLS v | RLS spk | RLS v, permuted labels | lowest fixture, RLS v |
|---|---|---|---|---|---|---|
| i.S1C0.f16 | carry | 0.998 | **0.998** | 0.621 | 0.512 | 0.969 |
| i.S1C0.f16 | neuter_carry | 1.000 | **1.000** | 0.840 | 0.510 | 1.000 |
| i.S1C0.f64 | carry | 0.611 | 0.637 | 0.596 | 0.508 | 0.438 |
| i.S1C0.f64 | neuter_carry | 0.793 | 0.773 | 0.840 | 0.518 | 0.500 |
| i.S1C1.f16 | carry | 0.541 | 0.557 | 0.531 | 0.506 | 0.375 |
| i.S1C1.f16 | neuter_carry | 0.756 | 0.734 | 0.674 | 0.510 | 0.469 |
| i.S1C1.f64 | carry | 0.525 | 0.523 | 0.492 | 0.471 | 0.344 |
| i.S1C1.f64 | neuter_carry | 0.705 | 0.707 | 0.682 | 0.504 | 0.469 |

- The label-permutation null is at 0.5, as it must be: held episodes come in c=0/c=1 pairs, so a cue-blind reader
  scores exactly 0.5.
- The same rule on the binary spike read scores 0.621 and 0.840 on the judged cell. The graded `v` carries what
  this read needs.
- F=64 and S1C1 stay far below 0.95 for both readers. There RLS is within 0.025 of the ridge's mean (-0.021 to
  +0.025). G5 found those cells limited by the pool and by linear readout.
- G5's pairing flag: the paired-minus-unpaired drop of RLS minus the ridge's is -0.004 in carry and +0.001 in
  neuter_carry. Under the design's reading rule (at most 0.03), RLS leans on the c=0/c=1 pairing no more than the
  ridge does. Halves, paired / unpaired: carry RLS 0.938 / 0.923, ridge 0.951 / 0.933; neuter_carry RLS
  0.998 / 0.991, ridge 1.000 / 0.994.
- Ten seeded teach orders: carry mean 0.994, lowest single score 0.906 (fixture 261031, 3 of 32 probes below its
  stream-order score of 1.0); neuter_carry mean 1.000, lowest 0.969. On fixed inputs RLS is the exact ridge and does
  not depend on order. The order effect comes from the running statistics, which standardize early episodes from
  few samples. The judged number uses the stream order.
- The fresh means repeat the dev record on the used-up fixtures 261003-261018 (0.998 and 1.000).

## What MET covers
- Covered: one pass of `rls()` as committed, over 240 teach episodes in stream order, with running z (each percept
  counted first), scored on 32 held episodes; the paired i.S1C0.f16 design; the TUNED pool at PR 25 8e4005910 with
  beta 0 and N = 256; this machine and venv.
- Not covered: unpaired streams, F=64, S1C1, other pools or sizes, other teach orders as a judged claim, the live
  posed path, and one reader shared across problems (forgetting).

## Disposition
- Fixtures 261019-261034 are spent and need a board line saying so. The used-up dev fixtures 261003-261018 still
  have no board line; this PR records their use.
- No NULL-RECORD: the result is MET.
- r1 is owed, as the design's "If MET" section lists:
  - build behind `reader_code`, read by lenses C and D;
  - P2: one online ridge in the tree, so reuse or merge `ReferenceReadout` (`instruments/memory_diagnostic.py`),
    measured on identical inputs, and name E.S1's fate on the posed path;
  - P3 per module and per learning method;
  - the GRADIENT_CLAIM (a recursive direct solve);
  - the read placed on the posed path, before the episode-end reset;
  - the shared-reader no-forgetting bar, with its red.
- G5's leak-heterogeneity pool row may pair with this reader on G5's own fresh seeds and pre-registration. G5's
  B1/B2 holds are G5's to lift.
