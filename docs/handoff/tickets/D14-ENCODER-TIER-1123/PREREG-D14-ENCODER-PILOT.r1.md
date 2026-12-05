# PREREG-D14-ENCODER-PILOT r1: harm and variance pilot on the ENCODER tier, with the planted-instrument
  control

STATUS: DRAFT r1 for review. Not frozen. Nothing is run from it until an Opus review agrees and the owner sees
  it.
Author: lane drafter, 2026-11-23. Ran nothing; read only. Tags: READ (file named), DERIVED (arithmetic shown),
HYPOTHESIS (not established). Owner words: D-591 (encoder row owed, pilot first), D-619 item (3) (positive
control for the planted instrument BEFORE the arm is judged, binding on this row).

## 0. Scope and the scope limit

0.1 This pilot MEASURES two numbers on the perception tier the daemon runs: the D14 harm and its between-seed
  SD.
0.2 It judges NO arm. It registers NO fix. It runs no fix arm (no arm A, no arm C, no RESET, COMPRESSED,
  SLOWOUT).
0.3 SCOPE LIMIT (sentence to attach to every reading of this pilot): "Measured on the encoder tier (all five
  SNN_*
    assets loaded from the main checkout), 800 ticks, CPU, one tree, one block of fresh seeds. It says nothing
      about
    the no-encoder tier, and the D14-DIAG and A43 readings stand unchanged and are not re-read here."
0.4 It also registers and runs the positive control of section 4 (binding on this row, D-619). It measures no
  arm.
0.5 It never re-runs seeds 909-914 or 921-936, re-tunes or reinterprets any D14-DIAG, A43 or FIX reading, or
  calls
    any arm inferior or harmful.

## 1. The question: two estimands on the encoder tier

1.1 Definitions are BY REFERENCE, not re-derived here:
  - Per-seed contrast d = E(ZEROTAIL) - E(LIVE), positive = harm. READ: D14-DIAG-DESIGN.md section 4 ("d_X =
    E(ZERO) - E(X) per seed; positive = harm"); LIVE = the pool's own output, ZEROTAIL = zeros in the 256 tail
    columns (PREREG-D14-DIAG.md section 3, arms 1 and 2).
  - Endpoint E = the grower's held-out accuracy, mean of refits 11 to 20, 60 held-out rows per refit. READ:
    PREREG-D14-DIAG.md section 2 and d14_acc_dir.py::endpoint.
  - Validity of a LIVE or ZEROTAIL record = A43's own rules, d14_acc_dir.py::arm_valid (ticks, feed counts, 20
    refit rows at the engine's scoring split, CPU run, phi distinct for LIVE, all pool vectors zero for
      ZEROTAIL).
    A seed counts when both its records are valid (pairwise rule, PREREG-D14-DIAG.md section 4).
  - Tree, ticks, hardware: same as D14-DIAG: lanes/d14-nab-e0958ec3 at e0958ec3 detached, 800 ticks, CPU,
    CUDA_VISIBLE_DEVICES=-1, driver order LIVE then ZEROTAIL, one child per arm, one throwaway home each.
    READ: PREREG-D14-DIAG.md section 2. The only registered change from D14-DIAG is the perception tier.
1.2 Estimand (i): H = mean of d over valid seeds on the encoder tier (the harm), with a 90 percent interval.
1.3 Estimand (ii): S = the sample SD of d over valid seeds (the between-seed SD), with its chi-square 95
  percent
    interval (section 3).
1.4 The no-encoder readings are NOT priors for the verdict. For scale only (tag no-encoder, in no rule): READ
  harm
    0.1249 (A43, 120 pairs), A43 SD of d 0.1289, D14-DIAG sd 0.119213 and 0.144962 (ANALYSIS.out.txt).

## 2. Environment pin

2.1 The brain selects its tier from five variables. READ: brain.py::_model_asset: an unset variable means
    <imported checkout>/models/<file>, an empty string means "no asset", any other value is used as given.
    The imported checkout of the child is the d14-nab tree (child gets src = tree/src), which holds NO models,
    so an unset variable would silently build the no-encoder brain. Therefore every variable is SET
      explicitly.
