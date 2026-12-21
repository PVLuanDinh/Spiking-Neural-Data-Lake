# T131 readout-encoding row: an online ridge read of pool `v` (DESIGN r0, 2026-12-21)

Status: design and the pre-registration of one gate on FRESH fixtures. Lenses C and D read r0 at c170ce6d8; both
said CONFIRM WITH CHANGES. Their changes are folded here before any fresh row (list at the end). No code is built, no
live default changes, and no G5 arm changes. Successor to `event.v3/vgraded`, whose dev gate was NOT MET
(`graded-read-1221/RESULT-DEV-GATE-1221.md`).

**Result, dated 2026-12-21: gate MET on the fresh fixtures 261019-261034 (RLS 0.998 carry, 1.000 neuter_carry; G5's
ridge 0.998 and 1.000; worst fixture, RLS minus ridge, +0.000). Apart from this line, the text is as frozen at
503bac424. r1 is owed.** See `graded-read-1221/RESULT-VRLS-GATE-1221.md` (lenses C and D: CONFIRM WITH CHANGES).

## Why
- The deposit rule on standardized `v` missed its gate in carry mode: 0.885 against a bar of 0.95.
  - G5's batch ridge on the same data scored 1.000.
  - Post-hoc, the same deposit on whitened `v` scored 0.980.
  - So the missing piece is what the ridge gets from the inverse covariance.
- G5 sections 17-20 (PR 25 at 7d83a0167): with slower-leaking units, the ridge also reads i.S1C0 at F=64 (neuter_carry
  0.994-1.000). G5's reading: the gating item is now a usable online graded reader, not the pool.

## The candidate (code name `event.v3/vrls`, not built)
- **Input.** Same as vgraded: z = (v - m)/(s + 1e-9), with running Welford statistics over the teach stream (each
  percept counted first), no forgetting.
