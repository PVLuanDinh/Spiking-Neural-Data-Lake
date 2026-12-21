# Online ridge read (`event.v3/vrls`): fresh gate result, 2026-12-21

**Verdict: MET (fixtures 261019-261034).** All six pre-registered endpoints pass. The rule, the gate and the run
script were frozen with `../ONLINE-RIDGE-READ-DESIGN-R0-1221.md` at 503bac424 (committed 10:56:29Z, pushed
10:56:31Z), before any fresh row. The block was dumped once (10:56:40-11:01:26Z, 4 min 46 s) and the gate ran once,
with no void. Nothing is built in `src/`, and no live default or G5 arm changes.

Read by lenses C and D (2026-12-21, at 69ae93296): both CONFIRM WITH CHANGES, no HIGH. Each recomputed MET with its
own code and matched every committed value. Each also re-ran the frozen gate on the spent dumps and got
byte-identical stdout and rows; that recomputes the same dumps and is not a second look. Their changes are folded
below, and no number moved. Their scripts: `lensC-vrls-fresh/` and `lensD-vrls-fresh/`.

## The judged numbers
Cell i.S1C0.f16, 16 fresh fixtures, mean held accuracy over the 32 held episodes of each:

| mode | (a) RLS, bar >= 0.95 | (b) G5's ridge; RLS at most 0.03 below | (c) worst fixture, RLS minus ridge; at most 0.125 below | paired SD (ddof 1) / mde |
|---|---|---|---|---|
| carry | **0.998** pass | 0.998 pass | +0.000 pass | 0 / 0 |
| neuter_carry | **1.000** pass | 1.000 pass | +0.000 pass | 0 / 0 |

- RLS gives the ridge's answer on all 512 held probes in each mode (lenses C and D). Every fixture scores 1.0,
  except 261032 in carry, where both readers miss the same probe and score 0.969 (31 of 32).
- Nothing sits near a bar: (b) would need 16 more RLS errors in a mode to fail, (c) 5 on one fixture, and (a) 25 in
  carry or 26 in neuter_carry.
- The fresh SD is 0 in both modes, so the formula's mde is 0 too. That is the formula at SD 0, not a resolution.
  What the data show is 0 differing probes of 512 in each mode. With 0 of 16 fixtures differing, the one-sided 95%
  bound is that at most 17% of fixtures would differ (0.6% of probes, if probes were independent). The P1 section
  said 16 fixtures are enough while the SD stays at or below 0.048. The dev SD was 0.008 in carry and 0 in
  neuter_carry.
- Both readers sit at their ceiling on this cell, so (b) worked as a fixed bar (RLS at least 0.968 in carry and
  0.970 in neuter_carry), not as a test of tracking. The claim MET licenses is the pre-registered one ("What MET
  covers" below). The gate cannot show how the two readers compare where the ridge itself fails, on shorter streams
  or in other teach orders. The report-only rows below show RLS trailing the ridge on half the stream and in other
  orders. Fed batch statistics, it gives the ridge's answers in both, so that loss is the running statistics.

## The run was the pre-registered run
- `HEAD.txt` is 8e4005910dc23346f6fdbec7bb040325357b6d78 (PR 25, the pool vgraded used). `STATUS.txt` is empty.
- The gate and `vdump.py.txt` sha256 the gate printed equal the files at 503bac424, and `run_vrls.sh.txt` is
  unchanged (lens D). Since 503bac424 the only change to the design is its dated result line.
- PYTHON was `/root/.sndl-precheck-venv315/bin/python` (Python 3.15.0b4 free-threading, numpy 2.5.5, torch
  2.15.0+cu132), the venv of both smokes. The run did not write it down. This rests on the author's record, and it
  is the only 3.15t interpreter with torch on this machine (lens D).
- The run directory holds exactly the frozen script's 81 jobs (64 dumps of 4 cells x 16 fixtures, 16 redumps of the
  judged cell, 1 canary): 245 files, at most 3 dumps at once. No dump wrote to stderr.
- Every void check passed:
  - each json names its own cell and seed, with beta 0;
  - the shapes are 240 teach, 32 held, 256 units and 2 labels, with float reads, integer labels and no non-finite
    value;
  - G5's ridge recomputed from each npz equals its json;
  - each redump's npz sha256 and json equal the first dump's (lens D: the json bytes are identical too);
  - the canary (i.S1C0.f16 261003) equals G5's committed row (PR 25, `pool-vread/rows.jsonl`), and its npz is
    byte-identical to the dev record's (sha256 `1c926ca0...`). So nothing that changes a dump moved between the
    smoke and this run. The bytes do not identify the machine or the venv.
- The 64 fresh npz are pairwise distinct and differ from all 64 dev npz (lens D).
- sha256, as printed by the gate: `vrls_gate.py.txt` e0a62adc..., `vdump.py.txt` 6e288ee2.... The committed rows are
  ec673228... and the stdout f52a2305....
