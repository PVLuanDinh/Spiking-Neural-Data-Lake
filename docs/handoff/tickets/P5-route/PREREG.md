# P5ROUTE PREREG v1 -- is KernelTick._route hot? (workflow step 3, to-spec)

Author g5-builder-1, 2026-11-05 ~21:10 CT. STATUS: DRAFT, frozen by sha posted on board thread P5ROUTE before ANY
timing data is taken (D-239). Rulings: D-261 (Q1/Q3, #8143), D-264 (independence, LIGHTRUN, no int3 promotion
before the D-211 confirmatory Record). Grill: GRILL.md (#8142, #8144). Base: origin/main 847706a7 (main checkout
9986ca48 reads the same kernel_tick.py: `git diff --stat HEAD origin/main -- src/.../kernel_tick.py` empty).
RESUME 2026-11-06 (D-344, lifts D-282): worktree sndl-p5route-1105 fast-forwarded b2bab88f -> int3 265b8193 before any
data; `git diff --stat b2bab88f 265b8193` touches only gates/capability_bar.py, instruments/representational_drift.py
(docstring) and tests/test_ratified_row_gates.py -- nothing under reservoir/, growth/h01_ingest.py or
gates/determinism_gate.py. The measured sha is 265b8193.

## 0. Raising-ambition self-apply (SNDL hook)
- Axis: DEPTH (do the measurement the way a performance engineer would, with the instrument, not a profile).
- Ladder: (1) measure `_route`'s tick share at the live widths; (2) PICKED: measure it across a width sweep, fit the
  cost model (route cost ~ fired x out-bundles vs propagate ~ n), PREDICT the share at the held-out >= 10x width
  before measuring it, then measure; (3) build a 10x-faster routing regardless of share.
- Rung 3 ruled out by D-261 ("speed-null closes the row with evidence, no code") and P5b c1 (no fix without a
  measured hot).
- Range: performance engineering (replay benchmark, paired design), clinical-trial statistics (sequential looks,
  alpha spending), adversarial: a skeptical reviewer constructing the input where the stub leaks dynamics.
- Outside judge: the dynamics-neutral replay timing itself, the planted-share control (section 4), and the
  held-out-width prediction scored against its own measurement.

## 1. Claim and decision (P5b criterion 1, verbatim per D-261)
HOT iff replacing `_route` by a stub moves the tick by >= 5% on the quiet-gated harness, OR removes a stall of
>= 1 s. Profiler share alone never qualifies. Credited only at the width measured (D-261 Q3).
- Endpoint per repeat r at width w: share_r = (T_full - T_stub) / T_full, T = wall time of N_TICK ticks
  (perf_counter_ns), same recorded fired trains in both arms.
- Stall arm: max over all ticks of one `_route` call's wall time (T_full arm, per-call perf_counter_ns wrapper
  timed separately in a third arm so the wrapper never enters share_r). Stall HOT iff max >= 1.0 s.
- Dispositions: HOT (lower bound > 0.05), NULL (upper bound < 0.05), INCONCLUSIVE (cap reached, neither).
  NULL -> evidence file, no code, no deletion (D-261; `_route` is charged code). HOT -> Python fix PREREG v2
  (ring representation + per-slot key order byte-identical, CSR replaces by_pre, parity oracle + mutants:
  GRILL Q5-Q7). Rust only if all six P5b hold; GPU only above the re-derived crossover.

## 2. Dynamics-neutral stub (D-261 Q1; g5-reviewer #8156 Q2a)
Record arm (untimed): run KernelTick from a fixed seed/drive for N_TICK ticks, wrapping `_route` to log the
APPENDS it makes this tick, grouped as A[t] = [(part, slot, [keys in append order])...] (the SAME key tuple objects).
Timed arms on a FRESH identical KernelTick, same ext_q sequence:
- FULL: unmodified `tick()`.
- STUB: `kt._route = lambda fired: [kt._rings[p][s].extend(ks) for p, s, ks in A[t]]` -- replays the recorded
  appends, so ring contents and delivery are unchanged. Fired trains AND `kt._rings` MUST equal the record arm at
  every tick (asserted; a mismatch voids the repeat). The stub's own extend cost (the FLOOR) is timed alone as
  T_floor and reported beside the result; the saving T_full - T_stub therefore UNDERSTATES `_route`'s cost by
  T_floor (disclosed). If T_floor > 0.5 x (T_full - T_stub) the reading is a loose bound (section 8).