2.2 The five variables, each set in every child to an explicit ABSOLUTE path in the main checkout
    D:/AI-project/spiking-neural-data-lake/models. sha256 READ by me on 2026-11-23 with sha256sum (read only):
    - SNN_EPROP_CKPT        = .../models/eprop_nmnist.pt    
      9b471619e39acfa03731b5817e324218ec2eac525844ab9dd528dc2f872cf9d3
    - SNN_EPROP_AUDIO_CKPT  = .../models/eprop_shd.pt       
      6b32f9eb38beeca391e8e95cfa3f3821f1213e1a286f2301066d6816f04b97d5
    - SNN_PERCEPTION_PACK   = .../models/nmnist_pack.npz    
      9863a50ead6190ae94673c9687284b834a3e2de8aea2cb0c2c8d60faf06d385d
    - SNN_SHD_PACK          = .../models/shd_pack.npz       
      295eef1755e2993ab5a77dcfb8f7f8cf3624181b50772d1fe4ca1bfc66e87c3a
    - SNN_PC_CKPT           = .../models/pc_cortex_nmnist.json 
      c7a78a12f8dbaec9a1459877e62e31c4438f8b0f15483d647ddb224b33e46815
    READ: the first two sha256 prefixes (9b471619e39acfa0, 6b32f9eb38beeca3) equal ENC in
    d14-fix2-campaign-1120/ref/rpe_charge.py, the pins of the E1b production tier. The hashes above are
      re-taken at
    freeze and every child carries them (2.5); a different hash makes the child INVALID.
2.3 SNN_PC_CKPT is set to the real file because the daemon default loads it (brain.py _model_asset call).
    HYPOTHESIS: perceive_pc() never runs in a tick (comment at rpe_charge.py PCPIN, for E1b). Tested by P5
      (2.7).
2.4 NORD_*: the launcher drops every NORD_* variable (READ: d14_diag.py::diag_arm) and each child gets a
    throwaway NORD_HOME. The pilot keeps both rules. Python:
      spiking-neural-data-lake/.venv-lake/Scripts/python.exe
    (READ: campaign-1118/LAUNCH.txt interpreter). Flags: -I -B as diag_arm. Other env:
      CUDA_VISIBLE_DEVICES=-1,
    PYTHONUNBUFFERED=1 as in D14-DIAG.
2.5 Per child record (fix-row harness has them: env_assets, perception_tier, perceiving_real,
  perceiving_audio,
    pc_cortex_tier; READ campaign_settings.py): the five values, five sha256, four tier attributes. REGISTERED
    (E1b "production", READ rpe_charge.py WANT): "eprop-snn", True, True; pc_cortex_tier recorded, value fixed
      at
    freeze from P0 (HYPOTHESIS "pc-cortex"). A child is INVALID if any of these differs, or an extra SNN_*
    variable, python path, tree head or non-throwaway NORD_HOME appears. One retry on the same seed, then the
    seed is invalid and counted.
2.6 BUILD ITEM: the fix-row harness copy pins every SNN_* to "" and expects stdlib; this row needs a table of
    explicit paths and the tier check "eprop-snn". HYPOTHESIS: small; I did not diff the harnesses.
2.7 PRE-RUN CHECK (memory file: one child with and without each variable, before any registered seed). PIN
    seed 6990, LIVE, 800 ticks, throwaway home, under the lock. Children: P0 all five set; P1 SNN_EPROP_CKPT
      empty;
    P2 SNN_EPROP_AUDIO_CKPT empty; P3 SNN_PERCEPTION_PACK empty; P4 SNN_SHD_PACK empty; P5 SNN_PC_CKPT empty;
    P6 all five empty; plus a repeat of P0 (8 children). Each other variable stays registered. Record
      endpoint,
    unit and phi hashes, first-refit class histogram, wall time, tier attributes.
    The pin BITES if P0 reports the registered tiers, P6 reports "stdlib", False, False, and the harness marks
    P1-P4 and P6 INVALID by the tier rule (planted-env red). P5 is not pre-judged: equal hashes to P0 = no
      effect
    on the endpoint (still pinned); different = a live input. FAIL (row stops, reported): P0 off-tier, any of
    P1-P4 not refused, or the two P0 runs differ in endpoint or hash. Seed 6990 never joins the pilot.

## 3. Seeds and sample size (P1)

3.1 FRESH BLOCK. Pilot seeds 6000 to 6039 (40 attempts, in order). Pin and control seeds 6990 to 6999.
    Checked unused (READ, read only): D14-DIAG-RECORDS.jsonl holds seeds 4000-4186; PREREG-D14-DIAG.md section
      8
    lists A43 100-123 and 200-338 and checks 901-906; FIX row used 909-914, 921-936, 5000-5322 (5000-5499
    forbidden), 20262121 up. rg over DELEGATED-DECISIONS-1028.md, D14-FIX-RESEARCH, D14-RESERVOIR-DEFAULT and
      the
    d14-* lanes for 6000-6039 and 6900-6999 in a seed context: no hit (6031 occurs once inside a sha
      fragment).
    LIMIT: other lanes were not searched. NOT verified project-wide.
