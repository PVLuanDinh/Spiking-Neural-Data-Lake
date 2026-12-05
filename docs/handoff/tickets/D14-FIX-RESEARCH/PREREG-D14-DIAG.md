# D14-DIAG PREREG: one campaign over the arms of both fix proposals (owner D-538)

Draft by lane D8, 2026-11-17 (the design v4 date, ref/D14-DIAG-DESIGN.md:137). PRE-REGISTRATION TEXT
ONLY: no campaign seed has run, no data exists, and this draft adds no code. Every number below is
quoted from a file in ref/ (design = ref/D14-DIAG-DESIGN.md, gate = ref/GATE-REGISTERED-1117.json,
plus the built code ref/d14_diag.py, ref/diag_driver.py, ref/diag_stats.py, ref/diag_gate.py,
ref/online_arms.py, ref/diag_campaign.py, and the tree's ref/rpe_charge.py); the citation sits beside
each number. Three values this lane cannot produce are marked FILL- and are filled by the orchestrator
before freeze (design:99-100 lists the registered constants; the seed, the pilot validity rate and the
rpe_charge.py sha256 are not in ref/). Design section 9 supersedes sections 5 and 8 where they
conflict; where sections 4 or 3 conflict with section 9 or with the built code, the conflict is not
resolved here -- ref/LANE-REPORT.md names each one. Freeze protocol: both reviewers ack this file's
sha; every later change is an append-only dated amendment; no D14-DIAG seed runs before every check of
section 7 passes (design:79, 90, 148-150).

## 1. Question and owner words

- Owner word D-538 "Test both campaigns" (design:1, 5). Reading of record (design:5-6): the union of
  the arms of D14-FIX-PROPOSAL.md pass 1 and D14-FIX-PROPOSAL-v2.md pass 2, ONE campaign so all arms
  share seeds and the ZERO reference; seven arms (ref/d14_diag.py ARMS, seven names).
- Questions, pre-stated by the attribution table (design:46-48), with ZERO as the control that is not
  the method for every arm (design:48):
  - R0: is a content-free block of the pool's size harmful at this scale (design:53)?
  - R1: does the pool's content harm beyond its size (design:54)?
  - R2: which of RESET, COMPRESSED, SLOW-OUT is non-inferior to nothing (design:55-56)?
  - R3: is such an arm also better than nothing (design:59)?
- THE NATURE OF THE MEASUREMENT, binding on every result sentence: A MEASUREMENT -- nothing in the
  D14 stack changes, nothing lands; the P8 harm-clause ruling stays open; no consequence for D14 is
  registered (D-530 hold, D-515) (design:6-8). This campaign registers no D14 consequence of any kind.

## 2. Instrument and tree

- The instrument is ref/d14_diag.py, which loads the agreed A43 instrument
  `lanes/tickets/D14-RESERVOIR-DEFAULT/d14_acc_dir.py` BY FULL HASH and refuses any other file:
  ACC_SHA256 = "d681d91f6acca2ca803c91667de29c54c3dadc7286d719ddf8ee8ca193ff38aa"
  (ref/d14_diag.py ACC_SHA256), the file the design pins as sha12 d681d91f6acc (design:12-13). The
  loader's refusal is a SystemExit before anything runs (ref/d14_diag.py module body). A43's agreed
  functions are reused, not rewritten: endpoint, arm validity, tree identity, and the seq machinery
  where it fits (design:13-14).
- Tree: `lanes/d14-nab-e0958ec3`, head e0958ec3, detached (design:15; the pin order design:122). No
  tree source file changes; the 256-column width is kept in every arm (design:16-17).
- Hardware: CPU only; a record with cuda_visible_devices other than "-1" or device other than "cpu"
  is invalid (design:15; ref/diag_driver.py _carry_reason). The launcher hides the GPU in every child
  (ref/d14_diag.py diag_arm, CUDA_VISIBLE_DEVICES "-1").
- Ticks: 800 (design:15). Per-arm wall-time cap: the launcher stops a child at 900 s
  (ref/d14_diag.py diag_arm, timeout=900; design:100 registers the per-arm wall-time cap).
- Endpoint E = the grower's held-out accuracy, the mean of refits 11 to 20, 60 held-out rows per
  refit (design:16); a valid record must carry the registered number of refit rows, each at the
  engine's scoring split (held == min(60, n // 3), train == n - held) (ref/diag_driver.py
  _carry_reason).
- One child per arm on a throwaway home; per seed the driver order is LIVE first, then the other six
  arms (design:15, 19; ref/diag_driver.py diag_seed).
- The tree's sequential machinery is `instruments/rpe_charge.py`, REUSED UNCHANGED, loaded by path
  (design:74; ref/diag_stats.py and ref/diag_gate.py module headers). Its sha256, required by the
  design's pin order (design:122), must be pasted over the next line before freeze; this lane has no
  shell and cannot hash the file:
  - sha256 of instruments/rpe_charge.py at tree head e0958ec3: 01fdbbf589a38e6acbb0a1b7c5bf86cf82a26f08f6409e760e63d81b10d36ead (orchestrator, 2026-11-17)
- Kept out of the campaign: seed 905 (a timing run, design:17) and the unregistered seeds 901-903 of
  the alignment measurement (design:170); every pre-campaign check seed is unregistered and never
  joins the campaign's registered sequence (design:49-50, 91-92, 127).

## 3. The arms (phi = the 256 pool columns the grower receives, design:19)

Driver order per seed is LIVE first: LIVE writes the seed's phi file, which the four derived arms read
(design:20; ref/diag_driver.py diag_seed). The seven arms, exact definitions and sources:

1. LIVE: the pool's own output (design:20).
2. ZEROTAIL (named ZERO in result sentences): zeros; the reference of every comparison (design:21;
   ref/d14_diag.py arm_percept).
3. NOISE: LIVE's phi of the same seed with EACH COLUMN permuted independently over calls by
   permutations drawn from one per-seed generator, np.random.default_rng(NOISE_BASE + seed), one
   column permutation drawn per column in column order (design:22; ref/d14_diag.py derive_table, arm
   NOISE). Registered constant NOISE_BASE = 0x6E00_0011 (ref/d14_diag.py NOISE_BASE). Exact per-column
   multiset, same silent columns, no temporal and no cross-column structure (design:22). Calls beyond
   the file's length wrap: call k and call k + length give the same row (design:22; ref/d14_diag.py
   table_row with wrap=True).
4. ROWSHUF: LIVE's phi with WHOLE ROWS permuted by one seeded permutation,
   np.random.default_rng(ROWSHUF_BASE + seed).permutation(n), all columns by the same row order
   (design:23; ref/d14_diag.py derive_table, arm ROWSHUF). Registered constant ROWSHUF_BASE =
   0x6E00_0022 (ref/d14_diag.py ROWSHUF_BASE). With NOISE it separates temporal structure from
   cross-column structure (design:23). Wraps as NOISE (WRAP_ARMS below).
5. RESET: the pool rebuilt in its "reset" form with the same configuration and recording seed,
   make_pool("lsm", R_B3_WITNESS["lsm"], res.recording_seed, "reset", window=0), driven live
   (design:24; ref/d14_diag.py diag_child).
6. COMPRESSED: the first 16 columns are Q phi, with Q drawn per seed as
   np.random.default_rng(Q_BASE + seed).standard_normal((256, 16)) orthonormalized by np.linalg.qr;
   registered constants Q_BASE = 0x6E00_0033 and N_COMPRESSED = 16 (ref/d14_diag.py derive_table, arm
   COMPRESSED; Q_BASE, N_COMPRESSED). Projection j is rescaled to the mean and SD of the j-th of the
   16 LIVE columns of largest SD, np.argsort(-phi.std(axis=0), kind="stable")[:16] (design:25;
   ref/d14_diag.py derive_table); about 30 percent of LIVE columns are silent, so the first 16 by
   index would leave a seed-dependent number of constant columns (design:25-26). The other 240
   columns are zero (design:26; ref/d14_diag.py derive_table).
7. SLOWOUT (named so everywhere; result sentences say "output-integrated", design:27, 109):
   s(t) = a s(t-1) + (1 - a) phi(t) per CALL with s(0) = phi(0) (no start transient),
   a = exp(-1/8) (design:27; ref/d14_diag.py derive_table, SLOW_A = float(np.exp(-1/8))); then each
   column is rescaled to the per-column mean and SD of LIVE's phi of the same seed (design:27;
   ref/d14_diag.py derive_table).

Registered structure constants (design:22, 24-27, 99-100; ref/d14_diag.py):
- NOISE_BASE = 0x6E00_0011 -- the per-seed generator of NOISE's column permutations.
- ROWSHUF_BASE = 0x6E00_0022 -- the per-seed generator of ROWSHUF's single row permutation.
- Q_BASE = 0x6E00_0033 -- the per-seed generator of COMPRESSED's Gaussian draw.
- SLOW_A = float(np.exp(-1/8)) -- SLOWOUT's leak per call.
- N_COMPRESSED = 16 -- the columns COMPRESSED keeps; the other 240 are zero.
- WRAP_ARMS = ("NOISE", "ROWSHUF") -- the only arms that may wrap past LIVE's last call.

