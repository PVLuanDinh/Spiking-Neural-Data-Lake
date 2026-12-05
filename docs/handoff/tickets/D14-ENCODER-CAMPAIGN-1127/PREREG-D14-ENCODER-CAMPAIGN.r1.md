# PREREG-D14-ENCODER-CAMPAIGN r1 (DRAFT FOR REVIEW; NOT FROZEN; NOTHING IS RUN FROM IT)

STATUS: draft r1, written 2026-11-27 by a drafting agent that ran no code. Every number below is tagged READ (file named),
DERIVED (arithmetic shown) or HYPOTHESIS. Numbers marked OWED are to be computed by the orchestrator (with code) and
fixed before freeze. This file edits nothing and licenses nothing until frozen and reviewed.
Sources READ: RESULT-r8.md (tickets/D14-ENCODER-TIER-1123); PREREG-r8.md sections 0,1,2,3,5,6,7 (same ticket, r8-draft);
POLICIES.md "P1 amendment" and "P8 amendment" (lanes/arb-verify-534c56c1/docs); memory feedback-sample-size-is-p1-sequential-1023.md.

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
1.1 QUESTION. On the encoder tier, is the mean of d = E(ZEROTAIL) - E(LIVE) above the margin M?
    H0: mu_d <= M.   H1: mu_d > M.   One-sided, overall alpha 0.05 across all looks. One endpoint, no multiplicity.
1.2 MARGIN M. READ PREREG-r8.md 5.2 and RESULT-r8 section 3: r8 used M = 0.03 "as a reading scale only" (inherited from the
    D14-DIAG no-encoder registered margin; "7.2 means M for arms, not set here"). It was never an effect size derived from a
    consequence. THIS CAMPAIGN MUST REGISTER ITS OWN MARGIN. That choice is an OWNER QUESTION (section 11, Q1).
    DRAFTED DEFAULT: M = 0.03 (continuity with r8 and D14-DIAG; HYPOTHESIS that 0.03 is a materially meaningful accuracy
    difference; nothing READ says why 0.03 matters). The whole draft is parametric in M, Delta; sizes for other values in 3.5.
1.3 SMALLEST EFFECT OF INTEREST. The claim "mu_d > M" is powered at the alternative mu_1 = M + Delta, Delta = 0.03, i.e.
    mu_1 = 0.06 (= 2M). The test statistic is gap-scaled: sizing depends on Delta only (the gap to M), not on M alone.
    HYPOTHESIS: Delta = 0.03 is a drafted default; owner Q2. Context READ: r8 mde against zero at n 30 was 0.05819
    (RESULT-r8 section 3), so a true mean of 0.06 is about the size the pilot could just see against zero. The r8 point
    estimate H = 0.04978 (READ) is NOT used as the alternative or as a prior: r8 6.1 licenses sizing from S only.
1.4 What it does not ask: whether any arm repairs the harm (that contrast E(X) - E(ZEROTAIL) has an SD not measured, READ
    PREREG-r8.md 6.1), whether the harm exists on the no-encoder tier (A43 stands, READ r8 0.3), or any rate or mechanism.

## 2. Estimator, statistic, and validity
2.1 At look k, with n_k valid pairs: mean_k, S_k = sample SD of d (n_k - 1 divisor; READ r8 1.3 constants),
    T_k = (mean_k - M) / (S_k / sqrt(n_k)). Boundaries are on the z scale, with T_k mapped to z_k = Phi^-1(F_t(T_k; n_k - 1))
    (the t correction, 3.3). Type I under this mapping is owed to simulation (4.6), not assumed.
2.2 VALIDITY. A seed counts only when both arms pass arm_valid and the env and tier rules, both endpoints present (READ r8 1.1).
    Attempts are consumed in order from the first campaign seed. An arm_valid failure is FINAL and counted (READ r8 2.6). A
    child failure is retried once on a new throwaway home and pyc prefix (READ r8 2.6). An env or tier rule failure HALTS.