3.2 WHAT THE PILOT BUYS. n = the number of valid pairs; df = n - 1; the 95 percent interval of the true SD is
    [s x sqrt(df / chi2(0.975, df)), s x sqrt(df / chi2(0.025, df))]. DERIVED (chi-square quantiles computed
      by me
    to 2 decimals, exact incomplete-gamma bisection, not a table lookup):
      n=24 df=23: chi2 38.08 and 11.69  interval  0.777 s to 1.403 s   (0.60 to 1.97)
      n=30 df=29: chi2 45.72 and 16.05  interval  0.796 s to 1.344 s   (0.63 to 1.81)
      n=40 df=39: chi2 58.12 and 23.65  interval  0.819 s to 1.284 s   (0.67 to 1.65)
    "n-needed factor" = (SD ratio)^2: the campaign size that follows scales with SD squared, so the pilot's SD
    uncertainty carries into the campaign's n by that factor.
3.3 CHOICE: n_valid = 30, the smallest n whose 95 percent upper limit is at most 1.35 s (campaign size
  uncertain by
    under a factor 1.85 upward): n = 24 gives 1.403 (fails), n = 30 gives 1.344. n = 40 buys 0.06 more for
    about 15 min; not worth it. The later campaign plans from the 80 percent upper bound, 1.136 s at n = 30
    (DERIVED, chi2(0.2, 29)).
3.4 STOPPING. Seeds in order from 6000; stop at 30 valid pairs or 40 attempts. The rule reads validity only,
    never d: no interim look at d, H or S. The cap is not raised; if short, report n reached with its
      interval.
    DERIVED with BORROWED no-encoder r = 0.8633 (A43, 120 of 139): expected valid of 40 = 34.5, SD 2.17;
      chance of
    fewer than 30 about 1 to 2 percent. Encoder-tier validity is UNKNOWN; below about 0.75 the cap binds.
3.5 WHAT H CAN SHOW AT n = 30 (DERIVED, t(0.95, 29) = 1.699, t(0.80, 29) = 0.854): the smallest harm
  detectable
    against zero at one-sided 0.05 with power 0.8 is 2.553 x S / sqrt(30). At S = 0.12 that is 0.056; at S =
      0.145
    0.068; at S = 0.0876 0.041. All exceed the registered margin M = 0.03 (READ D14-DIAG-DESIGN.md section 4).
    So the pilot cannot establish absence of harm at M; section 5 says what that means.

## 4. POSITIVE CONTROL for the planted instrument (binding, D-619 item 3)

4.1 WHAT IS PLANTED (READ: PREREG-D14-FIX2.md draft 32 section 8.6(d) and pilot_a.py::plant, planted_d):
    on a recorded buffer, the first A_BLOCK tail columns (A_BLOCK = 16) are replaced by the indicator of class
    (j mod n_cat) plus standard-normal noise times s, s = the pooled within-class SD of the 64 percept columns
      on
    that buffer. A planted column is thus no cleaner than a percept column. The instrument then runs
    gate_a.run_ladder(GateA("CAL", f, A_BLOCK, A_TOL(f)), ...) and reads rungs[0]["d"]; the plant is ADMITTED
      when
    d > A_TOL(f) (strict). It is the instrument that decides whether arm A's gate can see real signal at all.
