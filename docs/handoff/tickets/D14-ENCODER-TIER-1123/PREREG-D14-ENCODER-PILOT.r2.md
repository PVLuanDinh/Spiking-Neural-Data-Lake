# PREREG-D14-ENCODER-PILOT r2: harm and variance pilot on the ENCODER tier, with the planted-instrument
  control

STATUS: DRAFT r2 for review. Not frozen. Folds REVIEW1-prereg-opus.md (CHALLENGE, F1 to F21). r1 is untouched.
Nothing is run from this text until an Opus review agrees and the owner gives the GO of section 9.
Tags: READ (file named), DERIVED (arithmetic shown), HYPOTHESIS (not established). I ran nothing.
Owner words: D-591 (encoder row owed, pilot first), D-619 item (3) (positive control for the planted
instrument before the arm is judged, binding on this row).

## 0. Scope and the scope limit
0.1 This pilot MEASURES two numbers on the encoder tier: the D14 harm and its between-seed SD.
0.2 It judges NO arm, registers NO fix, runs no fix arm.
0.3 SCOPE LIMIT (attach to every reading): "Measured on the D14 tree e0958ec3 loaded with the main checkout's
    five model assets (the encoder tier), 800 ticks, CPU, one block of fresh seeds. It says nothing about the
    no-encoder tier, and it is not a run of the daemon's own checkout code. D14-DIAG and A43 readings stand."
0.4 It also registers and runs the positive control of section 4 (binding, D-619). It never re-runs seeds
  909-914 or
    921-936, re-tunes or reinterprets any D14-DIAG, A43 or FIX reading, or calls any arm inferior or harmful.

## 1. The question: two estimands on the encoder tier
1.1 Definitions BY REFERENCE: d = E(ZEROTAIL) - E(LIVE), positive = harm (READ D14-DIAG-DESIGN.md section 4;
  PREREG-D14-DIAG.md
    section 3). E = grower held-out accuracy, mean of refits 11 to 20 (READ PREREG-D14-DIAG.md section 2;
    d14_acc_dir.py endpoint). Validity = A43 arm_valid per arm; a seed counts when both arms are valid
      (pairwise,
    PREREG-D14-DIAG section 4). Tree e0958ec3, 800 ticks, CPU, LIVE then ZEROTAIL, one throwaway home per
      child.
1.2 Estimand (i): H = mean of d over valid seeds, with a 90 percent interval.
1.3 Estimand (ii): S = the sample SD of d (n - 1) with its chi-square 95 percent interval (3.2; assumes normal
  d). Beside
    it, DESCRIPTIVE only: the skew of d and one percentile bootstrap interval of S (F19). No decision reads
      them.
1.4 The no-encoder readings are NOT priors. Scale only, with contrasts: 0.1289 = A43 SD of E(ZERO) - E(LIVE)
  (READ
    D14-DIAG-DESIGN.md section 5); 0.1249 = A43 harm (READ D14-FIX2-CANDIDATES.r1.e581229c64fb.md line 14).
      Other
    D14-DIAG SDs (0.119213, 0.087605, 0.144962) are other contrasts and are NOT used (F12).

