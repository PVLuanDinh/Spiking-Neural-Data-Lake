# PREREG-D14-ENCODER-CAMPAIGN r2 (DRAFT r2, UNREVIEWED, NOT FROZEN; NOTHING IS RUN FROM IT)

STATUS: DRAFT r2, UNREVIEWED, NOT FROZEN. Supersedes r1 (sha 8280219ebf8e). Written 2026-11-27 by a Sonnet drafting lane (SNDL, D-671)
that ran no code and computed no number: every figure is taken from the files named. It folds the owner-ordered debate verdict
(DEBATE-VERDICT-opus.md, D-670, hash 5dc92cf237c3) into r1. Tags: READ (file:line or file section), DERIVED (arithmetic shown from
READ numbers), HYPOTHESIS. Numbers marked OWED are to be computed by the orchestrator (with code) and fixed before freeze. This
file edits nothing and licenses nothing until frozen and reviewed.
Sources READ: PREREG-D14-ENCODER-CAMPAIGN.r1.md; DEBATE-VERDICT-opus.md (BINDING, sections 1-4 and 8); DEBATE-TABLE.md;
DEBATE-TABLE-2.md; SIM-PRELIM-r2.md (orchestrator-computed, PRELIMINARY); and, through r1, RESULT-r8.md and PREREG-r8.md
(tickets/D14-ENCODER-TIER-1123), POLICIES.md "P1 amendment" and "P8 amendment".