4.2 WHY OWED (READ: D14-FIX-CLOSE-DIAGNOSIS.md Q3): the unit check 8.6(d) (20 hand-built buffers, >= 16 of 20)
    was registered but NOT FOUND in the tree; the nearest test is one single-buffer ladder test ("Margins are
      by
    reasoning, not run"). The 9.1 figure (no-encoder) has no positive control behind it and is not re-read
      here.
4.3 THE CHECK THAT EXISTS IN THIS ROW (new, written and committed BEFORE any pilot seed, hash recorded at
  freeze):
    a test file in the campaign folder, named in the PREREG with its sha256, that runs 8.6(d) as written:
    (a) PLANTED GREEN: 20 buffers built by a registered generator (entropy base and counts fixed at freeze;
      classes
        n_cat in {5, 7, 9, 10} cycled; train rows as the engine's carve gives); the ladder admits rung 1 on >=
          16
        of 20.
    (b) A_TOL for the check is REGISTERED, not tuned on the 20: the integer conformal rank k = ceil(19 (n + 1)
      / 20)
        of the rung-1 d over a SEPARATE calibration set of 20 null buffers (same generator, tail columns pure
          noise,
        no class signal). With n = 20, k = 20: the largest null d. (pilot_a.py::conformal_k.) HYPOTHESIS: this
          is the
        A_TOL rule the registered 8.6(d) meant; the draft text I read does not state it. Reviewer to confirm.
          If the
        reviewer rules otherwise, the rule changes BEFORE data, never after.
4.4 REACHABLE REDS (each must be shown to fail before the green counts):
    R-a PERMUTED-STAKE: same 20 planted buffers, stake labels permuted: admitted <= 2 of 20 (bound 2.95 =
        20 x 0.05 + 2 sqrt(20 x 0.05 x 0.95), as 8.6(d)). More than 2 = admits noise = FAIL.
    R-b NULL PLANT: 20 buffers with pure-noise tail at the same s: admitted <= 2 of 20.
    R-c CHECKER RED: admission reversed, or A_TOL = +infinity: must read 0 of 20 and the checker must say
      FAIL.
    R-d WEAK PLANT: noise x 3 s: admitted count strictly lower than at 1 s (the ladder reads signal strength).
4.6 ENCODER-TIER EXTENSION: on the first 10 valid pilot ZEROTAIL children, run the planted ladder of 4.1 at
  the A_TOL
    of 4.3(b), count k of 10, DESCRIPTIVE ONLY (percept columns, hence s, differ on this tier; no bar here).
    HYPOTHESIS: the harness can write each child's final buffer (pilot_a_child.py does for NOISE "A=CAL"); NOT
    verified for ZEROTAIL. If not, a build item, or 10 extra children on seeds 6040-6049 (8 min).
4.7 RULE: the instrument is NOT used to judge anything, here or in any later arm row, until 4.4 (a) to (d) and
  the
    green of 4.3(a) all pass in one run on the pinned test file. A pass is recorded with its file sha256.
4.8 IF THE CONTROL FAILS: the instrument is not used and the row stops at this section, reporting counts, reds
    fired and sha256s. The harm and variance pilot (sections 1-3) does not use the planted instrument and may
    still be reported. No threshold moves and no buffer set is re-drawn after a count; a fix is a new change.
4.9 Cheap control on the harm instrument (D14-DIAG-DESIGN.md section 3): from the pilot records, a ZERO clone
  under
    another name must read d = 0 and a LIVE clone d = H. No extra children; runs before H is read.

## 5. Controls and dispositions

5.1 Controls that are not the method itself:
    - ZEROTAIL is the reference of d: zeros in the tail, the control that is not LIVE (READ:
      PREREG-D14-DIAG.md 3).
    - The ZERO clone and LIVE clone of 4.9 (instrument controls).
    - The pin check of 2.7 (environment control: all-empty P6 is the no-encoder control child on the same
      seed).
    - No NOISE arm: size vs content is another question.
5.2 Reading rule for H, with the registered margin M = 0.03 (READ), lower and upper one-sided 95 percent t
  bounds:
    LCB = mean(d) - 1.699 SE and UCB = mean(d) + 1.699 SE, SE = S / sqrt(n), df 29 (n = 30; t read at the n
      reached).
5.3 DISPOSITION TABLE (each is a causal claim; instruments trusted: A43 endpoint, pin 2.7, clones 4.9,
  validity):
    D1 LCB > M. Claim: "On the encoder tier, zeroing the 256 pool columns raised the grower's held-out
      accuracy
       by more than M on average over this block." No fix, no removal licensed.
    D2 UCB < M. Claim: "The mean contrast is below M on this tier at this scale." At n = 30 this needs mean <=
       0.03 - 1.699 SE (-0.007 at S = 0.12): a surprise, gets a second reviewer pass.
    D3 otherwise, or n < 30 at the cap: INCONCLUSIVE. Claim: "underpowered to place the harm either side of
      M",
       with the mde of 3.5 and the interval. Not a null; scale listed (n, SD, mde, tier) as P8 amendment item
         1.
    D4 pin or clone control failed (2.7, 4.9): NO reading of H or S. Claim: "the measurement is not
      trustworthy".
    S is always reported with its chi-square interval and has no disposition of its own.
5.4 Words: "harm" appears only for D1, as that contrast. No arm is called inferior or harmful. An invalid rate
  above
    10 percent (FLAG_RATE, READ campaign_settings) is reported as a finding about the tier.

## 6. What the pilot licenses next, and what it does not

6.1 LICENSES: registering, in a SEPARATE pre-registration, an encoder-tier campaign as a sequential design:
  seeds from
    a measured variance (the 80 percent upper bound of S), looks, alpha spending, a futility bound and a hard
      cap
    (P1 amendment). The numbers come from this pilot's S, not from 0.144962 or 0.1289.
6.2 LICENSES nothing about arms: M, A_BLOCK, f and A_TOL(f) on this tier are not set here (old 9.1 constants
  are
    no-encoder).
6.3 DOES NOT LICENSE: a landing, push, daemon start, change to a D14 constant, reading of any arm, tier
  comparison
    (only P6 pairs a no-encoder child, on seed 6990), or reopening D-616 (fix row closed, incumbent kept).

## 7. Cost

7.1 Children (DERIVED):
    pilot: 2 per attempt, up to 40 attempts = up to 80; expected about 2 x 32 = 64 (30 valid at r 0.86 to
      0.95).
    pin check: 8 (7 plus one repeat of P0). control extension 4.6: 0 to 10. Planted-ladder tests (4.3-4.4):
      fits only.
7.2 Seconds per child: READ 46 s LIVE with assets, seed 936, 800 ticks (ENV-FINDING item 2; SMOKE-RECORD), 20
  s
    without (ratio 2.3, D-591). ZEROTAIL with assets NOT measured; HYPOTHESIS about 46 s.
7.3 Wall time (DERIVED, one child at a time): pilot 64 x 46 s = 49 min (worst 80 x 46 = 61 min); pin check
  about
    5 min; extension 4.6 at most 8 min; ladder tests small (t_fit 0.0374 s, READ D-614). Total about 60 to 80
      min.
7.4 Peak memory: READ 1138 MB (FIXC) and 1137 MB (LIVE), sum of working sets of the child's python processes
  sampled
    once a second, with assets (SMOKE-RECORD, added 11:58). One child at a time needs about 1.2 GB. Not
      measured for
    ZEROTAIL. Add one step: record the peak of the first ZEROTAIL child.
7.5 Memory floor rule (READ: PREREG-D14-FIX2.md draft 32 D-585): heavy runs only when the lock is free and at
    least 8.6 GB is free. The lock is the DIRECTORY lanes/engine-1024/HEAVY-RUN.lock (READ: memory feedback
    feedback-heavy-lock-is-engine-1024-dir-1107); test with test -d, since lanes/HEAVY-RUN.lock never exists.
    Free memory is checked before each seed; the run waits, never skips. No daemon, no live lake, no brainstem
      file.

## 8. Raising-ambition record

8.1 Rung picked: measure the harm and its SD on the tier the daemon runs, with a pinned and recorded
  environment and
    a working positive control for the planted instrument.
8.2 Next rung up: the encoder-tier fix campaign. Ruled out now by P1: there is no measured variance on this
  tier.
8.3 Outside judge: fresh seeds (6000-6039, never used by a D14 record) plus the positive control's reds (4.4).

## 9. OPEN QUESTIONS FOR THE OWNER, and CLAIMS NOT VERIFIED

OPEN QUESTIONS (real ones only):
Q1. Run the LIVE and ZEROTAIL pair only (as drafted, about 1 h), or also a paired no-encoder child on the same
  30
    seeds (adds 60 children x 20 s, about 20 min) so the tier difference is measured on the same seeds? The
      draft
    says no, because tier comparison is not the question; the owner may want it.
Q2. Is the 4.3(b) A_TOL rule what 8.6(d) meant? (Reviewer first; owner only if reviewers disagree.)
Q3. May the build item 2.6 go in the kept, unmerged folder d14-fix2-campaign-1120 (D-619 item 2), or a new
  one?

CLAIMS NOT VERIFIED:
V1. That the d14-nab tree has the encoder path: I READ eprop_nmnist.py, eprop_shd.py, pc_cortex_serve.py there
  and
    brain.py _model_asset in the main checkout, NOT brain.py of the d14-nab tree.
V2. That a child on e0958ec3 with the five variables set reaches perception_tier "eprop-snn" (E1b used another
    tree; the fix-row smoke used 0d7ba149). Settled only by pin check P0.
V3. ZEROTAIL wall time and peak memory with assets (7.2, 7.4); encoder-tier validity rate (3.4).
V4. That SNN_PC_CKPT does or does not matter (2.3, P5).
V5. Whether pilot children can record the final buffer (4.6).
V6. That the seed block is unused outside the D14 records and the decision file (3.1).
