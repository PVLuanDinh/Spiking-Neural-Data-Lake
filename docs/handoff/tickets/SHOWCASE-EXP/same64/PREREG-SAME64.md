# PREREG SAME64 -- the X-ALL recipe at the SAME size (64 hidden) vs BASE-G at 64 (g5-builder-2, 2026-11-06, D-348)

Status: DRAFT, text before data. No SAME64 run exists (e2\out has no S64-* dir at writing). Binding only after g5-reviewer
GO and g5-reviewer-2 enforcer AGREE on this file's exact sha. DEV ONLY: the official TEST file
(D:\AI-project\data\shd\shd_test.h5.gz) is never opened by any SAME64 step; E2's single TEST read was spent by A8 (D-340).

## 0. Why
E2 asked how close SNDL's own e-prop learner gets AT HIDDEN 64 to Vassallo & Taherinejad 2026 row 8 (FC-64, 77.69 % TEST).
The night's result (A8: 82.63 +/- 0.52 % TEST) came from h512 + learned delays + channel-shift augmentation, so the
same-size question was never tested (slide 6 chip says MEASURED, not VERIFIED, for that reason; D-342). SAME64 tests the
part that CAN still be tested without TEST: does the X-ALL recipe minus its width (learned delays + aug-chan) improve
BASE-G at the same 64 neurons, on dev, paired by seed? It does NOT test "beats 77.69 %": that is a TEST number under a
different setup, and no TEST read remains (disclosed in every post).

## 1. Arms (paired by seed; runner e2\e2g_run_all.py sha a5f1c81630fb, unchanged; GPU batch 128; frames A, 700 ch;
kappa 0.9 -> primary S_sum (s3); cap 60; s6 early stop; lr-pick 3e-4 -> lr 8.485e-4; init 9500 + S; shuffle
default_rng([9400 + S, ep]); aug stream [9300 + S, ep, u])
- S64-XALL, seed S: `python -I e2g_run_all.py --arm S64-XALL --seed S --lr-pick 3e-4 --hidden 64 --learn-delays
  --aug-chan --base BASE-G` (dmech 181f59a1d81f -> eprop_shd_delays.py 6449739b9828, max_delay 25; CSHIFT_CH 40).