2.3 STOPPING READS validity and the registered boundaries ONLY (6). No stop, look, seed choice, or analysis choice reads d,
    H or S except the single registered boundary comparison at a look (2.1, 4.4) and the S_k reports (6).

## 3. Sample size (P1): derived from the 80 percent upper bound of S
3.1 SD. S_pilot = 0.12483 (n 30); chi-square 95 percent interval 0.09942 to 0.16781; 80 percent upper bound 0.14180 (READ
    RESULT-r8.md section 3). DERIVED check: 0.12483 * sqrt(29 / 22.475) = 0.12483 * 1.1359 = 0.14180 (chi2(0.2, 29) = 22.475,
    READ PREREG-r8.md 3.3). The pre-registered SD for sizing is S0 = 0.14180. (Why the upper bound: P1 item 1 wants a derived
    target; sizing at the point value would give half-chance of being underpowered. READ P1 amendment item 1.)
3.2 FIXED-SAMPLE TARGET, normal approximation, one-sided alpha 0.05 (z = 1.6449), power 0.8 (z = 0.8416):
    n_fixed = ((1.6449 + 0.8416) * S0 / Delta)^2.
    DERIVED: (2.4865 * 0.14180) = 0.35259; 0.35259 / 0.03 = 11.753; 11.753^2 = 138.1; so n_fixed = 139 valid pairs.
    (Also DERIVED, same formula: Delta 0.05 gives (0.35259/0.05)^2 = 49.7, so 50; Delta 0.02 gives (0.35259/0.02)^2 = 310.8, so 311;
    Delta 0.06 gives 34.5, so 35.)
3.3 t CORRECTION: OWED to a reviewer. The normal approximation understates n at this size. DERIVED rough bound only (HYPOTHESIS,
    not exact): at df about 138, t(0.95) about 1.656 and t(0.80) about 0.844 (recalled, not READ), so the factor is
    (2.500 / 2.4865)^2 = 1.011, n about 140 to 141. A reviewer (or the orchestrator by code) fixes the exact noncentral-t
    value before freeze. The cap in 4.5 has headroom for it.
3.4 POWER AT THE CAP IF S IS WORSE. DERIVED, fixed-sample, ignoring spending: if true SD = 0.16781 (the 95 percent upper limit),
    ncp = 0.03 * sqrt(144) / 0.16781 = 2.145; power about Phi(2.145 - 1.645) = Phi(0.50) = 0.69 (HYPOTHESIS: the Phi(0.50) value is
    recalled, not computed). So the cap holds power 0.8 only if true SD <= about 0.1418; below that SD it is higher.
    If true SD = 0.12483 (point), ncp = 0.03 * 12 / 0.12483 = 2.884, power about Phi(1.24) = 0.89 (HYPOTHESIS, recalled Phi).
3.5 Sizes for other (Delta, M) are the 3.2 formula; M enters only through which alternative mu_1 = M + Delta means. Open Q1, Q2.

## 4. Group-sequential design
4.1 Information is counted in VALID PAIRS. Maximum information = the cap Nmax = 144 valid pairs (4.5). K = 4 looks at equal
    information fractions t = 0.25, 0.50, 0.75, 1.00, i.e. at 36, 72, 108, 144 valid pairs (DERIVED: 144 * 0.25 = 36 etc.).
    A look is taken exactly when the valid-pair count reaches a look count, in seed order, and at no other time. The campaign
    stops only at a look (or at the attempts cap, 4.5) and only on a written boundary. Seeds added after an unregistered look
    void the reading (READ P1 amendment item 2).