## 0. Scope, scope limit, and what is NOT used
0.1 A sequential, pre-registered replication campaign of the D14 harm on the ENCODER tier. It is the only thing the finished
    pilot licenses (READ RESULT-r8.md section 4, 6.1: "a SEPARATE pre-registration of a sequential encoder-tier campaign
    (looks, alpha spending, futility bound, hard cap, P1 amendment), sized from the 80 percent upper bound of S").
0.2 SCOPE LIMIT, verbatim (READ RESULT-r8.md, "SCOPE LIMIT (r8 0.3, attaches to every reading below)"), attached to every
    reading of this campaign:
    "Measured on the D14 tree e0958ec3 loaded with the main checkout's five model assets (the encoder tier), 800 ticks, CPU,
    one block of fresh seeds. It says nothing about the no-encoder tier, and it is not a run of the daemon's own checkout
    code. D14-DIAG and A43 readings stand."
    (The campaign's own block is a different block of fresh seeds; that clause changes only in the seed range, see 5.)
0.3 REUSED BY REFERENCE, unchanged: tree lanes/d14-nab-e0958ec3 at e0958ec3; the copied harness folder
    lanes/d14-encoder-pilot-1123 (launcher copy, d14_acc_dir.py full hash d681d91f..., pilot driver, analysis constants);
    the env ALLOWLIST (2.4), the five assets and their sha256 values (2.5), the retry rule (2.6), the flow rule (2.7), the
    validity rule (seed counts when both arms are valid, pairwise, arm_valid reason alone), and the estimand
    d = E(ZEROTAIL) - E(LIVE), positive = harm, E = mean of refits 11 to 20 (all READ PREREG-r8.md sections 1.1, 2.1-2.7).
    At freeze every file and asset is re-hashed against its r8 hash; any difference is a halt, reported, not folded (HYPOTHESIS
    that all hashes are unchanged; READ RESULT-r8 disclosure: the compiled extension 918dabe93a8c was equal at ten r8 lines only).
0.4 THE PLANTED INSTRUMENT IS NOT USED. READ RESULT-r8.md section 2: the planted-instrument control STOPPED D4b ("licensed f: []",
    "R-c at every f: False"; clean plants not seen at any f). No planted read, no A_TOL, no f, no ladder run, no 4.6 counts.
    NO ARM IS JUDGED. There is no fix arm, no NOISE arm, no X arm; only LIVE and ZEROTAIL (and the P6 environment child at
    re-pin, 7.3).
0.5 DOES NOT license (READ PREREG-r8.md 6.3 and RESULT-r8 4): a landing, a push, a daemon start, a change to any D14 constant,
    a reading of any arm, a tier comparison, a no-encoder claim, or reopening D-616 (fix row closed, incumbent kept). The words
    "inferior" and "harmful" are never applied to an arm.

## 1. The question
1.1 QUESTION. On the encoder tier, is the mean of d = E(ZEROTAIL) - E(LIVE) above zero?
    H0: mu_d <= M = 0.   H1: mu_d > 0.   One-sided, overall alpha 0.05 across all looks. One endpoint, no multiplicity.
1.2 MARGIN M = 0. ANSWERED by owner-ordered debate (D-670, D-671): verdict file hash 5dc92cf237c3 (READ DEBATE-VERDICT-opus.md
    section 1). Basis: no consequence-derived basis exists for any non-zero M; the r8 reading scale 0.03 is "about a quarter of the
    measured harm 0.125, near A43's delta 0.035" (READ D14-DIAG-DESIGN.md:62 as cited in the verdict), a NO-ENCODER number built for a
    non-inferiority test of fix arms; RESULT-r8.md section 1 says the encoder pilot "says nothing about the no-encoder tier". The
    claim is therefore the plain replication of the harm against zero. OVERTURN CONDITION (one observation, verdict section 6): an
    owner statement of a consequence-derived accuracy size X on this tier ("a mean d of X is the smallest that changes a decision");
    then M or Delta is re-set from X and this pair falls.
    THE COST OF M = 0 IS PRINTED, NOT HIDDEN: a crossing is not a size claim (see 8, C1 and the table in 4.7).
1.3 SMALLEST EFFECT OF INTEREST. Delta = 0.04, mu_1 = M + Delta = 0.04. ANSWERED by owner-ordered debate (D-670, D-671): verdict
    file hash 5dc92cf237c3 (READ verdict section 2). Principle: the smallest Delta whose C2 null stays reachable across the whole
    credible SD range (to the chi-square 95 percent upper 0.1678) under the stricter sequential-mde criterion, with worst-case hours
    inside 4.8 h including re-pin and E0. Only 0.04 passes (verdict section 2: Delta 0.035 at S 0.1678 needs cap 148, worst 4.88 h,
    over the envelope, a COST QUESTION not adoptable; READ DEBATE-TABLE-2.md rows cap 144 and 148). Same OVERTURN CONDITION as 1.2.
    The r8 pilot point estimate and its interval are NOT used as alternative, prior or argument; only the pilot SD sizes the
    campaign (READ r8 6.1).
1.4 What it does not ask: whether any arm repairs the harm (that contrast E(X) - E(ZEROTAIL) has an SD not measured, READ
    PREREG-r8.md 6.1), whether the harm exists on the no-encoder tier (A43 stands, READ r8 0.3), or any rate or mechanism.
1.5 DISCLOSURE (post-pilot choice; verbatim intent, READ verdict section 8 item 7):
    "M, Delta and the cap were chosen on 2026-11-27 by a two-round debate and a judge AFTER the r8 pilot's mean and interval were
    known to the orchestrator and the owner. The debaters and the judge were instructed not to use them and only the pilot SD sized
    the campaign; the choice is nonetheless post-pilot and is disclosed as such."

## 2. Estimator, statistic, and validity
2.1 At look k, with n_k valid pairs: mean_k, S_k = sample SD of d (n_k - 1 divisor; READ r8 1.3 constants),
    T_k = (mean_k - 0) / (S_k / sqrt(n_k)) (M = 0). Boundaries are on the z scale, with T_k mapped to z_k = Phi^-1(F_t(T_k; n_k - 1))
    (the per-look t correction; READ SIM-PRELIM-r2.md header). Type I under this mapping is owed to the frozen simulation (4.6) and
    is NOT 0.05 under the real shape in the preliminary simulation: see 4.7 (OPEN, prominent).
2.2 VALIDITY. A seed counts only when both arms pass arm_valid and the env and tier rules, both endpoints present (READ r8 1.1).
    Attempts are consumed in order from the first campaign seed. An arm_valid failure is FINAL and counted (READ r8 2.6). A
    child failure is retried once on a new throwaway home and pyc prefix (READ r8 2.6). An env or tier rule failure HALTS.
2.3 STOPPING READS validity and the registered boundaries ONLY (6). No stop, look, seed choice, or analysis choice reads d,
    H or S except the single registered boundary comparison at a look (2.1, 4.4) and the S_k reports (6).

## 3. Sample size (P1): sized from the 80 percent upper bound of S
3.1 SD. S_pilot = 0.12483 (n 30); chi-square 95 percent interval 0.09942 to 0.16781; 80 percent upper bound 0.14180 (READ
    RESULT-r8.md section 3). DERIVED check: 0.12483 * sqrt(29 / 22.475) = 0.12483 * 1.1359 = 0.14180 (chi2(0.2, 29) = 22.475,
    READ PREREG-r8.md 3.3). THE PRE-REGISTERED SIZING SD is S0 = 0.14180 (r8 6.1 wording; verdict section 8 item 5).
3.2 FIXED-SAMPLE TARGET at Delta = 0.04, one-sided alpha 0.05, power 0.8, S0: normal approximation n_fixed = 78, exact one-sample t
    n_t = 80 (READ DEBATE-TABLE.md row Delta 0.040: 78 and 80; self-check against r1 3.2 passed there). FIXED TARGET = 80 valid pairs
    (verdict section 4 item 2). Sequential inflation was NOT in that table (READ DEBATE-TABLE.md header); exact inflation is OWED (4.6).
3.3 CAP AS A STATED CHOICE, NOT A P1 REQUIREMENT. The cap is NOT "target x inflation" alone. Cap = 116 valid pairs = target 80 x
    sequential inflation x DISCLOSED HEADROOM (DERIVED 116 / 80 = 1.45 in total; the split between inflation, about 1.02 in r1 as a
    recalled HYPOTHESIS, and headroom is OWED to the frozen simulation). The headroom is a CHOICE, with its reason: it keeps the C2
    null reachable up to S_4 of about 0.171 (DERIVED, verdict section 2: 0.04 / 0.0393 x 0.1678 = 0.171), i.e. across the chi-square
    95 percent upper limit 0.1678 of S, under the sequential-mde criterion (8, C2). P1 itself requires power >= 0.8 at the cap at the
    pre-registered S0 only: READ verdict section 2: power at the cap at S0 0.1418 is 0.913 (preliminary simulation, normal, true mean
    0.04, READ SIM-PRELIM-r2.md: 0.9095; real shape 0.9115); covering S 0.1678 is NOT required by P1 (verdict, citing POLICIES.md:183-190).
    >>> FLAG FOR THE REVIEWER (R1): is this reading of P1 amendment item 2 acceptable, i.e. the cap stated as target x inflation x
    disclosed headroom (POLICIES.md:187 reads it as target x inflation), with S0 kept as THE sizing SD and the headroom disclosed as a
    choice and not derived from P1? If not, the cap falls to target x inflation (about 82 to 85, HYPOTHESIS, not computed here) and C2
    reachability at high S is lost (C3 more likely). <<<
3.4 POWER AT THE CAP FOR OTHER S (READ SIM-PRELIM-r2.md, normal model, true mean 0.04, cap 116): S 0.1248: 0.9598; S 0.1418: 0.9095;
    S 0.1678: 0.8097. Real shape: 0.9593, 0.9115, 0.8149. (Verdict, TABLE-2 normal without per-look t: 0.961, 0.913, 0.813.)
3.5 Sizes for other (Delta, M) are the DEBATE-TABLE.md formula: Delta 0.035 n_t 103; 0.03 n_t 140; 0.05 n_t 52 (READ); M enters only
    through which alternative mu_1 = M + Delta means. M and Delta are ANSWERED (1.2, 1.3), subject to the overturn condition.

## 4. Group-sequential design
4.1 Information is counted in VALID PAIRS. Maximum information = the cap Nmax = 116 valid pairs. K = 4 looks at equal information
    fractions 0.25, 0.50, 0.75, 1.00, i.e. 29 / 58 / 87 / 116 valid pairs (DERIVED: 116 * 0.25 = 29, *0.5 = 58, *0.75 = 87).
    A look is taken exactly when the valid-pair count reaches a look count, in seed order, and at no other time. The campaign
    stops only at a look (or at the attempts cap, 4.5) and only on a written boundary. Seeds added after an unregistered look
    void the reading (READ P1 amendment item 2).
4.2 ALPHA SPENDING: Lan-DeMets O'Brien-Fleming-type, overall one-sided alpha 0.05. Cumulative spend at looks 1-4 (READ
    DEBATE-TABLE-2.md header): 0.00009 / 0.00557 / 0.02363 / 0.05000. Incremental spend per look is the difference of consecutive
    cumulative values.
4.3 BOUNDARIES (upper, harm direction; reject H0 when z_k >= b_k): z = 3.757 / 2.543 / 2.017 / 1.720 (READ DEBATE-TABLE-2.md:3).
    MARKED: Monte Carlo, about 0.005; exact values by numerical integration OWED before freeze. READ: simulated overall type I at
    mu = M of 0.0500 under the normal model WITHOUT the per-look t correction and WITHOUT the real shape (DEBATE-TABLE-2.md header).
    The exact boundaries, with the cumulative crossing probability under H0 shown to equal the spend at each look, are fixed before
    freeze and never after data. (The verdict, header line, says "re-derived for these counts by the registered simulation".)
4.4 FUTILITY (non-binding, P1 amendment item 2). READ rule: a futility stop is taken only at a pre-registered look whose mde,
    computed from the PRE-REGISTERED SD (S0) at the design's alpha, is at or below the claimed effect. DERIVED
    mde_k = 2.4865 * 0.14180 / sqrt(n_k) = 0.35259 / sqrt(n_k) (r1 formula): n 29 gives 0.0655; n 58 gives 0.0463; n 87 gives 0.0378
    (0.35259 / 9.327); n 116 gives 0.0327. Against Delta = 0.04: look 3 (87) and look 4 qualify; looks 1 and 2 do not. So LOOK 3 (87
    valid pairs) IS A FUTILITY LOOK (verdict section 4 item 1; futility is no longer vacuous). Its NON-BINDING CONDITIONAL-POWER CUT
    (z_3 below a cut; crossing it never forces a stop) IS OWED and fixed before freeze. A futility stop at look 3 is C4, not a null by
    itself: it is a null only if the sequential mde computed from S_3 (not S0) is at or below 0.04, else INCONCLUSIVE (8, C4; READ
    verdict section 4 item 1; P8 amendment item 4, POLICIES.md:971-973).
4.5 HARD CAP. Valid pairs: Nmax = 116 (3.3). ATTEMPTS CAP: 145 attempts (DERIVED 116 / 0.80 = 145). The validity floor is 0.80, the
    r1 rule attempts = cap / 0.80 stands; a higher floor such as 0.935 is REJECTED because it equals the pilot's own point rate (30 of
    32 = 0.9375, READ RESULT-r8) and would make the attempts cap bind about as often as not, turning a would-be C2 into a C3 by
    bookkeeping (verdict section 2). Below validity 116 / 145 = 0.80 the attempts cap binds and the report is the n reached with its mde
    at that n (8, C3). If the simulated power at the cap (frozen simulation) or the sequential mde at cap 116 and S 0.1678 under the
    per-look t mapping and real shape exceeds 0.04, the cap is raised before freeze, never after, up to the 4.8 h line; beyond that it
    is a cost question for the owner (verdict section 6).