## 2. Tree, harness and environment pin
2.1 PAIRING (F1, the one chosen). Tree lanes/d14-nab-e0958ec3 at e0958ec3, UNCHANGED. Harness = a COPY in a
  NEW folder
    lanes/d14-encoder-pilot-1123 (precedent READ: draft 32 section 2, "the frozen folder is NEVER edited; the
      new
    campaign uses COPIES in a new folder, with new pins") of the D14-DIAG launcher ref/d14_diag.py, sha256
    b9d5b6af7ec682e995e79e5c9055d8804ef31e990094de0a83768397d3899ba9 (READ: the campaign copy and the
    D14-FIX-RESEARCH copy hash equal, 12018 bytes). The copy differs ONLY by additive record and env code: the
    make_brain wrapper also stores the brain; the record gains env_assets (the five values the child saw),
    env_snn_names, env_keys_sha (sha256 of the sorted env keys), asset_sha (sha256 of each named file) and
    perception (the four tier attributes, 2.5); the child env is an ALLOWLIST (2.4). No line of the arm logic,
      the
    percept wrapper or acc.child_main changes. d14_acc_dir.py is untouched and still loaded by full hash
    d681d91f6acca2ca803c91667de29c54c3dadc7286d719ddf8ee8ca193ff38aa (READ PREREG-D14-DIAG.md section 2). A
      thin NEW
    pilot driver (LIVE then ZEROTAIL per seed, arm_valid, env and tier rules, one fsynced JSON line per seed)
      is
    the only other new file. Both are named by sha256 at freeze and carry unit tests with reds (build item;
      size
    HYPOTHESIS, not drafted).
    WHY NOT the fix-row harness. READ: its d14_diag.py (sha256 56f5d41c...) imports
      snn_data_lake.growth.gate_config
    (diag_child, line 302); e0958ec3 growth/ has no gate_config.py. Pairing (b), the fix2 tree with GATE None,
      changes
    the tree head with the tier; READ draft 32 8.6(h) shows GATE "L" = GATE None inside the fix2 tree, not
      fix2 tree
    = e0958ec3. Pairing (a) changes the registered instrument least: same tree, child computation and acc
      file.
2.2 EQUIVALENCE CHECK E0 (before any pilot seed; seed 6991, throwaway homes, under the lock). Four children:
  the
    ORIGINAL launcher b9d5b6af7ec6, unedited, run from its frozen folder with a caller env that has no SNN_*
      (READ
    ENV-FINDING item 3; the launch records it), arms LIVE and ZEROTAIL; and the NEW harness with all five
      SNN_* set
    to "", same arms. Required: endpoint, trajectory, phi and u hashes, refit rows BYTE-EQUAL per arm. A
      mismatch
    stops the row. E0 tests the additive port, the allowlist and "unset = empty" at once; about 1.5 min.
2.3 CORRECTION of r1 (F2). READ: e0958ec3 models/ holds nmnist_pack.npz and shd_pack.npz, sha256 EQUAL to the
  main
    checkout's (9863a50e..., 295eef17...); only eprop_*.pt and pc_cortex_nmnist.json are missing. READ
      _model_asset:
    unset = <imported checkout>/models/<file>, "" = no asset. A pack variable left UNSET would load the
      worktree pack
    and pass the tier attributes; only the value rule catches it (red P7, 2.9). All five are set.
2.4 ENVIRONMENT (F5). The child env is an ALLOWLIST: SystemRoot, PATH, TEMP, TMP, the five SNN_*,
  CUDA_VISIBLE_
    DEVICES=-1, PYTHONUNBUFFERED=1, PYTHONPYCACHEPREFIX, throwaway NORD_HOME, NORD_PERSIST=0. READ: diag_arm
      passes the
    caller env minus NORD_*; the venv has sndl_doc_audit.pth and a1_coverage.pth (env-triggered; -I does not
      stop
    them); OMP_*, MKL_*, TORCH_* pass. An addition needed to start a child is registered BEFORE E0. Records
      carry
    the sorted key list and sha256; a key outside it is INVALID. Guard (READ): -I ignores PYTHONPATH and
    d14_acc_dir.py line 214 asserts snn_data_lake.__file__ starts with src. Python .venv-lake, -I -B.
2.5 THE FIVE VARIABLES: explicit absolute paths under D:/AI-project/spiking-neural-data-lake/models; sha256
  READ by me
    2026-11-23 (the reviewer's sha256sum agrees), re-taken at freeze and carried per child:
    (SNN_ EPROP_CKPT, EPROP_AUDIO_CKPT, PERCEPTION_PACK, SHD_PACK, PC_CKPT map to the files below in order)
    eprop_nmnist.pt  9b471619e39acfa03731b5817e324218ec2eac525844ab9dd528dc2f872cf9d3
    eprop_shd.pt     6b32f9eb38beeca391e8e95cfa3f3821f1213e1a286f2301066d6816f04b97d5
    nmnist_pack.npz  9863a50ead6190ae94673c9687284b834a3e2de8aea2cb0c2c8d60faf06d385d
    shd_pack.npz     295eef1755e2993ab5a77dcfb8f7f8cf3624181b50772d1fe4ca1bfc66e87c3a
    pc_cortex_nmnist.json  c7a78a12f8dbaec9a1459877e62e31c4438f8b0f15483d647ddb224b33e46815
    READ: the first two prefixes equal ENC in rpe_charge.py. REGISTERED NOW (F4): perception_tier "eprop-snn",
    perceiving_real True, perceiving_audio True, pc_cortex_tier "pc-cortex" (READ brain.py: the file existing
      sets
    it). A child is INVALID if any value, hash, tier attribute, key list or SNN_* name differs, or NORD_HOME
      is not
    throwaway. HYPOTHESIS: perceive_pc() never runs in a tick (rpe_charge.py PCPIN comment); P5 only describes
      it.
2.6 RETRY RULE (F13). A child is re-run once, on a NEW throwaway home and pyc prefix, ONLY for CHILD_FAILED
    (timeout 900 s, rc != 0, no DIAGOUT line) or an infrastructure failure. An arm_valid failure is FINAL: the
    seed is invalid and counted. An env or tier rule failure is a harness fault: the run HALTS and is
      reported,
    no retry. (Reason: a retry on a non-bit-deterministic failure would select seeds by their outcome.)
2.7 FLOW CONTROL (F6). READ (brain.py pack-load comment): perceiving_real can be True while every frame fails
  at the
    door. So P0 must show on seed 6990 that u_seq_sha, phi sequence hash and endpoint all DIFFER from P6, and
    feed_ticks = percept_calls > 0 (READ arm_valid). HYPOTHESIS: a counted real-percept field exists; the
      builder
    names one or adds an additive counter before freeze. NOT verified.
2.9 PRE-RUN PIN CHECK (memory file: one child with and without each variable). PIN seed 6990, LIVE, 800 ticks.
    Children: P0 all five set; P1-P4 one of EPROP_CKPT, EPROP_AUDIO_CKPT, PERCEPTION_PACK, SHD_PACK empty; P5
    PC_CKPT empty; P6 all five empty; P0b a repeat of P0; P7 both packs UNSET (keys removed, 2.3). The record
    shows EACH refusal reason. REQUIRED: P1 tier reason (stdlib); P2 and P4 perceiving_audio False; P3
    perceiving_real False; P5 pc_cortex_tier "stdlib" (INVALID by construction, F4; endpoint vs P0
      DESCRIPTIVE);
    P6 tier reason; P7 the VALUE rule with tier attributes passing. Each child differs in value too, so the
    reason named must be the stated one. PLANTED REDS (pre-launch, no child): r-sha a pack path naming a
    byte-different copy; r-extra SNN_FOO=1 in the caller env; r-key a key outside the allowlist; each must
      read
    INVALID by its own reason. PASS: P0 shows the registered tiers and the 2.7 flow, P0b equals P0, P6 is
    stdlib, every refusal and red fires as named. Any failure stops the row. 9 children, 6 min; seed 6990
      never
    joins the pilot.

## 3. Seeds and sample size (P1)
3.1 FRESH BLOCK. Pilot 6000-6039; pin 6990; equivalence 6991; control 6040-6049. Checked unused (READ):
  D14-DIAG-RECORDS.jsonl
    4000-4186; PREREG-D14-DIAG.md section 8: 100-123, 200-338, 901-906; fix row 909-914, 921-936, 5000-5322
      (5000-5499
    forbidden), 20262121 up. INSTRUMENT CHECK (F20): my seed-context rg over DELEGATED-DECISIONS-1028.md and
      the D14
    ticket and lane folders hit 80 times for 4000, 156 for 5000 (used) and 0 for 6000, 6020, 6040, 6990.
      LIMIT:
    other lanes not searched; NOT verified project-wide.
3.2 WHAT THE PILOT BUYS. 95 percent interval of the true SD: [s sqrt(df / chi2(0.975, df)), s sqrt(df /
  chi2(0.025,
    df))], df = n - 1. DERIVED (exact; the reviewer's rows agree): n=24 0.777 s to 1.403 s; n=29 upper 1.3525
      s;
    n=30 (chi2 45.72, 16.05) 0.796 s to 1.344 s; n=40 (58.12, 23.65) 0.819 s to 1.284 s. Campaign-size factor
      =
    SD ratio squared: 0.63 to 1.81 at n = 30.
3.3 CHOICE (F16): n_valid = 30, the smallest n with a 95 percent upper limit at most 1.35 s: n = 29 gives
  1.3525, n = 30
    gives 1.3443. A campaign size uncertain by under a factor 1.85 upward is acceptable because the campaign
      cap is
    re-derived from the 80 percent upper bound, s x 1.136 at n = 30 (DERIVED, chi2(0.2, 29) = 22.475). n = 40
    buys 0.06 for about 15 min: declined.
3.4 STOPPING. Seeds in order from 6000; stop at 30 valid pairs or 40 attempts, reading validity only, never d
  (no
    look at d, H or S). The cap is not raised; if short, report n reached. DERIVED with BORROWED no-encoder r
      =
    0.8633 (A43, 120 of 139): expected valid of 40 = 34.5, SD 2.17, P(< 30) about 1 percent. Encoder-tier
    validity UNKNOWN; below about 0.75 the cap binds.
3.5 WHAT H CAN SHOW. DERIVED (t(0.95, 29) = 1.699, t(0.80, 29) = 0.854): the smallest harm detectable against
  zero
    (one-sided 0.05, power 0.8) is 2.553 S / sqrt(30). SCENARIO S (not data): 0.09 gives 0.042; 0.1289 gives
      0.060;
    0.17 gives 0.079. All exceed M = 0.03: the pilot cannot establish absence of harm at M (section 5).

## 4. POSITIVE CONTROL for the planted instrument (binding, D-619 item 3)
4.1 WHAT IS PLANTED (READ draft 32 8.6(d); pilot_a.py plant, planted_d): the first 16 tail columns become the
  class
    indicator (j mod n_cat) plus N(0,1) noise x s (s = pooled within-class SD of the 64 percept columns); the
    ladder gate_a.run_ladder(GateA("CAL", f, 16, A_TOL(f))) is read at rungs[0]["d"]; ADMITTED when d >
      A_TOL(f).
4.2 WHY OWED (READ D14-FIX-CLOSE-DIAGNOSIS.md Q3): 8.6(d) (20 buffers, >= 16 of 20) was registered and NOT
  FOUND
    in the tree; the 9.1 figure (no-encoder) has no positive control behind it and is not re-read.
4.3 THE CHECK (F7). f: ALL THREE of {0.10, 0.20, 0.30} (READ pilot_a.py F_GRID), each with its own calibration
  and
    pass; an f that fails is not licensed. A_TOL(f) = the conformal rank k = ceil(19 (n + 1) / 20) = 20 (n =
      20):
    the largest rung-1 d over 20 CALIBRATION null buffers (role 1). DIFFERENT FROM the arm-A pilot (READ
      pilot_a.py
    a_tol_of: from NOISE CHILDREN's d); acceptable for a UNIT check on synthetic buffers (reviewer ruling
      F7d); the
    encoder-tier version is owed later (4.7). GENERATOR, fixed here (HYPOTHESIS that engine carve accepts it;
      a
    refused parameter is reported BEFORE freeze, never chosen by a count): 192 rows; n_cat cycles 5, 7, 9, 10
      over
    buffers 0-19; labels balanced within one row; 64 percept columns N(0,1) + class offset N(0, 0.25^2) per
      (class,
    column); 256 tail columns, zero except the planted 16; refit 14, held = min(60, n // 3); seed np.random.
    SeedSequence([0xD14E0001, index, role]), role 0 planted eval, 1 calibration, 2 null eval (R-b), 3 permuted
    (R-a), 4 weak plant (R-d); roles share no buffer. The test file is hashed in the PREREG and NOT run before
    the freeze; an earlier run is disclosed with its counts and sets no parameter.
4.4 GREEN AND REACHABLE REDS, per f; each red must be shown to fail before the green counts. DERIVED: under a
    shared conformal threshold the count c of 20 independent null test values above it has P(c >= m) = prod
      over
    i < m of (20 - i)/(40 - i): m=3 0.1154, m=4 0.0530, m=5 0.0236, m=6 0.0101 (the reviewer printed 0.0206
      for
    m=5; the product is 0.0236). GREEN: role 0 admitted >= 16 of 20.
    R-b NULL PLANT (role 2, independent of calibration): admitted <= 4 of 20; false-RED 0.0236.
    R-a PERMUTED-STAKE (role 3): admitted <= 4 of 20; HYPOTHESIS permuted d is exchangeable with null d. (The
      8.6(d)
        bound 2.95 assumed independent 0.05 tests.) Union false-RED of R-a and R-b at most 0.047 (DERIVED).
    R-c CHECKER RED: admission reversed, or A_TOL = +infinity: 0 of 20 and the checker reports FAIL.
    R-d WEAK PLANT (role 4, noise x 3 s; F9): read ONLY when the 1 s count is in [16, 20]; requires the 3 s
      count
        <= the 1 s count - 3; a saturated 3 s count (>= 16) reads FAIL. HYPOTHESIS: false-RED risk unknown; if
          it
        fires the row stops and a new registration is owed.
4.6 ORDER (F10). Runs only AFTER 4.3 and 4.4 pass. Seeds 6040-6049: 10 ZEROTAIL children (8 min) that write
  their final
    buffer (only these change; owed: endpoint and hashes equal with and without the write on seed 6990). Run
      the 4.1
    ladder at the 4.3 A_TOL, count k of 10 per f: DESCRIPTIVE, no bar. LIMIT: ZEROTAIL buffers have 240 zero
      tail
    columns, unlike arm-A NOISE buffers. HYPOTHESIS: the child can write the buffer; not verified.
4.7 LICENCE (F10b). The 4.3-4.4 pass is NECESSARY, not sufficient: D-619 item (3) asks a positive control
  before the
    arm is judged, and a synthetic-buffer control does not show sensitivity on encoder-tier buffers. The later
      arm
    row must carry an encoder-tier positive control WITH a bar, planned from 4.6's counts (owner question Q3).
4.8 IF THE CONTROL FAILS (D4b): the instrument is not used and the row stops at this section, reporting
  counts, reds
    and sha256s. Sections 1-3 do not use the planted instrument and may still be reported. No threshold moves
      and
    no buffer set is re-drawn after a count; a fix is a new change.
4.9 ANALYSIS-ROUTING CHECK (renamed, F11c): a ZERO clone filed under another name must read d = 0 and a LIVE
  clone
    d = H. True by construction, so it tests only the analysis script's arm routing, not the harm instrument.
      A real
    second-child clone (6 children) is DECLINED: P0b already runs one arm twice as real children.

## 5. Controls and dispositions
5.1 Controls that are not the method itself: ZEROTAIL (READ PREREG-D14-DIAG.md 3); P6, the no-encoder child of
  the same
    seed (environment control); the 4.9 routing check (script only). No NOISE arm (size vs content is another
      question).
5.2 Reading rule for H against M = 0.03, used here as the D14-DIAG no-encoder registered margin, AS A READING
    SCALE ONLY (F18; 7.2 means M for arms, not set here): LCB = mean - 1.699 SE, UCB = mean + 1.699 SE,
    SE = S / sqrt(n), t at the n reached (df 29 at n = 30).
5.3 DISPOSITION TABLE (each row a causal claim; trusts: A43 endpoint, 2.9, E0, 4.9, arm_valid):
    D1 LCB > M. "On the encoder tier, zeroing the 256 pool columns raised the grower's held-out accuracy by
      more
       than M on average over this block." Licenses a campaign plan (6.1), no fix, no removal.
    D2 UCB < M. "The mean contrast is below M on this tier; sensitivity to a harm of size M is NOT SHOWN
      here."
       Licenses nothing until a sensitivity control exists (F11a: the D14-DIAG NOISE-tail arm, not run here).
    D3 otherwise, or n < 30 at the cap: INCONCLUSIVE, "underpowered to place the harm either side of M", with
      the
       3.5 mde and interval; not a null; scale listed (n, SD, mde, tier), P8 amendment item 1.
    D4a pin or E0 failed: NO reading of H or S. "The pin does not control the tier, or the new harness is not
      the
       old instrument." Instrument: tier attributes, refusal reasons, E0 equality.
    D4b planted control failed (4.4): NO use of the planted instrument. "It cannot see a clean plant, or
      admits
       noise." Instrument: R-c and the 4.4 reds. H and S may still be reported.
    S is always reported with its chi-square interval and has no disposition of its own.
5.4 Words: "harm" only for D1, as that contrast; no arm is called inferior or harmful. An invalid rate above
  10
    percent (FLAG_RATE, READ campaign_settings) is reported as a finding about the tier.

## 6. What the pilot licenses next, and what it does not
6.1 LICENSES a SEPARATE pre-registration of a sequential encoder-tier campaign (looks, alpha spending,
  futility
    bound, hard cap, P1 amendment), sized from the 80 percent upper bound of S. S is the SD of E(ZEROTAIL) -
    E(LIVE) (F17): it sizes a harm-replication campaign directly and only PLANS a fix-arm campaign, whose
    contrast E(X) - E(ZEROTAIL) has an SD not measured here and must be re-estimated at looks.
6.2 LICENSES nothing about arms: M, A_BLOCK, f and A_TOL(f) on this tier are not set here.
6.3 DOES NOT LICENSE: a landing, push, daemon start, change to a D14 constant, reading of any arm, tier
  comparison
    (only P6 pairs a no-encoder child, on seed 6990), or reopening D-616 (fix row closed, incumbent kept).

## 7. Cost
7.1 Children: pilot up to 80 (expected about 64); E0 4; pin check 9; control 10. Ladder tests are fits only.
7.2 READ 46 s per LIVE child with assets (seed 936, 800 ticks; ENV-FINDING item 2, SMOKE-RECORD), 20 s
  without;
    ZEROTAIL with assets NOT measured (HYPOTHESIS about 46 s). Wall DERIVED, one child at a time: pilot 64 x
      46 s =
    49 min (worst 80 x 46 = 61) + E0 1.5 + pin 6 + control 8: about 65 to 80 min. Peak memory READ 1138 MB
    (FIXC), 1137 MB (LIVE) with assets (SMOKE-RECORD); ZEROTAIL not measured, its first child records the
      peak.
7.5 LOCK (F15). READ draft 32 "HEAVY-RUN.lock: halt, never wait (D7)": the lock rule is HALT. The lock is the
  DIRECTORY
    lanes/engine-1024/HEAVY-RUN.lock (READ memory feedback-heavy-lock-is-engine-1024-dir-1107); the pilot
      takes it
    while running (HYPOTHESIS: by creating it) and releases it. Free-memory floor 8.6 GB (READ D-585), checked
      before
    each seed: below it wait, re-check each 60 s, halt after 30 min (MY choice, not READ). No daemon, no live
    lake, no brainstem file.

## 8. Raising-ambition record
8.1 Rung picked: measure the harm and its SD on the tier the daemon runs, with a pinned, recorded environment
  and a
    working positive control. 8.2 Next rung up: the encoder-tier fix campaign, ruled out now by P1 (no
      measured
    variance on this tier). 8.3 Outside judge: fresh seeds plus the positive control's reds (4.4) and E0.

## 9. OPEN QUESTIONS FOR THE OWNER, and CLAIMS NOT VERIFIED
Q1. Pair a no-encoder child on the same 30 seeds (60 children x 20 s, about 20 min) to measure the tier
  difference
    on the same seeds? Drafted NO: tier comparison is not the question.
Q2. GO (F14c): D-585 covers the fix row's pre-campaign checks and campaign only (READ draft 32). May E0, the
  pin
    check, the unit control and the pilot run under the heavy-lock and 8.6 GB rule?
Q3. D-619 item (3) (F10b): is the synthetic-buffer control (necessary) plus an encoder-tier control with a bar
  owed
    by the later arm row (4.7) what the owner means, or must the encoder-tier control come first?
Moved out of the owner list: r1 Q2 (A_TOL rule: reviewer ruling F7d, now 4.3); r1 Q3 (folder: new folder by
  the
draft 32 precedent; D-619 item 2 keeps d14-fix2-campaign-1120 as is).
CLAIMS NOT VERIFIED:
V2. That e0958ec3 with the five variables reaches "eprop-snn", True, True at runtime; only P0 settles it.
    (r1 V1 is closed: the reviewer READ d14-nab's _model_asset and encoder blocks; I READ its pc_cortex_tier
      lines.)
V3. ZEROTAIL time and memory with assets; encoder-tier validity rate. V4. Whether SNN_PC_CKPT moves the
  endpoint.
V5. Whether carve accepts the 4.3 generator; whether the control child can write its buffer (4.6); whether a
    counted real-percept field exists (2.7); whether the allowlist suffices to start a child (2.4).
V6. Seed freshness outside the D14 files (3.1). V7. The new driver and the additive copy are not drafted.
V8. The reviewer's READs (.pth files, d14_acc_dir.py line 214, gate_config absence, models/ contents, pack
  hashes)
    I re-read: confirmed. His 0.0206 was wrong (4.4).

## 10. FOLD TABLE (finding | FOLDED or DECLINED | where in r2)
F1 tree vs harness | FOLDED, pairing (a) plus E0 | 2.1, 2.2   F2 packs in worktree | FOLDED | 2.3, 2.9
F3 pin check tier-only | FOLDED | 2.9   F4 P5 vs pc_cortex_tier | FOLDED | 2.5, 2.9
F5 inherited env | FOLDED (allowlist) | 2.4   F6 flow, not load | FOLDED | 2.7
F7 control spec | FOLDED (Q2 closed) | 4.3   F8 false-RED | FOLDED (<= 4; 0.0236 corrected) | 4.4
F9 R-d | FOLDED | 4.4   F10 order, licence, write | FOLDED | 4.6, 4.7, Q3
F11 D2, D4, clones | FOLDED a, b; c renamed, real clone DECLINED | 5.3, 4.9
F12 scale labels | FOLDED | 1.4, 3.5   F13 retry | FOLDED | 2.6   F14 owner list | FOLDED a-d | 9
F15 lock | FOLDED | 7.5   F16 1.35 | FOLDED | 3.2, 3.3   F17 what S sizes | FOLDED | 6.1
F18 M scope | FOLDED | 5.2, 6.2   F19 estimator | FOLDED | 1.3   F20 seed check | FOLDED | 3.1
F21 text, V1 | FOLDED | 0.3, 9