4.2 ALPHA SPENDING: Lan-DeMets O'Brien-Fleming-type (the example named in READ P1 amendment "disclosed session call").
    Cumulative one-sided spend at information fraction t, overall alpha = 0.05:
        alpha*(t) = 2 - 2 * Phi( z_(alpha/2) / sqrt(t) ),   z_(alpha/2) = z_0.025 = 1.95996.
    DERIVED (recalled normal tails, to about 2 significant digits, HYPOTHESIS until recomputed):
        t = 0.25: 1.95996 / 0.5000 = 3.920; upper tail about 4.4e-5; cumulative alpha* about 8.9e-5
        t = 0.50: 1.95996 / 0.7071 = 2.772; upper tail about 0.0028; cumulative alpha* about 0.0056
        t = 0.75: 1.95996 / 0.8660 = 2.263; upper tail about 0.0118; cumulative alpha* about 0.0236
        t = 1.00: cumulative alpha* = 0.05 (exact)
    Incremental spend per look is the difference of consecutive cumulative values.
4.3 BOUNDARIES (upper, harm direction; reject H0 when z_k >= b_k). Look 1: the incremental spend equals the cumulative spend,
    so b_1 is the z with upper tail 8.9e-5, about 3.75 (DERIVED from the 4.2 value, recalled tail, HYPOTHESIS). b_2, b_3, b_4
    need the joint distribution of the look statistics (correlation sqrt(t_j / t_k)); I cannot compute them without running
    code. NUMERIC BOUNDARIES b_2, b_3, b_4 are OWED: to be computed by the orchestrator (group-sequential recursion or a
    published package) and FIXED BEFORE FREEZE, with the cumulative crossing probability under H0 shown to equal alpha*(t)
    at each look. The final boundary b_4 is HYPOTHESIS: above 1.645 and about 1.7 to 1.8 for a four-look O'Brien-Fleming-type
    design. No boundary is chosen after any data.
4.4 FUTILITY (non-binding, P1 amendment item 2). READ the rule: a futility stop is taken only at a pre-registered look whose mde,
    computed from the PRE-REGISTERED SD (S0) at the design's alpha, is at or below the claimed effect. DERIVED
    mde_k = 2.4865 * 0.14180 / sqrt(n_k) = 0.35259 / sqrt(n_k): n 36 gives 0.0588; n 72 gives 0.0416; n 108 gives 0.0339;
    n 144 gives 0.0294. Against Delta = 0.03 only look 4 (0.0294) qualifies, and look 4 is the cap. So with the drafted
    Delta the futility bound is registered but VACUOUS before the cap: the campaign continues through looks 1 to 3 on any
    z_k not above its boundary. If the owner raises Delta (Q2), the futility look set and its bound (z_k below a conditional-power
    cut, OWED, and non-binding: crossing it never forces a stop) are re-derived. A futility stop is NOT a null; it reports its
    mde, and P8 item 4 decides (READ P8 amendment item 4).
4.5 HARD CAP. Valid pairs: Nmax = 144 = ceil(139 * inflation), inflation about 1.036 (DERIVED 144 / 139 = 1.036). HYPOTHESIS: the
    four-look O'Brien-Fleming-type inflation factor is about 1.02 (recalled from the group-sequential literature, not READ), so
    power at 144 is expected at or above 0.8 including the 3.3 t correction (1.011); the product 1.02 * 1.011 = 1.031 is under
    1.036. EXACT inflation and the power at 144 (with the 4.3 boundaries and 4.4 rule) are OWED by simulation (4.6) and decide
    whether 144 stands; if the simulated power at the cap is under 0.80, Nmax is raised before freeze, never after.
    ATTEMPTS CAP: 180 attempts. DERIVED: pilot validity 30 of 32 = 0.9375 (READ RESULT-r8), 144 / 0.9375 = 153.6 expected
    attempts; 180 attempts covers a validity rate down to 144 / 180 = 0.80. Below that the attempts cap binds and the report
    is the n reached with its mde at that n (disposition 8, C3).