Arms interleaved ABAB... per repeat (order alternates by repeat index) to cancel drift.

## 2b. Phase table (g5-reviewer #8156 Q2b; runtime-evidence invariant "neuter before optimising")
Same harness, same widths, a third untimed-for-share arm that times each phase per tick with perf_counter_ns:
propagate / route / deliver / executor setup (kernel_tick.py tick(): a NEW ThreadPoolExecutor is built twice per
tick when threads > 1). Run at threads = 1 and threads = 4. Reported as a table of mean ns/tick per phase. This
row's decision stays on `_route` (section 1); an executor-churn or other phase finding becomes ITS OWN row via the
orchestrator, never a scope change here. The phase table is descriptive (no decision rule on it).

## 3. Widths (D-261 Q3)
- W1 live: KernelLsmPool at the lineage config (`make_pool("lsm", R_B5_PERSISTENCE_WITNESS, DEV_SEED)`), drive =
  seeded Bernoulli(0.1) percept through the pool's own gain g and quantizer (`_quantize_drive`); disclosed: not
  the task stream. N_TICK = 2,000.
- W2 live: `h01_ingest.population()` at the pinned artifact (14,215 units, 70,001 edges), read-only from the main
  checkout's gitignored data/h01 (the fresh worktree lacks it, obs 2924); drive = `drive_indices(kt, 0.01)` units,
  each driven to threshold with p = 0.5 per tick (seeded); N_TICK = 2,000.
- W3 target: synthetic 142,150 units (10x W2), out-degree drawn to match W2's mean fan-out (70,001/14,215
  = 4.92 edges/unit, Poisson), delay 1, P = tools/kernel_partition_baseline.json "P" (= 1 today), weights scaled
  so the per-tick firing fraction is within 2x of W2's (calibrated on dev seed 9001, never the timing seeds);
  N_TICK = 500.
- Width-scaling prediction (rung 2): before W3 is measured, fit share(w) from W1/W2 and the per-call costs;
  write the predicted W3 share + interval into the board post. Scored after; a miss outside the interval is
  reported, never refit.
- `python -m snn_data_lake.infra.device` crossover() read once per session, printed beside W3 (P5a; no GPU arm).