4.6 SIMULATION BEFORE DATA (READ P1 amendment "Honesty guard"). OWED, by the orchestrator with code, before freeze (verdict section 8
    item 8): (a) type I at mu = 0 under a normal model AND under the REAL per-seed shape (pilot d values, centred, resampled, rescaled;
    this uses the pilot d SHAPE only, not its mean, a disclosed use of spent-seed data), with the per-look t mapping and S_k
    re-estimated at each look; (b) outcome probabilities at true mean 0, 0.01, 0.02, 0.04, 0.08 (and 0.005, 0.03) at S 0.1248, 0.1418,
    0.1678, including every row of section 8; (c) the sequential mde at the cap at S 0.1678 under the t mapping and real shape;
    (d) the exact boundaries, the inflation factor, the expected stopping time, the conditional-power cut of 4.4. Gate: the P1
    sample-size gate (gates/sample_size_gate.py --assert, READ P1 amendment "Mechanized (ARC 6)", PROVISIONAL) is run on the frozen
    file; whether it counts this file's fields is HYPOTHESIS.

4.7 >>> OPEN ITEM (NEW IN r2, PROMINENT): TYPE I IS ABOVE 0.05 UNDER THE REAL PILOT SHAPE <<<
    READ SIM-PRELIM-r2.md (PRELIMINARY, 200000 runs per cell, the 30 valid r8 run-2 pilot d, CENTRED on their own mean and rescaled
    to each S; the pilot mean enters nowhere): P(cross) at TRUE MEAN 0 is
      - normal model:  0.0503 (by look 0.0001 / 0.0055 / 0.0179 / 0.0268);
      - real shape:    0.0564 (by look 0.0003 / 0.0077 / 0.0202 / 0.0282), the same at every S.
    DERIVED: 0.0003 + 0.0077 + 0.0202 + 0.0282 = 0.0564; Monte Carlo SE at 200000 runs = sqrt(0.05 * 0.95 / 200000) = 0.0005, so
    0.0564 is about 13 SE above 0.05 (not noise); 0.0503 is within 1 SE (consistent with 0.05). The excess sits at looks 1 to 3
    (0.0003 vs 0.0001; 0.0077 vs 0.0055; 0.0202 vs 0.0179). r2 DOES NOT HIDE IT and does not claim "type I 0.05" for the real shape.
    OPEN QUESTION FOR THE REVIEWER AND THE OWNER (nothing here is decided as final). Options:
    (a) REGISTER THE CLAIM AT THE SIMULATED LEVEL, with the number printed: the registered claim reads "type I about 0.056 under the
        real pilot shape (0.050 under normal)" in the C1 row and the header of 8; boundaries stay z 3.757 / 2.543 / 2.017 / 1.720.
        Cost: the nominal alpha of P1 (0.05) is exceeded by about 0.006 under the shape estimate; no change to power, cap, hours or
        seeds; the claim stays honest because the number is printed. Risk: the 0.0564 itself rests on a shape from 30 pilot draws
        (skew -0.394, READ RESULT-r8), so it is an estimate with its own sampling error; the true shape could be better or worse.
    (b) TIGHTEN THE BOUNDARIES BY SIMULATION UNDER THE REAL SHAPE until type I <= 0.05, and re-derive power. Cost: every boundary
        rises (amount OWED); power at 0.04 falls below the 0.9095 to 0.9115 shown (amount OWED), and the S 0.1678 power of about 0.81
        (3.4) falls toward 0.8 or below; keeping C2 reachable to S_4 about 0.171 may then need a larger cap, and the verdict's 4.8 h
        line leaves about 0.8 h slack at cap 116 (worst about 3.96 h, 6) and the cap 148 costs 4.88 h (READ DEBATE-TABLE-2.md): the
        cap may not be affordable. It also tunes the design to a shape estimated from 30 spent draws, a post-pilot use of the pilot
        data beyond its SD (disclosed in 1.5, would need a second disclosure).
    RECOMMENDATION (the drafter's; not a decision): (a), with one added owed step: before freeze the orchestrator also runs the type I
    simulation over a SPREAD of plausible shapes (the bootstrap of the 30 pilot d, and skew from about -0.4 to 0), prints the range, and
    returns to (b) only if the range reaches above an owner-stated ceiling for type I. Reason: the 0.0564 excess is small, comes from a
    shape estimated on n 30 whose skew sign and size are uncertain (r8 bootstrap S upper 0.15083 vs chi-square 0.16781 shows the shape
    uncertainty is real), and (b) would trade a printed, bounded excess for an unquantified loss of power and possibly the C2 reach
    at S 0.1678 that the verdict chose the cap to keep. Printing the number meets the "honesty guard" (4.6); tightening to a noisy
    shape does not obviously improve the real type I.

## 5. Seed block
5.1 PROPOSED fresh block: 7000 onward. Re-pin and equivalence seeds 7000-7009 (7.3); campaign attempts 7010-7154 (145 seeds,
    DERIVED 7154 - 7010 + 1 = 145); the rest of the block, 7155-7199, RESERVED, never used, never added to a look.
5.2 MUST NOT overlap (READ, listed in the task and in PREREG-r8.md 3.1 and RESULT-r8): 6000-6049 (r8 pilot 6000-6031 run; 6040-6049
    control, unused), 6990-6999 (r8 pin/E0/identity), 4000-4186, 100-123, 200-338, 901-914, 921-936, 5000-5499, 20262121 up.
    DERIVED: 7000-7199 is disjoint from every listed range (smallest listed value above 6999 is 20262121).
5.3 FRESHNESS SEARCH IS STILL OWED. READ PREREG-r8.md 3.1 limit: other lanes were never searched; project-wide freshness has never
    been verified. Before freeze the orchestrator runs the seed-context search over the D14 ticket and lane folders and
    DELEGATED-DECISIONS, with a positive control (a known-used seed must hit), counts the hits for 7000, 7010, 7100, 7154, 7199 and
    records the counts. HYPOTHESIS: 7000-7199 are unused (not searched).

## 6. Looks, stopping, and S re-estimated at looks
6.1 STOPPING reads validity and the registered boundaries only. No look is taken, moved or skipped on d, H, S or any
    interim summary; the only data-dependent act is the registered boundary comparison at a registered look (4.1, 4.3), plus the
    non-binding futility comparison at look 3 (4.4).
6.2 S RE-ESTIMATED AT LOOKS, WITHOUT INFLATING ALPHA. (i) S_k (sample SD, n_k - 1) is the standardizer in T_k (2.1); for a normal
    d, S_k and the mean are independent, so S_k used this way does not bias the test beyond the t correction; for the real
    (skewed) shape that claim is HYPOTHESIS and 4.6(a) tests it (the preliminary simulation, 4.7, already shows type I 0.0564 there).
    (ii) The looks, Nmax = 116 and the boundaries are FIXED in valid pairs from S0 before data. S_k never changes them, never adds
    seeds, never moves a look. Sample-size re-estimation from observed S would need a Cui-Hung-Wang or Mueller-Proschan-type
    adjustment and is declined (HYPOTHESIS that those names fit; not READ). (iii) S_k is REPORTED at every look with its chi-square
    interval, and the sequential and fixed mde at n_k from S_k, for planning and for the C2/C3 split in 8. It decides no stop before
    the cap; at look 3 it feeds only the C4 reading (4.4). (iv) READ RESULT-r8 6.1: the fix-arm contrast SD E(X) - E(ZEROTAIL) is a
    different quantity, not estimated here.
6.3 ESTIMATE AT AN EARLY STOP. A crossing at look 1 to 3 reports the crossing, the interval is not read as a fixed-sample
    interval; a bias-adjusted estimate (stage-wise ordering) is OWED if the owner wants a size (Q7). No effect size is claimed
    from an early-stop mean (and none from any C1 crossing: 8, C1).

## 7. Controls that are not the method, harness, and cost
7.1 CONTROLS. ZEROTAIL is part of the estimand (the contrast), not a control. Controls not the method itself: (a) the re-hash of
    the launcher copy, d14_acc_dir.py, the five assets and the tree head against their r8 values (script only); (b) the P6 child
    (all five SNN_* empty, no-encoder) on each re-pin seed, an environment control that the tier attributes still distinguish the
    tier (READ PREREG-r8.md 2.9); (c) E0, the four-children equivalence of the original launcher and the copy (READ r8 2.2);
    (d) the REPEAT P0b equal to P0 (READ r8 2.9; same-seed determinism). Validity rate over 10 percent invalid is FLAGGED as a finding
    about the tier (READ r8 5.4, FLAG_RATE), not a stop.
7.2 NO SENSITIVITY CONTROL EXISTS. The planted instrument (D4b) and a NOISE arm are not used. So a NULL row (8, C2) carries
    the limit "sensitivity to a plant is NOT SHOWN by an instrument; only the endpoint's own power at n is stated".
7.3 RE-PIN BEFORE THE FIRST CAMPAIGN SEED (HYPOTHESIS that r8's E0 and pin pass still hold if every hash is equal): hash checks
    of 7.1(a); one pin pair P0 and P6 on seed 7000 (accepted if both arm_valid, else 7001..7002, at most 3 tries) with the
    r8 2.9 flow rule (P0 perc_seen > 0 and u_seq_sha, phi hash and endpoint differ from P6); full E0 (4 children, seed 7005, same
    rule) re-run only if any hash differs. Whether a fresh E0 and the full nine-child pin are required is OWNER/REVIEW Q5.
7.4 HALT RULE (READ r8 2.6 and RESULT-r8 3 attempt-1 precedent): an env or tier fault, a memory halt, or the lock rule HALTS.
    Seed lines already written are kept and counted by validity alone; resumption continues at the next unrun seed on the SAME
    registered looks; no seed is skipped or re-drawn; no d is read to decide a resume. HYPOTHESIS: this differs from r8, which
    re-ran seeds 6000-6008 after a void; here no re-run (Q6).
7.5 LOCK AND MEMORY (READ PREREG-r8.md 7.5): the lock rule is HALT, never wait. Lock = the DIRECTORY
    lanes/engine-1024/HEAVY-RUN.lock (READ memory feedback-heavy-lock-is-engine-1024-dir-1107), taken while running and released.
    Free-memory floor MIN_FREE_MB = 8644 MB checked before each seed: below it wait, re-check each 60 s, halt after 30 min (r8
    choice, not READ as a rule). One child at a time. No daemon, no live lake, no brainstem file.
7.6 COST (READ DEBATE-TABLE-2.md, verdict section 3). Rate 1.583 min per attempt (BORROWED from r8 and PREREG r1 7.6; the measured
    r8 per-child wall was never read: V5). Worst case = 145 attempts = 3.83 h (READ DEBATE-TABLE-2.md row cap 116). At the r8 valid
    rate 0.9375 = 3.27 h (READ same row). Re-pin 1.5 to 4.6 min, and E0 3.1 min if a hash differs (r1 7.3, 7.6).
    DERIVED worst total: 3.83 h + 4.6 min + 3.1 min = 229.7 + 7.7 = 237.4 min = 3.96 h (145 * 1.583 = 229.5 min). FITS the 4 to 4.8 h
    envelope with about 0.8 h slack (verdict section 3). BREAK-EVEN WALL: the envelope holds while the measured wall is at or below
    about 1.93 min per attempt (DERIVED (4.8 h - 0.13 h) * 60 / 145 = 280.2 / 145 = 1.93). Expected time is lower (early crossing;
    futility at look 3); the expected stopping time is a 4.6(d) output, OWED. Memory READ 1137 to 1138 MB peak per child (r8 7.2).
    Owner cost acceptance: Q3.

## 8. Disposition table (each row a causal claim; the instrument it trusts)
Trusts, all rows: the A43 arm_valid endpoint, the re-pin and hash checks (7.3), the registered boundaries and cap (4), the
per-look t mapping verified by simulation (4.6). Words: "harm" is used only in C1 for that contrast, not applied to an arm.
Registered type I printed beside C1 (4.7, OPEN): 0.0503 normal, 0.0564 real shape (PRELIMINARY, READ SIM-PRELIM-r2.md).
C1 BOUNDARY CROSSED at look k (z_k >= b_k), no D4a-type fault. Claim, FIXED WORDING (READ verdict section 1, word for word):
   "On the encoder tier (tree e0958ec3, this block of seeds), the mean of d = E(ZEROTAIL) - E(LIVE) is above zero: zeroing
   the 256 pool columns raised the grower's held-out accuracy on average. NO SIZE IS CLAIMED. This design crosses with
   probability about 0.18 at a true mean of 0.01 and 0.44 at 0.02 (S 0.1418), so a crossing is compatible with a small mean."
   (Cross-check, READ SIM-PRELIM-r2.md at S 0.1418, per-look t mapping: normal 0.1832 and 0.4371; real shape 0.1972 and 0.4537. The
   fixed sentence's 0.18 and 0.44 match the normal model; the real-shape values are about 0.02 higher: flagged for the reviewer.)
   Instrument: the grower held-out endpoint, E0 equality and the harness hash. Licenses only planning a fix-arm pre-registration,
   which owes its own size and SD (READ RESULT-r8.md:27). Does not license a fix, a landing, a removal, a size claim (6.3). The
   r1 parenthesis tying C1 to the r8 reading scale is dropped (verdict section 1).
C2 NULL AT THE CAP: look 4 reached (116 valid pairs), no crossing, and the SEQUENTIAL mde from S_4 (the effect the registered
   4-look design crosses with probability 0.8, t-corrected, computed by the registered code) at or below Delta = 0.04; the fixed-sample
   mde (exact t, one-sided 0.05, power 0.8 at n 116) is reported beside it. Claim, FIXED WORDING (READ verdict section 2, word for word):
   "mean d not shown above zero; a mean of 0.04 or more would have crossed with probability 0.8 at the n and S_4 reached; a true mean
   of 0.03 is NOT excluded (crossing probability about 0.6 to 0.8)". That weakness of 0.04 is owned, not removed.
   Reference values (READ DEBATE-TABLE-2.md, cap 116, normal, no per-look t): at S 0.1248 / 0.1418 / 0.1678 fixed mde 0.0290 / 0.0329 /
   0.0390, sequential mde 0.0292 / 0.0332 / 0.0393. C2 stays reachable up to S_4 of about 0.171 (DERIVED 0.04 / 0.0393 * 0.1678).
   Instrument: the endpoint's own variance at the n reached; NO sensitivity instrument (7.2). Record: a NULL-RECORD line per P8
   amendment item 1 (units: grown units and 800 ticks, CPU, encoder tier; seeds n; mde; re-test state). It is a harm null, not a
   method deletion; P8 item 2 (10x re-test axis) names no axis here (Q8) and licenses no deletion: this campaign deletes nothing.
C3 INCONCLUSIVE: no crossing and EITHER the attempts cap (145) reached with n < 116, OR look 4 reached with the sequential mde from S_4
   above 0.04 (S_4 above about 0.171). Claim: "Underpowered to place the mean of d either side of 0.04." Reports n, S_k and its
   interval, the sequential and fixed mde, scale. Not a null (READ P8 item 4: mde above the claimed effect is INCONCLUSIVE).
C4 FUTILITY STOP AT LOOK 3 (87 valid pairs; non-binding conditional-power cut OWED, 4.4). Not a null by itself: judged by the
   SEQUENTIAL mde from S_3 (not S0): at or below 0.04 it is reported as a futility null with that mde (a harm null, P8 item 4); above
   0.04 it is INCONCLUSIVE (READ verdict section 4 item 1; POLICIES.md:971-973). Reports its mde and S_3 with interval.
C5 INSTRUMENT FAULT: re-pin or hash check fails, or an env or tier rule fault (HALT, 7.4). NO reading of any d beyond the seeds
   already run. Claim: "The pin does not control the tier, or the harness is not the r8 instrument." Instrument: tier attributes,
   hashes, reasons. Seeds run are kept, counted, void for reading.
C6 INVALID RATE over 10 percent at any look: reported as a finding about the tier (not a stop; READ r8 5.4). It can push the
   attempts cap to bind (C3).
S_k is always reported with its chi-square interval; it has no disposition of its own (as in READ r8 5.3). No D4b row exists:
the planted instrument is not used. No arm is judged in any row.

OUTCOME TABLE (READ SIM-PRELIM-r2.md, PRELIMINARY; P(cross) at cap 116, per-look t mapping, 200000 runs; "normal / real shape"):
| true mean | S 0.1248 | S 0.1418 (S0) | S 0.1678 |
|---|---|---|---|
| 0.000 | 0.0503 / 0.0564 | 0.0503 / 0.0564 | 0.0503 / 0.0564 |
| 0.005 | 0.1110 / 0.1212 | 0.1019 / 0.1113 | 0.0924 / 0.1006 |
| 0.010 | 0.2109 / 0.2258 | 0.1832 / 0.1972 | 0.1549 / 0.1673 |
| 0.020 | 0.5175 / 0.5333 | 0.4371 / 0.4537 | 0.3483 / 0.3651 |
| 0.030 | 0.8155 / 0.8203 | 0.7227 / 0.7314 | 0.5967 / 0.6085 |
| 0.040 | 0.9598 / 0.9593 | 0.9095 / 0.9115 | 0.8097 / 0.8149 |
| 0.080 | 1.0000 / 1.0000 | 1.0000 / 1.0000 | 0.9997 / 0.9997 |
A crossing at a true mean of 0.01 to 0.02 is NOT a type I error (the claim "mean above zero" is then true); it is an over-read risk,
mitigated only by the C1 wording. The probabilities of the other rows (C2, C3, C4 and the look-3 stop) at each cell are OWED (4.6(b)).

## 9. What this licenses, and does not
9.1 Licenses (only if frozen, reviewed, and a row of 8 fires): a reading of "mean d above zero on the encoder tier" with no size
    (C1), a powered null for it at the stated sequential mde (C2), a futility reading judged by S_3 (C4), or an honest INCONCLUSIVE
    with its mde (C3).
9.2 Does not license (READ r8 6.2, 6.3): any fix arm, M or A_BLOCK, f or A_TOL for an arm row, a landing, a push, a daemon start,
    a change to a D14 constant, a no-encoder reading, a tier comparison, reopening D-616, or the use of the planted instrument.
    An arm row would owe its own encoder-tier positive control with a bar (READ r8 4.7), which D4b leaves unplanned.

## 10. CLAIMS NOT VERIFIED
V1  Exact boundaries 3.757 / 2.543 / 2.017 / 1.720 are Monte Carlo (about 0.005); numerical integration OWED before freeze.
V2  Exact sequential inflation, the inflation / headroom split of the cap, the conditional-power cut of look 3, the expected stopping
    time: OWED (4.6).
V3  Type I under the real shape is 0.0564 in a PRELIMINARY simulation (4.7); the frozen simulation and the spread over shapes are OWED.
    The real shape rests on 30 pilot d (skew -0.394); the chi-square interval assumes normal d; bootstrap S interval 0.09181 to 0.15083
    (READ RESULT-r8) so the 80 percent bound 0.14180 is not a hard ceiling.
V4  r8 hashes and assets unchanged since r8: not checked by me. The compiled extension equality is shown only at ten r8 lines.
V5  Wall 1.583 min per attempt is borrowed (the r8 measured wall was not read); break-even 1.93 min per attempt (7.6).
V6  Validity rate 0.9375 is 30 of 32 attempts (READ) and is borrowed; the 0.80 floor is a registered choice, not a measurement.
V7  Seed freshness of 7000-7199 is not searched. Project-wide freshness has never been verified (r8 3.1).
V8  M = 0 and Delta = 0.04 are ANSWERED by the debate (1.2, 1.3) on a stated principle, not on a consequence-derived size; the
    overturn condition stands. The choice is post-pilot (1.5).
V9  SIM-PRELIM-r2.md is the orchestrator's preliminary run, not the frozen simulation; I computed none of its numbers.
V10 I did not read the pilot jsonl, any d value, the freeze record, or r8 sections 4, 8, 9 directly (r1 sources only); whether the
    P1 gate parses this file is HYPOTHESIS. POLICIES.md line citations (:183-190, :971-973) are as cited in the verdict, not re-read.
V11 The P8 text says a null names its scale; "re-test axis" for a harm null is undecided (Q8).
V12 The C1 fixed sentence's 0.18 and 0.44 are the normal-model values; real-shape values are about 0.20 and 0.45 (8, C1).

## 11. OPEN QUESTIONS (owner / reviewer)
Q1  MARGIN M = 0. ANSWERED by owner-ordered debate (D-670, D-671): verdict file hash 5dc92cf237c3. OVERTURN CONDITION: an owner
    statement of a consequence-derived accuracy size X on this tier ("a mean d of X is the smallest that changes a decision"); then
    M or Delta is re-set from X and the pair falls.
Q2  SMALLEST EFFECT OF INTEREST Delta = 0.04 (mu_1 = 0.04, cap 116, attempts 145). ANSWERED by owner-ordered debate (D-670, D-671):
    verdict file hash 5dc92cf237c3. OVERTURN CONDITION: same observation as Q1. (Delta 0.035 robust to S 0.1678 is a cost question,
    cap 148, 4.88 h worst, READ DEBATE-TABLE-2.md.)
Q3  COST ACCEPTANCE (OPEN): worst about 3.96 h incl. re-pin and E0 (145 attempts, 3.83 h, 2 children per attempt, one at a time);
    3.27 h at the r8 valid rate 0.9375; break-even wall 1.93 min per attempt (7.6); expected lower with early crossing. The wall rate
    is borrowed. Go, or a smaller Delta pair? (Verdict section 3 says "Owner accepts the cost" as a ruling input; this draft keeps
    it OPEN until the owner states it in chat.)
Q4  LOOKS (OPEN): 4 equal looks at 29 / 58 / 87 / 116 valid pairs, OBF-type, look 3 a futility look. Prefer 3 looks or a Pocock-type
    (more early power, larger cap, hours above 3.96 not computed here)?
Q5  RE-PIN SCOPE (OPEN, 7.3): hash checks plus one P0/P6 pair (1.5 to 4.6 min), or a full E0 and nine-child pin as in r8 (more
    children, hours not recomputed here)? The break-even wall of 1.93 min per attempt assumes re-pin plus E0 of 0.13 h.
Q6  HALT-RESUME (OPEN): continue at the next unrun seed (drafted) or re-run void seeds as r8 did?
Q7  BIAS-ADJUSTED SIZE (OPEN): whether a bias-adjusted effect size at an early stop is wanted at all, or only the crossing. (C1 now
    claims no size in any case.)
Q8  RE-TEST AXIS FOR A C2 NULL (OPEN): P8 item 2 names a 10x re-test axis; is the axis here ticks, units, or none (a harm null, no
    deletion)? Under M = 0 and Delta = 0.04 the C2 null excludes only effects at or above 0.04 (C2 wording), which bears on this.
Q9  TYPE I UNDER THE REAL SHAPE (OPEN, NEW, 4.7): register at the simulated level with the number printed (a), or tighten the boundaries
    by simulation until type I <= 0.05 under the real shape and re-derive power (b)? Drafter's recommendation: (a) plus a spread of
    plausible shapes before freeze. Decided by the reviewer and the owner, not here.
R1  FOR THE REVIEWER (3.3): is the cap stated as target x inflation x disclosed headroom an acceptable reading of P1 amendment item 2?

## 12. CHANGES r1 -> r2
1.  Header: DRAFT r2, UNREVIEWED, NOT FROZEN, supersedes r1 8280219ebf8e; sources now include the verdict, both debate tables, SIM-PRELIM.
2.  M 0.03 -> 0 (1.2); Delta 0.03 -> 0.04, mu_1 0.06 -> 0.04 (1.3); both marked ANSWERED by the debate with hash 5dc92cf237c3 and the
    overturn condition. Statistic T_k uses M = 0 (2.1).
3.  Sizing (3): S0 = 0.14180 kept; fixed target 139/140 -> 80 (n_t at Delta 0.04); cap 144 -> 116 valid, stated as target x inflation x
    disclosed headroom, a choice and not a P1 requirement (3.3), with a reviewer flag R1; power-at-cap table replaced by SIM-PRELIM values.
4.  Looks 36/72/108/144 -> 29/58/87/116 (4.1); spend 0.00009/0.00557/0.02363/0.05 and boundaries 3.757/2.543/2.017/1.720 READ and marked
    Monte Carlo (about 0.005), exact integration OWED (4.2, 4.3); the recalled values of r1 4.2, 4.3 are removed.
5.  Futility: vacuous in r1 -> look 3 (87) is a futility look (mde from S0 0.0378 <= 0.04), non-binding conditional-power cut OWED (4.4).
6.  Attempts cap 180 -> 145 (116 / 0.80); a 0.935 floor and cap 154 rejected, reasons in 4.5.
7.  NEW OPEN ITEM 4.7 and Q9: type I 0.0564 under the real pilot shape (0.0503 normal) above 0.05; options (a) and (b) with costs, drafter
    recommends (a); decided nothing. Mirrored in 2.1, 6.2, 8, V3.
8.  Seeds: attempts 7010-7189 -> 7010-7154 (145); 7155-7199 reserved; freshness search still OWED (5).
9.  Cost: 241 to 285 min -> worst about 3.96 h incl. re-pin and E0, 3.27 h at the r8 valid rate, break-even wall 1.93 min per attempt (7.6).
10. Disposition (8): C1 fixed sentence added word for word (r1 parenthesis dropped); C2 criterion = sequential mde from S_4 <= 0.04, fixed
    mde beside it, fixed C2 sentence added; C3 redefined; C4 live at look 3 and judged by the sequential mde from S_3; outcome table added.
11. Disclosure of the post-pilot choice added (1.5). Simulation list (4.6) revised: per-look t mapping, real shape, outcomes at
    0 / 0.01 / 0.02 / 0.04 / 0.08, sequential mde at the cap.
12. Owner questions: Q1 and Q2 ANSWERED (hash 5dc92cf237c3, overturn condition); Q3 and Q4-Q8 OPEN, restated on the new numbers; Q9 and R1 added.
13. Unchanged: scope limit (0.2) verbatim; sections 0.3-0.5, 7.1-7.5, validity and halt rules; no arm called inferior or harmful.