4.6 SIMULATION BEFORE DATA (READ P1 amendment "Honesty guard"; memory file point 2). OWED, by the orchestrator with code,
    before freeze: (a) type I at mu = M (and at mu = 0) under a normal model AND under the REAL per-seed shape (pilot d values,
    skew -0.394, READ RESULT-r8, centered and resampled; using the pilot d values here is a disclosed use of spent seeds'
    data, not a use of their d for any decision), with the 2.1 t-to-z mapping and S_k re-estimated at each look; (b) power at
    mu_1 = 0.06 at S = 0.14180 and at S = 0.12483 and 0.16781; (c) the probability of every outcome of section 8 (crossing at
    each look, cap uncrossed, INCONCLUSIVE included) at mu = 0, M, M + Delta, and 2*(M + Delta); (d) the exact boundaries and
    inflation factor. Gate: the P1 sample-size gate (gates/sample_size_gate.py --assert, READ P1 amendment "Mechanized
    (ARC 6)", PROVISIONAL) is run on the frozen file; whether it counts this file's fields is HYPOTHESIS.

## 5. Seed block
5.1 PROPOSED fresh block: 7000 onward. Re-pin and equivalence seeds 7000-7009 (7.3); campaign attempts 7010-7189 (180 seeds,
    DERIVED 7189 - 7010 + 1 = 180); 7190-7199 reserved, unused, never added to a look.
5.2 MUST NOT overlap (READ, listed in the task and in PREREG-r8.md 3.1 and RESULT-r8): 6000-6049 (r8 pilot 6000-6031 run; 6040-6049
    control, unused), 6990-6999 (r8 pin/E0/identity), 4000-4186, 100-123, 200-338, 901-914, 921-936, 5000-5499, 20262121 up.
    DERIVED: 7000-7199 is disjoint from every listed range (smallest listed value above 6999 is 20262121).
5.3 FRESHNESS SEARCH IS OWED. READ PREREG-r8.md 3.1 limit: other lanes were never searched; project-wide freshness has never
    been verified. Before freeze the orchestrator runs the seed-context search over the D14 ticket and lane folders and
    DELEGATED-DECISIONS, with a positive control (a known-used seed must hit), counts the hits for 7000, 7010, 7100, 7189 and
    records the counts. HYPOTHESIS: 7000-7199 are unused (not searched).

## 6. Looks, stopping, and S re-estimated at looks
6.1 STOPPING reads validity and the registered boundaries only. No look is taken, moved or skipped on d, H, S or any
    interim summary; the only data-dependent act is the registered boundary comparison at a registered look (4.1, 4.3).
6.2 S RE-ESTIMATED AT LOOKS, WITHOUT INFLATING ALPHA. (i) S_k (sample SD, n_k - 1) is the standardizer in T_k (2.1); for a normal
    d, S_k and the mean are independent, so S_k used this way does not bias the test beyond the t correction; for the real
    (skewed) shape that claim is HYPOTHESIS and 4.6(a) tests it. (ii) The looks, Nmax = 144 and the boundaries are FIXED in
    valid pairs from S0 before data. S_k never changes them, never adds seeds, never moves a look. That is what keeps alpha;
    sample-size re-estimation from observed S would need a Cui-Hung-Wang or Mueller-Proschan-type adjustment and is declined
    (HYPOTHESIS that those names fit; not READ). (iii) S_k is REPORTED at every look with its chi-square interval, and the mde
    at n_k from S_k, for planning and for the C2/C3 split in 8 (powered or not at the n reached). It decides no stop before the cap.
    (iv) READ RESULT-r8 6.1: the fix-arm contrast SD E(X) - E(ZEROTAIL) is a different quantity, not estimated here; this
    campaign's S_k says nothing about it.
6.3 ESTIMATE AT AN EARLY STOP. A crossing at look 1 to 3 reports the crossing, the interval is not read as a fixed-sample
    interval; a bias-adjusted estimate (stage-wise ordering) is OWED if the owner wants a size (Q7). No effect size is claimed
    from an early-stop mean.

## 7. Controls that are not the method, harness, and cost
7.1 CONTROLS. ZEROTAIL is part of the estimand (the contrast), not a control. Controls not the method itself: (a) the re-hash of
    the launcher copy, d14_acc_dir.py, the five assets and the tree head against their r8 values (script only); (b) the P6 child
    (all five SNN_* empty, no-encoder) on each re-pin seed, an environment control that the tier attributes still distinguish the
    tier (READ PREREG-r8.md 2.9); (c) E0, the four-children equivalence of the original launcher and the copy (READ r8 2.2);
    (d) the REPEAT P0b equal to P0 (READ r8 2.9; same-seed determinism). Validity rate over 10 percent is FLAGGED as a finding
    about the tier (READ r8 5.4, FLAG_RATE), not a stop.
7.2 NO SENSITIVITY CONTROL EXISTS. The planted instrument (D4b) and a NOISE arm are not used. So a NULL row (8, C2) carries
    the limit "sensitivity to a plant of size M is NOT SHOWN by an instrument; only the endpoint's own power at n is stated".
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
7.6 COST. READ 46 s per LIVE child with assets (PREREG-r8.md 7.2; ZEROTAIL with assets HYPOTHESIS about 46 s; r8 pilot ran
    32 attempts, the measured per-child wall of r8 is NOT in the files I read). Children: 2 per attempt.
    DERIVED expected: 153.6 attempts * 2 = 307.2 children * 46 s = 14131 s = 235.5 min. DERIVED worst (attempts cap): 180 * 2 = 360
    children * 46 s = 16560 s = 276 min (4.6 h). Re-pin: 2 to 6 children (P0, P6, up to 3 tries) = 1.5 to 4.6 min; if E0 is also
    needed +4 children = +3.1 min. DERIVED campaign total about 241 min expected to about 285 min worst. Early stopping at a
    look would cut it: the expected stopping time is a 4.6(c) output, OWED. Memory READ 1137 to 1138 MB peak per child (r8 7.2),
    well under any limit; the floor is the free-memory check only.

## 8. Disposition table (each row a causal claim; the instrument it trusts)
Trusts, all rows: the A43 arm_valid endpoint, the re-pin and hash checks (7.3), the registered boundaries and cap (4), the
t-to-z mapping verified by simulation (4.6). Words: "harm" is used only in C1, for that contrast.
C1 BOUNDARY CROSSED at look k (z_k >= b_k), no D4a-type fault. Claim: "On the encoder tier, zeroing the 256 pool columns raised the
   grower's held-out accuracy by more than M on average over this block (a replication of the r8 pilot, which was
   inconclusive at M = 0.03)." Instrument: the grower held-out endpoint, E0 equality and the harness hash. Licenses: a separate
   pre-registration of a fix-arm campaign (planning only). Does not license a fix, a landing, a removal, a size claim (6.3).