- In `vrls-gate-261019/`, stored verbatim (`-text`): `gate-stdout.txt`, `rows.jsonl` (each row carries its npz's
  sha256), `HEAD.txt`, `STATUS.txt`, and `dump-time.txt` (the run's start and end clock, exit status and `time`).
  The 81 npz files (39.9 MB; the 64 that `rows.jsonl` hashes are 31.3 MB) are not committed. Lens D's
  `lensD-vrls-fresh/run-manifest.txt` lists the sha256, size and time of all 245 files in the run directory.
- For the next pre-registration: the run script should write its own and `vdump.py.txt`'s sha256 and `PYTHON -VV`
  into RUN_DIR before the first dump. Here they are shown only by the gate's print and the lenses.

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

- The label-permutation null is at chance: 0.512 in carry and 0.510 in neuter_carry on the judged cell, 0.471 to
  0.518 over all cells and modes. Single fixtures run 0.3125 to 0.6875 (exactly 0.5 on 28 of 128). A reader taught
  shuffled labels still reads the cue, in a random direction, so the c=0/c=1 pairing does not hold it at 0.5; it
  averages 0.5 because its labels are random.
- The same rule on the binary spike read scores 0.621 and 0.840 on the judged cell (G5's ridge on spikes: 0.647
  and 0.852). The graded `v` carries what this read needs.
- F=64 and S1C1 stay far below 0.95 for both readers. There the two means differ by -0.0215 to +0.0254, but per
  fixture the readers are not the same: they differ on 7 to 12 of 16 fixtures, by up to 4 probes either way
  (paired SD 0.034 to 0.061, above P1's 0.048 in three of the six cell-modes). G5 found those cells limited by the
  pool and by linear readout.
- G5's pairing flag: the paired-minus-unpaired drop of RLS minus the ridge's is -0.004 in carry and +0.001 in
  neuter_carry. Under the design's reading rule (at most 0.03), RLS leans on the c=0/c=1 pairing no more than the
  ridge does. Halves, paired / unpaired: carry RLS 0.938 / 0.923, ridge 0.951 / 0.933; neuter_carry RLS
  0.998 / 0.991, ridge 1.000 / 0.994.
- So on half the stream RLS trails the ridge: by 0.014 in carry on the paired halves, against the dev record's
  0.035.
- Ten seeded teach orders: carry mean 0.994, lowest single score 0.906 (fixture 261031, 3 of 32 probes below its
  stream-order score of 1.0), and 7 of 16 carry fixtures lose 1 to 3 probes in some order. neuter_carry mean
  1.000, lowest 0.969.
- On a fixed input sequence, RLS from P0 = I and W0 = 0 is the no-bias ridge with regulariser 1 on those inputs, a
  sum over episodes, so order cannot matter (W within 6e-13 of the closed form on the fresh dumps, lens C). Fed
  batch statistics, it gave G5's ridge's answer on every held probe of the judged cell in all ten orders and on all
  four half-stream subsets (lens C). So the order effect, like the half-stream gap, comes from the running
  statistics, which standardize early episodes from few samples. The judged number uses the stream order.
- The fresh means repeat the dev record on the used-up fixtures 261003-261018 (0.998 and 1.000).

## What MET covers
- The claim: on the paired i.S1C0.f16 cell, in carry and in neuter_carry, one pass of `rls()` as committed reads the
  held episodes at a mean of at least 0.95, at most 0.03 below G5's batch ridge on the same stream, with no fixture
  more than 0.125 below its ridge.
- Its conditions: 240 teach episodes in stream order, running z (each percept counted first), 32 held episodes; the
  TUNED pool at PR 25 8e4005910 with beta 0 and N = 256; this machine and venv.
- Not covered: unpaired streams, shorter streams (RLS trails the ridge on half the stream, above), F=64, S1C1, other
  pools, larger pools (O(N^2) state and work per teach; the design limits vrls to bounded pools), other teach
  orders as a judged claim, the live posed path, and one reader shared across problems (forgetting).
- Disclosed (design): the rule was chosen on the dev record (the used-up fixtures), from the candidates in its
  table, and (b)'s 0.03 and (c)'s 0.125 were set after that record was seen. The 0.95 bar is vgraded's. The dev
  record is not evidence; this block is. Each of (a), (b) and (c) can go red on its own (the planted checks,
  `successor-dev/planted.py.txt`).

## Disposition
- Fixtures 261019-261034 (SEEDS.md line 201) are SPENT; board marking is the coordinator's. The used-up dev
  fixtures 261003-261018 still have no board line (G5 section 16, vgraded and this dev record used them). The
  coordinator is asked to mark them SPENT too.
  - Board, dated 2026-12-21 11:29Z (coordinator): 261019-261034 SPENT at SEEDS.md line 202 (note on line 201);
    261003-261018 added at line 203 as USED UP, never to be claimed.
- No NULL-RECORD: the result is MET.
- r1 is owed, as the design's "If MET" and "When built (r1)" list:
  - build behind `reader_code`, read by lenses C and D, with the bind marker, READER_CODE_LIVE, the capacity
    certificate refusal and the rest of event.v1/v2's dormancy;
  - P2: one online ridge in the tree, so reuse or merge `ReferenceReadout` (`instruments/memory_diagnostic.py`),
    measured on identical inputs, and name E.S1's fate on the posed path;
  - P3 per module and per learning method: exempt with a reason and a date until it lands on a live path, wired
    and charged only once it is live and its charge is measured;
  - the GRADIENT_CLAIM (a recursive direct solve);
  - the read placed on the posed path, before the episode-end reset;
  - the shared-reader no-forgetting bar: after a second problem is taught, S1C0's held accuracy stays >= 0.95 and
    within 1/32 of its value before. Red: a forgetting factor of 0.95 fails it.
- G5's leak-heterogeneity pool row may pair with this reader on G5's own fresh seeds and pre-registration. Until r1
  lands, "this reader" is `rls()` as committed here, run offline. A copy in `src/` before then would be a second
  online ridge beside `ReferenceReadout` (P2). If that row is judged where the ridge is below its ceiling, its P1
  section cannot borrow this cell's SD of 0: off the ceiling, the paired SD here is 0.034 to 0.061. G5's B1/B2
  holds are G5's to lift.