ONLINE, registered by the alignment result (section 7.4): COMPRESSED and SLOW-OUT run ONLINE in the
child, causally, on the arm's own pool output -- a running state for the integral -- with only the
registered constants taken from LIVE's phi file (Q, a, the per-column mean and SD vectors)
(design:131-134, 170-173; ref/online_arms.py online_percept, online_params). derive_table stays the
batch reference: on the same phi sequence the online stream must equal it bit for bit (design:133-134;
ref/online_arms.py module docstring; the v4.1 resolution, design:174-176).

Not in this campaign, named so each is on record as not tested (design:28): FROZEN, SHIFTED,
OTHERSEED, BLIND (pilot arms, other questions); SFA/LSNN units, delay taps and the top-16 principal
projection (later rows if this one points there).

## 4. Validity

- LIVE and ZEROTAIL reuse A43's own arm validity rules (ref/diag_driver.py arm_reason, dg.acc.arm_valid;
  design:16).
- The new arms (NOISE, ROWSHUF, RESET, COMPRESSED, SLOWOUT) reuse A43's generic block, re-expressed in
  ref/diag_driver.py _carry_reason: CHILD_FAILED; the registered tick count completed; the grower fed
  one pool percept per feed tick (feed_refusals 0, reservoir blocked False, faults 0, refusals 0,
  zero_tails 0, feed > 0 and equal to percept_calls); grower_tick_errors 0; the registered number of
  refit rows, each at the engine's scoring split; a CPU run.
- This campaign's own reasons (ref/diag_driver.py): a derived arm with no usable LIVE phi is
  NO-LIVE-PHI; a CHILD_FAILED record is invalid with the child's failure text.
- TABLE-MISALIGNED (ref/diag_driver.py arm_reason): COMPRESSED or SLOWOUT with calls past LIVE's last
  call -- the "beyond" count is > 0 (ref/d14_diag.py arm_percept counts them and feeds the arm zeros
  for that call) -- is TABLE-MISALIGNED, invalid, and counted in the arm's invalid rate (design:126-
  127: wrap only for NOISE and ROWSHUF, and for COMPRESSED and SLOW-OUT a call past LIVE's last call
  is invalid; ref/diag_driver.py TABLE_MISALIGNED).
- u-hash alignment flag: every arm child hashes the u row it receives at each call and writes the
  sequence hash (ref/d14_diag.py arm_percept, seq_sha); the driver compares it with LIVE's u hash of
  the same seed (ref/diag_driver.py diag_seed, _aligned). The comparison stays in every seed as an
  outcome-independent flag with an aligned-seeds sensitivity set; no exclusion (design:130-131); for
  NOISE and ROWSHUF a mismatch is printed, meaning unchanged (design:126).
- PRIMARY analysis of arm X: the seeds where X and ZEROTAIL are both valid -- the pairwise rule
  (design:62-63); ref/diag_driver.py pair_valid. An arm whose content breaks the readout cannot
  silently remove the seeds where it fails (design:62-63).
- SENSITIVITY: the all-arms-valid set (design:63).
- Invalid counts and reasons per arm are tabulated (ref/diag_campaign.py _invalid_map); a per-arm
  invalid rate above 10 percent is a finding about that arm (design:64) and it cannot be called a
  CANDIDATE fix whatever its R2 reads (design:112-113); FLAG_RATE = 0.10 and the flag reads
  "NOT A CANDIDATE" (ref/diag_campaign.py FLAG_RATE).
- WORST-CASE sensitivity, printed beside the pairwise result: seeds where X is invalid and ZEROTAIL
  valid, counted at the lowest E(X) of X's valid seeds; descriptive, no test (design:112-114;
  ref/diag_stats.py worst_case).
- Validity is assumed outcome-independent by the gate; the per-arm invalid table and the worst-case
  sensitivity of section 8 stay as its check (design:168).

## 5. The readings (R0-R3) and their alphas

Sign convention of record: d_X = E(ZERO) - E(X) per seed (design:52). No result sentence ever carries
the tree's crossing word for a crossing: a crossing = non-inferiority SHOWN, the cap = NOT SHOWN,
futility nonbinding (design:120-121); the word map in ref/diag_stats.py translates the tree's
crossing word to NONINFERIOR_SHOWN and its guard raises if the word leaks (ref/diag_stats.py
_DECISION, _no_harm).

- Margin M = 0.03 (design:61; ref/d14_diag.py MARGIN, ref/diag_stats.py MARGIN, ref/diag_gate.py
  MARGIN; gate "margin": 0.03). Derivation quoted as registered: about a quarter of the measured harm
  0.125, near A43's delta 0.035 (design:61).
- R0 SIZE ALONE: d_NOISE with its interval, read with the margin M -- is a content-free block of the
  pool's size harmful (design:53). Descriptive.
- R1 SIZE OR CONTENT: TOST at margin M on E(NOISE) - E(LIVE), each one-sided test at alpha 0.05, read
  ONCE at the final n of the primary arms, not sequential (design:54, 118-119). Inside (-M, +M) = the
  harm is size; above +M = the pool's content harms beyond its size; below -M = content helps
  (design:54). ROWSHUF is read beside it the same way, labelled descriptive (design:54, 118). A
  degenerate d reads DEGENERATE before any t, never a bare sign (ref/diag_stats.py r1_tost).
- R2 A FIX: for X in RESET, COMPRESSED, SLOWOUT (FIX_ARMS, ref/d14_diag.py FIX_ARMS): non-inferiority
  E(X) >= E(ZERO) - M, one-sided, Bonferroni over the three, 0.05 / 3 per arm (design:55-56). The
  two registered alphas (design:141-145; gate "rule_alpha": 0.013, "claimed_alpha":
  0.016666666666666666):
  - CLAIMED alpha 0.05 / 3 per fix arm: the bar every type I line must stay at or under and the
    number a result sentence reports (design:141-142; ref/d14_diag.py ARM_ALPHA,
    ref/diag_stats.py CLAIMED_ALPHA).
  - RULE alpha 0.013: the alpha handed to seq_record (design:142; ref/diag_stats.py RULE_ALPHA).
    Stricter because the discrete empirical shape inflates type I by about 0.002 over the normal
    model; 0.015 failed the empirical shape at 0.0173 (design:144).
  - A pass = a CANDIDATE fix; it still owes its own P8 debt before any landing (design:57). An arm
    stopped at the cap without passing reads "NOT SHOWN non-inferior at this scale", never "inferior"
    (design:58).
- R3 BETTER THAN NOTHING: superiority E(X) > E(ZERO), tested fixed-sequence ONLY for an arm whose R2
  read is NONINFERIOR_SHOWN, at the same split -- rule 0.013 into the test, claimed 0.05 / 3 reported
  (design:59-60, 144-145); without that pass R3 is descriptive and labelled so (design:60). The code
  refuses any R3 whose prior is not NONINFERIOR_SHOWN (ref/diag_stats.py r3_superiority) and a
  degenerate series reads DEGENERATE, never SUPERIORITY_SHOWN (ref/diag_stats.py r3_superiority).
- DEGENERATE is a third result word: a series with zero sample variance, fewer than 2 distinct
  values, or a spread within rounding noise reads DEGENERATE, never SHOWN (design:155-158;
  section 6).

## 6. The sequential design and the registered gate

R2 runs through the tree's one alpha-spending implementation, seq_record (design:74-75;
ref/rpe_charge.py seq_record, seq_decision, seq_boundaries), on the shifted per-seed values
d' = E(X) - E(ZERO) + M with claimed = M (design:75; ref/diag_stats.py arm_look). A crossing is
exactly the one-sided non-inferiority test plus the count conjunct:

- Looks: 60, 120, 180 pairwise-valid seeds per arm (design:73-75; LOOKS = (60, 120, 180) in
  ref/d14_diag.py, ref/diag_stats.py, ref/diag_gate.py; gate "looks": [60, 120, 180]). Arm X is
  evaluated when ITS pairwise-valid count reaches exactly 60, 120 or 180; seq_record refuses any
  other length (design:115-116; ref/rpe_charge.py seq_record/seq_decision; ref/diag_stats.py
  arm_look). The seed sequence is shared and every arm keeps running to the end of the campaign; a
  stopped arm is not tested again; its later numbers feed only sensitivity and R0/R1, printed as
  descriptive (design:116-117; ref/diag_campaign.py _fix_track).
- Cap: hard cap 180 pairwise-valid seeds (design:74; ref/diag_campaign.py CAP). A campaign arm ends
  only by a crossing or the cap of 180 (design:154). The loop ends when every fix arm is stopped or a
  fix arm has reached the cap (ref/diag_campaign.py campaign_state "done"); recorded seeds are never
  re-run and a torn last record line is cut so its seed is re-run (ref/diag_campaign.py campaign_loop,
  append_record, load_records).
- Count conjunct: at least ceil(k_frac x n) = ceil(n / 2) seeds with d' > 0, that is
  E(X) - E(ZERO) > -M (design:75-76); k_frac = 1/2 (ref/d14_diag.py K_FRAC, ref/diag_stats.py
  K_FRAC; ref/rpe_charge.py seq_decision k_min = ceil(k_frac x n), crossing = t past the look's
  boundary AND k >= k_min).