C2 NULL AT THE CAP: look 4 reached, no crossing, mde at n 144 from S_4 (one-sided 0.05, power 0.8) at or below Delta. Claim: "On
   the encoder tier the mean d is not shown to exceed M, and it is not shown to exceed M by as much as Delta = 0.03 (mde at n
   <S_4 and n>); sensitivity to a plant of size M is NOT SHOWN by an instrument (7.2)." Instrument: the endpoint's own variance
   at the n reached. Record: a NULL-RECORD line per P8 amendment item 1 (units: grown units and 800 ticks, CPU, encoder tier;
   seeds n; mde; re-test state). It is a harm null, not a method deletion; P8 item 2 (10x re-test axis) names no axis here
   (Q8) and licenses no deletion: this campaign deletes nothing.
C3 INCONCLUSIVE: the attempts cap (180) reached with n < 144, or the cap reached with mde from S_k above Delta, and no crossing.
   Claim: "Underpowered to place the mean of d either side of M + Delta." Reports n, S_k and its interval, mde, scale. Not a null
   (READ P8 item 4: mde above the claimed effect is INCONCLUSIVE).
C4 FUTILITY STOP (only if the owner raises Delta, 4.4). Not a null; reports its mde; P8 item 4 decides. Under the drafted Delta
   this row cannot fire.
C5 INSTRUMENT FAULT: re-pin or hash check fails, or an env or tier rule fault (HALT, 7.4). NO reading of any d beyond the seeds
   already run. Claim: "The pin does not control the tier, or the harness is not the r8 instrument." Instrument: tier attributes,
   hashes, reasons. Seeds run are kept, counted, void for reading.