- **Rule.** Recursive least squares toward one-hot label targets.
  - P0 = I and W0 = 0, with no bias line. The regulariser is 1, the value in G5's ridge.
  - On each teach: g = Pz/(1 + z'Pz); W += (t - Wz) g'; P -= g (Pz)'.
  - It learns on every teach, right or wrong, and never decays anything: there is no forgetting factor.
  - Answer = argmax of Wz. Ties within 1e-9 times the row's largest sum of |w||z| go to the lowest index.
- **It is exact.** On the same z sequence it equals the no-bias batch ridge with regulariser 1 (W agrees to 4e-13 on
  the dev data, lens C). Fed G5's batch statistics, it gives G5's ridge's answer on all 4,096 dev held predictions
  (all cells): the bias line drops out, because batch-standardized z sums to zero and the labels are balanced. Fed
  its own running statistics, 294 of the 4,096 differ (lens D). So the running statistics are the one difference.
- **Cost and scale.** O(N^2) state and work per teach, against O(N) for E.S1.
  - At N = 256 that is 65,536 numbers per reader and about 130k multiply-adds per teach.
  - This reverses vgraded r0, which ruled out O(N^2) because it "does not scale to the brain's target size", and G5
    section 15's "N features like E.S1". So vrls is for bounded pools only. One reader holds 10^8 numbers (0.8 GB) at
    N = 10^4, and 10^12 at N = 10^6.
  - No sub-quadratic form is measured. Flattened-z NLMS gives 0.951-0.963 in carry at m = 16-64 (lens C), below the
    0.97 that (b) asks for while the ridge is at 1.000.
  - The upgrade path if pools grow is a sketched preconditioner at O(Nm). It is not chosen now: the dev record shows
    no small subspace suffices on this data.
- **Existing parts.** The repo's online ridge is `instruments/memory_diagnostic.py::ReferenceReadout` (G1B 2.2):
  streaming X'X and X'y, a solve every 20th pair, an unpenalized bias line. It is an instrument reader, used by
  `carried_state_campaign` and `ci_in_readout`. RLS updates a ridge of the same kind on every teach, so r1 reuses or
  merges it (P2). `plasticity/oja_pca.py` extracts top components, which the dev record shows is not enough.
- **When built (r1).** The `reader_code` bind marker, READER_CODE_LIVE, the capacity certificate refusal and the
  rest of event.v1/v2's dormancy, plus where the posed path reads `v`.

## Dev record (development only; used-up fixtures 261003-261018)
Scripts and outputs are in `graded-read-1221/successor-dev/`. These were run after vgraded's result and before
this design. All rows are the judged cell, i.S1C0.f16. Numbers marked "lens C" or "lens D" come from the lenses'
scripts, kept as run (with their /tmp paths) in `graded-read-1221/lensC-vrls/` (check1: the pairing difference and
per-cell gaps; check2: exactness, bias line, statistics order, ten orders, half size; check3: flattened NLMS;
check4: SDs and mde) and `graded-read-1221/lensD-vrls/` (batch: the 4,096 predictions; indep: an independent
implementation, which matched the gate's rls() on all 384 dev scores).

| candidate | carry | neuter_carry |
|---|---|---|
| normalized delta rule (NLMS, O(Nk)), step 0.5 (best carry of 4 sizes; best neuter 0.979 at 0.25) | 0.916 | 0.973 |
| NLMS step 0.5, with a bias line | 0.816 | 0.891 |
| top-m modes projected out, then NLMS* | 0.938 (m = 4, carry's best) | 0.988 (m = 4); best 0.996 (m = 8) |
| top-m modes flattened to the next mode's scale, then deposit* | 0.979 (m = 128 of 256) | 0.984 (m = 128); best 0.994 (m = 64) |
| **RLS, regulariser 1** | **0.998** | **1.000** |
| RLS, regulariser 10 | 0.986 | 1.000 |

- Rows marked * use batch statistics and batch eigenvectors: dev ceilings for an online subspace rule, not rules.
- RLS's regulariser is G5's value, and it was not tuned. The only other value tried, 10, scores lower on the judged
  cell in carry, the same in neuter_carry, and higher on F=64 (0.629 / 0.820 against 0.594 / 0.793).
- Neither the bias line nor when the statistics count the percept matters here: RLS scores 0.998 / 1.000 either way
  (lens C).
- Over ten seeded teach orders, RLS averages 0.993 in carry. Its lowest single score is 0.906, 0.094 below that
  fixture's ridge. The vgraded deposit averages 0.790.
- Per cell and mode, RLS's mean minus the ridge's runs from -0.023 to +0.006.
- On half the stream (the paired subsets, 112-120 teaches), RLS scores 0.899 in carry against the ridge's 0.935, a
  gap of 0.035. RLS on batch statistics equals G5's ridge at both sizes, so the gap is the running statistics.
- The r0 gate script was smoke-run twice on these fixtures, with the head check added between the runs; the rows
  were identical.
- The folded scripts were run end to end on the same fixtures (`successor-dev/vrls-smoke-261003.txt`).
  - `run_vrls.sh.txt` made the 81 dumps in 4 min 22 s at three at a time, and again in 4 min 46 s after the
    re-read's folds (with a relative PYTHON). Both times all 64 in dumps/ were byte-identical to the dev record's,
    and so were the 16 redumps and the canary. The two runs' gate rows are byte-identical.
  - The gate found no void, reproduced every number above, and printed "DEV RUN: no verdict".
  - 36 planted checks pass (`successor-dev/planted.py.txt`, output in `planted.out.txt`). 21 planted voids each
    print VOID and their reasons, no reader number, remove an old rows file and exit 2; three of them fire only
    the redump check or only the canary check. The run script refuses a third block. The same dumps renamed to
    401003-401018 print NO VERDICT, and MET once FRESH is set to them. Each of (a), (b) and (c) goes red on its
    own, and the four NOT MET readings come out as pinned below.

## Gate (pre-registration; FRESH fixtures)
**Fixtures.** 261019-261034 (16), SEEDS.md line 201, claimed by the coordinator at 2026-12-21 09:49Z, single use for
this one gate. All are below the brain's seed limit of 999,999. The used-up fixtures 261003-261018 have no board
line. G5 section 16, vgraded and this dev record used them, and this PR is the record of that use.

**Run.**
1. A clean PR 25 worktree at 8e4005910dc23346f6fdbec7bb040325357b6d78 (the pool vgraded used), with its `_native`
   built into `src/`.
2. `bash graded-read-1221/run_vrls.sh.txt PR25_DIR RUN_DIR 261019 PYTHON`, where PYTHON is the free-threaded 3.15t
   venv's python, with torch. It records `git rev-parse HEAD` and `git status --porcelain` first. Then it runs
   `graded-read-1221/vdump.py.txt` (unchanged) from PR 25's root with `PYTHONPATH=src python -P`, a scratch NORD_HOME
   and SNDL_LIVE_HOME_GUARD=1. Each dump is `CELL SEED 0 0 1 1 OUT.npz` (TUNED pool, beta 0), and its json is the
   script's stdout.
   - dumps/: 4 cells x 16 fixtures.
   - redump/: the judged cell's 16, dumped a second time.
   - canary/: i.S1C0.f16 261003.
   - It refuses any first seed but 261019 and 261003, and takes PYTHON as a path, relative or absolute.
   - It runs on the machine and venv that made the smoke, with no upgrade in between. The canary's sha256 also pins
     the machine, the venv and zlib.
3. `PYTHON graded-read-1221/vrls_gate.py.txt RUN_DIR ROWS.jsonl 261019`. The gate first prints its own and
   `vdump.py.txt`'s sha256 and deletes any old rows file at that path.
4. Commit under `graded-read-1221/vrls-gate-261019/`: the gate's stdout, its rows, HEAD.txt and STATUS.txt. Then a
   RESULT file. The npz files are not committed; each row carries its npz's sha256.

**Void.** Checked first. A void computes and prints no reader number, writes no rows, and exits 2.
- HEAD.txt is missing or not the full 40-character sha above; STATUS.txt is missing or not empty.
- A dump is missing, empty or unreadable.
- A json is not `vdump.py.txt`'s (not a dict, or a mode missing), or its cell, seed or beta differs from its file
  name and beta 0.
- An npz's arrays are not 240 teach, 32 held, 256 units and 2 labels per mode, with float reads, integer labels and
  no non-finite value.
- G5's ridge recomputed from an npz differs from its json.
- A judged-cell redump is not byte-identical to its first dump (npz sha256 and json).
- The canary's json differs from G5's committed row (PR 25, `g5-d1-cg-1215/pool-vread/rows.jsonl`), or its npz
  sha256 differs from the dev record's (`1c926ca0...`, the same for two dev dumps).
- After a void, `run_vrls.sh.txt` is re-run once, whole, into the same RUN_DIR (it rewrites every dump), with the
  same seeds and code, and the gate reruns. A second void stops the gate. It is reported as VOID, and a new block
  needs a new pre-registration. There are no reserve seeds.

**Rule under test.** `rls()` in `graded-read-1221/vrls_gate.py.txt` as committed with this text: one pass over the
240 teach episodes in stream order, scored on the 32 held episodes.

**Prediction.** On i.S1C0.f16, over the 16 fresh fixtures, in BOTH carry and neuter_carry:
- (a) the mean held accuracy is **>= 0.95**;
- (b) the mean is **at most 0.03 below G5's ridge** on the same dumps. This is one-sided: a reader above the ridge
  passes. It tests that the online form keeps up with the batch ridge on the same stream (lens C's anchor). While
  the ridge is at 1.000, (b) asks for 0.97, which binds harder than (a);
- (c) on **every fixture**, held accuracy is at most 0.125 (4 of 32 probes) below that fixture's ridge. A mean can
  hide one failed problem.

**MET** if (a), (b) and (c) hold in both modes: all six endpoints must pass, so no multiplicity correction applies.
Only the block 261019-261034 gets a verdict, and the verdict line names it. A run on 261003-261018 prints
"DEV RUN: no verdict", and any other block prints "NO VERDICT".

**How a NOT MET reads** (pinned here, printed by the gate). Either way the candidate stops at r0.
- The mde is 0.62 x the SD (ddof 1) of the per-fixture paired difference rls_v - ridge_v, in the failing mode; if
  both modes fail, the larger mde counts.
- mde at or below 0.03: a null for vrls. The RESULT (`graded-read-1221/RESULT-VRLS-GATE-1221.md`) carries
  `NULL-RECORD: event.v3/vrls | units=256 | ticks=240 | seeds=16 | mde=<fresh mde> | retest=PENDING since <the
  commit that froze this text>`.
- mde above 0.03: INCONCLUSIVE (P1 item 3, P8 item 4), with no NULL-RECORD.
- If only (a) fails, in each failing mode, and the ridge is below 0.95 there too, it is the cell's null, not
  vrls's.
- In these records, ticks counts the rule's updates, one per teach episode: the rule runs offline on the
  episode-end reads. `docs/handoff/` is outside `null_scale_gate`'s scope, and no module or EXEMPT entry exists for
  the rule, so the line records the scale and no gate expiry runs on it. If the rule is ever proposed for `src/`,
  the line moves into that row's evidence file and its 10x re-test comes first.

Disclosed: the 0.03 in (b) was set after the dev smoke showed a gap of 0.002. The 0.125 in (c) was set after the dev
record's worst fixture fell 0.031 below its ridge (0.094 over ten orders). The bar of 0.95 is vgraded's.

### Sample size (P1)
- One-shot: a fixed 16-fixture confirmation on fresh seeds, because the claim is one judged cell, read once.
- Measured SD (ddof 1) of the per-fixture paired difference reader - ridge, on the used-up fixtures, where the ridge
  is 1.000 on every fixture: RLS 0.008 in carry and 0 in neuter_carry; the vgraded deposit 0.090 in carry.
- Effect: the 0.03 of (b).
- Target: 16 fixtures. The mde (one-sided .05, power .8) is 0.62 x SD: 0.005 for RLS and 0.056 for the deposit.
  So 16 are enough while the fresh SD stays at or below 0.048. The RESULT reports the fresh SD.
- Looks: one. Cap: 16 fixtures. One look needs no spending function and no futility bound.

## Reported, not judged
- A label-permutation null.
- The same rule on the binary spike read.
- F=64 and S1C1 (G5 found those limited by the pool and by linear readout).
- Each fixture's score, in both modes.
- Paired against unpaired teach subsets of equal size (lens C's construction), for RLS and the ridge.
- RLS over ten seeded teach orders.

## G5's pairing flag
- i.S1C0's streams are paired on both sides by construction: G2's B3 check, `taught_problems.check_b3_if` on
  PR 25. So this block keeps the c=0/c=1 identical-filler pairing in teach and held, and the epoch order.
- The 0.95 bar is a statement about that paired design only.
- Reading rule for the unpaired-subset report: RLS leans on the pairing no more than the ridge does if its
  paired-minus-unpaired drop exceeds the ridge's by at most 0.03. On the dev fixtures that difference is -0.029 in
  carry (bootstrap 95% interval over fixtures -0.050 to -0.012, lens C) and 0.000 in neuter_carry; for the vgraded
  deposit it is +0.096.
- On half the stream, paired RLS trails the ridge (0.899 against 0.935 in carry). That gap is the running
  statistics on a shorter stream.
- A claim about unpaired streams still needs its own run.

## Ambition (raising-ambition, self-applied)
- **Axis:** depth. Online least squares is the field's standard online readout (FORCE / RLS).
- **Rung picked:** an online ridge judged on fresh fixtures against the batch ridge on the same stream.
- **Next rung up:** an O(Nm) sketched preconditioner that matches RLS at pool sizes of 10^4 and up. Ruled out for
  now because P2 says "better" needs a measurement that exists: no m is measured, and the dev record shows m would
  be about N/2 on this data.
- **Outside judge:** held accuracy on fresh fixtures, the same-stream batch ridge, and the label-permutation null.

## If MET (r1, owed)
- Build `event.v3/vrls` behind `reader_code`, with lenses C and D.
- P2: one online ridge in the tree. r1 reuses or merges `ReferenceReadout`, measured on identical inputs. It names
  E.S1's P2 fate on the posed path: adopt one of the two, or merge them into one reader of spikes and `v`. It names
  its own P3 disposition, per module and per learning method (P3 amendment): exempt with a reason and a date until
  it lands on a live path, and wired + charged only once it is live and its charge is measured.
- It declares its GRADIENT_CLAIM for `gradient_claim_gate`: a recursive direct solve, not a gradient rule.
- Place the read on the posed path, before the episode-end reset.
- A no-forgetting bar for one shared reader (shared W, P and statistics): after a second problem is taught, S1C0's
  held accuracy stays >= 0.95 and within 1/32 of its value before. Red: a forgetting factor of 0.95 fails it.
  Per-problem readers cannot forget, so they need no such bar.
- G5's leak-heterogeneity pool row pairs with it on G5's own fresh seeds and pre-registration. G5's B1/B2 holds are
  G5's to lift.

## Lens folds (2026-12-21, before any fresh row)
- Void checks ran inside the scoring loop, so a void printed every number and then NOT MET (C HIGH, D MED). They now
  run first, and a void prints no reader number and exits 2.
- A copied dump passed: json identity was never checked (C, D MED). Cell, seed and beta are now checked against the
  file name.
- A short head passed the old head check (C). The full sha and a clean tree are now required.
- Canary (C): i.S1C0.f16 261003 is dumped again; its json must equal G5's row and its npz the dev record's bytes.
- V was weakly bound on the judged cell, where the ridge is 1.000 everywhere (D LOW). The judged cell is now dumped
  twice and must be byte-identical. Each row records its npz's sha256, in place of a separate manifest.
- Shapes and used-up fixtures (D LOW): the gate checks every array's shape, and a run on 261003-261018 prints
  "DEV RUN: no verdict".
- Run procedure gaps (D): `run_vrls.sh.txt` and the Run steps above.
- (b) said "within" but the code was one-sided (D MED, C MED). It now says "at most 0.03 below", one-sided by
  intent, and notes that it binds at 0.97 while the ridge is at ceiling.
- Added (c), the per-fixture floor (C MED); the P1 section (C MED); and the NULL-RECORD on NOT MET (C MED). vgraded's
  RESULT now carries its NULL-RECORD too.
- The pairing reading rule and the half-size gap (C MED); ReferenceReadout and P2 (C MED, the old text was false);
  the scale reversal (C MED); the shared-reader no-forgetting bar (C MED).
- Wording (C LOW, D LOW): the relative tie tolerance, "exact", each mode's best m, regulariser 10, the two smoke
  runs, the disclosed thresholds, and label-0 slots and half sizes in `paired_unpaired`.
- Not adopted: reserve seeds S+16 and S+17 (C). A failed dump is re-run once and a second void stops the gate. No dev
  dump has failed, and a failure that repeats is a pipeline bug to fix, not a seed to replace. On the re-read, lens C
  did not object: a seed swapped in after a failure is a choice made after seeing data.

### Re-read of the folds (2026-12-21, at 55d713350; both CONFIRM WITH CHANGES, no HIGH)
- The fresh block is pinned (D MED): only first seed 261019 gets a verdict, the verdict line names the block, and
  the run script refuses any other first seed but the dev one.
- How a NOT MET reads is pinned (C MED): the paired SD with ddof 1, the failing mode's mde, null against
  INCONCLUSIVE, the cell's null, and vrls's NULL-RECORD in full. vgraded's record now gives ticks and says why it
  sits outside the gate's scope (C MED).
- Crash paths are now voids (C LOW, D LOW): a missing HEAD.txt or STATUS.txt, a json that is not vdump's, float
  labels, and non-finite arrays. A void also removes an old rows file (D LOW).
- The gate prints its own and `vdump.py.txt`'s sha256 (D LOW). The run script takes a relative PYTHON, and a
  re-run is the whole script; the canary pins machine and venv (D LOW).
- Planted cases where only the redump check or only the canary check fires (D LOW). MET needs all six endpoints
  (C LOW). The P3 disposition is per module and per method (C LOW).