- Boundaries: Lan-DeMets O'Brien-Fleming-type spending per arm at the RULE alpha, the t boundary
  keeping each look's nominal p at df = n - 1 (design:73-75; ref/rpe_charge.py
  seq_boundaries); looks use t statistics with the SD re-estimated at each look (design:71).
- NO FUTILITY STOP. No sd_pre is passed, and seq_record's futility opens only with an sd_pre and only
  when its mde is at or below M (design:151-152; ref/rpe_charge.py futility_open, seq_decision;
  ref/diag_stats.py arm_look passes no sd_pre). The registered mde check (gate "futility_open_possible":
  false; gate "futility_mde": n=60 -> 0.08879744117898068, n=120 -> 0.04385228669939023) shows both
  interim mdes above M = 0.03, so no look could open (design:151-154). Design section 5's "futility is
  the reused nonbinding conditional power" is WITHDRAWN (design:153); the word appears only in the
  translation table, nonbinding (ref/diag_stats.py _DECISION).
- DEGENERATE GUARD. A look series with zero sample variance, fewer than 2 distinct values, or a spread
  within rounding noise -- sample spread at most NOISE_ULPS = 4096 units in the last place of the
  series' magnitude (ref/diag_stats.py NOISE_ULPS; design:155-157) -- would read t = +inf or near it
  in seq_record (ref/rpe_charge.py ttest returns +inf on a zero-variance positive series) and would
  read a crossing with no evidence. Such a series is recorded DEGENERATE, never SHOWN; the tree's
  rpe_charge.py is not changed -- the guard sits in the D14-DIAG statistics, before the call, at every
  look prefix and before any t of R1 and R3 (design:155-158; ref/diag_stats.py _degenerate_reason,
  arm_look, r1_tost, r3_superiority).
- Sampling basis, quoted as registered (design:68-69): power at true difference 0, margin 0.03,
  one-sided 0.0167, power 0.8, SD 0.1289 (A43's SD of E(ZERO) - E(LIVE)) gives n about
  ((2.13 + 0.84) x 0.1289 / 0.03)^2 = 163 per arm; at a true shortfall of 0.01 the effective margin is
  0.02 and n would be about 365, so the cap gives power 0.8 only for arms whose true difference is at
  or above 0. The SD of E(ZERO) - E(X) for the other arms is unknown; if it is larger the cap is NOT
  raised silently (a change needs both reviewers and is disclosed) (design:69-72).
- THE REGISTERED GATE (gate = ref/GATE-REGISTERED-1117.json; the PREREG quotes THIS file, not the
  preview, design:145-146). Settings of record: n_campaigns 50000, margin 0.03, rule_alpha 0.013,
  claimed_alpha 0.016666666666666666, looks [60, 120, 180], seed 20261117 (each gate key cited in
  place below). Run before any campaign seed, every campaign through seq_record, count conjunct
  included, a futility or cap stop counting as not shown (design:79-80).
  - Type I at true difference exactly -M, bar = the claimed alpha, three shapes (normal at SD 0.1289,
    normal at 1.5 x 0.1289, the EMPIRICAL shape of A43's 120 measured per-seed d, centred and
    resampled; design:80-82, 145): type1_normal [0.01346, 0.0005153412151186823],
    type1_normal15 [0.01328, 0.0005119304952823186], type1_empirical [0.01498,
    0.000543242111769697] (gate keys of the same names) -- each at or under the claimed bar.
  - Power at true difference 0, bar 0.8 (ref/diag_gate.py POWER_MIN = 0.8), at the measured SD and in
    the empirical shape (design:82-83): power_normal [0.80614, 0.001767927036955994],
    power_empirical [0.8085, 0.00175970309995749] (gate keys of the same names).
  - At 1.5 x SD power cannot reach 0.8 under the cap (fixed n about 367); it is counted and printed
    only, with its consequence stated before data: the cap is not raised and such an arm reads NOT
    SHOWN (design:83-84): power_normal15 [0.4334, 0.0022161427751839456] (gate key "power_normal15").
  - futility_open_possible false and futility_mde as above; "pass": true (gate keys).
  - The design's print rounding of these same numbers -- type I 0.0135, 0.0133, 0.0150, power 0.806,
    0.809, 0.433 (design:147-148) -- quotes the same file; where the rounding differs from the JSON
    the JSON is the number of record (design:145 says the PREREG quotes the file).
  - The REGISTERED gate is re-run before any campaign seed with the split constants in the gate code
    (CLAIMED_ALPHA as the bar, RULE_ALPHA into seq_record) and with the Monte-Carlo seeds pinned so
    it reproduces bit for bit (design:148-150; ref/diag_gate.py gate, SeedSequence(seed).spawn). The
    re-run must reproduce the registered lines and "pass": true; rule 0.012 fails power, 0.015 fails
    the empirical shape (design:144, 148). Any gate failure changes the design before data, and
    both reviewers ack the change (design:86). If power at the measured SD lands
    under 0.8, the pre-stated first lever is k_frac, then the alpha split, never the cap or the
    margin (design:85-86).

## 7. Pre-campaign checks that must pass before seed 1

Every check below runs before the first registered seed. The seeds used are unregistered and kept out
(design:49-50, 127-129, 170).

7.0 GATE RE-RUN. The registered gate re-run of section 6, with the split constants and pinned
Monte-Carlo seeds, reproducing bit for bit and reading "pass": true (design:148-150).

7.1 ARM DETERMINISM. Every new arm -- NOISE, ROWSHUF, RESET, COMPRESSED, SLOWOUT -- run twice on
3 unregistered seeds; identical endpoint and identical phi sequence hash required, A43's two-run LIVE
equality rule (design:91-92).

7.2 THE SIMULATED-NULL PLANTED GREEN (the ZERO-clone green of design:49 is retired: a ZERO clone gives
d' = M exactly at every seed, a degenerate series, now refused by the DEGENERATE guard, design:159-
160). In its place, pinned by the v4 review (design:159-167): a synthetic arm whose per-seed d is
drawn from the empirical shape centred at 0 must read SHOWN in at least the gate's power fraction of
pinned simulated campaigns; a draw centred at -M must read SHOWN at most at the claimed alpha. The
bars are from the registered gate, each re-run with seed 20261117 and 50,000 campaigns (design:164-
165): the green bar is the registered power_empirical line, 0.8085 (gate "power_empirical"); the type
I bar is the registered type1_empirical line, 0.01498 (gate "type1_empirical").

7.3 THE LIVE-CLONE PLANTED RED. A LIVE clone (d = d_LIVE) must never read SHOWN (design:162-163). A
planted arm returning LIVE's phi under another name reads d = d_LIVE (the unit test, design:98). The
red also runs once in the campaign on 3 seeds before the first registered seed (design:49-50).

7.4 THE ALIGNMENT FLAGS. The u-hash machinery is verified before the campaign: a planted child with a
different u sequence must be flagged (the piece-2 test, design:135; ref/diag_driver.py _aligned). The
u-hash comparison stays in every seed as an outcome-independent flag with an aligned-seeds
sensitivity set, no exclusion (design:130-131). The step (a) call-by-call comparison (the pre-pool
percept rows and the label stream over the first 200 calls, hashed and compared with LIVE for
ZEROTAIL, RESET and one derived arm on the 3 determinism seeds, design:127-129) HAS RUN, on unregistered
seeds 901-903 (7 arms, 800 ticks, run 2026-11-16): seed 901 showed NOISE, RESET and SLOW-OUT on a
different input sequence from LIVE, so step (c) is in force and COMPRESSED and SLOW-OUT run ONLINE
(design:170-173). Recorded beside it: SLOW-OUT online equals the batch table bit for bit, and COMPRESSED
differed by at most 2e-15 (summation order) before the v4.1 rebuild (design:172-173); the v4.1
resolution -- derive_table computes COMPRESSED's projection ROW BY ROW, the same per-call operation as
the online arm -- makes the batch reference and the online stream bit-for-bit equal, and the section
8(c) unit test (online stream equals derive_table on the same phi sequence, design:133-134) holds as
written (design:174-176; ref/online_arms.py docstring; ref/d14_diag.py derive_table).

7.5 UNIT TESTS (design:94-98), all owed before seed 1: each arm's phi is 256 wide and finite; NOISE
and ROWSHUF have exactly LIVE's column multiset (np.sort per column equal); the wrap (call k and
k + length give the same row); COMPRESSED has 240 zero columns and 16 columns at LIVE's per-column
mean and SD; SLOW-OUT with a = 0 returns LIVE's phi and with a = 1 returns phi(0) on every call (with
s(0) = phi(0)); RESET is bit-equal to the pool rebuilt separately; a planted arm returning LIVE's phi
under another name reads d = d_LIVE.