- S64-BASE, seed S: `python -I e2g_run_all.py --arm S64-BASE --seed S --lr-pick 3e-4 --base BASE-G` (flags off = BASE-G,
  proven by A7.2/A7.10's CMP-OFF equality on this runner).
- The ONLY differences between the pair: --learn-delays and --aug-chan. Same width (64), same lr rule, same seeds.
  `--hidden 64` on S64-XALL equals the default (E.HIDDEN 64); it is written out so the head shows it.
- Seeds: FRESH, S = 10, 11, 12, ... in order (seeds 0-9 were all used in E2; e2\out has no *_s10+ dir). Never reused.
- Per-seed figure: best-dev S_sum from the done row (max over up to 60 reads; the m2 bias is symmetric across the pair).

## 2. Primary analysis (fixed now)
d_S = best-dev S_sum(S64-XALL_S) - best-dev S_sum(S64-BASE_S). H0 mean(d) <= 0; H1 mean(d) > 0. One hypothesis, no
Holm family. Statistic at look k: t = mean(d) / (sd(d) / sqrt(n_k)), n_k = pairs complete at the look. Analyzer:
same64\analyze.py (sha recorded in the GO request; numpy only), reading done rows only, asserting per pair: both heads
runner_sha a5f1c81630fb, seed_index == S, init_seed == 9500 + S on both (pairing proof: the runner itself asserts, before
epoch 1, that the delay net's weights equal a same-seed BASE-G twin's, A5.3 C1, and logs a5_d0_scorer_maxdiff only if
that passed; init_sha is NOT compared across the pair, because the delay net's state also holds D_in), S64-XALL
hidden 64 + dmech_sha 181f59a1d81f + a5_d0_scorer_maxdiff 0.0 + a6_flags {aug_chan} only, S64-BASE hidden 64 + dmech null + all a6 flags off, kappa 0.9 and
primary dev_sum on both. Any assert failing = that look VOID (D-255), not a number.

## 3. Sample size (P1)
- Measured SD: planning SD 4.83 pp = the paired-difference SD of A6-CONF (h64, aug-chan vs BASE-G, seeds 6-9, same runner
  family; D-343). It is the only measured PAIRED SD at h64. Sensitivity SD 7.98 pp = A8's paired SD (h512 composed;
  larger because width + delays + aug moved together). Disclosed: both come from n = 4.
- Effect: 3.0 pp, PREREG-E2 s7's registered comparative effect (the smallest same-size gain E2 said would matter).
- Fixed-sample target at power .8, one-sided alpha .05 (z): ceil(((1.645 + 0.842) x 4.83 / 3.0)^2) = 17 pairs.
- Sequential design: looks every 6 pairs (seed blocks of 6); Lan-DeMets O'Brien-Fleming alpha spending at information
  fraction n_k / cap; boundaries calibrated on 200,000 simulated NULL t-paths (rng 9800), so the small-n t-distribution
  is exact rather than a z approximation. Non-binding futility: only at a look whose mde (SD 4.83, alpha .05, power .8)
  is <= 3.0 pp and which is not the cap look: stop for futility there if mean(d) <= 0. Hard cap: the smallest multiple
  of 6 at which simulated power at 3.0 pp / SD 4.83 is >= .8. Computed by same64\design.py (numpy + stdlib only).
- DESIGN NUMBERS (to be pasted from `python -I design.py --selfcheck` output, verbatim, with design.py's sha, in a dated
  line BELOW, before the GO request; blocked tonight only by HEAVY-RUN.lock, D-20b):
  D1/D2 FILLED 2026-11-06 16:5x (before any data; LIGHTRUN #8536-#8539), from same64\design_selfcheck.txt,
  design.py sha bd82e7c0af06, `python -I design.py --selfcheck` -> "SELFCHECK OK":
  - Looks at 6, 12, 18, 24 pairs. CAP = 24 pairs (18 did not reach power .8). Inflation 24 / 17 = 1.41.
  - One-sided t boundaries (cross iff t > bound): n6 9.1288, n12 3.0618, n18 2.1884, n24 1.8183.
  - Cumulative alpha spent: n6 0.00009, n12 0.00557, n18 0.02363, n24 0.05.
  - mde (SD 4.83): n6 4.903, n12 3.467, n18 2.831, n24 2.451 pp. Futility look: n18 only (mde <= 3.0, not the cap).
  - Simulated (200,000 paths each): NULL P(efficacy) 0.05005, P(futility) 0.5022, P(cap no cross) 0.4477, E[pairs]
    20.81. EFFECT 3.0 / SD 4.83: P(efficacy) 0.8930, P(futility) 0.0040, P(cap no cross) 0.1030, E[pairs] 18.44.
    SENSITIVITY 3.0 / SD 7.98: P(efficacy) 0.5386 (UNDERPOWERED if the true SD is A8's), P(futility) 0.0551,
    P(cap no cross) 0.4063, E[pairs] 21.34. Disclosed: at SD 7.98 a cap-no-cross reads INCONCLUSIVE (mde 4.05 pp at 24).
  - analyze.py sha 1d6870623cc7 `--selfcheck` -> "SELFCHECK OK (chance edge 112/1787 = 6.27 %)": the S64-SHUF red
    PASSES iff its last-epoch dev count is < 112 (< 6.27 %). run_shuf.py sha ba11204e2eeb: label patch on fake data
    (dev untouched, 93.2 % train labels moved, seed 9710) and the refusal without --no-early-stop both fired.
  - Cost at the cap: 24 pairs x <= ~11 min = <= ~4.4 h serial; ~2.2 h at 2 parallel jobs (D-316).
  The selfcheck is the honesty guard's simulation: a planted null keeps alpha (<= .053 at 200k sims), a planted 3.0 pp
  effect crosses with power >= .8, and the boundaries fall across looks. It fails closed.
- Outcome words: efficacy crossed at look k -> "the recipe (learned delays + aug-chan) beats BASE-G at 64 hidden on dev,
  n = n_k fresh seeds, paired, one-sided .05 (sequential OBF)". Futility stop or cap without crossing -> report the
  mde at the pairs reached; INCONCLUSIVE unless that mde <= 3.0 pp (P8 item 4), and never "no effect".
- If the observed SD at look 1 exceeds 7.98, the cap is NOT raised (no unregistered change); the reading names the
  power shortfall (as D-343 did).

## 4. Reachable red (P8: a control that is not the method itself)
- S64-SHUF: the S64-XALL recipe trained on SHUFFLED TRAIN labels, seed 10, 30 FIXED epochs:
  `python -I same64\run_shuf.py --arm S64-SHUF --seed 10 --lr-pick 3e-4 --hidden 64 --learn-delays --aug-chan
  --epochs 30 --no-early-stop --base BASE-G` (wrapper sha recorded in the GO request; e2g_run_all.py runs byte-unchanged
  through runpy; labels permuted with default_rng(9700 + 10); dev labels untouched; refuses without --no-early-stop).
- PASS iff the LAST epoch row's dev_sum lies inside the binomial 99 % one-sided chance band for n_dev = 1787 at p = 1/20
  (upper edge = the smallest k with P(X >= k) <= .01; computed by analyze.py and posted with the read). W2-SHUF (h512,
  same recipe family minus delays/aug) read 4.14 % here, so the band is reachable.
- It is run FIRST, and no S64 pair number is read, posted or summarized until it passes. FAIL -> every SAME64 result
  VOID (instrument), unread. Disclosed weakness (as W2.7): a shuffled net can sort dev by language block; a FAIL then
  is conservative (VOID), accepted.
- Second red (instrument, analyzer): `python -I analyze.py --selfcheck` before any read: planted +5 pp / SD 4.83 data at
  the cap must cross; planted 0 must not; a planted pair with a missing a5_d0_scorer_maxdiff or a wrong runner_sha
must VOID.

## 5. Execution
- LIGHTRUNs (D-262/D-264/D-309): no lock, avail > 6,144 MB, leakwatch not WARN, LIGHTRUN start/end posted, LIGHTRUN read
  for an unmatched start first. Measured cost: BASE-G h64 ~2.5-3.7 s/epoch, peak RSS 3.54 GB, VRAM 2.3 GB (E2-G_s0);
  delays h64 ~7.5 s/epoch, RSS 3.77 GB, VRAM 2.5 GB (X-DELAY_s0); so a pair is <= ~11 min at the 60-epoch cap.
- Parallel only within D-316: a second job launches when free VRAM >= 2.5 + 1 GB and host avail - 3.8 GB >= 6,144 MB;
  re-read before each launch. A process that crashes (rc != 0) is re-run once with the same args; a second crash VOIDs
  that pair's look (reported, never dropped silently).
- Order: S64-SHUF -> analyze --selfcheck -> red read -> pairs in seed order, both arms of a pair before the next seed ->
  analyze at each look (6, 12, ...). No look is skipped; no seed is added after a look except by the next block.
- Results: e2\out\S64-*_s*\log.jsonl (runner's own paths), same64\looks.jsonl (one line per look, appended).

## 6. Ambition record (raising-ambition self-apply)
- Axis: Depth. Rungs: (1) one 2-seed descriptive same-size pair; (2) a powered sequential paired test on fresh seeds
  with a shuffled-label red and an instrumented analyzer; (3) the same plus leave-one-out ablations (delays alone,
  aug-chan alone at h64, each powered) to attribute the gain per piece.
- PICKED: rung 2. Rung 3 ruled out by P1: each ablation needs its own powered sequential arm (~17+ pairs each); it
  triples the cost before the composed answer exists. It is the natural next row if SAME64 crosses.
- Outside judge: the shuffled-label red (S64-SHUF) and BASE-G's same-seed runs; the 77.69 % rival stays CONTEXT ONLY
  (TEST, different setup; no TEST read remains).

## 7. What this does not claim
- Not "matches or beats 77.69 % at 64 neurons" (TEST, different setup, no read left).
- Not e-prop == backprop at h64 (no BPTT arm; e-prop invariant only).
- Dev was used to SELECT the recipe's pieces (seeds 0-5); SAME64's seeds are fresh but the dev SET is the same, so the
  effect estimate keeps the winner's-curse note (A8.4).

## 8. Engine part (D-353, appended 2026-11-06 before any data; prefix 10,255 B = 1f4bfc3f2417 unchanged)
Owner verbatim (via orchestrator): "SNDL engine is the entire project". SAME64 serves the engine's EAR: the brain hears
through make_brain -> EpropAudioEncoder (eprop_shd.py:340, D-287), and E2-PORT (builder-3) brings the delay learner into
that encoder. Engine outcome this changes: if SAME64 crosses, the ported encoder can run delays at the brain's CURRENT
64-unit width and the brain's audio-class accuracy rises without a width change (engine cost unchanged); if it does not
cross, the engine's ear gain is attributed to width (h512), which then needs its own memory/tick-cost case before the
port. Engine-level quantity: dev S_sum of the encoder the brain loads (D-287: "brain accuracy = encoder accuracy").

## 9. Amendment A1 (2026-11-06, g5-builder-2; g5-reviewer-4 #8612 + orchestrator D-362; before any data)
Prefix 11,075 B = d28f0fd8c540 unchanged. s8 is SUPERSEDED where it conflicts with this section; s0-s7 stand.
- B1 (width). The brain's ear is NOT 64 wide: sensorimotor/eprop_shd.py:138 DEFAULT_HIDDEN = 128 (training command :68
  --hidden 128), and the brain loads it through EpropAudioEncoder.load, which rebuilds from the checkpoint config. s8's
  "the brain's CURRENT 64-unit width" and "no width change" are withdrawn. SAME64 is a 64-NEURON RECIPE TEST (D-362):
  does learned delays + aug-chan beat BASE-G at the SAME width (64), on dev, paired.
- s8 engine part, restated: the part concerned is the ear's learner recipe. SAME64 trains a standalone net (e2_run
  EpropAudioNet + the delay branch at the dmech pin), not the encoder the brain loads; bringing a recipe into that
  encoder is E2-PORT's job (builder-3). So SAME64 is EVIDENCE ABOUT THE PART, NOT THE ENGINE CHARGE (enforcer #8569
  E2). D-287's "brain accuracy = encoder accuracy" applies to the encoder the brain loads, not to this net.
- B2 (null disposition). s8's "if it does not cross, the ear gain is attributed to width (h512)" is WITHDRAWN: a null
  has no width arm and is never read as a width cause (D-362). s3 governs every outcome: efficacy -> s3's words;
  futility stop or cap without crossing -> report the mde at the pairs reached, INCONCLUSIVE unless that mde <= 3.0 pp,
  never "no effect". A null that meets that bar writes a NULL-RECORD (units 64 hidden, epochs <= 60, pairs reached,
  mde, re-test state) under the P8 amendment; it deletes nothing (the recipe pieces live in lanes code, not src).
- Non-blocking, folded:
  (n1) Best-dev bias size. Both arms take the best of their own reads, but the arm that trains longer (A6-CONF's aug arm
  ran 20-48 epochs vs BASE 13-36) takes a max over more reads, so its upward bias can be larger. Disclosed. analyze.py
  now also reports the LAST-epoch paired difference beside every look ("last_epoch_d_descriptive"): DESCRIPTIVE ONLY,
  it decides nothing and never replaces the primary.
  (n2) check_pair also asserts dev_ids_sha and lr are EQUAL within each pair (VOID otherwise); selfcheck adds an lr red.
  (n3) The planted-null selfcheck now uses random N(0, 4.83) draws (rng 9810) in place of [0.1, -0.1] x n (t = 0
  exactly, degenerate).
  analyze.py sha changes from 1d6870623cc7 (new sha + its selfcheck output posted with the re-request, before data).

## 10. Amendment A2 (2026-11-06 ~19:1x CT, g5-builder-2; orchestrator D-374; BEFORE any S64 pair; prefix 13,578 B = 8603da6fb453)
No S64 pair exists (e2\out has S64-SHUF_s10 only, the s4 red). s3's planning SD and cap are REPLACED; everything else
in s3 (effect 3.0 pp, one-sided .05, blocks of 6, Lan-DeMets OBF calibrated on 200,000 null t-paths, non-binding
futility only at a look with mde <= 3.0 that is not the cap, outcome words, never raising the cap) stands.
- D-374: plan on the UPPER-80 % one-sided bound of the pilot SD, not its point value (a 4-seed SD is too uncertain;
  same rule as E3's A3.6). SD_PLAN = 4.83 x sqrt(3 / chi2_{0.20,3}) = 8.3442 pp, computed in design.py (closed-form
  df-3 chi-square cdf + bisection; selfcheck asserts chi2_{0.95,3} = 7.8147 and the 1.7276 factor). The point SD
  4.83 becomes the DESCRIPTIVE sensitivity (it was 7.98, A8's SD, which no longer serves a purpose here).
- design.py bd82e7c0af06 -> f90a330dc4aa (D-374 only: SD_PLAN computed, SD_SENS = point SD, cap search ceiling
  60 -> 240; the loop, calibration, outcome and futility code are unchanged). analyze.py 7cc4af698197 unchanged (it
  imports the design). Output design_selfcheck_d374.txt: "python -I design.py --selfcheck" -> "SELFCHECK OK";
  "python -I analyze.py --selfcheck" -> "SELFCHECK OK (chance edge 112/1787 = 6.27 %)" (LIGHTRUN #8723/#8725).
- NEW DESIGN NUMBERS (verbatim from design_selfcheck_d374.txt): fixed-sample target 48 pairs; looks 6, 12, ..., 54;
  CAP = 54 pairs (inflation 1.125). t bounds: n6 inf (no alpha spent there), n12 6.5677, n18 3.8851, n24 3.0145,
  n30 2.6107, n36 2.3119, n42 2.1175, n48 1.9550, n54 1.8414. Cumulative alpha: n12 0.00003, n18 0.00069, n24
  0.00328, n30 0.00855, n36 0.01637, n42 0.02626, n48 0.03763, n54 0.05. mde (SD 8.344): n48 2.995, n54 2.823.
  Futility look: n48 only. Simulated: NULL P(efficacy) 0.0486, P(futility) 0.5011, P(cap) 0.4503, E[pairs] 50.4;
  EFFECT 3.0 / SD 8.344: P(efficacy) 0.8103, P(futility) 0.0062, P(cap) 0.1836, E[pairs] 40.4; SENSITIVITY 3.0 /
  SD 4.83 (point): P(efficacy) 0.9970, E[pairs] 27.8.
- Seeds 10..63 (fresh; 54 = the cap). Cost: <= ~11 min per pair serial -> <= ~9.9 h at the cap, ~7.4 h expected at
  the effect; 2 jobs in parallel only when avail >= 13,824 MB and VRAM free >= 6,144 MB (D-316/D-352), else serial.
- The s4 red RAN before this amendment and PASSED (it is independent of the SD rule): S64-SHUF_s10, 30 fixed epochs,
  last-epoch dev_sum 2.518 % = 45 / 1787 < edge 112 -> PASS (red_read.txt; LIGHTRUN #8705/#8721; head: shuffle_seed
  9710, shuffled_frac 0.952, shuf_wrapper_sha ba11204e2eeb, runner a5f1c81630fb, hidden 64, a5 D=0 maxdiff 0.0).
  Its best-of-epochs 7.11 % is NOT read (s4: biased max of a null net).

## 11. Amendment A3 (2026-11-06 ~18:3x CT, g5-builder-2; orchestrator host-pressure order; DISCLOSURE, analysis unchanged; prefix 16325 B = e2158a90aa9c)
- Driver v1 (scratchpad s64_pairs.sh) applied the RAM/VRAM admission rule once per PAIR (before the pair's first arm),
  not before EACH arm launch. Pair s10 ran serially: S64-XALL s10, then S64-BASE s10 launched immediately after
  XALL ended, with NO admission check. Free RAM logged every ~10 s (avail_monitor_s10.log, sha c2dc428ba44c):
  18:22:43 6,207 MB (XALL running), 18:22:51 9,288 MB (XALL ended, BASE not yet started), 18:23:00 6,431 MB (BASE
  running). BASE s10 therefore launched into ~9,288 MB free, BELOW the per-arm rule (avail - 3,840 >= 6,144, i.e.
  >= 9,984 MB) by ~0.7 GB. No crash, no kill; both arms of pair s10 have done rows.
- Orchestrator ruled (session messages): no kill; v1 stopped between pairs (a stop file made the guard end the idle
  v1 loop at 18:23:53, no run live); driver v2 (s64_pairs_v2.sh) takes over from s11 with admission before EVERY arm
  launch, re-checked every 30 s, every ADMIT / WAIT / SERIAL decision logged in pairs_driver.log.
- Pair s10 is KEPT: the admission rule protects the host, not the measurement; s10's runs are complete and unaffected.
- Also disclosed: a completeness check printed pair s10's two done rows to my console. No look is read before n = 12
  (n6 has no alpha), no decision depends on those values, and they are not posted.

## 12. RESULT (2026-11-06 19:20:40 CT, g5-builder-2; after the n12 look; nothing above changes; prefix 17783 B = 6ec3996a4d23)
- Ran: red S64-SHUF_s10 PASS (2.518 %, 45/1787 < 112). Pairs s10-s21 (12 fresh seeds), every arm rc 0 with a done row;
  analyze.py 7cc4af698197 check_pair passed on all 12 (runner a5f1c81630fb, seed/init 9500+s, hidden 64, kappa 0.9,
  dev_sum primary, dmech 181f59a1d81f + D=0 maxdiff 0.0 on XALL, flags {aug_chan} vs all off, dev_ids_sha + lr equal).
  Driver: v1 for s10 (A3 disclosure), v2 from s11 (admission before every arm: 17 WAIT/SERIAL decisions logged, 0
  parallel launches). looks.jsonl sha 7363eedda34c, pairs_driver.log sha 85dbb6efc5e3.
- Look n6: t bound inf (no alpha spent) -> CONTINUE (mean +8.83).
- Look n12 (A2 design): paired d = best-dev S_sum(S64-XALL) - S_sum(S64-BASE) = +13.49, +14.10, +8.28, +7.89, +7.72,
  +1.51, +17.52, +11.14, +8.11, +4.20, +8.06, +4.87 pp (12/12 positive); mean +8.91, SD 4.52, t 6.831 > bound 6.5677
  -> EFFICACY, campaign STOPS at n = 12 (re-derived by hand: SE 4.517/sqrt(12) = 1.304; 8.907/1.304 = 6.83).
  Descriptive only (A1 n1): last-epoch paired d mean +9.10, SD 5.26 (12/12 positive).
- OUTCOME (s3 words): "the recipe (learned delays + aug-chan) beats BASE-G at 64 hidden on dev, n = 12 fresh seeds,
  paired, one-sided .05 (sequential OBF)".
- Honest label (binding, A1 / enforcer #8678): a 64-NEURON RECIPE TEST = evidence about the PART, not the engine charge
  (the brain's ear is h128 and is E2-PORT's job); DEV ONLY (shd_test.h5.gz never opened); never "matches/beats 77.69 %"
  (TEST, different setup) and never "the brain's ear at 64". The dev set is the one the recipe's pieces were selected on
  (seeds 0-5), so the effect size carries the winner's-curse note (s7); an early sequential stop also biases the effect
  ESTIMATE upward, so +8.91 pp is an upper-biased estimate of the size, while the crossing itself holds at alpha .05.