C6 INVALID RATE over 10 percent at any look: reported as a finding about the tier (not a stop; READ r8 5.4). It can push the
   attempts cap to bind (C3).
S_k is always reported with its chi-square interval; it has no disposition of its own (as in READ r8 5.3). No D4b row exists:
the planted instrument is not used. No arm is judged in any row.

## 9. What this licenses, and does not
9.1 Licenses (only if frozen, reviewed, and a row of 8 fires): a reading of "mean d above M on the encoder tier" (C1), a powered
    null for it (C2), or an honest INCONCLUSIVE with its mde (C3).
9.2 Does not license (READ r8 6.2, 6.3): any fix arm, M or A_BLOCK, f or A_TOL for an arm row, a landing, a push, a daemon start,
    a change to a D14 constant, a no-encoder reading, a tier comparison, reopening D-616, or the use of the planted instrument.
    An arm row would owe its own encoder-tier positive control with a bar (READ r8 4.7), which D4b leaves unplanned.

## 10. CLAIMS NOT VERIFIED
V1  Normal tail values in 4.2 and 4.3 (3.75, 0.0056, 0.0236, power Phi values) are recalled, not computed. OWED by code.
V2  The O'Brien-Fleming-type inflation factor (about 1.02), the t quantiles at df 138, and b_4 (about 1.7 to 1.8) are recalled.
V3  Exact b_2, b_3, b_4, cap, power at the cap, type I under the real shape: all OWED to simulation (4.6) before freeze.
V4  r8 hashes and assets unchanged since r8: not checked by me. The compiled extension equality is shown only at ten r8 lines.
V5  ZEROTAIL child wall at 46 s: HYPOTHESIS (r8 7.2); I did not read the r8 measured pilot wall.
V6  Validity rate 0.9375 is 30 of 32 attempts (READ) and is borrowed for 180-attempt sizing; a drift is possible.
V7  Seed freshness of 7000-7199 is not searched. Projects-wide freshness has never been verified (r8 3.1).
V8  M = 0.03 and Delta = 0.03 carry no READ justification as meaningful effects; they are a default and a drafted size.
V9  The pilot S is estimated on 30 pairs, one block, possibly non-normal (skew -0.394, READ); the chi-square interval assumes
    normal d; the bootstrap interval of S was 0.09181 to 0.15083 (READ), so the 80 percent bound 0.14180 is not a hard ceiling.
V10 I did not read r8 sections 4, 8 or 9, the freeze record, the pilot jsonl, or any d value; whether the P1 gate parses this file.
V11 The P8 text READ here says a null names its scale; "re-test axis" for a harm null is undecided (Q8).

## 11. OPEN QUESTIONS (owner)
Q1  MARGIN: register M for this campaign. Default 0.03 (r8 reading scale). What accuracy difference matters? OWNER, not the drafter.
Q2  Smallest effect of interest above M (Delta). Default 0.03 (so mu_1 = 0.06, n 139 fixed, cap 144). Sensitivity 3.2: Delta 0.05 gives n 50; 0.02 gives n 311.
Q3  Cost acceptance: expected about 241 min, worst about 285 min (4.6 h), 2 children per attempt, one at a time. Go or smaller Delta.
Q4  Looks: 4 equal looks at 36/72/108/144 valid pairs, OBF-type. Prefer 3 looks or Pocock-type (more early power, bigger cap)?
Q5  Re-pin scope (7.3): hash checks + one P0/P6 pair, or a full E0 and nine-child pin as in r8?
Q6  Halt-resume: continue at the next unrun seed (drafted) or re-run void seeds as r8 did?
Q7  Whether a bias-adjusted effect size at an early stop is wanted at all, or only the crossing.
Q8  For a C2 null: P8 item 2 names a 10x re-test axis; is the axis here ticks, units, or none (a harm null, no deletion)?