### 7.A Dated amendment 2026-11-17 (owner D-553 "Fresh seed (stricter)"; written BEFORE the re-count, nothing re-run yet)
- RECORD: the first simulated planted green (seed 20261117, 50,000 campaigns, PRECAMPAIGN-1117.json) FAILED AS REGISTERED
  on its power side: rate 0.8021 against the bar 0.80322 (registered power_empirical 0.8085 minus 3 x its SE 0.00176). Its
  type I side passed (0.01448 <= 0.01661). This FAIL stands in the record; it is not re-labelled.
- WHY THE BAR CHANGES (both reviewers, #13060s round): the check compares an INDEPENDENT fresh estimate with the registered
  one, so the right tolerance is on their DIFFERENCE. The old bar used only the registered SE, about 2.1 SE of the
  difference, so an identical clone fails it about 1.6 percent of the time. Reviewer t1110-reviewer ruled (a): failed, with
  this pre-stated remedy; t1110-reviewer-b ruled (b): mis-specified. The owner chose the stricter path, a FRESH draw.
- THE RULE, pre-stated: for each side, se_diff = sqrt(se_registered^2 + se_new^2).
  - POWER side: SHOWN rate at true difference 0, empirical shape; must satisfy
    rate_new >= 0.8085 - 3 x se_diff, AND rate_new >= 0.80 (the gate's own floor).
  - TYPE I side: SHOWN rate at true difference -M, empirical shape; must satisfy
    rate_new <= 0.01498 + 3 x se_diff, AND rate_new <= 0.0167 (the claimed alpha).
  - Both sides must hold.
- FRESH PINNED SEED: 20261119 (never used before; 50,000 campaigns per side, RULE_ALPHA 0.013, the same A43 empirical shape
  a43_d_empirical.npy). The re-count is run ONCE; if it fails, the campaign does not start and the failure goes to the
  owner. No further bar change is allowed.
- Pinned with this amendment: the LIVE-clone red is re-run on A43's 120 real (ZERO, LIVE) pairs at looks 60 and 120 (the
  first red read no look and is WITHDRAWN as vacuous); determinism also compares online_sha and table_sha.

## 8. Seeds, attempts and budget

- The seed sequence is shared by all seven arms -- one campaign (design:5-6). The registered seed
  sequence starts at a seed this lane must not choose, because it is not in ref/:
  - first registered seed: 4000 (orchestrator, 2026-11-17; seeds run in order 4000, 4001, ...; clear of every seed used before: A43 pilot 100-123, A43 campaign 200-338, unregistered checks 901-906).
- One attempt = one seed run through all seven arms. The attempt cap is the campaign's TOTAL attempt
  budget; seeds already recorded count against it, so a resumed run cannot push past it
  (ref/diag_campaign.py campaign_loop, max_attempts).
- The attempt cap is computed from the pilot validity rate (design:87: "with 7 arms the all-valid
  rate falls a little; the attempt cap is computed from the pilot validity rate in the PREREG"); the
  rate is not in ref/ and is measured on unregistered pilot seeds before seed 1:
  - pilot pairwise-validity rate r: 0.8633 (orchestrator, 2026-11-17: A43's measured validity, 120 valid of 139 seed rows in acc_campaign_a43.jsonl, BORROWED because the 7-arm rate is measured only on the 3-seed alignment run, 21 of 21 valid; attempt cap = ceil(1.25 x ceil(180 / 0.8633)) = 262). r is the smallest, over the three fix arms, of the
    per-seed rates at which the arm and ZEROTAIL are both valid (the pairwise rule of section 4), so
    the budget carries every fix arm to its cap.
  - Formula, the A43 limit convention -- ceil(1.25 x cap), ref/diag_campaign.py ATTEMPT_CAP -- applied
    to the attempts the cap needs at rate r:
    attempt_cap = ceil(1.25 x ceil(180 / r)).
    At r = 1 this is ceil(1.25 x 180) = 225, the shipped default (ref/diag_campaign.py ATTEMPT_CAP =
    225, "the PREREG registers the real budget").
- Cost basis, descriptive (design:88): 7 children of about 24 s, about 3 minutes per seed; about
  200 attempts, about 10 hours of CPU.
- Record discipline: one strict JSON line per seed, flushed and fsynced; a torn LAST line is ignored,
  reported and cut so its seed is re-run and no record can join onto it
  (ref/diag_campaign.py append_record, load_records, _repair_tail).

## 9. Disclosed limits

- SLOW-OUT is NOT a slower pool: the pool's leak lambda 0.9 is the top of its registered grid and
  make_pool refuses more, so a failure of SLOW-OUT says nothing about a slower pool. One constant is
  one scale. Calls are 1 tick apart except a 12 to 15 tick wait about every 25th call, so 8 calls is
  not 8 ticks (all design:27).
- COMPRESSED conflates width with content loss: a random projection keeps about 6 percent of the
  energy, so a harmful COMPRESSED reads the two conflated; the top-16 principal projection is the
  named follow-up arm and is not in this campaign (design:26). The 16 columns kept are the largest-SD
  columns because about 30 percent of LIVE columns are silent (design:25-26).
- The simulated green exercises the decision layer only -- the statistics and seq_record -- not the
  launcher, child or endpoint path; the through-instrument direction is carried by the LIVE-clone red
  and the arm-determinism runs (design:165-167).
- Validity is assumed outcome-independent by the gate; the per-arm invalid table and the worst-case
  sensitivity stay as its check (design:168).
- R1's ROWSHUF TOST is labelled descriptive (design:54, 118).
- The gate's power holds at SD 0.1289 and in the empirical shape; at 1.5 x SD power is 0.4334 (gate
  "power_normal15") and such an arm reads NOT SHOWN under the cap; the cap is not raised
  (design:83-84, 146-147).
- This campaign is a measurement: nothing lands, the P8 harm-clause ruling stays open, and no
  consequence for D14 is registered (design:6-8).

## 10. What each outcome would mean, and what it would NOT license

- R0's interval vs M: whether a content-free block of the pool's size is harmful at this scale
  (design:53). It licenses nothing beyond that reading -- it does not attribute the measured harm to
  content and does not open the P8 harm-clause ruling, which stays open (design:7).
- R1 INSIDE (-M, +M): the pool's content does not push E(NOISE) past the margin at this scale, so the
  harm is size (design:54). R1 ABOVE +M: the pool's content harms beyond its size. R1 BELOW -M:
  content helps. None of the three licenses any D14 change, any landing, or a harm-clause ruling; the
  ROWSHUF reading beside it is descriptive (design:54, 118).
- R2 NONINFERIOR_SHOWN for X: X is non-inferior to nothing at this scale, at rule alpha 0.013 under
  the registered look design. X is a CANDIDATE fix and still owes its own P8 debt before any landing
  (design:57). It does NOT license landing, a claim that X is better than LIVE, or any statement
  about a slower pool (SLOW-OUT) or content-preserving compression (COMPRESSED) beyond the arm as
  built and disclosed in section 9.
- R2 NOT SHOWN at the cap: "NOT SHOWN non-inferior at this scale", never "inferior" (design:58). It
  does NOT license calling the arm harmful; at a larger SD the cap is simply underpowered
  (design:69-72, 83-84).
- DEGENERATE: the series carries no t evidence; recorded, never SHOWN (design:155-158). It licenses
  nothing; why the series is flat is a finding about the arm, to be reported.
- An arm whose invalid rate is above 10 percent: a finding about the arm; it cannot be called a
  CANDIDATE fix whatever its R2 reads (design:64, 112-114).
- R3 SUPERIORITY_SHOWN: X is better than nothing at this scale, tested only after its own R2 pass
  (design:59-60, 144-145). It licenses no landing and no D14 consequence: nothing lands and the
  D-530 hold stands (design:6-8).
- A u-hash mismatch flag, for NOISE or ROWSHUF, is printed and changes no meaning (design:126); the
  aligned-seeds sensitivity set is descriptive (design:130-131). Neither licenses an exclusion.
- The campaign as a whole licenses, at most, a re-ranking of the candidate fixes for a future fix row
  with its own pre-registration. It does NOT: land any arm, change the D14 stack, resolve the P8
  harm-clause ruling (open), raise the cap, move M, or extend the looks -- each of those needs both
  reviewers and a dated amendment before data (design:69-72, 85-86; the campaign's nature
  design:6-8).

End of pre-registration draft. FILL- tokens: none left (filled by the orchestrator, 2026-11-17).

### 7.B Dated amendment 2026-11-17 (owner D-554 "Fresh run", D-555 "Text plus one run"; final review round, board #13080-#13085; written BEFORE either run of this section, nothing re-run yet)
Append-only. Where this section and an earlier line of this file disagree, this section is the text of record; the earlier
lines are left as written.

- B1. TYPE I CEILING (both reviewers). In 7.A, "0.0167" is the display rounding of the registered claimed alpha 0.05/3 =
  0.016666666666666666. The claimed alpha is the number of record (precampaign.py CLAIMED_ALPHA; gate "claimed_alpha"). The
  re-count's type I rate 0.01562 is under both. Nothing is re-run.
- B2. THE GREEN'S SEED (t1110-reviewer). The 7.A re-count is the run at seed 20261119 recorded in
  precampaign-1117/GREEN-RECOUNT-7A-20261119.json (sha12 668cbc144358). A planted green at any other seed is VOID as a
  7.A re-count, whatever it reads; precampaign.py only warns on another seed, so this line is the rule.
- B3. SECTION 4, THE "TABLE-MISALIGNED" BULLET, IS SUPERSEDED (both reviewers). The bullet describes a rule the built code
  does not have: it gives "beyond" > 0 to COMPRESSED and SLOWOUT, which run ONLINE on their own pool output and never count
  beyond (ref/d14_diag.py diag_child: "beyond" is 0 for an online arm). The rule of record, as the pinned driver has it
  (ref/diag_driver.py arm_reason, constant TABLE_ARM_BEYOND, reason text "CHILD-INVALID"): a table arm (NOISE, ROWSHUF)
  wraps, so its call index can never pass LIVE's last call; a NOISE or ROWSHUF record with "beyond" > 0 means the child is
  wrong, is invalid, and is counted in that arm's invalid rate. The name TABLE-MISALIGNED no longer exists in the code. The
  same reading applies to design lines 125 and 186-187 (D14-DIAG-DESIGN.md is not edited; this line governs).
- B4. DETERMINISM IS RE-RUN ON THE PINNED CODE (owner D-554). DISCLOSED: the determinism runs of 2026-11-17 00:38-00:54
  (PRECAMPAIGN-1117.json, sha12 92fa9d888116) used diag_driver.py sha12 20415968125a and an earlier precampaign.py that
  compared endpoint, phi_seq_sha and u_seq_sha only. The pinned driver 0fab4a47464e was written at 01:02, after those
  runs; the diff is the module docstring, the constant TABLE_MISALIGNED renamed TABLE_ARM_BEYOND, and its return in
  arm_reason (both reviewers read both copies: no compared value changes). online_sha and table_sha were recomputed by the
  orchestrator from the stored runs, in no record. So no determinism record exists on the pinned code. RULE: 7.1 is run
  again, once, on the pinned pair (precampaign.py 6edd8334b760, driver 0fab4a47464e), seeds 901, 902, 903, 800 ticks,
  every arm twice, comparing endpoint, phi_seq_sha, u_seq_sha, and online_sha / table_sha where the arm carries them
  (precampaign.py determinism, COMPARE_FIELDS, EXTRA_COMPARE_FIELDS). Command:
  `python precampaign-7B/run_7b.py det precampaign-7B/DETERMINISM-7B.json`. It calls precampaign.determinism exactly as
  precampaign.main does and runs neither the red nor the green. PASS = determinism "pass" true AND the code manifest
  (sha256 of precampaign.py and every file under lanes/fcc-d9-1117/ref) equal before and after the run. A FAIL is
  recorded as failed, the campaign does not start, and it goes to the owner. The 00:54 record stays as it is.
- B5. 7.3 AND THE THIRD BULLET OF SECTION 9 ARE SUPERSEDED ON THE THROUGH-INSTRUMENT DIRECTION (both reviewers; owner D-555).
  FACTS: the red of record reads A43's 120 real valid (ZERO, LIVE) pairs at looks 60 and 120 (7.A; RED-A43-120.json,
  sha12 e29eb2f8fd1f). It does not pass through the 7-arm child or driver. A 3-seed walk reads no look and can never be a
  red; 7.3's sentence "The red also runs once in the campaign on 3 seeds" is withdrawn. Section 9's "the through-
  instrument direction is carried by the LIVE-clone red" is false as written. Also DISCLOSED: 7.5's last unit test (a
  planted arm returning LIVE's phi under another name reads d = d_LIVE) is not among the built tests.
  THE REPLACEMENT CHECK, pre-stated, run ONCE: THE PLANTED LIVE-PHI ARM THROUGH THE REAL LAUNCHER.
  - What runs: on unregistered seed 907 (never used; 901-906 are used), 800 ticks: (1) diag_driver.diag_seed runs all
    seven arms and writes LIVE's phi file; (2) d14_diag.diag_arm is launched as the arm NOISE with LIVE's own phi file
    given as its table. The launcher refuses any arm name outside ARMS, so "another name" is NOISE: a real child, the real
    percept swap, the real endpoint path, fed LIVE's phi row by row.
  - PASS, all of: the planted record is valid (arm_reason None) and LIVE is valid; its endpoint equals LIVE's endpoint
    exactly (so d_planted = d_LIVE for any ZEROTAIL); its u_seq_sha equals LIVE's; its u_calls equals the number of rows
    of LIVE's phi (NOISE wraps silently, so the endpoint alone is not enough); "beyond" is 0; its table_sha equals the
    sha of LIVE's phi file; AND THE REACHABLE RED: the same seed's real NOISE record (the permuted table, from step 1)
    has an endpoint different from LIVE's. The code manifest must be equal before and after.
  - Command: `python precampaign-7B/run_7b.py planted precampaign-7B/PLANTED-907.json 907 800` (run_7b.py sha12
    dc14b91adc8b; it calls only pinned functions).
  - WHAT IT SHOWS AND DOES NOT: one seed reads no look. It shows only that a clone of LIVE's content reads LIVE's
    endpoint through launcher, child and endpoint. "A LIVE clone never reads SHOWN" still rests on the A43 red. LIVE is
    exempt from 7.1, so a mismatch is ambiguous between the instrument and LIVE's own repeatability: on any failed
    check the script runs LIVE a second time on seed 907 and records whether its endpoint repeats.
  - A FAIL is recorded FAILED AS REGISTERED, the campaign does not start, and it goes to the owner. No second seed, no
    changed criterion. A 100-tick smoke on seed 906 (already used, unregistered) may precede it to prove the script
    runs; the smoke is not the check and its result is recorded beside it.
  - Section 8's used-seed list gains 907: unregistered checks 901-907.
- B6. CODE PINS OF RECORD (this file carried none for the built code). The campaign imports exactly these, and its runner
  re-hashes them before seed 1 (sha12 of sha256):
  d14_diag.py b9d5b6af7ec6; diag_driver.py 0fab4a47464e; online_arms.py 2d2f3df8f43b; diag_stats.py cbed4c00524c;
  diag_gate.py 9063041cbac2; diag_campaign.py 7f30419a3cb1; rpe_charge.py 01fdbbf589a3; d14_acc_dir.py d681d91f6acc;
  precampaign.py 6edd8334b760; GATE-REGISTERED-1117.json b6bd4497487c; brain tree lanes/d14-nab-e0958ec3 at e0958ec3,
  clean. A changed byte in any of them before or during the campaign voids the seeds run on it.
  DISCLOSED: lanes/fcc-d9-1117/ref holds design v4.1 (633c1cb068c7), not v4.2 (2d7f50b6f195); it is a document, read by
  no code.
- B7. FOLD OF THE FD REVIEW (both reviewers AGREE WITH CONDITIONS on 7.B and run_7b.py dc14b91adc8b, 2026-11-17, before any
  run; the one condition, from both: a failed LIVE child leaves no phi file, and the script would crash without writing
  the FAILED record B5 requires). run_7b.py is now sha12 ce83e1c4f609: the phi load is guarded, the two checks that read phi are
  false when it is missing, and the load error is stored in the record. Nothing else changed; nothing has run. This
  fold is re-read by both reviewers together with the run records.
- B8. RESULTS OF B4 AND B5 (2026-11-17, run ONCE each under HEAVY-RUN.lock, board #13094 START / #13095 END; written
  after the runs, changing no rule above).
  - SMOKE (not the check): seed 906, 100 ticks, precampaign-7B/SMOKE-906-100.json sha12 5127c6417f08. The script ran; no
    arm has an endpoint at 100 ticks, so its "pass" is false as expected; u_calls 49 = phi rows 49; manifest unchanged.
  - B4 DETERMINISM ON THE PINNED CODE: PASS. precampaign-7B/DETERMINISM-7B.json sha12 cd2d90ded67a. Seeds 901, 902, 903,
    800 ticks, each arm twice (854 s): NOISE, ROWSHUF, RESET, COMPRESSED, SLOWOUT equal on endpoint, phi_seq_sha and
    u_seq_sha in all 3 seeds; online_sha equal for COMPRESSED and SLOWOUT; table_sha equal for NOISE and ROWSHUF. Code
    manifest (15 files: precampaign.py 6edd8334b760 and every file under ref, driver 0fab4a47464e) equal before and after.
    The record's own limit stands: this shows repeatability, not validity or correctness, and LIVE / ZEROTAIL are exempt
    (A43's two-run LIVE equality carries LIVE).
  - B5 PLANTED LIVE-PHI ARM THROUGH THE REAL LAUNCHER: PASS. precampaign-7B/PLANTED-907.json sha12 844776e1e160. Seed 907,
    800 ticks (163 s). LIVE endpoint 0.5516666680574417; the NOISE child fed LIVE's phi: 0.5516666680574417 (equal); the
    real permuted NOISE: 0.6299999982118607 (different: the red is reachable and fired). u_seq_sha equal; u_calls 392 =
    phi rows 392; beyond 0; table_sha = the sha of LIVE's phi; both records valid; manifest equal before and after. The
    second-LIVE diagnostic did not run (it runs only on a failed check).
  - Run script as run: run_7b.py ce83e1c4f609 (B7). Not covered by the manifest: the brain tree (B6 pins it at e0958ec3,
    clean when read at 14:36) and run_7b.py itself.
  - Every pre-campaign check of section 7, as amended by 7.A and 7.B, has now passed on the pinned code: 7.0 the
    registered gate; 7.1 determinism (B4); 7.2 the green (7.A, seed 20261119); 7.3 the red on A43's 120 pairs (7.A) with
    the through-instrument direction carried by B5; 7.4; and 7.5's unit tests EXCEPT its last one, whose launcher-level
    form is B5 (B5 disclosed that no unit test of it was built).
- B9. DISCLOSED AFTER B8, FOUND BY THE ORCHESTRATOR WHILE RE-RUNNING THE UNIT TESTS ON THE PINNED CODE (2026-11-17 15:2x):
  - Re-run on the pinned modules: tickets/D14-FIX-RESEARCH test_d14_diag.py + test_diag_driver.py + test_online_arms.py 47
    passed; lanes/fcc-d9-1117 test_precampaign.py 36 passed; lanes/fcc-d4-1116 test_diag_stats.py 18 passed;
    lanes/fcc-d5-1116 test_diag_gate.py 8 passed.
  - THE CAMPAIGN LOOP'S TESTS ARE NOT GREEN ON THE PINNED MODULES. lanes/fcc-d7-1116/test_diag_campaign.py (f289254a1881)
    cannot be collected in its own lane folder (its ref copies are old: d14_diag af867c67536f, diag_driver 6b3b226d2659,
    diag_stats a2314dd827ff, and no D14-RESERVOIR-DEFAULT). Run against a scratch copy of the pinned ref tree it reads 6
    passed, 2 FAILED: test_a_stopped_arm_is_never_retested and test_the_loop_stops_at_done expect NONINFERIOR_SHOWN and
    read DEGENERATE, because their fake endpoints are constant series and the pinned diag_stats.py cbed4c00524c screens a
    zero-variance series as DEGENERATE (the round-4 guard, added after the loop was built). The "8/8" on record for
    diag_campaign.py 7f30419a3cb1 was measured against the older diag_stats.
  - The orchestrator's reading, NOT yet reviewed: the two failures are stale test data, not a loop defect; the loop
    stops an arm on any decision other than CONTINUE (_fix_track), so a DEGENERATE look stops that arm for the rest of
    the campaign, which is what section 10 says of DEGENERATE (recorded, never SHOWN) but is nowhere stated as a STOP.
  - RULE: no campaign seed runs until (a) test_diag_campaign.py is green on the pinned modules with non-constant fake
    series, by a reviewed change, and (b) both reviewers have ruled whether "DEGENERATE at a look stops the arm" is the
    registered behaviour or needs its own line here. If diag_campaign.py itself must change, B6's pin for it changes by
    a dated line and both reviewers re-read it. This does not touch any rule, bar, seed or alpha above.
- B10. DATED AMENDMENT 2026-11-17, written 2026-11-18 00:3x (owner D-557 "Register the stop"; both reviewers, closing round FE,
  per B9(b); BEFORE any campaign seed, no campaign data exists). A DEGENERATE look is a registered STOP: the arm is never
  tested again; its later seeds feed only sensitivity and R0/R1; it can never read SHOWN. If every fix arm has stopped,
  whether by a crossing or by DEGENERATE, the loop is done (ref/diag_campaign.py _fix_track, campaign_state "done"). This
  amends section 6's "A campaign arm ends only by a crossing or the cap of 180". WHY IT CHANGES NO OUTCOME (t1110-reviewer):
  arm_look screens every look prefix, so a prefix that is degenerate at one look is re-screened unchanged at every later
  look. No bar, seed, alpha, look or code change; B6's pin for diag_campaign.py 7f30419a3cb1 stands.
- B11. RECORDS NAMED AFTER THE CLOSING ROUND (both reviewers' conditions on B8 and B9; no rule changes).
  - 7.0 GATE RE-RUN: B8's last bullet claimed 7.0 with no re-run record (both reviewers). Re-run 2026-11-17 by the
    orchestrator on the pinned ref/diag_gate.py 9063041cbac2: gate(0.1289, a43_d_empirical.npy, 50000, seed 20261117)
    equals GATE-REGISTERED-1117.json b6bd4497487c on every key, bit for bit, "pass": true (32 s). Record:
    precampaign-7B/GATE-RERUN-7_0.json sha12 1974ce30441a.
  - B8's "(854 s)" and "(163 s)" are the orchestrator's stopwatch output of the run command; neither is a field of the
    two JSON records (both reviewers).
  - B9(a) MET, pending both reviewers' read: lanes/fcc-d7-1116/test_diag_campaign.py is now sha12 b72b8825bca9 (Vibe lane
    D7 round 3, then the formatter; the old file is kept as .f289254a1881). The two crossing fixtures are non-constant
    series; one new test pins B10 (a constant series reads DEGENERATE at look 60, stops, is never retested, and all-
    DEGENERATE reads done). Orchestrator run against a scratch copy of the pinned ref tree (diag_stats cbed4c00524c,
    d14_diag b9d5b6af7ec6, diag_driver 0fab4a47464e; diag_campaign.py 7f30419a3cb1 byte-unchanged): 9 passed; ruff check
    and format clean. DISCLOSED: the lane folder's own ref copies are still the old ones, so the test collects only
    against the pinned tree; the campaign must be launched from a tree whose files match B6.
  - B9(b) MET by B10.

### 7.C Dated amendment 2026-11-18 (owner D-560, D-561, D-563, D-564, D-565; both reviewers' rulings FG and debate FH, board #13106-#13111; the EGM review of this file, egm-review-1117/consolidated_review_report.md items C1-C13; written BEFORE any campaign seed, no campaign data exists)
Append-only. Where this section and an earlier line of this file disagree, this section is the text of record. It fixes rules the
earlier text left open or stated two ways. No bar, margin, alpha, look, seed or attempt cap of sections 5, 6 and 8 changes.

- C1. WHEN THE CAMPAIGN ENDS (owner D-560 "Each arm to its own 180", D-565; both reviewers after debate). Supersedes section 6's
  "The loop ends when every fix arm is stopped or a fix arm has reached the cap" and B10's "done" sentence. The campaign runs
  the shared seed order until BOTH of these hold, or the attempt cap 262 is spent, whichever is first:
  (i) every fix arm (RESET, COMPRESSED, SLOWOUT) has stopped: a crossing, DEGENERATE (B10), or its OWN look 180 read without
      a crossing (arm_look reads NOT_SHOWN there). A fix arm's count reaching 180 never ends the campaign for another arm;
  (ii) the number of seeds on which NOISE and LIVE are both valid is 180.
  The end depends only on pair COUNTS and the attempt count, never on any reading. No stopped arm is tested again
  (diag_campaign._fix_track). The cap is not raised. WHY (ii): R1 is a pre-stated question; if all three fix arms crossed at
  look 60, R1 would hold about 60 pairs, where its mde (about 0.041) is above M (POLICIES P1 amendment items 1 and 3).
- C2. A FIX ARM THAT ENDS WITHOUT A CROSSING (POLICIES P1 amendment item 2, P8 amendment item 4; both reviewers: "NOT SHOWN"
  alone is a policy violation). The analysis prints, for such an arm, its n, its measured SD of d' and
  mde(n) = (2.2262 + 0.8416) x SD / sqrt(n)   (one-sided rule alpha 0.013, power 0.8, normal quantiles), and reads:
  (a) at its own look 180: "X NOT SHOWN non-inferior at this scale (cap), n = 180, mde = ..."; the reading stands only if
      mde <= M = 0.03; if mde > M it reads "INCONCLUSIVE (underpowered at the cap)" beside it. Never "inferior";
  (b) attempt cap spent below 180 pairs: "X: ATTEMPT CAP SPENT at n = ..., last look read ..., mde = ..."; it reads
      INCONCLUSIVE unless mde <= M; it licenses no null.
  This mde is NOT the tree's seq_record "mde" field nor the gate's futility_mde; those are other quantities.
- C3. R1 (both reviewers; diag_stats.r1_tost is unchanged, margin 0.03, alpha 0.05 a side). Seed set: the seeds on which
  NOISE and LIVE are both valid, all of them, read ONCE at the campaign's end (C1). The analysis reads the function's own two
  p-values and registers these words, in this order of test:
  DEGENERATE (the guard); "R1 INSIDE" iff p_below < 0.05 and p_above < 0.05 (the harm is size); "R1 ABOVE" iff
  p_below < 0.05 <= p_above; "R1 BELOW" iff p_above < 0.05 <= p_below; "R1 INCONCLUSIVE" iff both >= 0.05. The function's
  own fall-back word by the SIGN of the mean is never carried into a result sentence. Printed with every R1 reading: n,
  mean, SD, both p-values, and mde = (1.6449 + 0.8416) x SD / sqrt(n). n_R1 = 115 = ceil(((1.6449 + 0.8416) x 0.1289 /
  0.03)^2), where 0.1289 is the BORROWED SD of E(ZERO) - E(LIVE); the SD of E(NOISE) - E(LIVE) is unknown before data.
  If n < 115 the reading carries the label UNDERPOWERED and an INSIDE is not quoted as "size, not content". The ROWSHUF
  reading is the same computation on the seeds where ROWSHUF and LIVE are both valid, labelled descriptive.
  (The "about 160" in the EGM report and in the orchestrator's questions was R2's target, the wrong test.)
- C4. R0 (both reviewers). d_NOISE = E(ZERO) - E(NOISE) on the seeds where NOISE and ZEROTAIL are both valid, read ONCE at the
  campaign's end; the two-sided 90 percent t interval. "R0 SIZE-ALONE HARM SHOWN at this scale" iff the lower end > +M;
  "R0 SIZE-ALONE HARM NOT SHOWN at this scale" iff the upper end < +M; "R0 INCONCLUSIVE" iff the interval contains +M.
  n and the interval are printed. Descriptive and ungated: quotable only as this reading at this scale; never as
  attributing A43's harm to content, as evidence on a fix arm, as a type-I-controlled claim, or as opening the P8 harm clause.
- C5. R3 (both reviewers; diag_stats.r3_superiority unchanged). Tested ONCE, on the prefix of the look at which that arm's
  R2 crossed: r3_superiority(e_x[:look], e_zero[:look], "NONINFERIOR_SHOWN"). Never on later pairs, never repeated. Words:
  SUPERIORITY_SHOWN (p < 0.013), SUPERIORITY_NOT_SHOWN (reported with n; at n < 163 it is uninformative, not evidence of
  equality), DEGENERATE.
  R3's OWN GATE LINE (owner D-563 "Add the gate line"; a seventh pre-campaign check, run ONCE before the freeze): for each
  n in (60, 120, 180), 50,000 series of n values drawn from the A43 empirical shape (a43_d_empirical.npy) centred at 0, the
  one-sided t test of mean > 0 at 0.013; PASS iff the SHOWN rate at every n is at or under the claimed alpha 0.05/3. Pinned
  seed 20261120 (never used). A FAIL is recorded FAILED AS REGISTERED and goes to the owner; no second seed. DISCLOSED: this
  is R3's unconditional rate; R3 is only ever read after an R2 crossing, so the joint rate is also bounded by R2's gated one.
- C6. THE INVALID FLAG (both reviewers; diag_campaign._invalid_map). Rate of arm X = (seed records in which X's OWN record
  is invalid or missing; a DRIVER_ERROR record counts once for every arm) / (all seed records of the campaign). Read ONCE,
  at the campaign's end (C1), for the label NOT A CANDIDATE; the loop's recomputation during the run is operational only. A
  flag at the end removes the CANDIDATE label whatever the arm's R2 read, and never re-opens or re-tests the arm.
  DISCLOSED: this own-arm rate is not the pairwise rate; r = 0.8633 implies 13.7 percent pairwise-invalid.
- C7. SENSITIVITY SETS (both reviewers). The worst-case, all-valid and aligned-seeds sets never change a primary reading. A
  disagreement is printed beside the primary reading and no sentence may call the arm a candidate without it. None
  licenses an exclusion. All are read once at the campaign's end.
- C8. DISCLOSED LIMITS ADDED TO SECTION 9 (both reviewers confirm each).
  (a) NOISE_BASE 0x6E000011, ROWSHUF_BASE 0x6E000022 and Q_BASE 0x6E000033 are 17 apart and each is used as
      default_rng(BASE + seed), so one arm at seed s shares its generator integer with another arm at seed s +/- 17. The
      stream is applied to a different phi and a different draw shape; the effect is expected negligible and is NOT tested.
      The constants stay: changing them would void the pinned checks. R0 and R1 sentences carry this limit.
  (b) The red of record (A43's 120 pairs) covers looks 60 and 120 only; with d_LIVE about 0.125 against M 0.03 it can fail
      only through a sign error. Look 180 and boundary behaviour rest on the simulated green and the registered gate.
  (c) ATTEMPT CAP (owner D-564 "Register the borrowed rate"): r = 0.8633 is A43's LIVE / ZEROTAIL validity (120 of 139). It
      does NOT meet section 8's own definition (the smallest fix-arm pairwise rate, measured on pilot seeds); no pilot is
      run. The cap stays 262. If it is spent first, C2(b) and C3's UNDERPOWERED label are the registered readings.
  (d) R0, R1, R2 and R3 are each their own family; no adjustment across them. No ranking among arms is registered: two
      arms that pass are reported as an unordered set.
  (e) Result sentences state alpha one way: "at rule alpha 0.013 (claimed bar 0.05/3)".
- C9. CORRECTIONS OF EARLIER LINES.
  (a) B6 said "its runner re-hashes them before seed 1". No runner existed when that was written (EGM C8). Owner D-561: a
      runner and a final-analysis program are built and reviewed before the freeze. The runner must: refuse to start unless
      every B6 file matches its pin and the brain tree is at e0958ec3 and clean; re-hash them before EVERY seed and on every
      resume and write the manifest into each seed's record; halt to the owner on any difference (the seeds run on changed
      bytes are VOID); pass the attempt cap 262 explicitly (diag_campaign's shipped default is 225); run seeds 4000, 4001,
      ... in order; hold HEAVY-RUN.lock per seed, never across seeds; write only to its own record file.
  (b) diag_campaign.py's pin 7f30419a3cb1 in B6 is SUPERSEDED when C1 is built; the new sha12, and the sha12 of the runner,
      the analysis program, the R3 gate record and test_diag_campaign.py, are registered in the FREEZE RECORD below.
  (c) B5 REPLACES 7.5's last unit test (a planted arm returning LIVE's phi under another name): "every check of section 7
      passes" is read with that replacement, with 7.2 and 7.3 as amended by 7.A, and with C5's gate line added.
  (d) 7.2's numbers of record (GREEN-RECOUNT-7A-20261119.json 668cbc144358): power rate 0.80458 against the bar
      0.8010052965870557 and the floor 0.80; type I rate 0.01562 against the bar 0.0173088818638995 and the ceiling
      0.05/3. 7.2's own bars (0.8085, 0.01498) are superseded by 7.A and B1.
  (e) B10's reason, made exact: diag_stats.arm_look screens the look prefixes in order and returns DEGENERATE at the FIRST
      degenerate prefix, so a degenerate first look is DEGENERATE at every later look whatever the later seeds are.
  (f) Marked here because the file is append-only: section 4's TABLE-MISALIGNED bullet is superseded by B3; the header's "Draft", "FILL-" and "End of pre-registration draft" lines describe
      the file before 7.A; "design:N" cites are provenance, and this file is the text of record where they differ; the
      header's "design section 9 supersedes sections 5 and 8" should read "2, 3, 4, 5 and 8" (design line 137).
  (g) A u-hash mismatch on any arm, RESET included, changes nothing in R2; it is printed beside the aligned-seeds set.
- C10. WHAT THE EARLIER RECORDS STILL COVER. The determinism (B4), planted-arm (B5), gate re-run (B11), green (7.A) and red
  (7.A) checks import neither diag_campaign.py nor the runner nor the analysis program (checked by text search, with
  diag_stats as the firing control), so C1's loop change does not touch them and none is re-run.
- C11. NOT YET TRUE WHEN THIS LINE WAS WRITTEN: C1's loop change, the runner, the analysis program and C5's gate run are
  not built. No campaign seed runs, and this file is not frozen, until the FREEZE RECORD names their shas and both
  reviewers' acks.

### 7.D Dated amendment 2026-11-18 (both reviewers' conditions in the pre-freeze round FI-1 / FI-2, board #13127-#13133; owner D-561; BEFORE any campaign seed and before the R3 gate's one run; append-only, no bar, margin, alpha, look, seed or cap changes)
- D1. "NO READING" (both reviewers). A reading whose own both-valid seed set holds fewer than 2 pairs has no registered t. The
  analysis prints exactly "NO READING: n = <n> pairs (fewer than 2)" and no numbers; it licenses nothing. This applies to
  R0, R1 and the descriptive ROWSHUF reading. A fix arm with no look read stays with C2(b).
- D2. C1, MADE EXACT (t1110-reviewer-b). C1's bullet (i) governs "done" and DOES depend on the fix arms' registered readings (a
  crossing or DEGENERATE stops an arm, as sections 5-6 and B10 register). C1's sentence "The end depends only on pair COUNTS
  and the attempt count, never on any reading" attaches to rule (ii), the continuation for R1, and to the attempt cap: the
  continuation never stops on an R1, R0 or sensitivity reading.
- D3. C2(a) AND SECTION 9. Section 9's "such an arm reads NOT SHOWN under the cap" is read with C2(a): the word is printed
  with n, SD and mde, and reads INCONCLUSIVE beside it when mde > M (7.C's header names 7.C the text of record).
- D4. R0's WORDS, a case stated. t1110-reviewer's FG ruling had a fourth descriptive R0 word (upper end < -M: "NOISE ABOVE
  ZERO"). C4 registers three words; in that case R0 reads "R0 SIZE-ALONE HARM NOT SHOWN at this scale", which is true, and
  the printed interval shows the sign. A constant or rounding-noise d reads DEGENERATE for R0 and R1 (section 5's third word).
- D5. THE RUNNER'S PIN SCOPE (t1110-reviewer-b). C9(a)'s "every B6 file" is read as: every file the CAMPAIGN imports or
  reads, which are the runner's PINS entries. precampaign.py 6edd8334b760 is a B6 pin of the PRE-campaign checks; the
  campaign, the runner and the analysis import none of it, so the runner does not hash it. The runner's own file is not in
  its own PINS (it would be self-referential): its sha256 is written into every seed's manifest, and the analysis program
  prints a CODE MANIFEST check (one manifest across all records, the runner's sha12 against the FREEZE RECORD's).
- D6. A DRIVER-ERROR SEED'S RECORD carries the manifest too (both reviewers): the runner turns a driver exception into the
  loop's driver-error record itself and annotates it, so no record is written without the bytes it ran on.
- D7. THE LOCK (both reviewers accept; disclosed). If another run holds HEAVY-RUN.lock when a seed is about to start, the
  campaign HALTS (exit 3) rather than waits; a restart resumes from the record file. After a hard kill of the runner the
  lock directory may be left behind; removing it is a manual act of the owner, never automatic.
- D8. BYTES CHANGED DURING A SEED are past that seed's pre-seed hash: the next seed's check halts the campaign, and the seed
  that ran while they changed is VOID by C9(a) even though its record was appended (its manifest shows the pre-seed bytes).
- D9. AN UNENDED RECORD FILE. The analysis prints C2(b)'s words for any fix arm that is not stopped. When the file shows the
  campaign neither done nor at 262 attempts, every reading is INTERIM and is not a registered reading; the analysis says so
  in its END FACTS. A registered reading exists only for a campaign that ended by C1 or by the attempt cap.
- D10. C1(ii)'s COUNT AND R1's PAIRS (both reviewers). The loop's count of seeds on which NOISE and LIVE are both valid governs
  C1(ii). If such a seed's endpoint is unreadable, R1 is computed on the readable pairs and the analysis prints the seed as a
  PROBLEM with both numbers. Valid driver records carry endpoints, so the two are expected equal.
- D11. C5's R3 line, wording kept: a SUPERIORITY_NOT_SHOWN at n < 163 is printed with "uninformative, not evidence of equality".
- D12. THE R3 GATE's RECORD (both reviewers, before its one run): it is the registered run only at seed 20261120, 50,000
  series per n and the shape file a43_d_empirical.npy beside the program; the record names the draw path that ran.

### 7.E FREEZE RECORD, 2026-11-18 (the last block of this file; C11 and C9(b) require it; written BEFORE any campaign seed)
- E1. THE TEXT OF RECORD is this whole file. Amendments in force: 7.A; 7.B (B1-B11); 7.C (C1-C11); 7.D (D1-D12); 7.E. A later
  amendment wins over an earlier line it contradicts. Supersessions, in one place: B3 over section 4's TABLE-MISALIGNED
  bullet and design lines 125, 186-187; 7.A and B1 over 7.2's bars; B5 over 7.3's "once in the campaign on 3 seeds", section
  9's third bullet and 7.5's last unit test; B10, then C1 and D2, over section 6's "ends only by a crossing or the cap of 180"
  and "the loop ends when ... a fix arm has reached the cap"; C2 and D3 over a bare "NOT SHOWN"; C3 over r1_tost's sign
  fall-back; C9(a) and D5 over B6's runner sentence; C9(b) and this block over B6's pin of diag_campaign.py and B11's test sha.
- E2. CODE OF RECORD: the folder lanes\d14-diag-campaign-1118 (sha12 of sha256; the runner re-checks its PINS before every seed):
  the campaign loop diag_campaign.py 9aae47ac048d (C1; it replaces 7f30419a3cb1);
  the runner run_campaign.py c58d68df500b; the final-analysis program diag_analysis.py 37ce7e2259d4;
  the R3 gate r3_gate.py b6fe931bb690;
  unchanged pins, read by the runner: ref\d14_diag.py b9d5b6af7ec6; ref\diag_driver.py 0fab4a47464e; ref\online_arms.py
  2d2f3df8f43b; ref\diag_stats.py cbed4c00524c; ref\diag_gate.py 9063041cbac2; ref\rpe_charge.py 01fdbbf589a3;
  ref\D14-RESERVOIR-DEFAULT\d14_acc_dir.py d681d91f6acc; ref\ref\d14_diag.py b9d5b6af7ec6; ref\ref\online_arms.py
  2d2f3df8f43b; ref\ref\rpe_charge.py 01fdbbf589a3; ref\GATE-REGISTERED-1117.json b6bd4497487c; brain tree
  lanes\d14-nab-e0958ec3 at e0958ec3, clean;
  tests (not pinned by the runner; registered here so they cannot drift unseen): test_diag_campaign.py a9c269014a8b (15);
  test_run_campaign.py 7bc4e9c1e9ad (12); test_diag_analysis.py 894520c0f6f6 (39); test_r3_gate.py af06688f2868 (10).
  Orchestrator runs on these bytes, 2026-11-18: 76 passed; ruff check and ruff format clean; `run_campaign.py --dry-run`
  clean (every pin matches, tree at e0958ec3 clean); six of the loop's new tests and the rewritten done test fail on the old
  loop 7f30419a3cb1 (7 of 15).
- E3. CHECKS ADDED SINCE B8, each run once:
  - C5's R3 GATE LINE: PASS. precampaign-7C\R3-GATE-20261120.json sha12 57a8b2c366da; seed 20261120, 50,000 series per n,
    draw path diag_gate.draw, registered true. SHOWN rates: n 60: 0.01454 (se 0.00054); n 120: 0.01546 (se 0.00055);
    n 180: 0.01418 (se 0.00053); bar 0.05/3 = 0.016667. DISCLOSED: every rate is above the nominal 0.013 the test runs at
    (the empirical shape is not normal) and under the claimed bar; the nearest, n 120, is about 2.2 se under it.
  - RUNNER SMOKE on a real brain, NOT the campaign and no registered seed: unregistered seed 908, 100 ticks, the final
    runner's guarded launcher and the loop, scratch records (lanes\d14-diag-campaign-1118\smoke-908c): all 7 arms ran; every
    arm invalid only for "ticks: 100 completed, 800 registered"; the record carries manifest, tree_head e0958ec3 and
    versions; the lock was taken and released; the analysis program read the record without error and its CODE MANIFEST
    check reads "one manifest across all 1 records" against runner c58d68df500b. Seed 908 joins section 8's used list:
    unregistered checks 901-908. Two earlier smoke folders are kept (smoke-908: the smoke script skipped the work-folder
    mkdir; smoke-908b: an earlier runner, which the manifest check correctly reports as a mismatch).
- E4. EVERY PRE-CAMPAIGN CHECK, with its record: 7.0 GATE-RERUN-7_0.json 1974ce30441a; 7.1 DETERMINISM-7B.json cd2d90ded67a;
  7.2 GREEN-RECOUNT-7A-20261119.json 668cbc144358; 7.3 RED-A43-120.json e29eb2f8fd1f with the through-instrument direction
  in PLANTED-907.json 844776e1e160; 7.4 as recorded in 7.4; 7.5's unit tests (47 + 36 + 18 + 8 passed, B9) with its last
  test replaced by B5; C5's gate line R3-GATE-20261120.json 57a8b2c366da. None of the earlier records imports the loop, the
  runner or the analysis program (C10).
- E5. HOW THE CAMPAIGN IS LAUNCHED, and only on the owner's word in the orchestrator's chat: from lanes\d14-diag-campaign-1118,
  `python run_campaign.py --records <campaign folder>\D14-DIAG-RECORDS.jsonl --work <campaign folder>\work`, once; a halt
  (exit 3) or an interruption is resumed with the same command and the same record file. Its readings are produced once,
  after it ends by C1 or by the attempt cap, by `python diag_analysis.py --records <that file> --expect-runner c58d68df500b`.
  An outcome that misses a registered bar is recorded as it reads; no rule above is re-tuned after seed 4000 has run.
- E6. REVIEW STATE WHEN THIS BLOCK WAS WRITTEN. Acked by both reviewers: B1-B9 (rounds FA-FE), B10 and B11 (round FI-1), the
  text of 7.C and the loop, runner, analysis program and R3 gate as reviewed in FI-1 / FI-2, each AGREE WITH CONDITIONS.
  NOT yet re-read by them: the folds of those conditions, which are 7.D, this block, and the code changes from the reviewed
  shas (runner 81c70d6a3bfa -> c58d68df500b; analysis 3549adf256d2 -> 37ce7e2259d4; R3 gate 24878ec521c0 -> b6fe931bb690)
  and the R3 gate's record.
- E7. GO / NO-GO. This file is FROZEN when both reviewers ack the sha256 of the file that ends with this block; the frozen
  sha12 is recorded in tickets\D14-FIX-RESEARCH\FREEZE.txt, on the board, in a decision row and in the handoff log, not here
  (a file cannot carry its own hash). After that, NO campaign seed runs until the owner says so in the orchestrator's chat.
  Until both acks exist the answer is NO-GO.