## 4. Controls and reds (P8)
- Positive control (harness sensitivity; fixed per g5-reviewer #8207 C1): PLANTED arm -- `_route` wrapped with a
  PURELY ADDITIVE busy-wait (timer starts AFTER the real `_route` returns) of plant = 0.10 x T_full / N_TICK ns per
  call. Criterion is PAIRED, never absolute (a hot `_route` alone could pass an absolute bar): expected
  share_planted = (share + 0.10) / 1.10, so share_planted - share must lie in [0.06, 0.12] (expected
  0.091 x (1 - share)), else the repeat is VOID. (v1 draft #8203 padded `_route` UP TO plant instead: blind exactly
  in the HOT case; withdrawn.)
- Negative control: STUB vs STUB (two identical stub arms) must read |share| < 0.01, else VOID (timer noise).
- Reachable red of the decision rule: the simulation guard (section 5) plants share 0.10 and 0.00 and shows the
  rule calls HOT / NULL with the stated power and alpha.
- Dynamics red: a stub that replays A[t-1] instead of A[t] must break ring/train equality (asserted once).
- Control that is not the method: determinism_gate.py's own independent by_pre loop is untouched and its
  `--assert` stays green on the measured sha (nothing in src changes in this PREREG).

## 5. Sample size (P1 amendment)
- Measured SD source: a PRE-REGISTERED PILOT, 5 repeats per width, under LIGHTRUN, on dev seed 9001; pilot
  repeats never count toward the decision. sigma_w = SD of share_r over the 5.
- Effect: the decision is two-sided around the 0.05 bar; claimed effect for power = 0.025 (half the bar):
  detect share 0.075 as HOT and share 0.025 as NULL.
- Fixed-sample target per width: n0 = ceil(((z_.95 + z_.80) * sigma_w / 0.025)^2), min 5.
  Multiplicity: 3 widths x 2 directions -> alpha 0.05 / 6 per test (Bonferroni), z from that.
- Sequential: looks at ceil(n0/2), n0, and the hard cap = ceil(1.1 x 1.5 n0) (inflation 1.1; the last look IS the
  cap); Lan-DeMets O'Brien-Fleming spending per direction, information fraction n/cap; non-binding futility only
  at a look whose mde <= 0.025 (mde per look printed). Bounds and power checked by simulation (seq_sim.py,
  10,000 draws, Normal(share, sigma_w), plug-in sigma treated as known: disclosed) BEFORE the first counted
  repeat; guard = per-direction FPR at share 0.05 <= 1.5 x alpha and power >= 0.80 at 0.05 +/- 0.025, else the
  design is re-registered (amendment) before any counted repeat. Output posted with its sha.
- Repeat = one full record+FULL+STUB cycle at fixed seed sequence 9100+r (fresh objects per repeat).
- Quiet gate before every repeat: lanes/r02-1017/rows/pfc-p2/scripts/cpucheck.py (copied verbatim into the ticket
  folder, sha recorded), `--wait`, quiet_reached must be true; heavy_named non-empty -> repeat skipped, logged.

## 6. Run class and serialization (D-262/D-264)
LIGHT: one process, no xdist, no lake write (NORD_HOME = a throwaway home), target < 4 min per batch, peak RSS
measured and cited (> 4 GB reclassifies to heavy -> g5-integrator queue). Every batch: no HEAVY-RUN.lock /
GATE-LIVE.txt (checked in a SEPARATE tool call before python), avail RAM > 6,144 MB, leakwatch not WARN,
`board post --kind status --thread LIGHTRUN "start P5ROUTE <batch> pid"` / `"end rc"`, never between the owner's
wpr START and STOP. W3 is the most likely to exceed 4 min; if the pilot shows it does, W3 goes to the integrator.

## 7. Where things land
Harness: lanes/tickets/P5-route/route_bench.py (outside the repo; run against the worktree's src via PYTHONPATH,
`print(snn_data_lake.__file__)` asserted). On NULL/INCONCLUSIVE: one evidence file
specs/022-unified-brain-arc/evidence/p5-route-share.md (NULL-RECORD line per P8 amendment item 1, even though no
deletion follows) delivered as a patch to g5-integrator; the harness text is quoted in it (P4c: no new src
module on a null, GRILL Q9). No int3 promotion before the D-211 confirmatory Record (D-264).

## 7b. Bindings carried into PREREG v2 if HOT (from #8156 Q5-Q7; not run under v1)
- Order proof: ring[part][slot] holds one part only, and one fired u adds at most one key per (part, slot) per
  tick because (pre, part, delay) is unique per bundle (kernel_tick.py compile_bundles). So per-slot order today =
  fired-ascending u, after earlier ticks' appends. A STABLE group by (part, slot) over a u-ascending gather keeps
  it. Append the SAME key tuple objects (object array built at compile), never new tuples.
- Parity cases at fired = 0 and fired = 1; report the fired-count crossover where the vectorized path wins (at
  DELAY 1 numpy's per-call overhead can lose at low firing). A size branch keeping the loop below it is a
  disclosed P2 risk, ruled in v2, kept only if measured.
- CSR replaces by_pre in the same commit; compile_bundles' docstring (return contract) changes in that commit.
- Reds: (i) ring-parity test comparing kt._rings exactly, tick by tick, against an ORACLE = HEAD's `_route` loop
  copied verbatim into the test (determinism_gate's per-edge by_pre is a trains oracle only); (ii) Mutant A' =
  reversed fired order -> ring-parity RED while replay_gate stays GREEN (disclosed: replay_gate compares trains,
  and integer delivery is order-free, so it is blind to within-slot order; test_recurrent_pool.py:1029 is
  twin-vs-twin and blind too); (iii) Mutant B = drop the delay offset -> delay-arrival train RED.
  (The GRILL's Mutant A, "part-major within a slot", was a NO-OP: withdrawn.)

## 8. What would make this PREREG wrong (pre-mortem)
- The stub leaks dynamics -> caught by train byte-equality per tick.
- Replay floor hides route cost -> T_floor reported; if T_floor > 0.5 x (T_full - T_stub) the reading is
  disclosed as a loose lower bound and a HOT call needs a second stub design (amendment before data).
- W3 synthetic firing differs from live -> firing fraction reported; the W3 credit is only "at this synthetic
  width and rate".
- Box noise -> negative control + quiet gate + ABAB order.
- gc stays ENABLED in every arm, as on the live path (#8207 C3); a gc pause lands in whichever arm it hits and
  is part of the SD the pilot measures.
- Threads: the share arm runs at threads = 1, the default of both live consumers (KernelLsmPool recurrent_pool.py
  _start, h01 population); the decision is CREDITED AT threads = 1 ONLY. threads = 4 appears only in the
  descriptive phase table (2b).
- frac_bits: W3 reads `gates.determinism_gate.binding_frac_bits(default=16)` like h01 population (#8207 C2, P1);
  W1/W2 use their own constructors' binding value.

## A1. Amendment 2026-11-06 (enforcer #8462, before any data; append-only, supersedes the named lines above)
- A1.C1 (supersedes section 4's paired window): the planted positive control is SHARE-INDEPENDENT.
  planted_rel = (T_planted - mean(T_full)) / mean(T_full) must lie in [0.06, 0.14] (expected 0.10: plant =
  0.10 x mean(T_full) / N_TICK ns per call, and `_route` is called once every tick, fired empty or not), else
  the repeat is VOID. Why: the [0.06, 0.12] window on share_planted - share = 0.0909 x (1 - share) fell below
  0.06 at share > 0.34, so it VOIDed an exact harness in the strong-HOT case (the mirror of #8207 C1).
  route_bench.py computes planted_rel and planted_ok from it; planted_delta stays as a descriptive field.
- A1.C2 (supersedes section 5's "5 repeats per width ... on dev seed 9001"): the pilot is 5 repeats per width at
  5 DISTINCT dev seeds 9001-9005 (disjoint from the counted 9100+r), each repeat defined exactly as a counted
  one (record + FULL + STUB cycle, fresh objects). sigma_w = SD of share_r over those 5, so between-seed
  variance enters n0. W3's weight calibration stays on dev seed 9001 only and is untimed.
- A1.C3 (section 5 quiet gate): cpucheck.py copied verbatim into this folder from
  lanes/r02-1017/rows/pfc-p2/scripts/cpucheck.py; sha256 source = copy =
  EA1249B22FDDDA8B45845BE4A9C7F7595A4912CBDB6ED7754D9F2B7FF97DD0C9.
- A1.m4: the VOID rules (stub_valid false, dyn_red_fires false, planted_ok false, |share_stubstub| >= 0.01) and
  the sequential looks are applied by an analyzer script whose sha is posted and reviewed BEFORE the first
  counted repeat (D-239). Pilot repeats are read only for sigma_w and the A1 VOID rules.
- A1.m5: route_bench.py docstring corrected (it writes nothing; one JSON line to stdout).

## A2. Amendment 2026-11-06 (after freeze GO #8479 / AGREE #8476, before any data; append-only)
- A2.m4 (owed by #8476): analysis = p5_analyze.py, driver = p5_drive.py, both in this folder; shas posted and
  reviewed before the first COUNTED repeat. VOID rules exactly A1.m4. A VOID repeat is excluded from the looks; a
  cpucheck skip consumes its seed 9100+r; looks count VALID repeats in run order. sigma_w for the counted design is
  recomputed from out/pilot_<W>.jsonl by the analyzer itself (no hand-carried number), with seq_sim's
  design/boundaries at seed 20261105, 10,000 draws. A pilot with any VOID row VOIDs that width's pilot (sigma
  needs all 5); re-running it needs a further amendment. STALL-HOT if any valid repeat's max_route_ns >= 1e9.
- A2.n1 (disclosure, #8479 note 1): the planted arm is ONE timed sample against the MEAN of the two FULL samples,
  so its VOID rate includes one-sample timer noise. Kept as frozen; the VOID count per width is reported.
- A2.n2 (disclosure, #8479 note 2): W1's make_pool uses the fixed DEV_SEED, so at W1 a seed changes only the drive
  trains, not the pool; sigma_W1 is between-drive-train variance. At W2 the population is the pinned artifact (the
  seed changes only drive) likewise; at W3 the seed changes the synthetic graph AND the drive.
- A2.rss: peak RSS = max of the route_bench child's whole process tree, polled every 0.2 s by p5_drive.py (the venv
  python.exe is a launcher stub). Order: pilot W1, W2 (LIGHTRUN each); W3 calibration then pilot only if the W2
  pilot's wall time and RSS predict < 4 min and < 4 GB at 10x, else W3 goes to g5-integrator (section 6).

## A3. Amendment 2026-11-06 ~16:30 (enforcer #8493; AFTER the uncounted pilot ran, BEFORE any counted repeat)
- A3.C1 (total cap, P1 amendment): per width, VOID + skip + valid repeats <= 2 x cap. Exceeding it, or reaching
  it before the cap look is decided, makes that width VOID (instrument), never INCONCLUSIVE. In p5_analyze.py
  counted() (TOTAL_CAP_X = 2).
- A3.C2 (pin record, verify-first): p5_drive.py writes one {"kind":"pins"} record before each COUNTED batch with
  sha256 of route_bench.py, cpucheck.py and p5_drive.py, `git.exe -C sndl-p5route-1105 rev-parse HEAD` and
  `status --porcelain`. counted() requires the counted file to start with a pins record and every pins record to
  equal route_bench 3fa886589892, cpucheck ea1249b22fdd, p5_drive fa170e70112e, HEAD
  265b8193041f40c6d01bcff54c6cfab781e53eb2 and an empty porcelain, else exit 2 (VOID). Pilot rows are exempt
  (sigma only); the pilot ran on driver 570e513aa3a3.
- A3.m3: a single cpucheck skip during a pilot makes its seed list != 9001-9005, so that width's pilot VOIDs and
  cannot be re-run without an amendment. Conservative by design, not a defect.
- A3.d1 (driver defect, disclosed): the pilot W2 driver process crashed on its FIRST repeat with
  psutil.NoSuchProcess in tree_rss (a child exited between poll() and children()). No row was written
  (out/pilot_W2.jsonl was never created), so W2 has NO pilot data. The fix (tree_rss returns 0 for a process that
  exits mid-walk) is in p5_drive.py fa170e70112e. The W2 pilot then runs ONCE, seeds 9001-9005, under this text.
  That is a first run, not a re-run (A2): no W2 measurement exists.
- A3.r1 (RESULT, recorded, never lifted, D-255): the W1 pilot is VOID under A2 (a VOID pilot row VOIDs the width).
  4 of 5 rows VOID: STUB-vs-STUB |share_stubstub| = 0.034, 0.079, 0.097, 0.022 (seed 9005: 0.002) against the
  0.01 bar, and seed 9003 planted_rel 0.522 against [0.06, 0.14]. The whole W1 run is ~43-51 ms (2,000 ticks at
  n = 256, ~28 fired/tick), so one-sample timer noise is 2-10%, an order above the bar. Under this design W1 is
  undecidable. Disclosed as seen, never used to decide: the five W1 shares read 0.100-0.146.
  Any W1 redesign (more ticks, more timed samples per arm) is a NEW pre-registration via the orchestrator,
  written knowing these numbers, and is not part of this PREREG. W2 and W3 proceed under v1 + A1-A3.
- Process disclosure: two staging edits ran as python without a fresh separate lock check (16:1x; locks absent
  at 16:11:49 and again at the next check). One of them ran beside this lane's own pilot LIGHTRUN.

## A4. Amendment 2026-11-06 ~16:25 (W2 pilot crashed in route_bench; BEFORE any W2 timing and any counted repeat)
- A4.f1 (harness defect): route_bench.py build("W2") used `.size` on h01_ingest.drive_indices(), which returns a
  Python list (h01_ingest.py:1507). Every W2 repeat died at construction, before any timed arm:
  rc = 1 in 0.2 s, AttributeError: 'list' object has no attribute 'size'. Fix: `idx = np.asarray(..., np.int64)`,
  one line; W1/W3 paths untouched. route_bench.py 3fa886589892 -> 77416ea7e52c (pinned in p5_analyze PINS).
- A4.f2 (corrects A3.d1): the first W2 attempt's psutil.NoSuchProcess was this same instant child death (exited
  before the tree walk), not an independent race. The driver fix (fa170e70112e) stays: it is still correct.
- A4.f3 (W2 pilot re-run): the second W2 attempt wrote 5 rc=1 rows and no timing. That file is kept as
  out/pilot_W2.VOID-A4-crash.jsonl (renamed, not deleted). No W2 share, time or sigma exists. The W2 pilot runs
  once more, seeds 9001-9005, on route_bench 77416ea7e52c. Before it, ONE untimed smoke check:
  `p5_drive.py calib W2` (record arm only, no timing fields, out/calib_W2.jsonl) must exit rc 0, else stop.
- W1 stays VOID (A3.r1); the W1 path is untouched by A4.

## A5. Amendment 2026-11-06 16:20 CT (g5-reviewer #8487 C1 / #8506; written after the W2 pilot, BEFORE any counted repeat)
(Clock note, enforcer #8512 n1: A3's "~16:30" and A4's "~16:25" headers ran ahead of the real times. A3 was
written ~16:14 and A4 ~16:17, per file mtimes and board order. From here on the header carries the real time.)
- A5.C1 (the guard is ENFORCED, section 5): p5_analyze.guard(sigma) computes the design and the simulation guard.
  counted() calls require_guard(width) first and VOIDs (exit 2) unless guard_fpr_ok AND guard_power_ok, both
  from the pilot sigma. p5_drive.py counted refuses (exit 2) on the same check before writing anything. A failed
  guard means re-registration (amendment) before any counted repeat, as section 5 says. Selfcheck red: a planted
  simulation result (power 0.5) makes counted() VOID on otherwise-good files.
- A5.n1 (#8487): a crashed repeat (rc != 0) asserts in check_row, so the WHOLE width goes VOID (exit 2), not just
  that repeat. Fail-closed, stated here.
- A5.n2 (#8487): = A3.m3 (a pilot cpucheck skip VOIDs that pilot; re-run only by amendment).
- A5.n3 (#8487): pilot() and guard() now output mde_at_look (section 5 "mde per look printed").
- A5.d (#8506 n1): the driver also refuses (exit 4) a dirty worktree before writing a pins record.
- Shas: p5_drive.py f497498bbfd4 (pinned in PINS), p5_analyze.py re-pinned below in the board post.
- The W2 pilot (first measurement, A4) ran 16:18-16:19 on route_bench 77416ea7e52c and driver fa170e70112e
  (smoke rc 0; 5/5 rc 0; ~5.6 s and ~328 MB peak per repeat). No code it ran is changed by A5.
- Freeze (enforcer #8512 n3): after A5 the folder is frozen; any further edit = a new amendment + re-hash
  before the next counted batch.

## A6. RESULT record 2026-11-06 16:20 CT (W2 pilot read by p5_analyze 3f986a82496b; recorded, never lifted, D-255)
- A6.r2: the W2 pilot is VOID under A2 (a VOID pilot row VOIDs the width): 4 of 5 rows VOID. STUB-vs-STUB
  share_stubstub = 0.081, -0.184, 0.010, -0.228 (seed 9005: -0.002) against the 0.01 bar; seed 9002 planted_rel
  0.006 against [0.06, 0.14]. One W2 run is 0.42-0.61 s and single timed samples jump up to ~22% (e.g. stub2 522
  vs 425 ms). stub_valid and dyn_red_fires held on all 5. max_route_ns <= 0.35 ms (no stall). Peak RSS ~328 MB.
  Disclosed as seen, never used to decide: the five W2 shares read 0.134-0.212.
- Consequence: v1's single-sample arms + 0.01 negative-control bar are too strict for this box at W1 (~45 ms runs)
  AND W2 (~0.5 s runs). Under v1 + A1-A5 neither width is decidable, and W3 (500 ticks of a 10x graph) would face
  the same per-sample noise. No counted repeat runs under this PREREG. A redesign (e.g. k timed samples per arm,
  median, a negative-control bar set from a measured noise floor) is a NEW pre-registration for the orchestrator,
  written knowing these numbers.

## A7. CLOSE 2026-11-06 16:22 CT (orchestrator D-347)
v1 is CLOSED as INCONCLUSIVE-BY-INSTRUMENT. Its VOIDs (A3.r1 W1, A6.r2 W2) stay VOID. The shares seen in A3.r1 /
A6.r2 are never cited as evidence anywhere, v1b included. No counted repeat ran. No src change. Successor:
PREREG-v1b.md in this folder (a NEW pre-registration; v1's files stay frozen at their last shas).
