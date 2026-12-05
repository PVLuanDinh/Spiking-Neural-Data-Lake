# PREREG-D14-ENCODER-CAMPAIGN r3 (DRAFT r3, round 11, 2026-11-28, UNFROZEN, PANEL- AND JUDGE-REVIEWED; rounds 4-5 confirmed with conditions (CONFIRM-CAMPAIGN-r3-opus.md); the round-6 to round-9 folds are not re-read by the panel (rounds 9 to 10b were read as diffs by a reviewer: CONFIRM3-CAMPAIGN-r3-opus.md up to round 9b, and CONFIRM4-CAMPAIGN-r3-opus.md, CONFIRM, rounds 10-10b; the round-11 edit corrects five stale record lines only, and its reviewer read is recorded outside this file, in the freeze record) (the driver itself was reviewed and confirmed: REVIEW-DRIVER-r1-opus.md, CONFIRM-DRIVER-opus.md; its last fold was read by the orchestrator, not re-read by the reviewer); CONFIRM2-CAMPAIGN-r3-opus.md (CONFIRM WITH CONDITIONS) read the rounds 7-8 text and its conditions are folded in round 9, and the "freeze-ready" of CONFIRM-CAMPAIGN-r3-opus.md is SUPERSEDED (it judged text with no driver); NOTHING IS RUN FROM IT)

STATUS: r3, 2026-11-28, DRAFT, UNFROZEN, PANEL- AND JUDGE-REVIEWED; rounds 4-5 confirmed with conditions (CONFIRM-CAMPAIGN-r3-opus.md). Only the owner's typed word freezes it. Supersedes r2 (DRAFT, UNFROZEN; the r2
file keeps its own hash) in full: this file is self-contained. Written by a Sonnet text-writing lane (SNDL) that ran no code and
computed no number: every figure is READ from a named file, or is a hand computation marked "hand-computed, unverified", or is a
placeholder token owed by a run. Tags: READ (file and section), DERIVED (hand arithmetic shown), HYPOTHESIS. This file edits
nothing, runs nothing and licenses nothing until it is re-paneled (C-12), frozen by the owner, and every line marked
"RUN BY THE ORCHESTRATOR BEFORE FREEZE" has been run.
Sources READ in full (round 2 adds CALIBRATION-RESULT-r2.md and DEBATE-R3-VERDICT-fable.md): PREREG-D14-ENCODER-CAMPAIGN.r2.md; REVIEW-CAMPAIGN-r2-opus.md (conditions C-1..C-12, section 9 list);
DEBATE-VERDICT-opus.md (context; its M and Delta are REPLACED); CALIBRATION-RULE.r2.md (BINDING for statistic, spending,
calibration, cap loop); REVIEW-CALIBRATION-r2-opus.md; CALIBRATION-RESULT.md (the r1 run: SUPERSEDED as a design, context only).
ROUND 2 (same day): the calibration ended exit 0 (CALIBRATION-RESULT-r2.md: cap 224) and every CAL:... token is replaced by the value copied from that file, with its section
reference (table below). The fable debate verdict DEBATE-R3-VERDICT-fable.md (D-680) is ADOPTED (D-682); its registered wording for I1-I9 is folded verbatim where it is named. Still owed:
the futility acceptance run (done in round 3). Rounds 2 and 3 were written by the same text-only lane: no code run, values copied, hand arithmetic marked.
ROUND 3 (same day): FUTILITY-RESULT.md (exit 0, FUTILITY ADOPTED) fills the last three tokens; SEED-FRESHNESS-r3.md replaces the seed hypothesis; the FINAL DEBATE-R3-VERDICT-fable.md (changed
after its first write) was re-read and the round-2 wording re-checked against it: mismatches found and fixed are listed in the change log (round 3). NO FUT TOKEN REMAINS (round 3).
ROUND 4 (same day): JUDGE-C1C2-r3-opus.md (the C1-C4 sentences and the C4 row text are the judge's, replaced verbatim) and REVIEW-CAMPAIGN-r3-opus.md (AGREE WITH CONDITIONS; MUST 1-5 and SHOULD 6-9 folded, the fold is NOT re-panelled) are applied;
PREFREEZE-CHECKS-r3.md is read. ROUND 5: OUTCOME-PROBS.md (outcome_probs.py exit 0, self-checks all PASS; REVIEW-OUTCOME-r1-opus.md AGREE) fills the last two tokens, S_C2* and the outcome table. NO TOKEN REMAINS.
The r8 pilot is untouched: nothing of r8 section 4 is re-run, re-drawn or re-tuned. The pilot mean is never used to justify
M, Delta or the cap. I did not open any pilot jsonl file.

## PLACEHOLDERS (round 2: only the FUT tokens remain; the CAL values below are COPIED from CALIBRATION-RESULT-r2.md, script sha256 79ef78986657f8a622a7e28b05897625f2662afdc658c51c3fae3840ddce46a9, exit 0)

| formerly | value now in the text | section of CALIBRATION-RESULT-r2.md |
|---|---|---|
| CAL:cap | 224 valid pairs (216 and 220 failed the gate; 224 passed) | RESULT (Final cap); Cap loop (R7) |
| CAL:looks | 56 / 112 / 168 / 224 | RESULT (looks) |
| CAL:attempts | 280 | RESULT (attempts cap) |
| CAL:a | a' = 0.0410 | RESULT (Accepted a') |
| CAL:b1..b4 | 3.9232 / 2.6661 / 2.1180 / 1.8075 | RESULT (Boundaries z_1..z_4) |
| CAL:spend | cumulative 0.000044 / 0.003853 / 0.018291 / 0.041000; integrated H0 crossing equal, max abs diff 3.19e-08 | RESULT (Spend; Integrated H0 crossing) |
| CAL:typeI-normal | 0.04099 (p + 2 SE 0.04139) | Per-shape type I, row 0 |
| CAL:typeI-pilot-shape | 0.04468 (p + 2 SE 0.04509) | Per-shape type I, row 1 |
| CAL:typeI-max | 0.04923, shape boot15 (p + 2 SE 0.04966); boot08 0.04921 | Per-shape type I (Maximum type I over F) |
| CAL:power-at-Delta | P(cross) at excess 0.03, S0 0.14180: 0.9173 normal / 0.9117 pilot shape / 0.9063 worst boot08, no futility | R8.1 |
| CAL:cross-at-excess-0.01 | S 0.14180: 0.2412 normal / 0.2479 pilot shape / 0.2546 worst boot08 | R8.1 |
| CAL:cross-at-excess-0.015 | S 0.14180: 0.4298 normal / 0.4314 pilot shape / 0.4338 worst boot08 | R8.1 |
| CAL:seq-mde | 0.0298 (max over F, shape boot08, S 0.16781); normal 0.0294 | Cap loop (R7) last row; R8.3 |
| CAL:worst-minutes | 433.8 min (280 attempts) | RESULT; Cap loop (R7) |
| CAL:S3star | 0.12876 = the smallest of the three R8.3 values (0.13117 normal, 0.12988 pilot, 0.12876 worst boot08): an orchestrator CHOICE, flagged for review | R8.3 |
| CAL:inflation | 1.033 (N_seq 156 / N_fixed(a') 151); against N_fixed at 0.05 (140) the ratio is 1.114 | R8.4 |
| CAL:headroom | 1.436 (cap 224 / N_seq 156) | R8.4 |
| CAL:Nfixed-a | 151 at a' = 0.0410 | R8.4 |
| CAL:R8-table | the whole R8.1 table, Appendix A below, copied unchanged | R8.1 |

ROUND 3 FILLS (copied from FUTILITY-RESULT.md, script sha256 prefix 0f27f8bef8ee, exit 0: "FUTILITY ADOPTED: PASS line met for all 22 shapes"):
| formerly | value now in the text | section of FUTILITY-RESULT.md |
|---|---|---|
| FUT:power-with-futility | P(C1) with the rule ON at excess 0.03, S0 0.14180: 0.9173 / 0.9117 / 0.9063 (normal / pilot shape / worst boot08); minimum over F 0.9063 (boot08); equal to the rule-OFF value to 4 decimals | Acceptance run table (P(C1) ON); PASS line |
| FUT:P-stop-under-H0 | P(C4) at excess 0, normal / pilot shape / worst boot08 / maximum over F: S 0.12483: 0.44150 / 0.41446 / 0.37006 / 0.52038 (boot09); S 0.14180: 0.02856 / 0.01299 / 0.00792 / 0.05390 (boot20); S 0.16781: 0.00000 / 0.00001 / 0.00000 / 0.00012 (boot07); boot15 (largest type I in F): 0.37032 / 0.00930 / 0.00000 | Acceptance run table (P(C4)); "Maximum P(C4) over F and all cells: 0.52038 (shape boot09, S 0.12483, excess 0.000)" |
| FUT:lost-S-high | 0.00000: the maximum LOST at S 0.16781, excess 0.03, over all 22 shapes (printed to 5 decimals; every shape prints 0.00000) | Acceptance run table (LOST); PASS line (LOST+2SE 0.00000 at S 0.16781 for every shape) |

TOKENS LEFT: NONE (round 9b): the report sha256 is filled (INSTRUMENTS and 8): the final sha256 of campaign_report.py (the report code, final; REVIEW-REPORT-r1-opus.md AGREE WITH CONDITIONS, MUST 1-2 and SHOULDs folded; CONFIRM-REPORT-opus.md; self-check report-selfcheck-r3.log, 31 PASS lines (DONE 17)). The driver sha256 is filled in INSTRUMENTS (2b85caa1d1bc...). ROUND 5 FILLS (copied from OUTCOME-PROBS.md; script sha256 prefix fc0ef762f4d6; OUTCOME-RULE.r1.md reviewed by REVIEW-OUTCOME-r1-opus.md, AGREE):
| formerly | value now in the text | section of OUTCOME-PROBS.md |
|---|---|---|
| C2:S-star | S_C2* = 0.16905 (= 0.03 / 0.17746; delta_seq = 0.17746 SD units, the maximum over F, shape boot08) | delta_seq table, "Maximum over F: 0.17746 (boot08) ; S_C2* = 0.03 / 0.17746 = 0.16905" |
| C2:probs | the table in 8 (C2 threshold) and the six "Max P(C3) over F" lines, copied verbatim | Outcome probabilities per shape and cell; the six "Max P(C3) over F" lines |
The old token names of rounds 1-4 survive only in the "formerly" columns and the history, written without brackets.

## D. Decisions (typed by the owner in the orchestrator tab; verbatim; each with its D-row)

D-670 (launcher relay): "Tell it to determine the best value through debate rounds, I'm not sure"
    -> the debate and judge returned M = 0 and Delta = 0.04 (D-671, DEBATE-VERDICT-opus.md). THAT PAIR IS NOW REPLACED by D-676.
    The debate is kept as history only; its M, Delta, cap 116 and boundaries are not used.
D-676 (owner): "M 0.03, effect 0.03"
    ORCHESTRATOR'S READING, printed as a reading: M = 0.03 is the MARGIN; Delta = 0.03 is the GAP ABOVE M, so the design is powered
    for a true mean of M + Delta = 0.06 (DERIVED 0.03 + 0.03, hand-computed, unverified); a crossing claims that the paired
    mean difference is above 0.03. The owner's words give no consequence-derived accuracy size; none is claimed here.
D-677 (owner): "cost 7.5 h ok", given after being quoted "about 232 valid pairs in at most 290 attempts, worst case about 7.5 h"
    READING: the cap is AT MOST 232 valid pairs and 290 attempts (232 / 0.80 = 290); worst case 449.2 min plus E0 3.1 min = 452.3 min =
    7.54 h (hand-computed, unverified; CALIBRATION-RULE.r2.md R7 gives 449.2 and 452.3 and the review re-did it by hand: 449.17).
    The owner's word covers a cap up to 232. It does not cover a larger cap: exit 4 returns the question to the owner.

D-680 (owner): "run debate rounds with fable advisors and pick the best option, I approve every decision"
    -> a fable debate and judge returned DEBATE-R3-VERDICT-fable.md (items I1-I9 and conditions).
D-682 (orchestrator record, under D-680): the verdict is ADOPTED. Its registered wording is folded verbatim into 0.3, 4.6, 4.8, 4.9, 6.3, 7.3 and 8 (C2, C4, NULL-RECORD lines), and Q4-Q8 are closed
    "DECIDED by fable debate, D-682". The owner's own typed words for D-682 were not given to this lane; only D-680 is quoted.
    The calibration result (cap 224, a' 0.0410) is within D-677: 224 <= 232 and 280 <= 290; cost 436.9 min = 7.28 h against 452.3 min = 7.54 h.

## 0. Scope, scope limit, and what is NOT used
0.1 A sequential, pre-registered replication campaign of the contrast d on the ENCODER tier. It is the only thing the finished pilot
    licenses (READ RESULT-r8.md sections 4, 6.1: "a SEPARATE pre-registration of a sequential encoder-tier campaign (looks, alpha
    spending, futility bound, hard cap, P1 amendment), sized from the 80 percent upper bound of S").
0.2 SCOPE LIMIT, verbatim (READ RESULT-r8.md, "SCOPE LIMIT (r8 0.3, attaches to every reading below)"), attached to EVERY reading of this
    campaign:
    "Measured on the D14 tree e0958ec3 loaded with the main checkout's five model assets (the encoder tier), 800 ticks, CPU,
    one block of fresh seeds. It says nothing about the no-encoder tier, and it is not a run of the daemon's own checkout
    code. D14-DIAG and A43 readings stand."
    (The campaign's own block is a different block of fresh seeds; that clause changes only in the seed range, see 5.)
0.3 REUSED BY REFERENCE, unchanged: tree lanes/d14-nab-e0958ec3 at e0958ec3; ONE instrument folder, lanes/tickets/D14-ENCODER-TIER-1123/ref-r8 (the frozen r8 instruments:
    the eleven files of INSTRUMENTS below), with d14_acc_dir.py (full hash d681d91f..., held in lanes/tickets/D14-RESERVOIR-DEFAULT, hash-pinned) and the analysis constants (D-686, J9, verdict wording, verbatim: "the frozen harness folder lanes/tickets/D14-ENCODER-TIER-1123/ref-r8; outputs in lanes/d14-encoder-pilot-1123"; that folder holds run outputs, no .py); the env ALLOWLIST (r8 2.4), the five
    assets and their sha256 values (r8 2.5), the retry rule (r8 2.6), the flow rule (r8 2.7), the validity rule (a seed counts when both
    arms are valid, pairwise, arm_valid reason alone), and the estimand d = E(ZEROTAIL) - E(LIVE), E = mean of refits 11 to 20 (READ
    PREREG-r8.md sections 1.1, 2.1-2.7). Sign convention of r8 kept: a positive d means ZEROTAIL's held-out accuracy is higher.
    ONE HASH RULE (C-1): at freeze, and again under the lock before the re-pin and at every resume, every file and asset is re-hashed against its r8 hash; ANY difference
    is a HALT, reported, never folded and never answered by re-running E0 and carrying on (7.3). RUN BY THE ORCHESTRATOR BEFORE FREEZE: the
    re-hash of every file listed in INSTRUMENTS below (including the compiled extension, r8 value 918dabe93a8c...; D-682 I1) and the tree head against the r8 values, with a PLANTED RED (C-2; the extension check sits inside that red): a
    copy of one file altered by one byte must make the same script report a difference, and that red is shown BEFORE the real check
    counts. J9 PROOF (D-686, DONE: item 14 of section 10, run by the orchestrator): pc.own_shas() equals the own_shas key of PIN-r8 P0 and of the PILOT-r8 header (the script reads that key only), with a one-byte red.
    HYPOTHESIS that all hashes are unchanged (READ RESULT-r8 disclosure: the compiled extension 918dabe93a8c was equal at ten
    r8 lines only).
0.4 THE PLANTED INSTRUMENT IS NOT USED (READ RESULT-r8.md section 2: D4b stopped; "licensed f: []"). No planted read, no A_TOL, no f, no
    ladder run. NO ARM IS JUDGED. No fix arm, no NOISE arm, no X arm; only LIVE and ZEROTAIL (and the P6 environment child at re-pin, 7.3).
0.5 DOES NOT license (READ PREREG-r8.md 6.3, RESULT-r8 4): a landing, a push, a daemon start, a change to any D14 constant, a reading
    of any arm, a tier comparison, a no-encoder claim, or reopening D-616 (fix row closed, incumbent kept). The words "inferior" and
    "harmful" are never applied to an arm, and this campaign claims no harm of any kind: it asks only whether a paired mean exceeds 0.03.
0.6 NOT USED: the pilot mean and its interval (never as alternative, prior, margin, effect, cap or argument). Only the pilot SD sizes the
    campaign (S0, 3.1) and only the centred, rescaled pilot SHAPE enters the calibration (4.3), with no mean (R4 of the calibration rule).

## 1. The question
1.1 QUESTION. On the encoder tier, is the mean of d = E(ZEROTAIL) - E(LIVE) above 0.03?
    H0: mu_d <= M = 0.03.   H1: mu_d > 0.03.   One-sided, overall alpha at most 0.05 across all looks (4.3 prints the calibrated level).
    One endpoint, no multiplicity.
1.2 MARGIN M = 0.03 (D-676). The margin is the owner's stated number. No consequence-derived basis is claimed for it (the debate found
    none for any non-zero M, DEBATE-VERDICT-opus.md section 1; that finding is context, not a use of the debate's M).
1.3 SMALLEST EFFECT OF INTEREST Delta = 0.03 ABOVE M (D-676, reading in D). Alternative for power: a true mean of 0.06 (an EXCESS of 0.03
    over M). Every table calls the true mean minus M the EXCESS: excess 0 is true mean 0.03 (the null boundary), excess 0.03 is 0.06.
1.4 What it does not ask: whether any arm repairs anything, whether the contrast exists on the no-encoder tier (A43 stands), or any rate
    or mechanism.
1.5 DISCLOSURES (post-pilot choices). (1) The r2 disclosure, kept as history and SUPERSEDED where it names M, Delta and the cap (they
    are now the owner's D-676 and the calibration's): "M, Delta and the cap were chosen on 2026-11-27 by a two-round debate and a
    judge AFTER the r8 pilot's mean and interval were known to the orchestrator and the owner. The debaters and the judge were
    instructed not to use them and only the pilot SD sized the campaign; the choice is nonetheless post-pilot and is disclosed as such."
    (2) The three sentences of CALIBRATION-RULE.r2.md, verbatim:
    "The look boundaries were calibrated on the centred, rescaled shape of the 30 valid r8 pilot values and 20 bootstrap resamples of it,
    with type I held at or below 0.05 for the worst shape over that bootstrap spread; the pilot mean entered nowhere. M = 0.03 and
    Delta = 0.03 were stated by the owner after the pilot mean was known. The 232 cap line and the cost acceptance were also set
    after the pilot mean was known."

## 2. Estimator, statistic, and validity
2.1 STATISTIC (BINDING from CALIBRATION-RULE.r2.md R1; the calibration applies to nothing else). At look k, with n_k valid pairs, mean_k and
    S_k the sample SD of d (n_k - 1 divisor):
        T_k = (mean_k - 0.03) / (S_k / sqrt(n_k)),     z_k = Phi^-1( F_t(T_k; n_k - 1) ),     cross when z_k >= b_k.
    4 equal looks at n_k = 56 / 112 / 168 / 224. If the analysis computes anything else (another margin, another standardiser, no per-look t
    mapping), the calibration does not apply and the file is void. LOCATION-SHIFT ASSUMPTION (calibration R1): the calibration assumes
    the data around M have the shape of the pilot data around its own mean; this is an assumption, stated, not tested by the campaign.
2.2 VALIDITY. A seed counts only when both arms pass arm_valid and the env and tier rules, both endpoints present (READ r8 1.1). Attempts
    are consumed in order from the first campaign seed. An arm_valid failure is FINAL and counted (r8 2.6). A child failure is retried
    once on a new throwaway home and pyc prefix (r8 2.6). An env or tier rule failure HALTS (7.4). INCOMPLETE SEED (C-9): a seed that
    lacks a complete pair line at a halt is re-run under the SAME seed number; same-seed runs are deterministic (READ RESULT-r8:15 found
    130 of 136 paths equal), so the re-run is unbiased; no seed is skipped and none is re-drawn.
2.3 STOPPING reads validity and the registered boundaries ONLY (6). No stop, look, seed choice or analysis choice reads d, mean_k or S_k
    except the single registered boundary comparison at a look (2.1, 4.4), the look-3 futility comparison (4.6) and the S_k report (6).

## 3. Sample size (P1): sized from the 80 percent upper bound of S

3.1 SD. S_pilot = 0.12483 (n 30); chi-square 95 percent interval 0.09942 to 0.16781; 80 percent upper bound 0.14180 (READ RESULT-r8.md
    section 3). DERIVED check: 0.12483 x sqrt(29 / 22.475) = 0.12483 x 1.1359 = 0.14180 (chi2(0.2, 29) = 22.475, READ PREREG-r8.md 3.3;
    the review hand-checked sqrt(29/22.475) = 1.1359). THE PRE-REGISTERED SIZING SD is S0 = 0.14180 (r8 6.1 wording). The upper chi-square
    limit 0.16781 is the SD at which the sequential mde is gated (4.7).
3.2 FIXED-SAMPLE TARGET at an excess of 0.03, one-sided alpha 0.05, power 0.8, S0: exact one-sample t n_t = 140 (READ r2 3.5 citing
    DEBATE-TABLE.md formula: "Delta 0.03 n_t 140"; DERIVED normal check ((1.6449 + 0.8416) x 0.14180 / 0.03)^2 = (11.753)^2 = 138.1,
    so 139 in the normal approximation and 140 exact, hand-computed, unverified). FIXED TARGET = 140 valid pairs at level 0.05. At the
    calibrated level a' the fixed target is 151 (printed by the calibration, R8.4).
3.3 CAP, INFLATION AND HEADROOM (C-7), as a stated choice. Cap = 224 valid pairs. The cap is NOT "target x inflation" alone. With the
    calibration's definitions (CALIBRATION-RULE.r2.md R8): N_seq = the smallest cap (multiple of 4) at which the 4-look design (boundaries
    b(a'), t mapping, normal shape, excess 0.03, S0) crosses with probability at least 0.8; inflation = N_seq / N_fixed(a') = 1.033;
    headroom = 224 / N_seq = 1.436. IDENTITY: 224 = 151 x 1.033 x 1.436 (each factor
    printed, so "x headroom" is a number and not a residue). Reference: N_fixed at level 0.05 is 140 (3.2); the inflation against that
    figure is also printed by the calibration.
    REASON FOR THE HEADROOM, a CHOICE and not a P1 requirement: it keeps the C2 null reachable across the credible SD range up to the
    chi-square 95 percent upper limit 0.16781, under the sequential-mde criterion (8, C2): the cap is the smallest multiple of 4, at least
    216 and at most 232, whose max-over-F sequential mde at S 0.16781 is at most 0.03 (CALIBRATION-RULE.r2.md R7). P1 itself requires power
    at least 0.8 at the cap at S0 only; the REVIEW-CAMPAIGN-r2-opus 2.2 RULING reads POLICIES.md:187-188 as a floor, so a larger cap meets
    it a fortiori, and accepts the "x headroom" reading on two conditions (the split is computed, above; the gate parses the cap, 3.5).
    RESULT (CALIBRATION-RESULT-r2.md, Cap loop R7): cap 216 failed (0.0303), 220 failed (0.0301), 224 PASSED (0.0298); exit 0. The pass margin is thin (see PLACEHOLDERS).
3.4 POWER. P1 power at the cap at S0 for an excess of 0.03: 0.9173 / 0.9117 / 0.9063 (normal / pilot shape / worst boot08) (rule OFF; with the look-3 rule ON: 0.9173 / 0.9117 / 0.9063, minimum over F 0.9063, equal to OFF to 4 decimals, FUTILITY-RESULT.md). The power at S 0.16781 is not a P1 requirement; it is gated through the sequential mde: 0.0298
    (must be at most 0.03). A quoted power that ignores futility is not the power of the registered design: both are printed.
3.5 P1 FIELD BLOCK (C-11; the fields POLICIES P1 amendment names, one per line, so the sample-size gate has each to count):
    measured SD: S_pilot = 0.12483 (n 30); sizing SD S0 = 0.14180 (80 percent upper bound)
    effect: M = 0.03, Delta = 0.03 above M, alternative true mean 0.06
    fixed-sample target at power 0.8: 140 valid pairs (alpha 0.05, exact t, S0); 151 at level a'
    looks: 4 equal looks at 56 / 112 / 168 / 224 valid pairs
    spending function: alpha*(t; a) = 2 - 2 Phi(z_(a/2) / sqrt t), t = n_k / cap, a = 0.0410
    futility: look 3 only, automatic two-condition rule (CP_3 < 0.10 and S_3 <= 0.12876, 4.6), ADOPTED by the futility acceptance run (FUTILITY-RESULT.md)
    cap: 224 valid pairs; attempts cap 280
    simulation guard: planted null SC(iii), planted effect SC(iv), type I over F (4.3), futility acceptance (4.6)
    RUN BY THE ORCHESTRATOR BEFORE FREEZE (first run DONE, PREFREEZE-CHECKS-r3.md; re-run owed on the final bytes): gates/sample_size_gate.py --assert on this file (C-11), with a PLANTED-MISSING-FIELD RED: a
    copy of this file with one field line deleted must make the gate fail, and that red is shown first; then the gate is run on the
    real file and its output is counted (how many fields it found; whether it parsed 224 as the cap). Whether the gate parses this
    block's syntax is HYPOTHESIS.

## 4. Group-sequential design

4.1 Information is counted in VALID PAIRS. Maximum information = the cap Nmax = 224. K = 4 looks at equal information fractions 0.25,
    0.50, 0.75, 1.00, i.e. 56 / 112 / 168 / 224. A look is taken exactly when the valid-pair count reaches a look count, in seed order, and at no
    other time. The campaign stops only at a look (or at the attempts cap, 4.8) and only on a written boundary. Seeds added after an
    unregistered look void the reading (READ P1 amendment item 2).
4.2 SPENDING FUNCTION (formula restored, C-9). Lan-DeMets O'Brien-Fleming-type:
        alpha*(t; a) = 2 - 2 Phi( z_(a/2) / sqrt(t) ),   t = n_k / cap = 0.25, 0.5, 0.75, 1,   z_(a/2) = Phi^-1(1 - a/2),
    the last cumulative spend equals a exactly; a is the one scalar a' = 0.0410 (the calibrated level, at most 0.05). Cumulative spend at
    looks 1-4: 0.000044 / 0.003853 / 0.018291 / 0.041000. The incremental spend per look is the difference of consecutive cumulative values.
4.3 BOUNDARIES AND CALIBRATION (C-4, C-5; the rule is CALIBRATION-RULE.r2.md R2-R6, binding, and is not restated beyond what is needed here).
    Boundaries b_1..b_4 (reject H0 when z_k >= b_k) = 3.9232 / 2.6661 / 2.1180 / 1.8075, by NUMERICAL INTEGRATION of the sequential
    normal density (no Monte Carlo), solved look by look so the cumulative H0 crossing equals 0.000044 / 0.003853 / 0.018291 / 0.041000 to within 1e-5 (self-checks R9
    (i), (ii), (vii) of the rule). The scalar a' is the LARGEST value on the grid 0.0500, 0.0495, ... 0.0300 for which, for every one of the
    22 shapes of F (normal; the centred pilot shape; 20 bootstrap resamples of it), the simulated type I p satisfies p + 2 SE <= 0.05, with the
    per-look t mapping, 1,000,000 campaigns per shape. Reported: type I normal 0.04099 (p + 2 SE 0.04139); centred pilot shape 0.04468 (p + 2 SE 0.04509);
    maximum over F 0.04923 (boot15; p + 2 SE 0.04966). No pilot mean, LCB or UCB is printed and no per-seed d is printed or written.
    r2's recommendation of "option (a)" (registering the type I of 0.0564 as printed) is DROPPED: it was rejected by REVIEW-CAMPAIGN-r2-opus
    3.1 and replaced by this calibration.
    THE THREE DISCLOSURE SENTENCES of the calibration rule (verbatim; they also stand in 1.5):
    "The look boundaries were calibrated on the centred, rescaled shape of the 30 valid r8 pilot values and 20 bootstrap resamples of it,
    with type I held at or below 0.05 for the worst shape over that bootstrap spread; the pilot mean entered nowhere." /
    "M = 0.03 and Delta = 0.03 were stated by the owner after the pilot mean was known." /
    "The 232 cap line and the cost acceptance were also set after the pilot mean was known."
    GUARANTEE'S LIMIT (the rule's "does NOT cover"): the guarantee holds over F, with the t mapping, at true excess 0 only; the real d may
    differ from every shape in F. DONE (round 2): the calibration (calibrate_boundaries_r2.py, sha256 79ef7898...) ran with its planted reds R9 (i)-(vii) passing (CALIBRATION-RESULT-r2.md, Self-checks); the results above are
    copied unchanged. The orchestrator re-confirms the file hashes at freeze.
4.4 TYPE I STATEMENT. Overall one-sided type I is at most 0.05 for every shape in F at the calibrated boundaries (largest over F:
    0.04923 (boot15; p + 2 SE 0.04966)). The nominal 0.05 is an upper bound; the used level is a' = 0.0410. For a shape outside F nothing is claimed.
    DISCLOSURE (P8 item 4; REVIEW-CAMPAIGN-r3-opus MUST 5): FUTILITY-RESULT.md prints rule-OFF type I 0.0501 for boot15 at 200,000 campaigns. The rule-ON value is 0.05013, so the gap lies between the two simulations, not in the rule.
    That is about 1.9 SE above the 1,000,000-campaign 0.04923 (SE of the 200,000-campaign estimate about 0.00048; both hand-computed, unverified, as the reviewer gives them). The registered figure is the calibration's.
    DISCLOSURE (D-686, J8): the calibration ran with UNROUNDED boundaries (the integrator's values); the campaign uses the four-decimal literals 3.9232 / 2.6661 / 2.1180 / 1.8075. The effect of that rounding on type I is NOT VERIFIED (4.10).
4.5 FUTILITY ALPHA. Futility is NON-BINDING: the boundaries and a' are computed as if futility never fires, so type I is unchanged whether or
    not a futility stop is taken (a stop can only remove crossings). The alpha that governs the futility LAWFULNESS TEST (P1 item 2: the mde at a
    pre-registered look, from the PRE-REGISTERED SD S0 at the design's alpha, must be at or below the claimed effect) is the CALIBRATED level
    a' = 0.0410, the stricter of the two; the value at alpha 0.05 is printed beside it. CONFIRMED by D-682 (verdict I6). Rider (P8 item 1 letter): the NULL-RECORD prints the fixed mde at one-sided 0.05 (the format) AND at a'; the C2/C3 split is decided by the sequential mde at b(a'), the stricter.
4.6 LOOK-3 FUTILITY RULE (C-6; ADOPTED: DEBATE-R3-VERDICT-fable.md I4, I5, I7, D-682; ACCEPTED by FUTILITY-RESULT.md, exit 0, rule FUTILITY-RULE.r1.md). A futility look exists only if the exact-t mde at look 3
    from S0 at level a' is at or below 0.03: READ CALIBRATION-RESULT-r2.md R8.2: look 3 (n = 168) 0.0284 at a' = 0.0410 and 0.0273 at alpha 0.05; look 2 (n = 112) 0.0348 and 0.0335, above 0.03. FUTILITY-RESULT.md recomputed
    the look-3 value (0.0284, "CONDITION 2 met") and its planted red (alpha 0.001 gives 0.0436, above 0.03). Look 3 is the only futility look.
    REGISTERED WORDING (verdict I4, final file, verbatim with the value filled): "At look 3 with no crossing the campaign STOPS as C4 if and only if BOTH (i) CP_3 < 0.10 and (ii) S_3 <= 0.12876. After freeze no one may order a
    futility stop, or a continuation past a met rule. Non-binding means only that b_k and a' are computed as if the rule did not exist."
    CP_3 WORDING (verdict I7, verbatim with b_4 filled): "CP_3 = 1 - Phi( ( 1.8075 sqrt(n_4) - z_3 sqrt(n_3) - (n_4 - n_3) x 0.03 / S_3 ) / sqrt(n_4 - n_3) ): the normal-approximation probability of crossing at look 4 given
    the t-mapped z_3, under excess 0.03 with S_3 as the SD; b4 is b_4(a')." Here n_3 = 168, n_4 = 224. The cut 0.10 is a CHOICE (convention), fixed now. S_3* = 0.12876 is the smallest of the three R8.3 values (0.13117 normal,
    0.12988 pilot shape, 0.12876 worst boot08): an orchestrator CHOICE, flagged for review.
    WHAT THE RULE DOES IN PRACTICE (READ FUTILITY-RESULT.md). It can only fire when S_3 <= 0.12876. At a true S near 0.168 it NEVER fires in practice: P(C4) at excess 0, S 0.16781, is 0.00000 / 0.00001 / 0.00000 (normal / pilot / worst boot08), at most
    0.00012 over F. At S0 0.14180 it fires a few percent of the time at excess 0: 0.02856 / 0.01299 / 0.00792, at most 0.05390 over F (boot20). At S 0.12483 it fires often at excess 0: 0.44150 / 0.41446 / 0.37006, at most 0.52038 over F
    (boot09, the overall maximum P(C4)); there the expected saving is up to 55.843 min per campaign (boot09, excess 0; the table's own figure). At excess 0.03 it all but vanishes: P(C4) at S0 0.00032 / 0.00004 (normal / pilot).
    COSTS TO POWER AND TYPE I: power at excess 0.03, S0, rule ON: 0.9173 / 0.9117 / 0.9063 (normal / pilot / worst boot08; minimum over F 0.9063), equal to rule OFF to 4 decimals. LOST (stop as C4 and would have crossed at look 4)
    at excess 0.03: at most 0.00008 at S 0.12483 (boot18), at most 0.00006 at S 0.14180 (boot09 and boot20 tie), 0.00000 at S 0.16781 for every shape (the maximum LOST at S 0.16781 is 0.00000). Maximum rule-ON type I over F: 0.05013 (excess 0,
    printed as is; the rule can only remove crossings, and the registered type I is the calibration's 0.04923; the 0.05013 is the rule-ON figure at 200,000 campaigns and the gap lies between two simulations, not in the rule: see 4.4). PASS LINE (verdict condition 1, final: LOST + 2 SE <= 0.001 at S 0.16781 and <= 0.01 at the other two S, power ON at S0 >= 0.80): met for all 22 shapes (PASS lines of FUTILITY-RESULT.md).
    DECLARED DEVIATION: the verdict asks P(C2) and P(C3) per cell; the acceptance run did NOT simulate them (they need the data-side mde). One column, "no crossing" (neither C1 nor C4), is printed instead. P(C2) and P(C3) are not
    quoted from that run; they are in OUTCOME-PROBS.md (8, C2 threshold). Not covered: a real d outside F, CP_3 treating S_3 as known.
    The C2 sentence does not carry the LOST figure (final verdict: "LOST per S is printed beside the C2 sentence"); see C2.
4.7 HARD CAP and the cap loop (CALIBRATION-RULE.r2.md R7, binding). Start cap 216, step 4, hard line 232. Gate: the max over F of the sequential mde (the excess crossed with probability 0.8,
    looks 1-4, no futility) at S = 0.16781 is at most 0.03. RESULT (CALIBRATION-RESULT-r2.md, R7): 216 gave 0.0303 and 220 gave 0.0301 (raise cap); 224 gave 0.0298 (boot08), normal 0.0294: PASS.
    Final cap 224, max-over-F sequential mde 0.0298. THE PASS MARGIN IS THIN: 0.0298 against 0.03, simulation error about 0.0003; the outcome is a registered rule on fixed seeds from one run.
    Hard line (not reached): 232 -> 290 attempts, 449.2 min + E0 3.1 = 452.3 min = 7.54 h (rule R7; hand-computed, unverified).
4.8 ATTEMPTS CAP AND ITS TERMINAL RULE (C-9). Attempts cap = ceil(cap / 0.80) = 280 (at the hard line: 232 / 0.80 = 290). The validity
    floor 0.80 is the r1 rule; a floor equal to the pilot's own point rate (30 of 32 = 0.9375, READ RESULT-r8) is REJECTED because the attempts cap
    would then bind about as often as not, turning a would-be C2 into a C3 by bookkeeping (READ DEBATE-VERDICT-opus section 2). TERMINAL RULE,
    registered, the option "no test" (CONFIRMED by D-682, verdict I8): if the attempts cap is reached with n < cap, NO boundary test is made beyond the last registered look
    already reached; the report is C3 with n, S_n, and the fixed mde at n. An ad hoc test at n / cap would be an unregistered look
    and is not made. At the attempts cap the report prints n, S_n, its interval and the fixed mde at n (at 0.05 and at a'); the sequential mde over the looks reached only is not computed (no registered multiplier for fewer than 4 looks). (JUDGE-CAP-AND-C1S-opus.md, replacing the round-4 sentence.)
4.9 INTERIM BLINDING (C-9; verdict I9 wording, verbatim with the value filled, D-682): "A CONTINUE look prints only: CONTINUE, the look number, n_k, attempts_k, S_k. No interval, mean_k, T_k, z_k or CP_3. Look 3
    prints CONTINUE or the C4 stop (n_3, S_3, 0.12876); no 'cut met' token exists. Disclosed: a look-3 CONTINUE with S_3 <= 0.12876 implies CP_3 >= 0.10; no registered act can use it." Attempts serve C6
    and carry no d. At a look where a boundary is crossed, the look prints the crossing, the look number, n_k and S_k. A cost or abort decision may never read mean_k, T_k, z_k or CP_3.
    PAUSE AND ABANDONED (D-686, J6, verbatim, final verdict wording): "A kill, crash, power loss, or any stop not written here is a PAUSE (7.4). After the first campaign seed no one may decline to resume. Only an owner-typed D-row ends it, as ABANDONED: no C-row, no d read, no null, never resumed, seeds spent. Nobody opens journal seed lines before a recorded stop; resume reads only kind, seed, valid." (As the verdict says, C3's trigger clause "OR an unregistered abort" is deleted.)
    (r3, aligned to the driver; CONFIRM2-CAMPAIGN-r3-opus SHOULD 8:) An ABANDONED D-row quotes the last journaled look line and its reason. A PAUSE open more than 7 days is reported to the owner. ABANDONED has its own row in 8 (not a C-row).
4.10 CONSTANTS BLOCK AND OUTPUT WHITELIST (D-686, J8, verbatim): "The literals 3.9232 / 2.6661 / 2.1180 / 1.8075, 0.12876, 0.16905 in ONE constants block govern. Crossing iff unrounded z_k >= b_k; S compared unrounded with <=. Nothing is recomputed."
    OUTPUT WHITELIST: the 4.9 tokens; per seed: number, flag, reason label, counts. Planted red (owed): a planted mean, T_k, z_k, CP_3 or d digits on stdout must be caught. DONE (item 14 of section 10; verdict condition 3): each literal equals the calibration value rounded as printed (planted red; driver SC(4), SC(9)).

## 5. Seed block
5.1 PROPOSED fresh block: 7000 onward, sized for 280 attempts. Re-pin seeds 7000-7009 (7.3); campaign attempts 7010 to
    7010 + 280 - 1 (280 attempts: 7010 to 7289, DERIVED 7010 + 280 - 1 = 7289, hand-computed, unverified); the rest
    of the block is RESERVED, never used, never added to a look. Proposed start 7010.
5.2 MUST NOT overlap (READ PREREG-r8.md 3.1, RESULT-r8, r2 5.2): SPENT seeds 6990-6993 (r8 pin, E0, identity seeds; the whole range 6990-6999 is
    kept off-limits) and 6000-6031 (r8 pilot; 6000-6049 kept off-limits), 4000-4186, 100-123, 200-338, 901-914, 921-936, 5000-5499, 20262121 up.
    DERIVED: 7000-7289 is disjoint from every listed range (the largest listed value below 20262121 is 6999).
5.3 FRESHNESS SEARCH (C-3), DONE: SEED-FRESHNESS-r3.md (file hash prefix e78d73867c73), run by the orchestrator 2026-11-28 02:30 CST, ripgrep 15.1.0 through the rtk proxy (the rtk grep wrapper not used: it collapses matches).
    POSITIVE CONTROL FIRST: pattern seed\W{0,8}6000\b hit 14 files (among them PILOT-r8-run2.jsonl, PILOT-r8.jsonl, pilot_driver.py, FREEZE-RECORD-r8.md); seed\W{0,8}6993\b hit 7 files (among them PIN-r8.jsonl with 11 lines, RESULT-r8.md,
    pin_check.py). THE BLOCK: pattern seed\W{0,8}7[0-2][0-9][0-9]\b hit 3 files, all three the campaign's own drafts (PREREG r1, r2, r3); no run file, driver, jsonl, stdout or record hit. The no-seed-context pattern \b7[0-2][0-9][0-9]\b was read
    hit by hit: GUARD_TIMEOUT = 7200, board message numbers 7033-7299 and a process id in DELEGATED-DECISIONS, a paper URL, split decimals, the drafts and calibration outputs.
    SCOPE LIMIT: six folders (lanes/d14-encoder-pilot-1123 and, under lanes/tickets, D14-D4B-DIAG-1127, D14-ENCODER-CAMPAIGN-1127, D14-ENCODER-TIER-1123, D14-FIX-RESEARCH, D14-RESERVOIR-DEFAULT) and one file (DELEGATED-DECISIONS-1028.md).
    NOT searched: the rest of lanes, the repo, the lake. PROJECT-WIDE FRESHNESS STAYS UNVERIFIED.
    READING: in that scope no seed in 7000-7299 was run or registered outside this campaign's drafts; the re-pin block 7000-7009 and the campaign block 7010-7289 are disjoint from 6990-6999.
    WHY 6990-6999 STAYS OFF-LIMITS: pin_check.py has PIN_SEEDS = tuple(range(6992, 7000)), so the r8 pin could have tried 6992..6999 (7000 itself is outside that range).

## 6. Looks, stopping, and S re-estimated at looks
6.1 STOPPING reads validity and the registered boundaries only (2.3, 4.9). No look is taken, moved or skipped on d, mean_k, S_k or any interim
    summary; the only data-dependent acts are the registered boundary comparison at a registered look and the look-3 futility comparison (4.6), which reads CP_3 and S_3 against BOTH conditions.
6.2 S RE-ESTIMATED AT LOOKS, WITHOUT INFLATING ALPHA. (i) S_k is the standardiser in T_k (2.1); the t mapping gives z exactly N(0,1) per look under
    a normal shape (calibration, R1), and the calibration tests the size over F. (ii) The looks, the cap and the boundaries are FIXED in valid pairs
    before data; S_k never changes them, never adds seeds, never moves a look. Sample-size re-estimation from the observed S is declined.
    (iii) S_k is REPORTED at every look, with its chi-square interval at a crossing look and at the end, and the sequential and fixed mde at n_k
    from S_k, for the C2/C3 split in 8. It decides no stop before the cap except through C4 (4.6), which needs BOTH CP_3 < 0.10 and S_3 <= 0.12876.
6.3 ESTIMATE AT AN EARLY STOP. A crossing at look 1 to 3 reports the crossing; the interval is not read as a fixed-sample interval. No effect size
    is claimed from an early-stop mean, nor from any C1 crossing (8, C1). No size is printed at any crossing; a mean computed later from the per-seed file is unregistered and biased upward (D-682, I2).

## 7. Controls that are not the method, harness, and cost
7.1 CONTROLS. ZEROTAIL is part of the estimand, not a control. Controls not the method itself: (a) the re-hash of the INSTRUMENTS list (d14_acc_dir.py is in it),
    the five assets and the tree head against the r8 values (script only; planted red, 0.3); (b) the P6 child (all five SNN_* empty, no-encoder) on
    each re-pin seed, an environment control that the tier attributes still distinguish the tier (READ PREREG-r8.md 2.9); (c) E0, the four-children
    equivalence of the original launcher and the copy (READ r8 2.2); (d) the REPEAT P0b equal to P0 (READ r8 2.9; it RUNS, 7.3, and is not only cited, D-682 I1). A validity rate under 0.90 is
    FLAGGED as a finding about the tier (READ r8 5.4, FLAG_RATE), not a stop.
7.2 NO SENSITIVITY CONTROL EXISTS. The planted instrument (D4b) and a NOISE arm are not used, so a NULL row (8, C2) carries the limit "sensitivity to a
    plant is NOT SHOWN by an instrument; only the endpoint's own power at n is stated".
7.3 RE-PIN BEFORE THE FIRST CAMPAIGN SEED. Hash checks of 7.1(a) (any difference is TERMINAL, 0.3); one pin pair P0 and P6 on seed 7000 (accepted if both arm_valid, else 7001..7002, at most 3 tries) with the r8 2.9 flow rule (P0 perc_seen > 0 and u_seq_sha, phi hash and endpoint differ from P6).
    After the accepted P0/P6 pair, one REPEAT child P0b runs on the same seed and must pass the r8 2.9 REPEAT rule against P0, as written there, else HALT as C5. Its 46 s is charged to the E0 reserve line (3.1 min); the R7 term + 4.6 is unchanged (verdict I1, final file, verbatim, D-682).
    THE r8 2.9 TEXT ON P0b, READ (PREREG-r8.md, the frozen r8 draft, sha prefix 0e922f620876), verbatim: line 213: "P0b a repeat of P0" (in the list of children, lines 212-213); lines 220-222, the PASS clause: "PASS: P0 shows the registered tiers (the r7 2.5 classes only: value, sha, tier, keys, snn_names, home, caller_snn; arm_valid is REPORTED for pin children, not judged) and the 2.7 flow, P0b equals P0, P6 is stdlib, every refusal and red fires as named. Any failure stops the row."
    WHICH FIELDS pin_check.py COMPARES, READ (not run): for "P0b equals P0" it calls pc.same_fields(p0, recs["P0b"]) (pin_check.py:147), whose default keys are endpoint, trajectory, phi_seq_sha, u_seq_sha and refits, each present in both records and JSON-exact (pilot_common.py:135-142).
    HOW THE RE-PIN RUNS ON SEED 7000 (D-686, J1; this settles the round-6 OPEN note): the frozen pin_check.py is not run, because it cannot run P0b alone on seed 7000 (PIN_SEEDS is range(6992, 7000) at pin_check.py:33; main takes only --out and --self-check at :359-365; run() runs all nine children at :339-342) and a reduced ORDER is a KeyError. The campaign has its OWN DRIVER, campaign_driver.py, OUTSIDE ref-r8 (own_shas globs ref-r8, so the driver is not hashed into it). J1, verdict wording, verbatim: "CALLED unchanged: snn_of, reds, arm_is_valid, tier_reasons, differs, counter, is_fault, same_fields, the pc checks, heavy_lock, wait_memory, diag_arm, reasons, append_line. Self-check oracles only: choose_seed, judge, pilot. NEW: three-seed loop, pin rows, seed body, looks, resume. No frozen name is assigned; the driver lives outside ref-r8." (r3, aligned to the driver: the oracles run in the driver self-check only.)
    J2 ROWS (D-686, verbatim; no child added): "P0 no tier-class reason; perc_seen > 0; u_seq_sha, phi_seq_sha, endpoint differ from P6; feed_ticks = percept_calls > 0; P0b equals P0; P6 is stdlib; P6 states tier:perception_tier. Any FAIL is C5."
    E0 (4 children, seed 7005, same rule) is NOT a reaction to a hash difference (a hash difference halts, C-1); E0 stays in the worst-case cost as a reserve because the owner's accepted figure (D-677) includes it. Whether a fresh E0 and the full nine-child pin are required at all: DECIDED by fable debate, D-682 (I1): option (a), E0 is a reserve line, never a step.
7.4 HALT RULE (READ r8 2.6 and RESULT-r8 3 attempt-1 precedent): A hash difference, a re-pin failure or an env or tier rule fault is TERMINAL: C5, no resume. A memory halt or the lock rule is a PAUSE: seed
    lines already written are kept and counted by validity alone; resumption continues at the next unrun seed on the SAME registered looks, except that a seed with an incomplete pair line is re-run under the same seed (2.2); no seed is skipped or re-drawn; no d is read to decide a resume.
    RESUME RULES (D-686, J5, verdict wording inside the quotation marks, final file; "Sole option: journal path."):
    1. "A terminal or stop line refuses resume (Halt classed by call site); a look line with a stop token is a stop."
    2. "Hashes, assets, tree, reds again; a difference from the header is C5. No second re-pin; without a pin-pass line the whole re-pin reruns from 7000."
    3. "Seed lines: 7010 upward, ordered, no gap or duplicate, else C5."
    4. "An unparseable line counts as unwritten only if FINAL or directly before a resume line; else C5. Resume first writes a newline (READ: append_line ends lines with one), then a resume line." (r3, aligned to the driver, which governs: at most two trailing unparseable lines count as unwritten; more, or a non-empty file of more than one line with none parsed, is C5 and nothing is written; REVIEW-DRIVER-r1-opus and CONFIRM-DRIVER-opus MUST 1.)
    5. "attempts = seed lines; n_valid = their valid flags; next seed = 7010 + attempts. An interrupted pair reruns under its number."
    6. "n_valid at a look point without its look line: the look runs before any child; a journaled look is never retaken."
    7. "PLANTED: an unbroken fake run gives J; cut after every line, mid-pair, at a look, torn line, twice; resumed seed and look lines equal J. Reds: gap, duplicate, changed hash, skipped killed seed, a check_tree Halt read as PAUSE."
    DRIVER RULES (round 8; REVIEW-DRIVER-r1-opus.md, CONFIRM-DRIVER-opus.md; the code is the reviewed one and r3 is aligned to it):
    a. A crash (any unregistered exception) is a PAUSE line carrying the exception type name only; the message is never written. A real C5 (Terminal) is caught first and is not turned into a PAUSE.
    b. An instrument check that fails BEFORE the lock is held prints TERMINAL and writes NOTHING. The orchestrator records that stdout line in a D-row, and the campaign is C5 (this is a rule about the record).
    c. A planted red that cannot run is C5 (an assertion in the red's own run raises Terminal "a planted red could not run").
    d. A tree check runs before every stop line (a tree change before a stop is C5).
    e. --out naming a file that is not this campaign's journal is refused, unwritten (the journal's header must carry seed0 7010).
    f. The terminal line of a harness fault stores seed, arm and reasons only, no arms; the resume path counts the valid flags and rebuilds the d list only inside a look or cap branch.
    g. A header write torn twice is an instrument fault, recorded by D-row and relaunched on a NEW journal (CONFIRM2-DRIVER-opus SHOULD; a rule for the orchestrator).
    h. Before launch the orchestrator checks that --out does not exist (CONFIRM2-DRIVER-opus SHOULD; a rule for the orchestrator).
    CHILD_FAILED, STALE LOCK (D-686, J7, verbatim, final verdict wording): "Second CHILD_FAILED on one seed: as frozen pilot() (READ: not in HARNESS_KINDS): counted INVALID, final. Guard: "Two consecutive seed lines invalid by CHILD_FAILED within one invocation: PAUSE." Re-pin: CHILD_FAILED is C5 (frozen choose_seed), printed as the fault; no campaign seed spent; relaunch owner-typed. Memory or lock halt: PAUSE. Stale lock: the journal carries lock-taken (pid) and lock-released lines; only the orchestrator removes it, D-row, pid proven dead."
7.5 LOCK AND MEMORY (READ PREREG-r8.md 7.5; D-686, J3 and J4, final verdict wording). J3, verbatim: "Lock found: PAUSE at once; the driver never removes a lock. Memory: before each pair pc.wait_memory(pct), defaults (Halt after 30 min = PAUSE), lock held. The driver cleans nothing (D-585..D-587)."
    J4, verbatim: "Frozen pattern; per pair yields only by a race. READ: a 900 s child timeout becomes CHILD_FAILED (attempts, C6), so every child runs locked; no other timing dependency was looked for." (the verdict's pick B: the lock = the DIRECTORY lanes/engine-1024/HEAVY-RUN.lock is taken once per driver invocation.) RIDER, verbatim: "Before each pair the driver tests for lanes/engine-1024/CAMPAIGN-YIELD.request (orchestrator-made and orchestrator-removed, D-row). Found: PAUSE; no d is read."
    The free-memory floor is pct.MIN_FREE_MB inside pc.wait_memory (8644 MB was the r8 choice, second-hand through r1). One child at a time. No daemon, no live lake, no brainstem file. Memory READ 1137 to 1138 MB peak per child
    (r8 7.2). The orchestrator checks free memory and the runtime before launch (review SHOULD 7; the 11-20 low-memory rule).
7.6 COST (C-8, rate provenance corrected). RATE: 1.533 min per attempt = 2 children x 46 s (PREREG r1 lines 175-177), DERIVED 2 x 46 = 92 s = 1.533 min (hand-computed, unverified). The orchestrator reports an
    observed rate of about 1.52 min per attempt (relayed to this lane; I did not check it). THE 1.583 FIGURE IS DELETED: its only origin was DEBATE-TABLE.md line 4, with no source, and r2 mis-cited it as borrowed
    from PREREG r1 (REVIEW-CAMPAIGN-r2-opus 1.3). WORST CASE (READ CALIBRATION-RESULT-r2.md RESULT and R7): 280 attempts, worst minutes 433.8 = 280 x 1.533 + 4.6 (re-pin 1.5 to 4.6 min); E0 reserve 3.1 min
    (it also covers P0b, 7.3); TOTAL 436.9 min = 7.28 h (433.8 + 3.1 as the lane order gives it; the division is hand-computed, unverified). That is INSIDE the owner-accepted limit of D-677 (cap at most 232 /
    290 attempts, 449.2 + 3.1 = 452.3 min = 7.54 h). The figure RESTS on 1.533: a higher true rate raises it. 436.9 min is child time, not wall time; memory waits, PAUSE gaps and 900 s timeouts add wall time; the binding line is the attempts cap. Expected time is lower: the calibration prints E[n stop], no futility, in R8.1 (for example
    164.5 valid pairs at excess 0.03, S0, normal).

## 8. Disposition table (each row a causal claim; the instrument it trusts)
Trusts, all rows: the arm_valid endpoint, the re-pin and hash checks (7.3), the registered boundaries and cap (4), the per-look t mapping and the
calibration over F (4.3). The scope limit (0.2) attaches to every row. Registered type I printed beside C1: 0.04923 (maximum over F), a' = 0.0410.
INCONCLUSIVE is not a null. No per-seed d is printed in any row.

C1 BOUNDARY CROSSED at look k (z_k >= b_k), no instrument fault. CLAIM SENTENCE (JUDGED; judge's replacement text, verbatim):
   "On the encoder tier (tree e0958ec3, 800 ticks, CPU, this block of seeds), the paired mean of d = E(ZEROTAIL) - E(LIVE) is shown above 0.03 at one-sided type I at most 0.05 (registered maximum 0.04923 over the calibrated family F). NO SIZE ABOVE 0.03 IS CLAIMED: a crossing does not say the mean is 0.06, or any other value. S_k and its interval are printed for the record only: with the crossing they imply that the SAMPLE mean of d is at least about 0.03 + b_k x S_k / sqrt(n_k) (up to the t mapping). That is the boundary, not an estimate of the true mean, and no mean or size is printed. This design crosses with probability about 0.24 to 0.25 at a true mean of 0.04 and about 0.43 at a true mean of 0.045 (S 0.1418; over S 0.12483 to 0.16781, 0.19 to 0.30 and 0.34 to 0.51), so a crossing is compatible with a mean only slightly above 0.03. The scope limit of 0.2 attaches."
   Source of the figures (R8.1; the judge checked them): excess 0.01 at S 0.14180: 0.2412 normal / 0.2479 pilot shape / 0.2546 worst boot08; excess 0.015: 0.4298 / 0.4314 / 0.4338; across S: 0.1935 to 0.3000 and 0.3364 to 0.5144.
   WHAT SIZE IS AND IS NOT CLAIMED: claimed, only that the mean exceeds 0.03 (type I at most 0.05 over F). Not claimed: that the mean is 0.06 (the power alternative), any bias-adjusted size, any cause, any
   statement about an arm. No size is printed at a crossing (6.3). A crossing at a true mean slightly above 0.03 is not a type I error; it is an over-read risk, mitigated only by the wording. Instrument: the
   held-out endpoint, the re-pin and the harness hash. Licenses only planning a fix-arm pre-registration, which owes its own size and SD (READ RESULT-r8.md:27). Licenses no landing and no size.
C2 NULL AT THE CAP: look 4 reached (224 valid pairs), no crossing, and S_4 <= S_C2* (C2 threshold below), i.e. the SEQUENTIAL mde from S_4 (the EXCESS over 0.03 that the registered 4-look design crosses with probability 0.8, t-corrected, no futility,
   = delta_seq x S_4 = 0.17746 x S_4, the plug-in of the C2 threshold below; no routine is re-run at the data) is at or below Delta = 0.03; the fixed-sample mde (exact t, one-sided, power 0.8 at n reached) is reported beside it at 0.05 AND at a' (D-682 I6).
   C2 THRESHOLD (REVIEW-CAMPAIGN-r3-opus MUST 2; closes the fork in which "the registered code" at S_4 was undefined). Because T is scale-free, the sequential mde is delta_seq x S_4. C2 holds iff S_4 <= S_C2* = 0.16905; otherwise C3.
   S_C2* = 0.03 / delta_seq, with delta_seq the maximum over F of the SD-unit sequential mde: COPIED from OUTCOME-PROBS.md: normal 0.17498, pilot 0.17630, boot08 0.17746; "Maximum over F: 0.17746 (boot08) ; S_C2* = 0.03 / 0.17746 = 0.16905".
   OUTCOME PROBABILITIES (OUTCOME-PROBS.md, outcome_probs.py, rule OUTCOME-RULE.r1.md; 200,000 campaigns per cell, shape i seed 673 + i, validity 1.0, attempts cap not modelled; the P(C4) values are those of FUTILITY-RESULT.md), at S 0.16781, excess 0.000 and 0.030:
| shape | S | excess | P(C1) | P(C2) | P(C3) | P(C4) |
|---|---|---|---|---|---|---|
| normal | 0.16781 | 0.000 | 0.04097 | 0.54737 | 0.41165 | 0.00000 |
| normal | 0.16781 | 0.030 | 0.81542 | 0.09749 | 0.08710 | 0.00000 |
| pilot | 0.16781 | 0.000 | 0.04397 | 0.53527 | 0.42075 | 0.00001 |
| pilot | 0.16781 | 0.030 | 0.80985 | 0.07068 | 0.11947 | 0.00000 |
| boot08 | 0.16781 | 0.000 | 0.04913 | 0.51657 | 0.43430 | 0.00000 |
| boot08 | 0.16781 | 0.030 | 0.80515 | 0.04277 | 0.15208 | 0.00000 |
   The six maxima over F, verbatim:
   Max P(C3) over F at excess 0.03, S 0.12483: 0.00000 (boot20)
   Max P(C3) over F at excess 0.03, S 0.14180: 0.00042 (boot07)
   Max P(C3) over F at excess 0.03, S 0.16781: 0.15208 (boot08)
   Max P(C3) over F at excess 0.00, S 0.12483: 0.00000 (boot20)
   Max P(C3) over F at excess 0.00, S 0.14180: 0.00077 (boot07)
   Max P(C3) over F at excess 0.00, S 0.16781: 0.43430 (boot08)
   WHAT THEY MEAN, in one sentence: at S 0.16781 with no true excess, a campaign ends INCONCLUSIVE (C3) with probability up to 0.43430 (boot08); at S 0.14180 and 0.12483 C3 is rare. This supplies the INCONCLUSIVE probability that P1 item 2 requires, for C1-C4.
   DISCLOSURES (REVIEW-OUTCOME-r1-opus SHOULD 4 and 6, verbatim): "S_C2* is a plug-in: C2 compares the observed S_4 with 0.03 / delta_seq; delta_seq is the rule-OFF sequential mde (R7); with the rule ON it is at least as large." "C5 and C6 lie outside the simulation: P1 item 2 'every outcome' is met for C1-C4 only."
   Also: validity is 1.0 and the attempts cap is not modelled, so the probabilities are conditional on 224 valid pairs being reached.
   CLAIM SENTENCE (JUDGED; judge's replacement text, verbatim):
   "Look 4 reached (n = 224) with no crossing: mean d not shown above 0.03. By the registered sequential-mde routine (looks 1-4, t-mapped, boundaries b(a'), futility rule not modelled) at the S_4 observed, an excess of 0.03 over the margin (a true mean of 0.06) or more would have crossed with probability at least 0.8; a true mean of 0.045 is NOT excluded (crossing probability about 0.43 at S 0.1418; 0.34 to 0.51 over S 0.12483 to 0.16781). Sensitivity to a plant is not shown by an instrument (7.2); the scope limit of 0.2 attaches."
   LOST per S, printed beside this sentence (the look-3 rule, FUTILITY-RESULT.md, excess 0.03, maximum over F): S 0.12483 0.00008; S 0.14180 0.00006; S 0.16781 0.00000.
   That weakness is owned, not removed. Reference: the gate at S 0.16781 is 0.0298. Instrument: the endpoint's own variance at the n reached; NO sensitivity instrument (7.2). Record: a NULL-RECORD line per
   P8 amendment item 1 (units: grown units and 800 ticks, CPU, encoder tier; seeds n; the fixed mde at one-sided 0.05 AND at a'; the sequential mde). RE-TEST STATE (D-682, I3): "none owed: no method deleted".
   Added: "A later deletion citing this null owes its own pre-registration naming the axis before its data." P8 item 2 binds deletion; nothing is deleted here.
C3 INCONCLUSIVE: no crossing and EITHER the attempts cap (280) reached with n < 224 (no test beyond the last look reached, 4.8), OR look 4 reached with S_4 > S_C2* (the sequential mde from S_4 above 0.03).
   CLAIM (JUDGED; judge's replacement text, verbatim, the sequential mde using the C2 routine):
   "INCONCLUSIVE: mean d not shown above 0.03, and at the n and S_k reached the design would not have crossed an excess of 0.03 (a true mean of 0.06) with probability 0.8 (sequential mde above 0.03). No null is claimed."
   CLAIM, ATTEMPTS-CAP VARIANT (JUDGE-CAP-AND-C1S-opus.md, verbatim): "INCONCLUSIVE (attempts cap): 280 attempts reached with n = <n> valid pairs, below 224; mean d not shown above 0.03 at the looks reached, and no test is made at n. The fixed mde at n is printed for scale only; it understates the sequential design's mde and does not make this a null. No null is claimed."
   Reports n, S_k and its interval, the fixed mde, the sequential mde (look-4 branch only), scale. Not a null (P8 item 4; at the attempts cap by the terminal rule, 4.8).
C4 FUTILITY STOP AT LOOK 3 (ADOPTED, 4.6; a row of this table). The stop needs BOTH CP_3 < 0.10 and S_3 <= 0.12876, with no crossing at looks 1-3. DEFINED AS "CROSSED BY LOOK 3", exactly as REVIEW-CAMPAIGN-r2-opus 2.4 reads it: S_3* = 0.03 /
   delta3, delta3 = the effect in SD units that the design crosses BY LOOK 3 with probability 0.8. ROW TEXT (JUDGED; judge's replacement text, verbatim): "C4 reports the mde by look 3 at n = 168. Because the stop requires S_3 <= S_3* = 0.03 / delta3, that mde is at or below 0.03, and P8 item 4 reads it as a null (P1 amendment item 2: the stop by itself is not a null). D-682 I4 deleted the INCONCLUSIVE branch because the S_3 condition makes it unreachable, not because a futility stop is a null."
   It does NOT judge power at a count never reached (the 4-look design at the cap evaluated with S_3), which would contradict POLICIES.md:189-190. P1 item 2's second clause holds: the look-3 exact-t mde at S0 at a' is 0.0284 (R8.2; FUTILITY-RESULT).
   CLAIM SENTENCE (JUDGED; judge's replacement text, verbatim):
   "Stopped at look 3 (n = 168) under the registered rule with no crossing: mean d not shown above 0.03. It is a null by its mde, not by the stop: at the S_3 observed (at most 0.12876) the mde by look 3 (delta3 x S_3, delta3 0.2330 of boot08, the worst-power shape) is at or below 0.03, so an excess of 0.03 over the margin (a true mean of 0.06) would have crossed by look 3 with probability at least 0.8 for the normal, pilot and boot08 shapes (delta3 was not computed over all of F); the probability of crossing at look 4 under that excess, given the look-3 state, was below 0.10 (normal approximation, S_3 treated as known). No smaller excess is excluded. Sensitivity to a plant is not shown by an instrument; the scope limit of 0.2 attaches."
   (JUDGED: JUDGE-C4-QUALIFIER-opus.md, FINAL C4 SENTENCE, verbatim; the round-4 PANEL NOTE is deleted. boot08 is the worst-POWER shape of R7, not the worst-type-I shape; the largest type I in F is boot15.)
   NULL-RECORD LINE (judge: APPROVED AS WRITTEN): "units: grown units and 800 ticks, CPU, encoder tier; seeds n_3 = 168; S_3 as observed; mde by look 3 = delta3 x S_3 (at most 0.03); fixed mde at n = 168 at one-sided 0.05 AND at a'; re-test
   state: none owed: no method deleted." Reports n_3, S_3, 0.12876; CP_3 is not printed (4.9). Consequence figures are read from 4.6, not re-stated here.
C5 INSTRUMENT FAULT: re-pin or hash check fails (ANY hash difference, 0.3), or an env or tier rule fault (TERMINAL, 7.4). NO reading of any d beyond the
   seeds already run. Claim: "The pin does not control the tier, or the harness is not the r8 instrument." Seeds run are kept, counted, void for reading. "Loop control flow is new code, tied to r8 by self-check." (D-686, J1, verbatim, final verdict wording)
C6 INVALID RATE over 10 percent at any look: reported as a finding about the tier (not a stop; READ r8 5.4). It can push the attempts cap to bind (C3).
ABANDONED (4.9, J6) is its own outcome row, not a C-row (JUDGE-C3-TRIGGER-opus.md, FINAL ABANDONED row, verbatim): an owner-typed D-row ends the campaign after its first seed, at any point. CLAIM: "Abandoned by owner D-row <id> after <attempts> attempts (<valid> valid); no reading of d is made: not a null, not INCONCLUSIVE, no C-row." LICENSES: nothing (no reading, no deletion, no sizing argument from d). RECORD: "ABANDONED: D-row <id>; seeds <first>-<last> spent, never resumed or pooled; journaled look lines verbatim; scope limit 0.2."
   (b) MAY BE REPORTED (judge's ruling, copied): the owner D-row, the seed range spent, the counts of attempts and valid seeds, and the journaled look lines verbatim (CONTINUE, k, n_k, attempts_k, S_k). Nothing about d: no mean, T, z, CP_3, interval or mde reading. "No crossing at looks 1..k" is not restated as evidence. A d computed from the journal at any later time is unregistered and void.
   (c) A LATER CAMPAIGN OWES (judge's ruling, copied; a CONTINUE token carries information about d, so there is a selection risk): a fresh seed block disjoint from the spent one; no pooling with, and no re-use of, the abandoned seeds; disclosure in its pre-registration of the D-row and of every journaled line seen; any S_k it uses for sizing disclosed as post-hoc; and no use of CONTINUE as evidence.
REPORT CODE (CONFIRM2-CAMPAIGN-r3-opus MUST 3, verbatim): "The report figures are computed after the recorded stop by report code registered before freeze (name, sha256, reviewed): the chi-square 95 percent interval of S; the sequential mde = 0.17746 x S (C4: 0.2330 x S_3); the fixed exact-t mde (R8.2 routine) at 0.05 and a'. Nothing else is computed." (r3, aligned to the code:) the report code is campaign_report.py, sha256 8245dd97e2728c73ea47cde11071e1a8251b360d9468cc40250df98f6606be34, reviewed in REVIEW-REPORT-r1-opus.md (AGREE WITH CONDITIONS; MUST 1-2 and SHOULDs folded) and CONFIRM-REPORT-opus.md (CONFIRM, 0 MUST); final; self-check report-selfcheck-r3.log (DONE 17). The last fold, CONFIRM-REPORT-opus.md SHOULD 1 (a stop line whose look and why disagree is refused; 4 changed lines, bytes 3f5834e4 to 8245dd97), was read by the ORCHESTRATOR only, not re-read by a reviewer. It is the ONLY code that may read d from the journal, and only after a recorded stop C1-C4, never after ABANDONED, a PAUSE or a TERMINAL. It takes --driver-sha and --prereg-sha and refuses on a difference. It never prints the mean. The --prereg-sha the report is given at run time is the FROZEN r3 hash, recorded in the freeze D-row, since a file cannot contain its own hash. Self-check of the final bytes: report-selfcheck-r3.log (orchestrator, exit 0, 31 PASS lines, run with --prereg-sha). At the attempts cap it prints no sequential mde (4.8).
S_k is reported at every look; its interval only at the recorded stop (4.9, 6.2(iii)); it has no disposition of its own (as in READ r8 5.3). No arm is judged in any row.

C-10 WORDING GATE. The C1, C2, C3 and C4 sentences and the C4 row text below are the JUDGE'S REPLACEMENT TEXT, verbatim (JUDGE-C1C2-r3-opus.md). A phrase outside the judged wording (including "about" when a frozen value rounds
outside it) goes back to the judge; the fold does not re-word it. RUN BY THE ORCHESTRATOR BEFORE FREEZE: re-print the outcome table at the final boundaries and check the quoted figures against it.

OUTCOME TABLE (P(cross) at cap 224, a' 0.0410, per-look t mapping, by EXCESS over M = 0.03; cell = normal / centred pilot shape / worst boot08, copied from CALIBRATION-RESULT-r2.md R8.1; the true mean in
brackets is 0.03 + excess, hand-computed, unverified; the whole table with the by-look split is Appendix A):
| excess (true mean) | S 0.12483 | S 0.14180 (S0) | S 0.16781 |
|---|---|---|---|
| 0.000 (0.030) | 0.0410 / 0.0440 / 0.0491 | 0.0410 / 0.0440 / 0.0491 | 0.0410 / 0.0440 / 0.0491 |
| 0.005 (0.035) | 0.1240 / 0.1320 / 0.1377 | 0.1104 / 0.1174 / 0.1230 | 0.0963 / 0.1027 / 0.1084 |
| 0.010 (0.040) | 0.2879 / 0.2928 / 0.3000 | 0.2412 / 0.2479 / 0.2546 | 0.1935 / 0.2007 / 0.2081 |
| 0.015 (0.045) | 0.5134 / 0.5137 / 0.5144 | 0.4298 / 0.4314 / 0.4338 | 0.3364 / 0.3405 / 0.3463 |
| 0.020 (0.050) | 0.7327 / 0.7298 / 0.7259 | 0.6333 / 0.6321 / 0.6290 | 0.5077 / 0.5081 / 0.5088 |
| 0.030 (0.060) | 0.9647 / 0.9607 / 0.9575 | 0.9173 / 0.9117 / 0.9063 | 0.8154 / 0.8098 / 0.8052 |
| 0.040 (0.070) | 0.9988 / 0.9983 / 0.9976 | 0.9926 / 0.9910 / 0.9894 | 0.9622 / 0.9583 / 0.9551 |
| 0.080 (0.110) | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 | 1.0000 / 1.0000 / 1.0000 |
P(C4) per cell: FUTILITY-RESULT.md (read in 4.6). P(C2) and P(C3): see 8, C2 threshold (OUTCOME-PROBS.md).

## 9. What this licenses, and does not
9.1 Licenses (only if frozen by the owner, re-paneled, and a row of 8 fires): a reading of "paired mean of d above 0.03 on the encoder tier" with no size
    (C1), a null for it at the stated sequential mde (C2), a futility reading judged by S_3 (C4), or an honest INCONCLUSIVE with its mde (C3).
9.2 Does not license (READ r8 6.2, 6.3): any fix arm, any arm row, f or A_TOL, a landing, a push, a daemon start, a change to a D14 constant, a no-encoder
    reading, a tier comparison, reopening D-616, or the use of the planted instrument. An arm row would owe its own encoder-tier positive control.

## INSTRUMENTS (hashes filled before freeze; D-686, J9; sha256 copied from REHASH-r8.sha256 and from the result files; a hash I copied is not a hash I computed)
ONE instrument folder: lanes/tickets/D14-ENCODER-TIER-1123/ref-r8. Eleven ref-r8 files:
| file | path | sha256 |
|---|---|---|
| analysis.py | lanes/tickets/D14-ENCODER-TIER-1123/ref-r8/analysis.py | 854eba36cc826b4c694cd62c2e5ed5f11aca30798e0ceb4a8ceace4ebc60693c |
| carve_check.py | lanes/tickets/D14-ENCODER-TIER-1123/ref-r8/carve_check.py | 7ddea8c3e94f6dcdd9c71d49752e7a11baa0b1cf58b91479099761d4d0a81eb9 |
| ctl_child.py | lanes/tickets/D14-ENCODER-TIER-1123/ref-r8/ctl_child.py | 1da93bd47f8804be3886c3901a5be384b33fa18f5cf04f5928c2d4efe1ed4146 |
| ctl_ladder.py | lanes/tickets/D14-ENCODER-TIER-1123/ref-r8/ctl_ladder.py | 2815f1ecd7bed567ba7c47381d1eaf2c5f8ec6c5bf71de48e690347b82de2669 |
| ctl_run.py | lanes/tickets/D14-ENCODER-TIER-1123/ref-r8/ctl_run.py | c5c8d4323e5f725afa15c052a7ca1c0f5166bc949103eb5e0f8d6a2921b591f6 |
| d14_diag_enc.py | lanes/tickets/D14-ENCODER-TIER-1123/ref-r8/d14_diag_enc.py | c3fa4fccfd660ecbd087e6fc4a997bf487a0c4a809465e95752da68a3e85d9ed |
| e0_caller.py | lanes/tickets/D14-ENCODER-TIER-1123/ref-r8/e0_caller.py | 424ac56e3875219b12749cd80bb24e171b718c6956d49aacb5e40be2ef8dd042 |
| ladder_control.py | lanes/tickets/D14-ENCODER-TIER-1123/ref-r8/ladder_control.py | 50cc684d1000f4ba5233b0990668c6d97cc97cc8c00cc73e5916449401be3afb |
| pilot_common.py | lanes/tickets/D14-ENCODER-TIER-1123/ref-r8/pilot_common.py | 845abd3b6eb11d81ddde0b39948f5c67c40703f90dee616ec8fb7c9b8c82dca7 |
| pilot_driver.py | lanes/tickets/D14-ENCODER-TIER-1123/ref-r8/pilot_driver.py | 4ebea01c09541de1faaebf885890ffe9764248ef4b42aff83d0015ea1025aac0 |
| pin_check.py | lanes/tickets/D14-ENCODER-TIER-1123/ref-r8/pin_check.py | b0d921d03bdd150e6a65e388daf4f62a9908eaeac6f35f2eb5a7395d837b0f97 |
d14_diag.py (two copies, one hash), d14_acc_dir.py, the compiled extension:
| file | path | sha256 |
|---|---|---|
| d14_diag.py | lanes/tickets/D14-FIX-RESEARCH/d14_diag.py | b9d5b6af7ec682e995e79e5c9055d8804ef31e990094de0a83768397d3899ba9 |
| d14_diag.py | lanes/d14-diag-campaign-1118/ref/d14_diag.py | b9d5b6af7ec682e995e79e5c9055d8804ef31e990094de0a83768397d3899ba9 |
| d14_acc_dir.py | lanes/tickets/D14-RESERVOIR-DEFAULT/d14_acc_dir.py | d681d91f6acca2ca803c91667de29c54c3dadc7286d719ddf8ee8ca193ff38aa |
| _native.cp314t-win_amd64.pyd | lanes/d14-nab-e0958ec3/src/snn_data_lake/_native.cp314t-win_amd64.pyd | 918dabe93a8c7137bc8aca1fd57692978656497bca83303206a3ef27cecfcbef |
The five assets:
| file | path | sha256 |
|---|---|---|
| eprop_nmnist.pt | spiking-neural-data-lake/models/eprop_nmnist.pt | 9b471619e39acfa03731b5817e324218ec2eac525844ab9dd528dc2f872cf9d3 |
| eprop_shd.pt | spiking-neural-data-lake/models/eprop_shd.pt | 6b32f9eb38beeca391e8e95cfa3f3821f1213e1a286f2301066d6816f04b97d5 |
| nmnist_pack.npz | spiking-neural-data-lake/models/nmnist_pack.npz | 9863a50ead6190ae94673c9687284b834a3e2de8aea2cb0c2c8d60faf06d385d |
| shd_pack.npz | spiking-neural-data-lake/models/shd_pack.npz | 295eef1755e2993ab5a77dcfb8f7f8cf3624181b50772d1fe4ca1bfc66e87c3a |
| pc_cortex_nmnist.json | spiking-neural-data-lake/models/pc_cortex_nmnist.json | c7a78a12f8dbaec9a1459877e62e31c4438f8b0f15483d647ddb224b33e46815 |
The campaign's own code (from the result files; none is in ref-r8):
| file | sha256 | source of the hash |
|---|---|---|
| calibrate_boundaries_r2.py | 79ef78986657f8a622a7e28b05897625f2662afdc658c51c3fae3840ddce46a9 | CALIBRATION-RESULT-r2.md, FUTILITY-RESULT.md, OUTCOME-PROBS.md headers |
| futility_acceptance.py | 0f27f8bef8eecbbbfe3a12c094b15daa02fcc7e3b381f7accd888b4c2a00fc4d | FUTILITY-RESULT.md line 2; OUTCOME-PROBS.md header |
| outcome_probs.py | fc0ef762f4d64695439b344a3dce91e3acd01cdb09e6c3a58a0f9c65c5410df3 | OUTCOME-PROBS.md line 2 |
| campaign_driver.py | 2b85caa1d1bcce692b524d83e4ea30505758cdea4e2dbcfca89c31865c7fe174 | final bytes; driver-selfcheck-r3.log (orchestrator, exit 0: "driver sha256 before run" and "after run" equal) |
| campaign_report.py | 8245dd97e2728c73ea47cde11071e1a8251b360d9468cc40250df98f6606be34 | the report code (8, REPORT CODE); final; self-check report-selfcheck-r3.log, 31 PASS lines (DONE 17); REVIEW-REPORT-r1-opus.md, CONFIRM-REPORT-opus.md |
THE DRIVER PINS 22 INSTRUMENT HASHES: its HASHES table is the 20 rows of REHASH-r8.sha256 plus the two campaign scripts (calibrate_boundaries_r2.py, futility_acceptance.py); they are checked before any import, under the lock before the re-pin, and at every resume (outcome_probs.py is listed above but is not in that table: the campaign does not run it). The driver lives OUTSIDE ref-r8 (4.10, 7.3).
DRIVER SELF-CHECK (driver-selfcheck-r3.log, run by the orchestrator on the final bytes, exit 0; copied line by line; no child runs in it):
    HASHES filled: 22 of 22; SC(4) asserts they equal the disk table
    SC(1) PASS: 8 scripts equal by index (order, flags, choice, halts); choosing on tiers is told apart
    SC(2) PASS: 9 rows equal judge() on the full set and on 9 single-break sets; an always-true row is caught
    SC(3) PASS: 40 seeds equal pilot() (twice-failed, retry-once, invalid, halt); no-retry told apart
    SC(4) PASS: HASHES equals disk (22 rows); one-byte change refused in 16 .py rows; missing file refused; FILL refuses a real run
    SC(5) PASS: child env equals snn_of(L, label) for P0, P6, P0b; P0b runs once; an unequal P0b is C5
    SC(6) PASS: 129 resumed journals (cuts, torn, two torn, kills) equal the unbroken one; gap, duplicate, hash are C5; a skipped seed is told apart; Halt classed by call site
    SC(7) PASS: 7 planted lines with d, mean, T, z, CP_3 or digit labels are refused; every line of a real run is on the list
    SC(8) PASS: C1 (look 2), C4 (look 3), C2 and C3 (look 4, S_4 each side), C2 at S_3 just above S3STAR, attempts cap C3, C5 on hash, yield, guard
    SC(9) PASS: z equals z_from_base on 40 campaigns x 4 looks (wrong margin and plain T differ); literals equal the calibration; decisions at the edges
    SC(10) PASS: real checks, lock held during every child, found lock = PAUSE and untouched, a dead red = C5, diag_arm has 7 parameters
    SC(11) PASS: crash = PAUSE with the type name; a foreign journal is untouched; a fault terminal line has no arms; a tree change before a stop is C5
    SELF-CHECK OK campaign_driver
    STILL NOT COVERED by any self-check (CONFIRM-DRIVER-opus.md section 5, verbatim):
    - main 1033-1043 with the real pct, HASHES and L.diag_arm, and the early-C5 print path.
    - wait_memory's Halt branch through the real wiring (30-minute wait).
    - The real LOCK_DIR and YIELD paths (stubs are used).
    - A double fault inside jl.
    - The reds-assert path (SHOULD 1).
    - Real children, by design.
    DISCLOSED LIMIT: the real main path, the 30-minute memory wait, and the real lock and yield paths are first exercised by the re-pin of the real run.
REVIEWS: REVIEW-DRIVER-r1-opus.md (AGREE WITH CONDITIONS; decision logic found correct; M1-M4, S1-S7 folded) and CONFIRM-DRIVER-opus.md (CONFIRM WITH CONDITIONS; MUST 1, SHOULD 1-2 folded; the last fold was read by the orchestrator, not re-read by the reviewer). The tree head e0958ec3c14c5e157ff5aae4cd8c3a79a90148cf is re-checked beside these (PREFREEZE-CHECKS-r3.md).

## 10. Owed before freeze (round 4; DONE items name the file; hash prefixes as given by the orchestrator)
 DONE 1. Calibration: CALIBRATION-RESULT-r2.md (ae6a4f3c92fb), exit 0, cap 224, reds R9 passing.
 DONE 2. Futility acceptance: FUTILITY-RESULT.md (1fd08be4699a; its script sha256 prefix 0f27f8bef8ee), exit 0, FUTILITY ADOPTED, PASS line (LOST + 2 SE form) met for all 22 shapes; CONDITION 2 (look-3 mde at a' 0.0284) met; self-checks SC(0), SC(0b), SC(a),
     SC(b), SC(d) and SC(e) PASS and SC(c) (X = 0.90) FAILED as required. Review: REVIEW-FUTILITY-r1-opus.md (2 MUST, 5 SHOULD, folded in FUTILITY-RULE.r1.md).
 DONE 3. Seed freshness search with a positive control: SEED-FRESHNESS-r3.md (e78d73867c73); scope limited (5.3).
 DONE 4. Re-hash of the r8 files and assets with the planted red first: PREFREEZE-CHECKS-r3.md, 20 of 20 OK, planted red fired (exit 1). Not covered there: the env allowlist, the launcher's runtime behaviour, a second re-hash at every re-pin. The compiled-extension full r8 hash
     is among the 20 (_native.cp314t-win_amd64.pyd OK).
 DONE 5. P1 sample-size gate on r3 (sha 79e6c4c39863) in a temp tree: PREFREEZE-CHECKS-r3.md, clean, two planted reds fired. LIMIT: it checks that fields are written, not that a number is right. THE GATE MUST BE RE-RUN ON THE FINAL BYTES (this round changed the file).
 DONE 6. Judge of the C1/C2 sentences (and C3, C4): JUDGE-C1C2-r3-opus.md; replacement text folded verbatim in 8.
 DONE 7. Re-panel of r3: REVIEW-CAMPAIGN-r3-opus.md (AGREE WITH CONDITIONS); MUST 1-5 and SHOULD 6-9 folded in round 4. THE FOLD IS NOT RE-PANELLED.
 DONE 8. Outcome probabilities and S_C2*: OUTCOME-PROBS.md (outcome_probs.py exit 0, self-checks all PASS; script sha256 prefix fc0ef762f4d6), rule OUTCOME-RULE.r1.md, review REVIEW-OUTCOME-r1-opus.md (AGREE); folded in round 5 (8, C2 threshold).
 DONE 9. Panel SHOULD 7 qualifiers: JUDGE-C4-QUALIFIER-opus.md (Q1 accepted merged, Q2 modified); the final C4 sentence is in 8.
 DONE 10. The r8 2.9 P0b text pasted into 7.3 (verbatim check by the orchestrator against PREREG-r8.md lines 213 and 220-222). The 3.1 min E0 reserve covers P0b's 46 s; total stays 436.9 min (7.28 h). The round-6 OPEN note on pin_check.py and seed 7000 is SETTLED by J1 (7.3: the campaign's own driver, outside ref-r8; pin_check.py is not run).
 DONE 11. Confirm pass of rounds 4 and 5: CONFIRM-CAMPAIGN-r3-opus.md (CONFIRM WITH CONDITIONS); conditions 1-5 folded in round 6. THE ROUND-6 FOLD IS NOT RE-READ BY THE PANEL. ITS "freeze-ready" IS SUPERSEDED: it judged text with no driver (round 7).
 DONE 12. Fable debate R4: DEBATE-R4-VERDICT-fable.md (with DEBATE-R4-A.md and -B.md), adopted under D-680 as D-686; J1-J9 folded in round 7; in round 9 the quoted texts were restored to the FINAL verdict file inside quotation marks, with r3 additions outside the quotes marked "(r3, aligned to the driver)".
 DONE 13. Driver: campaign_driver.py, sha256 2b85caa1d1bcce692b524d83e4ea30505758cdea4e2dbcfca89c31865c7fe174; REVIEW-DRIVER-r1-opus.md, CONFIRM-DRIVER-opus.md, CONFIRM2-DRIVER-opus.md (CONFIRM: the re-read of the fold 46afe350 to 2b85caa1), driver-selfcheck-r3.log (exit 0, SC(1)-SC(11) PASS, HASHES 22 of 22 equal to disk).
 DONE 14. Verdict conditions 1-3 of DEBATE-R4-VERDICT-fable.md: (1) checks run red-first (SC(1)-SC(6) of the driver self-check); (2) the J9 equality was run by the orchestrator: the ref-r8 own_shas equal those in the PILOT-r8-run2 header and a PIN-r8 line, and a planted one-character red was detected; (3) each literal equals the calibration value rounded as printed (SC(4), SC(9) "literals equal the calibration"), and 4.4 discloses that the calibration ran unrounded.
 DONE 15. Judges: JUDGE-C3-TRIGGER-opus.md (C3 trigger sentence, the ABANDONED row, rulings (b) and (c)) and JUDGE-CAP-AND-C1S-opus.md (cap C3 pick accepted, three replacements, the added C1 sentence); folded in round 9. The C3 trigger no longer names ABANDONED.
 DONE 16. CONFIRM2-CAMPAIGN-r3-opus.md (CONFIRM WITH CONDITIONS, 4 MUST, 5 SHOULD): folded in round 9; its MUST 4 (a reviewer re-read of the driver fold) is DONE by CONFIRM2-DRIVER-opus.md. THIS FOLD AWAITS A LAST DIFF READ.
 DONE 17. The report script: campaign_report.py sha256 8245dd97e2728c73ea47cde11071e1a8251b360d9468cc40250df98f6606be34; self-check log report-selfcheck-r3.log (orchestrator, exit 0, self-check 31 PASS lines, run with --prereg-sha); REVIEW-REPORT-r1-opus.md.
 DONE 18. CONFIRM-REPORT-opus.md (CONFIRM, 0 MUST; re-read of the report fold bc85f0a7 to 3f5834e4) = CONFIRM3-CAMPAIGN-r3-opus.md MUST 1. The last fold (3f5834e4 to 8245dd97: CONFIRM-REPORT SHOULD 1, 4 changed lines) was read by the ORCHESTRATOR only, not re-read by a reviewer.
 DONE b (for rounds up to 10b). The last diff read by a reviewer: CONFIRM3-CAMPAIGN-r3-opus.md (round 9 fold, up to 9b) and CONFIRM4-CAMPAIGN-r3-opus.md (CONFIRM; rounds 10-10b). The round-11 diff read is recorded in the freeze record (a file cannot hold the read of its own final bytes).
 STILL OWED c. The P1 sample-size gate re-run on the FINAL bytes, AFTER every item above and any later change; the final r3 sha256 is recorded in the freeze offer. Planted-missing reds (C-11): sample_size_gate parses "futility: look 3 only, automatic two-condition rule" and the cap; null_scale_gate accepts "none owed: no method deleted" and the two mde values.
 STILL OWED d. A hash check of every result and instrument file at freeze, after the last byte change: CALIBRATION-RESULT-r2.md, FUTILITY-RESULT.md, SEED-FRESHNESS-r3.md, OUTCOME-PROBS.md, campaign_driver.py, campaign_report.py and the INSTRUMENTS rows; the final r3 sha256 is recorded in the freeze offer: the prefixes above are as given.
 DONE g (for the round-10b bytes 774ff44637dd). campaign_report.py --self-check with --prereg-sha of the r3 bytes of round 10b: report-selfcheck-final.log (orchestrator, exit 0, 31 PASS lines; CONFIRM3-CAMPAIGN-r3-opus.md MUST 2; the earlier self-check pinned an earlier prereg sha, 9f52f07d..., and one check read "verbatim in the prereg"). The same self-check is re-run by the orchestrator on the round-11 bytes, and its log is recorded in PREFREEZE-CHECKS-r3.md and the freeze record, not here.
 STILL OWED e. The freeze offer to the owner, inside which the owner confirms the readings of D-676 and D-677 (V7, Q1). Only the owner's typed word freezes.

## 11. CLAIMS NOT VERIFIED
V1  All CAL and FUT values are COPIED from CALIBRATION-RESULT-r2.md and FUTILITY-RESULT.md, not recomputed by me (maxima over F were picked by reading the table rows). The cut 0.10 and S_3* = 0.12876 are CHOICES. P(C2) and P(C3) are COPIED from OUTCOME-PROBS.md (8, C2 threshold); C5 and C6 are not simulated.
V2  The location-shift assumption (2.1); the real d may differ from every shape in F (4.3).
V3  r8 hashes and assets unchanged since r8: not checked by me; the compiled extension equality is shown only at ten r8 lines.
V4  The rate 1.533 (derivation from PREREG r1 175-177 not re-read by me; taken from the review and the rule); the about-1.52 observation is relayed.
V5  The validity floor 0.80 is a registered choice, not a measurement; validity 0.9375 is 30 of 32 (READ RESULT-r8) and is not borrowed as a floor.
V6  Seed freshness of 7000-7299 was searched in six folders and one file (5.3); project-wide freshness is not verified.
V11 (verdict R4, NOT VERIFIED, verbatim): "130 of 136 paths equal"; where r8 ran from; reason labels free of endpoint digits; type I change from rounding; other sessions honouring the lock. (2.2 cites the "130 of 136 paths equal" figure of RESULT-r8:15.)
V7  The reading of D-676 and D-677 is the orchestrator's; the owner has not confirmed the readings.
V8  The pilot jsonl, any d value and r8 sections 4, 8, 9 were not read by me; POLICIES.md line cites are as cited in the review and verdict, not re-read.
V9  Whether the P1 gate parses the field block of 3.5 is HYPOTHESIS.
V10 The 0.0564 type I and the 0.9095 power of r2 belong to the retired M = 0, cap 116 design and are NOT carried into this file.

## 12. OPEN QUESTIONS (owner / reviewer)
Q1  M = 0.03 and Delta = 0.03: ANSWERED by the owner (D-676); the reading in D is the orchestrator's and is printed for the owner to confirm.
Q2  Cost: ANSWERED by D-677 for a cap up to 232 (7.54 h with E0); a larger cap would be asked again (the calibration ended exit 0 at cap 224).
Q3  LOOKS: 4 equal looks, binding (CALIBRATION-RULE.r2.md R1). Closed by the rule; reopened only by a new calibration.
Q4  RE-PIN SCOPE: DECIDED by fable debate, D-682 (I1): hash checks plus the P0/P6 pair plus P0b; E0 is a reserve line, never a step.
Q5  BIAS-ADJUSTED SIZE: DECIDED by fable debate, D-682 (I2): none; no size is printed at any crossing.
Q6  RE-TEST AXIS for a C2 null: DECIDED by fable debate, D-682 (I3): none owed, no method deleted.
Q7  FUTILITY DEFAULT: DECIDED by fable debate, D-682 (I4): automatic, both conditions, no override after freeze (I4 wording, 4.6).
Q8  Look 3 as the futility look: DECIDED by fable debate, D-682 (I5): it exists only if the exact-t mde at a' is at most 0.03 (0.0284, so it exists); the futility acceptance run PASSED (FUTILITY-RESULT.md).
(r2's Q9 type I and R1 cap-reading are SETTLED by the review: b-robust calibration, cap reading accepted.)

## Appendix A. The whole R8.1 table (copied unchanged from CALIBRATION-RESULT-r2.md)

## R8.1 Crossing probabilities at the final (cap 224, a 0.0410), by excess true mean x S x shape (200000 campaigns per shape, common draws)
| shape | S | excess true mean | P(cross) | look 1 | look 2 | look 3 | look 4 | P(by look 3) | E[n stop], no futility |
|---|---|---|---|---|---|---|---|---|---|
| normal | 0.12483 | 0.000 | 0.0410 | 0.0000 | 0.0038 | 0.0142 | 0.0229 | 0.0180 | 222.8 |
| normal | 0.12483 | 0.005 | 0.1240 | 0.0001 | 0.0123 | 0.0446 | 0.0670 | 0.0570 | 220.1 |
| normal | 0.12483 | 0.010 | 0.2879 | 0.0003 | 0.0331 | 0.1102 | 0.1443 | 0.1436 | 214.1 |
| normal | 0.12483 | 0.015 | 0.5134 | 0.0010 | 0.0775 | 0.2125 | 0.2224 | 0.2910 | 203.2 |
| normal | 0.12483 | 0.020 | 0.7327 | 0.0025 | 0.1567 | 0.3269 | 0.2466 | 0.4861 | 187.7 |
| normal | 0.12483 | 0.030 | 0.9647 | 0.0121 | 0.4244 | 0.4027 | 0.1255 | 0.8392 | 151.9 |
| normal | 0.12483 | 0.040 | 0.9988 | 0.0458 | 0.7046 | 0.2276 | 0.0207 | 0.9780 | 124.6 |
| normal | 0.12483 | 0.080 | 1.0000 | 0.7067 | 0.2933 | 0.0000 | 0.0000 | 1.0000 | 72.4 |
| normal | 0.14180 | 0.000 | 0.0410 | 0.0000 | 0.0038 | 0.0142 | 0.0229 | 0.0180 | 222.8 |
| normal | 0.14180 | 0.005 | 0.1104 | 0.0001 | 0.0106 | 0.0396 | 0.0602 | 0.0503 | 220.6 |
| normal | 0.14180 | 0.010 | 0.2412 | 0.0002 | 0.0266 | 0.0907 | 0.1236 | 0.1175 | 215.9 |
| normal | 0.14180 | 0.015 | 0.4298 | 0.0007 | 0.0580 | 0.1718 | 0.1994 | 0.2305 | 207.8 |
| normal | 0.14180 | 0.020 | 0.6333 | 0.0015 | 0.1139 | 0.2734 | 0.2445 | 0.3888 | 195.7 |
| normal | 0.14180 | 0.030 | 0.9173 | 0.0070 | 0.3167 | 0.4087 | 0.1848 | 0.7325 | 164.5 |
| normal | 0.14180 | 0.040 | 0.9926 | 0.0252 | 0.5835 | 0.3283 | 0.0556 | 0.9370 | 136.0 |
| normal | 0.14180 | 0.080 | 1.0000 | 0.5041 | 0.4951 | 0.0008 | 0.0000 | 1.0000 | 83.8 |
| normal | 0.16781 | 0.000 | 0.0410 | 0.0000 | 0.0038 | 0.0142 | 0.0229 | 0.0180 | 222.8 |
| normal | 0.16781 | 0.005 | 0.0963 | 0.0001 | 0.0091 | 0.0343 | 0.0528 | 0.0435 | 221.0 |
| normal | 0.16781 | 0.010 | 0.1935 | 0.0002 | 0.0202 | 0.0712 | 0.1019 | 0.0916 | 217.7 |
| normal | 0.16781 | 0.015 | 0.3364 | 0.0004 | 0.0406 | 0.1313 | 0.1641 | 0.1723 | 212.0 |
| normal | 0.16781 | 0.020 | 0.5077 | 0.0010 | 0.0761 | 0.2096 | 0.2211 | 0.2866 | 203.6 |
| normal | 0.16781 | 0.030 | 0.8154 | 0.0037 | 0.2074 | 0.3690 | 0.2353 | 0.5801 | 179.5 |
| normal | 0.16781 | 0.040 | 0.9622 | 0.0117 | 0.4170 | 0.4046 | 0.1290 | 0.8332 | 152.7 |
| normal | 0.16781 | 0.080 | 1.0000 | 0.2737 | 0.7156 | 0.0107 | 0.0000 | 1.0000 | 97.3 |
| pilot shape | 0.12483 | 0.000 | 0.0440 | 0.0001 | 0.0049 | 0.0153 | 0.0237 | 0.0202 | 222.6 |
| pilot shape | 0.12483 | 0.005 | 0.1320 | 0.0003 | 0.0149 | 0.0470 | 0.0698 | 0.0622 | 219.7 |
| pilot shape | 0.12483 | 0.010 | 0.2928 | 0.0009 | 0.0382 | 0.1116 | 0.1421 | 0.1507 | 213.3 |
| pilot shape | 0.12483 | 0.015 | 0.5137 | 0.0021 | 0.0853 | 0.2092 | 0.2171 | 0.2966 | 202.4 |
| pilot shape | 0.12483 | 0.020 | 0.7298 | 0.0046 | 0.1644 | 0.3183 | 0.2424 | 0.4874 | 187.0 |
| pilot shape | 0.12483 | 0.030 | 0.9607 | 0.0188 | 0.4191 | 0.3935 | 0.1293 | 0.8314 | 151.9 |
| pilot shape | 0.12483 | 0.040 | 0.9983 | 0.0588 | 0.6799 | 0.2357 | 0.0238 | 0.9745 | 124.8 |
| pilot shape | 0.12483 | 0.080 | 1.0000 | 0.6877 | 0.3122 | 0.0001 | 0.0000 | 1.0000 | 73.5 |
| pilot shape | 0.14180 | 0.000 | 0.0440 | 0.0001 | 0.0049 | 0.0153 | 0.0237 | 0.0202 | 222.6 |
| pilot shape | 0.14180 | 0.005 | 0.1174 | 0.0002 | 0.0131 | 0.0420 | 0.0620 | 0.0554 | 220.1 |
| pilot shape | 0.14180 | 0.010 | 0.2479 | 0.0007 | 0.0305 | 0.0935 | 0.1233 | 0.1247 | 215.2 |
| pilot shape | 0.14180 | 0.015 | 0.4314 | 0.0016 | 0.0651 | 0.1704 | 0.1943 | 0.2371 | 206.9 |
| pilot shape | 0.14180 | 0.020 | 0.6321 | 0.0033 | 0.1226 | 0.2672 | 0.2390 | 0.3932 | 194.7 |
| pilot shape | 0.14180 | 0.030 | 0.9117 | 0.0116 | 0.3174 | 0.3982 | 0.1846 | 0.7272 | 164.2 |
| pilot shape | 0.14180 | 0.040 | 0.9910 | 0.0350 | 0.5676 | 0.3280 | 0.0604 | 0.9306 | 136.2 |
| pilot shape | 0.14180 | 0.080 | 1.0000 | 0.4994 | 0.4994 | 0.0012 | 0.0000 | 1.0000 | 84.1 |
| pilot shape | 0.16781 | 0.000 | 0.0440 | 0.0001 | 0.0049 | 0.0153 | 0.0237 | 0.0202 | 222.6 |
| pilot shape | 0.16781 | 0.005 | 0.1027 | 0.0002 | 0.0114 | 0.0366 | 0.0545 | 0.0482 | 220.6 |
| pilot shape | 0.16781 | 0.010 | 0.2007 | 0.0005 | 0.0236 | 0.0748 | 0.1017 | 0.0989 | 217.1 |
| pilot shape | 0.16781 | 0.015 | 0.3405 | 0.0011 | 0.0468 | 0.1318 | 0.1608 | 0.1797 | 211.2 |
| pilot shape | 0.16781 | 0.020 | 0.5081 | 0.0020 | 0.0838 | 0.2065 | 0.2158 | 0.2923 | 202.7 |
| pilot shape | 0.16781 | 0.030 | 0.8098 | 0.0065 | 0.2138 | 0.3587 | 0.2309 | 0.5789 | 178.9 |
| pilot shape | 0.16781 | 0.040 | 0.9583 | 0.0182 | 0.4121 | 0.3949 | 0.1330 | 0.8253 | 152.7 |
| pilot shape | 0.16781 | 0.080 | 1.0000 | 0.2880 | 0.6979 | 0.0141 | 0.0000 | 1.0000 | 96.7 |
| worst (boot08) | 0.12483 | 0.000 | 0.0491 | 0.0004 | 0.0062 | 0.0176 | 0.0250 | 0.0241 | 222.3 |
| worst (boot08) | 0.12483 | 0.005 | 0.1377 | 0.0009 | 0.0178 | 0.0500 | 0.0690 | 0.0687 | 219.1 |
| worst (boot08) | 0.12483 | 0.010 | 0.3000 | 0.0020 | 0.0439 | 0.1136 | 0.1405 | 0.1595 | 212.4 |
| worst (boot08) | 0.12483 | 0.015 | 0.5144 | 0.0042 | 0.0930 | 0.2069 | 0.2103 | 0.3040 | 201.3 |
| worst (boot08) | 0.12483 | 0.020 | 0.7259 | 0.0085 | 0.1742 | 0.3073 | 0.2360 | 0.4899 | 185.9 |
| worst (boot08) | 0.12483 | 0.030 | 0.9575 | 0.0282 | 0.4140 | 0.3815 | 0.1338 | 0.8237 | 151.5 |
| worst (boot08) | 0.12483 | 0.040 | 0.9976 | 0.0752 | 0.6538 | 0.2413 | 0.0274 | 0.9703 | 124.6 |
| worst (boot08) | 0.12483 | 0.080 | 1.0000 | 0.6750 | 0.3249 | 0.0001 | 0.0000 | 1.0000 | 74.2 |
| worst (boot08) | 0.14180 | 0.000 | 0.0491 | 0.0004 | 0.0062 | 0.0176 | 0.0250 | 0.0241 | 222.3 |
| worst (boot08) | 0.14180 | 0.005 | 0.1230 | 0.0009 | 0.0158 | 0.0446 | 0.0617 | 0.0612 | 219.6 |
| worst (boot08) | 0.14180 | 0.010 | 0.2546 | 0.0017 | 0.0357 | 0.0951 | 0.1221 | 0.1325 | 214.4 |
| worst (boot08) | 0.14180 | 0.015 | 0.4338 | 0.0032 | 0.0721 | 0.1713 | 0.1872 | 0.2466 | 205.8 |
| worst (boot08) | 0.14180 | 0.020 | 0.6290 | 0.0062 | 0.1314 | 0.2601 | 0.2313 | 0.3977 | 193.7 |
| worst (boot08) | 0.14180 | 0.030 | 0.9063 | 0.0190 | 0.3195 | 0.3837 | 0.1842 | 0.7221 | 163.5 |
| worst (boot08) | 0.14180 | 0.040 | 0.9894 | 0.0481 | 0.5500 | 0.3253 | 0.0660 | 0.9233 | 136.1 |
| worst (boot08) | 0.14180 | 0.080 | 1.0000 | 0.5004 | 0.4977 | 0.0019 | 0.0000 | 1.0000 | 84.1 |
| worst (boot08) | 0.16781 | 0.000 | 0.0491 | 0.0004 | 0.0062 | 0.0176 | 0.0250 | 0.0241 | 222.3 |
| worst (boot08) | 0.16781 | 0.005 | 0.1084 | 0.0008 | 0.0138 | 0.0393 | 0.0545 | 0.0539 | 220.1 |
| worst (boot08) | 0.16781 | 0.010 | 0.2081 | 0.0014 | 0.0282 | 0.0766 | 0.1020 | 0.1061 | 216.3 |
| worst (boot08) | 0.16781 | 0.015 | 0.3463 | 0.0024 | 0.0528 | 0.1330 | 0.1581 | 0.1882 | 210.2 |
| worst (boot08) | 0.16781 | 0.020 | 0.5088 | 0.0041 | 0.0913 | 0.2047 | 0.2087 | 0.3001 | 201.6 |
| worst (boot08) | 0.16781 | 0.030 | 0.8052 | 0.0115 | 0.2220 | 0.3437 | 0.2280 | 0.5771 | 178.0 |
| worst (boot08) | 0.16781 | 0.040 | 0.9551 | 0.0275 | 0.4073 | 0.3826 | 0.1377 | 0.8175 | 152.3 |
| worst (boot08) | 0.16781 | 0.080 | 1.0000 | 0.3036 | 0.6778 | 0.0184 | 0.0001 | 0.9999 | 96.0 |


## r3 CHANGE LOG (each change, the condition it answers, the r2 text it replaces)
 1. Header and status: r3, 2026-11-28, UNFROZEN, UNREVIEWED; PLACEHOLDERS table; exit-4 warning. Answers the lane order; replaces r2 header (status paragraph).
 2. Decisions section D (D-670, D-671 replaced, D-676 with reading, D-677 with reading). Replaces r2 1.2, 1.3 (M = 0, Delta = 0.04) and Q1, Q2 (debate answers).
 3. M = 0.03, Delta = 0.03, alternative mean 0.06; T = (mean - 0.03)/(S/sqrt n), z = Phi^-1(F_t(T; n-1)); location-shift assumption and binding. Answers CALIBRATION-RULE.r2.md R1
    and MUST 2. Replaces r2 1.1-1.3, 2.1 (T with M = 0).
 4. Sizing: fixed target 80 -> 140 (exact t at excess 0.03); cap 116 -> 224 (216 to 232); inflation / headroom identity with tokens. Answers C-7. Replaces r2 3.2-3.4.
 5. Looks 29/58/87/116 -> 56 / 112 / 168 / 224; spend and boundaries by integration, tokens; r2 Monte Carlo boundaries removed. Answers C-4. Replaces r2 4.1-4.3.
 6. Spending-function formula restored. Answers C-9 and review 1.2. Replaces r2 4.2 (name and four values only).
 7. Type I: r2 4.7 (option (a)/(b), 0.0564) replaced by the b-robust calibration over F, the three disclosure sentences, type I tokens; option (a) DROPPED. Answers C-5 and
    review 3.1-3.3. Replaces r2 4.7, Q9, and r2 1.5 (kept only as history).
 8. Futility: look 3 is a futility look only if its exact t mde at a' is at most 0.03; cut and consequences as tokens FUT:...; governing alpha stated (a'); non-binding default
    stop. Answers C-6. Replaces r2 4.4.
 9. C4 defined as "crossed by look 3" with S_3*; no power at a count not reached. Answers C-6 and review 2.4. Replaces r2 4.4 and 8 (C4).
10. Attempts cap = ceil(cap/0.80) = 280; terminal rule "no test beyond the last look reached"; interim blinding; incomplete-seed rule re-runs the same seed. Answers C-9 (6.2, 6.3, 6.4).
    Replaces r2 4.5 (attempts cap 145), 7.4 (no re-run of void seeds) and Q6.
11. One hash rule: ANY difference HALTS; E0 is not a reaction to a difference; planted red for the re-hash script. Answers C-1, C-2. Replaces r2 0.3 / 7.3 / 7.6 ("E0 only if any hash differs").
12. Seeds: block for 280 attempts, start 7010, up to 7299; SPENT seeds named; freshness search with a positive control. Answers C-3. Replaces r2 5.1 (7010-7154) and 5.3.
13. Cost: rate 1.533 with its source (PREREG r1 175-177), observed about 1.52 relayed, 1.583 DELETED; worst case 452.27 min = 7.54 h at the hard line. Answers C-8 and D-677.
    Replaces r2 7.6 (1.583, 3.83 h, 3.96 h, break-even 1.93).
14. Disposition: C1 and C2 sentences rewritten for M = 0.03 and marked TO THE OPUS JUDGE BEFORE FREEZE; C2 by sequential mde at most 0.03; C3 threshold 0.03; outcome table by excess with
    Appendix A; the word "harm" is no longer used. Answers C-10. Replaces r2 8 (C1, C2, C3 sentences, outcome table).
15. Section 3.5 P1 FIELD BLOCK with every field POLICIES P1 amendment names, and the gate run with a planted-missing-field red. Answers C-11. Replaces r2 3 (no block) and 4.6 (gate hypothesis).
16. Owed-before-freeze list (10) and C-12 (Opus re-panel of the fold before any freeze offer). Answers C-12 and review 9. Replaces r2 11 (open questions order) and 4.6.
17. Open questions renumbered (Q1-Q8); r2 Q9, R1 settled by the review.

18. round 2: every CAL:... token replaced by the value copied from CALIBRATION-RESULT-r2.md (cap 224, looks 56/112/168/224, attempts 280, a' 0.0410, boundaries, type I, power, S_3* 0.12876, inflation 1.033,
    headroom 1.436, N_fixed(a') 151, cost 436.9 min = 7.28 h); PLACEHOLDERS now lists only the FUT tokens and a value-and-source table. Answers the round-2 order item 1. Replaces the round-1 tokens.
19. round 2: exit-4 warning removed (not reached); one line says the pass margin is thin (0.0298 against 0.03, error about 0.0003). Replaces the PLACEHOLDERS exit-4 paragraph and 3.3 / 4.7 text.
20. round 2: seeds block resized, attempts 7010-7289. Replaces 5.1-5.3 values (7299).
21. round 2: verdict I1-I9 wording adopted verbatim: 0.3 extension rider, 7.1(d) and 7.3 P0b, 6.3 (I2), 4.6 (I4, I5, I7), 4.5 (I6), 4.8 (I8), 4.9 (I9), C2/C4/NULL-RECORD (I3, I6). Replaces round-1 4.6 (non-binding cut, default
    stop, S_3 judged INCONCLUSIVE branch), 4.9 and C4. the round-1 cut token is replaced by the fixed cut 0.10; FUT:lost-S-high added.
22. round 2: C1 and C2 sentences filled (0.24, 0.43) and still marked TO THE OPUS JUDGE BEFORE FREEZE; outcome table filled from R8.1; Appendix A added. Replaces the round-1 token cells.
23. round 2: D-680 and D-682 added to Decisions; Q4-Q8 closed "DECIDED by fable debate, D-682"; owed-before-freeze list rewritten (futility acceptance run, extension full hash, gates, re-panel). Replaces round-1 section 10 and Q4-Q8.

24. round 3: the three FUT:... tokens replaced by values copied from FUTILITY-RESULT.md (4.6, PLACEHOLDERS); "none left". Answers round-3 item 1. Replaces the round-2 tokens and the "if the run fails" conditionals in 3.5, 4.6, C4.
25. round 3: 4.6 now reads the ADOPTED two-condition rule and states what it does in practice (cannot fire above S_3 0.12876; at S near 0.168 it never fires); the P(C2)/P(C3) not-simulated deviation declared. Replaces round-2 4.6 (acceptance run owed).
26. round 3: MISMATCHES against the FINAL verdict fixed. (a) I4 verbatim wording: the final file reads "After freeze no one may order a futility stop, or a continuation past a met rule." and has no "The stop is automatic" and no "unregistered abort" sentences;
    round 2 had the first draft. (b) I1(2) P0b: the final wording is "must pass the r8 2.9 REPEAT rule against P0, as written there"; round 2 said "its endpoint must equal P0". (c) Condition 1: pass line is LOST + 2 SE; the "z_3 just under b_3 CONTINUES" red is gone; "LOST per
    S is printed beside the C2 sentence" replaces the C2 sentence clause "lowers this by at most FUT:lost-S-high". (d) New conditions 5 (paste the r8 2.9 REPEAT text) and 6 (C4 claim sentence and NULL-RECORD line, to the judge): added to 7.3, C4 and section 10. I9, I6, I7 and I8 wording matched.
27. round 3: C4 claim sentence and NULL-RECORD line drafted, marked TO THE OPUS JUDGE. Answers verdict condition 6. Replaces the round-2 C4 row (no sentence).
28. round 3: 5.3 replaced by the result of SEED-FRESHNESS-r3.md with its scope limit and the pin_check.py PIN_SEEDS range(6992, 7000) reason. Answers round-3 item 2. Replaces the round-2 5.3 (search owed).
29. round 3: owed-before-freeze list rewritten: DONE items with file and hash prefix; still owed: re-hash with planted red, r8 2.9 paste, P1 and null_scale gates with planted reds, Opus judge of C1/C2/C4, Opus re-panel.

30. round 4: C1, C2, C3 and C4 sentences and the C4 row text replaced by the judge's text verbatim (JUDGE-C1C2-r3-opus.md); C3 gains the unregistered-abort route (panel SHOULD 6); 4.8 gains the judge's line on the sequential mde at n over the looks reached only. Replaces the round-3 sentences and row text in 8.
31. round 4: panel MUST 1 (stale power and P(C2/C3/C4) lines in 3.4 and the outcome-table note), MUST 3 (7.4: hash difference, re-pin failure, env or tier rule fault TERMINAL = C5; memory halt and lock rule = PAUSE), MUST 4 (Q7 "after freeze"; V6 rewritten), MUST 5 (type I disclosure in 4.4, HYPOTHESIS deleted in 4.6) applied. Replaces round-3 lines.
32. round 4: panel MUST 2: C2 threshold added (C2 iff S_4 <= S_C2*, else C3), with tokens C2:S-star and C2:probs printed by outcome_probs.py, listed in PLACEHOLDERS and section 10. No number written from hand arithmetic.
33. round 4: panel SHOULD 7 (qualifiers kept as a PANEL NOTE under C4 because the judged text may not be altered), SHOULD 8 (simulation-guard line in 3.5), SHOULD 9 and the two small points (SC(0) and SC(d) listed; boot09 and boot20 tie) applied. Section 10 rewritten with DONE items (PREFREEZE-CHECKS-r3.md, judge, re-panel).

34. round 5: C2:S-star replaced by 0.16905 (delta_seq 0.17746, boot08) and C2:probs by a table and the six "Max P(C3) over F" lines, all copied from OUTCOME-PROBS.md; the two disclosures of REVIEW-OUTCOME SHOULD 4 and 6 and the validity-1.0 note added; PLACEHOLDERS now lists none. Replaces the round-4 tokens in 8 (C2 threshold), PLACEHOLDERS, 4.6 and 8 references.
35. round 5: owed-before-freeze: outcome_probs DONE (item 8); still owed: P1 gate on the final bytes, r8 2.9 paste, SHOULD 7 to the judge, hash check of the result files, confirm pass of rounds 4-5, owner confirmation of the D-676 and D-677 readings in the freeze offer. Replaces round-4 STILL OWED a-f.

36. round 6: CONFIRM conditions 1-5 applied verbatim: C2 mde = delta_seq x S_4 = 0.17746 x S_4, no routine re-run at the data (8, C2); V1 now says P(C2) and P(C3) are copied from OUTCOME-PROBS.md; 7.5 lock rule is a PAUSE (7.4); header wording "PANEL- AND JUDGE-REVIEWED; rounds 4-5 confirmed with conditions"; owed items a and d say after the last byte change and record the final sha256. Replaces the round-5 phrases at those places.
37. round 6: the C4 sentence replaced by the FINAL C4 SENTENCE of JUDGE-C4-QUALIFIER-opus.md, the PANEL NOTE deleted. The judge ruled: Q1 accepted, merged; Q2 modified: delta3 is computed for normal, pilot and boot08 only (R8.3), and boot08 is the worst-POWER shape (R7), not the worst-type-I shape. Other lines checked: only the deleted PANEL NOTE (round 4) and round-1 LANE DOUBT 2 (history) said "worst-type-I"; no other line says delta3 covers all of F.
38. round 6: 7.3 now quotes the r8 2.9 P0b text (PREREG-r8.md lines 213 and 220-222) and states the fields pin_check.py compares (pin_check.py:147, pilot_common.py:135); owed item b of round 5 done. Replaces the round-5 "to be pasted" instruction.

39. round 7: DEBATE-R4-VERDICT-fable.md J1-J9 folded (D-686): C5 control-flow sentence (J1); 7.3 how the re-pin runs, the called and oracle names, the J2 rows (J1, J2); 7.5 J3 and J4 with the CAMPAIGN-YIELD.request rider; 7.4 resume rules and J7; 4.9 PAUSE and ABANDONED (J6); 4.10 constants block and whitelist (J8); 0.3 one instrument folder (J9); new INSTRUMENTS section. Replaces round-6 7.3 ("CANNOT RUN AS IS ... OPEN"), 7.4, 7.5 and the 4.9 "unregistered abort" sentence.
40. round 7: C3 trigger "unregistered abort" becomes "ABANDONED", marked TO THE OPUS JUDGE (live text only; rounds 2-6 history lines keep the old words as quotations).
41. round 7: 4.4 discloses that the calibration ran unrounded and the campaign uses the four-decimal literals. The round-6 doubt 29 (pin_check.py cannot run P0b alone) is SETTLED by J1; the OPEN notes in 7.3 and section 10 are removed.
42. round 7: owed list: DONE 12 (debate), the four CONDITIONS BEFORE FREEZE, owed item d (driver, checks 1-6, Opus review); CONFIRM-CAMPAIGN-r3-opus.md's "freeze-ready" stated SUPERSEDED. One token remains: DRV:sha256.

43. round 8: DRV:sha256 replaced by 2b85caa1d1bcce692b524d83e4ea30505758cdea4e2dbcfca89c31865c7fe174; INSTRUMENTS states that the driver pins 22 hashes (checked before any import, under the lock before the re-pin, at every resume) and carries the SC(1)-SC(11) lines and the not-covered list of CONFIRM-DRIVER section 5 as a disclosed limit. Replaces the round-7 token and "self-check owed".
44. round 8: aligned to the reviewed code: the J7 guard reads "within one invocation"; the torn-line rule (7.4 resume rule 4) now allows at most two trailing unparseable lines and refuses more (it REPLACES the verdict's J5.4 wording); a crash is a PAUSE with the exception type name only; a failed instrument check before the lock prints TERMINAL, writes nothing, and the orchestrator records it in a D-row (C5); a planted red that cannot run is C5; a tree check before every stop line; --out naming a foreign file is refused unwritten (new 7.4 DRIVER RULES a-f). Replaces round-7 7.4 resume rule 4 and the J7 guard wording.
45. round 8: owed-before-freeze: driver DONE (item 13), verdict conditions 1-3 DONE (item 14); still owed: confirm pass of rounds 7-8, the Opus judge on the C3 trigger sentence, the P1 gate on the final bytes, the result-file hash check, the freeze offer.

46. round 9: CONFIRM2 MUST 1: the C3 trigger sentence is the judge's FINAL sentence verbatim (no ABANDONED in C3); a NEW row ABANDONED after C6 carries the judge's FINAL row text, with the judge's rulings (b) and (c) as the row's rules; 4.9 restores J6 verbatim ("no C-row"); the "[TO THE OPUS JUDGE]" marker and the judge owed item are removed. Replaces round-7 C3 trigger, 4.9 J6 text and owed d.
47. round 9: CONFIRM2 MUST 2: the J1, J3, J4 rider, J5.1-J5.7, J6 and J7 texts and the C5 sentence are restored to the FINAL verdict file (it had changed after round 7), inside quotation marks; r3 additions are outside the quotes, marked "(r3, aligned to the driver)"; DONE 12 no longer calls the texts verbatim without that qualifier. Replaces round-7 7.3, 7.4, 7.5 and C5 wording.
48. round 9: CONFIRM2 MUST 3: section 8 gains the REPORT CODE paragraph (campaign_report.py, 3f5834e4f3ea9663d6024841c0021c6683fadd6af9dfdb6464f97278100095a4, REVIEW-REPORT-r1-opus.md, the only code that reads d, only after a recorded stop C1-C4, never after ABANDONED, PAUSE or TERMINAL, refuses on a --driver-sha or --prereg-sha difference, never prints the mean); INSTRUMENTS gains its row.
49. round 9: JUDGE-CAP-AND-C1S: the three replacements (4.8 sentence, C3 reports line, 4.8 terminal rule), the C3 cap-variant sentence, and the added C1 sentence inserted directly after "...or any other value." Replaces the round-4 4.8 sentence and the round-4 C3 reports line.
50. round 9: CONFIRM2 MUST 4 DONE (CONFIRM2-DRIVER-opus.md); its two SHOULDs recorded as 7.4 driver rules g and h. CONFIRM2 SHOULD 5-9: the cost sentence (child time, not wall time), S_k "at every look, interval only at the recorded stop", 0.3 "under the lock before the re-pin and at every resume", the ABANDONED D-row and 7-day PAUSE rule, the J9 proof and the 4.10 owed marks set to DONE, doubt 29 marked SETTLED by J1.
51. round 9: owed-before-freeze rewritten: DONE 13-16; owed: report hash and self-check log, a last diff read, the P1 gate on the final bytes, a hash check of every result and instrument file, the freeze offer.

52. round 10: campaign_report.py final sha256 8245dd97e2728c73ea47cde11071e1a8251b360d9468cc40250df98f6606be34 replaces the old report hash (prefix 3f5834e4) in every live place (placeholders note, INSTRUMENTS, REPORT CODE, DONE 17). The last fold (CONFIRM-REPORT-opus.md SHOULD 1; 4 changed lines) is stated as read by the ORCHESTRATOR only, not re-read by a reviewer.
53. round 10: CONFIRM3-CAMPAIGN-r3-opus.md: MUST 1 is DONE (DONE 18: CONFIRM-REPORT-opus.md, CONFIRM, 0 MUST); MUST 2 added as STILL OWED g (report self-check re-run on the final r3 bytes, log report-selfcheck-final.log recorded with the freeze offer); SHOULD 3 applied ("being finalised" and "self-check log of the final bytes owed" replaced by "final; self-check report-selfcheck-r3.log (DONE 17)", 31 PASS lines); lane doubt 42 marked SETTLED.
54. round 11: owner word "B" by relay (D-690); the five stale record lines corrected as CONFIRM4-CAMPAIGN-r3-opus.md finding 5 listed them (header line 1, STILL OWED b, STILL OWED g, change-log row 48, lane doubt 42); no rule, constant, boundary, seed range, cap or claim sentence changed. CONFIRM4 finding 4 read the last report fold (3f5834e4 to 8245dd97) in the final campaign_report.py and found no defect, so the statements at the REPORT CODE paragraph, DONE 18 and change-log row 52 that it "was read by the ORCHESTRATOR only" describe the state before that read and are left as written.

## LANE DOUBTS
1. Three tokens were added beyond the lane's list (1.436, 151, Appendix A) because the identity in 3.3 and the outcome table need them; the calibration rule
   prints each. The orchestrator may rename them.
2. The two cross-at-excess tokens at S 0.14180 are given as normal / worst-type-I shape pairs; "about" in the C1 sentence is the judge's call, and the C2 sentence reuses the 0.015 token at S0
   although its premise is "at the n and S_4 reached" (a different S): wording to the judge.
3. Which alpha governs futility: I registered a' (4.5), the stricter; the rule says "the design's alpha" and does not say which. The reviewer should confirm.
4. "Non-binding" with a default stop (4.6) is my drafting; r2 said only that crossing the cut never forces a stop. Who may override, and whether a stop is then automatic, is Q7.
5. The terminal rule (4.8) chooses "no test" (the review's first option) without simulating the alternative; a Lan-DeMets test at n / cap was not weighed.
6. The fixed target 140 is READ from r2 3.5 (which cites DEBATE-TABLE.md); I did not open that table. My normal check gives 138.1 by hand.
7. E0: the owner's cost figure includes it, my rule never runs it after a hash difference; so E0 is a reserve line, not a step. Q4 asks whether it should be a step.
8. Sequential mde and C2 at S_4: the calibration computes the mde over F with no futility; the registered code for C2 at a data-given S_4 is not described in the rule; it must be the same
   routine at S = S_4 (assumed).
9. Interim blinding prints S_k at CONTINUE (lane order); the review wrote "S_k with its interval". I chose S_k alone.
10. No condition was left unfolded as text, but the tokens are holes, and C-4, C-5, C-6, C-7, C-10, C-11 are TEXT only until the orchestrator's runs.
11. round 2: the owner's own words for D-682 were not supplied; D-682 is recorded as the orchestrator's adoption under D-680.
12. round 2: the cut token no longer exists as a token (the verdict fixes 0.10); the order said keep it. Tokens left: 3.
13. round 2: the C1 "about 0.24" sits between the normal/pilot values (0.2412/0.2479) and the worst-shape 0.2546; "about 0.43" likewise. Judge's call.
14. round 2: S_3* = 0.12876 is the smallest of three shape values, a choice that makes the stop rarer; CP_3 uses S_3 as known (verdict AGAINST lines).
15. round 2: Appendix A makes the file long; it is a verbatim copy and can move to a sidecar if the gate or the judge prefers.
16. round 2: the true-mean brackets in the outcome table (0.03 + excess) are hand-added, unverified.
17. round 2: round-1 doubts 3 (futility alpha), 4 (stop default), 5 (terminal rule) and 7 (E0 as reserve) are RESOLVED by D-682 (I6, I4, I8, I1); doubts 1, 2, 6, 8, 9 stand (9 now by I9: S_k only).
18. round 3: the 5th-decimal figures (LOST 0.00000, P(C4) 0.00000) are rounded; they mean below 0.000005, not exactly zero.
19. round 3: the acceptance run prints a maximum rule-ON type I of 0.05013 at excess 0, above the calibrated maximum 0.04923 and above 0.05. The result file calls the rule-ON line an identity (ON at most OFF on the same campaigns), so the gap is between two
    different simulations (the calibration's 1,000,000 campaigns against this run's 200,000 per cell). I have not reconciled it and I say so; the reviewer should ask the orchestrator whether 0.05013 is within 200,000-campaign noise (SE about 0.0005, hand-computed, unverified).
20. round 3: I could not paste the r8 2.9 REPEAT criterion (not read); a placeholder instruction stands in 7.3 and in the owed list.
21. round 3: the file hash prefixes ae6a4f3c92fb, 1fd08be4699a and e78d73867c73 are as given in the order; I did not hash anything. The C4 claim sentence's "probability at least 0.8" rests on S_3* being the minimum over three shapes (R8.3), not over all of F.
22. round 3: the P1 field and 3.5 now say the futility rule is adopted; the sample-size gate may not parse the two-condition rule (HYPOTHESIS, owed gate run).
23. round 4: SHOULD 7 and the judge conflict (the judge's C4 sentence is verbatim and lacks the qualifiers); I kept the judge's text and put the qualifiers in a PANEL NOTE for the judge. The orchestrator may rule otherwise.
24. round 4: the C2 threshold now makes a C3 out of any S_4 above S_C2*, including a look-4 result with S_4 slightly above it; the number is not in the file until outcome_probs.py runs.
25. round 4: reviewer figures all matched their sources: boot15 rule-OFF type I 0.0501 and rule-ON 0.05013 (FUTILITY-RESULT.md), boot09 and boot20 LOST tie 0.00006, SC lists. The hand figures "about 1.9 SE" and "SE about 0.00048" are the reviewer's, not re-derived by me beyond reading them.
26. round 4: the judge's C1 and C2 range "0.19 to 0.30 and 0.34 to 0.51" matches the R8.1 rows I re-read (0.1935 to 0.3000; 0.3364 to 0.5144).
27. round 5: the reviewer's hand S_C2* (0.16894) differs from the file's 0.16905 (it used the rounded 0.0298); the file's value is used.
28. round 5: P(C3) up to 0.43430 at S 0.16781, excess 0.000 means a campaign at that S is more often INCONCLUSIVE than null; the owner should read this before the freeze offer. Doubt 24 (number not in file) is resolved.
29. round 6 (SETTLED by J1, round 7): the frozen pin_check.py cannot run P0b alone on seed 7000 without a change (PIN_SEEDS range(6992, 7000) at :33; main takes only --out at :359-365; run() runs nine children at :339-342). The 7.3 re-pin of seed 7000 is therefore not runnable by the frozen instrument as is; I did not edit it and propose nothing here beyond flagging it.
30. round 6: I read PREREG-r8.md from r8-draft/ at the sha prefix the order named (0e922f620876); I did not hash it. The quoted lines are 213 and 220-222 of that file.
31. round 7: the order asked for "seven J5 resume rules" and "self-check checks 1-7"; the verdict numbers six resume rules plus a PLANTED line (I pasted the PLANTED line as rule 7) and lists self-check checks 1-6 (I list six). If a seventh check exists, it is not in the verdict file I read.
32. round 7: J6 says resume reads only kind, seed, valid, while the J7 guard ("two consecutive seed lines invalid by CHILD_FAILED: PAUSE") needs the reason label of consecutive lines. I read the guard as evaluated live by the driver, not by resume; the verdict does not say. For the judge.
33. round 7: J2 says "no child added" while 7.3 already runs P0, P6 and P0b; I read it as no child beyond those three. The self-check 2 compares to judge() on the nine-record set although only three children run. Unreconciled; the Opus review of the driver should settle it.
34. round 7: J4's "frozen pattern" and "900 s child timeout" claims are the verdict's reading of frozen code; I did not read heavy_lock or pc.wait_memory. The J3 text says wait_memory defaults, and the old 7.5 sentence of "re-check each 60 s" is replaced; the 8644 MB figure is kept only as the r8 choice.
35. round 7: the INSTRUMENTS hashes are copied from REHASH-r8.sha256 and the result files; the tree head is from PREFREEZE-CHECKS-r3.md. I computed no hash.
36. round 8: the reviewed code overrides two verbatim verdict wordings, which I changed on the order of the orchestrator: J5.4 (torn line) and the J7 guard (verdict wording restored: "within one invocation"). The J5.4 change means r3 no longer matches the verdict file there; the choice is the orchestrator's.
37. round 8: J6 (verbatim in 4.9) says resume reads only kind, seed, valid; the driver, on resume, counts the valid flags and reads d only inside a look or cap branch (REVIEW-DRIVER S4, closed). The two sentences are not identical; I added the sentence to 7.4 (f) and did not edit J6.
38. round 8: INSTRUMENTS says 22 hashes are pinned; the 22 are 20 REHASH rows plus two campaign scripts. outcome_probs.py is listed but not pinned by the driver (I copied the orchestrator's accounting; I did not open the driver).
39. round 8: I read the review and confirm files and the self-check log; I did not open campaign_driver.py and hashed nothing; the sha256 and the SC lines are copied.
40. round 9: CONFIRM2 SHOULD 8 said "ABANDONED is not a row" while the judge made it a NEW row; I followed the judge ("keep both, no contradiction"): ABANDONED is its own row but not a C-row. CONFIRM2's sentence "ABANDONED (4.9, J6) is not a row" is therefore not written.
41. round 9: the verdict file changed after my round-7 and round-8 reads (J1, J3, J4, J5, J6, J7 wording); I re-read the current file and restored it. The round-8 driver-aligned J5.4 (two trailing unparseable lines) stays outside the quotes and governs.
42. round 9 (SETTLED, round 10: report MUST 1 folded; the self-check log line "a lawful torn line ... REPORTS" passes, per CONFIRM3-CAMPAIGN-r3-opus.md): I read only the first part of REVIEW-REPORT-r1-opus.md (the report is "being finalised"). Its MUST 1 (the report refuses journals the driver lawfully keeps, torn lines) is not reflected in r3 beyond naming the review; r3 says the report refuses on a --driver-sha or --prereg-sha difference as the order states. 3f5834e4f3ea9663d6024841c0021c6683fadd6af9dfdb6464f97278100095a4 was the then-hole until the report was final (round 9).
43. round 9: the J4 verbatim text says "Frozen pattern; per pair yields only by a race"; the lock is "taken once per invocation" is the pick, in parentheses outside the quotes. The judge's text and the verdict's J4 were not independently checked by me against the frozen heavy_lock.
44. round 10: the order gives "self-check 31 PASS lines" without a log name; I kept the log name report-selfcheck-r2.log from round 9b, and did not open the log. If the 31-line log has a different name, the name is wrong. (SETTLED, round 10b: the log is report-selfcheck-r3.log; report-selfcheck-r2.log is the 30-PASS run of the earlier bytes 3f5834e4.)
45. round 10: the CONFIRM3 letters: its condition 1 was "STILL OWED f"; the order marks it DONE, so r3 has DONE 18 and no f (g follows e/d as ordered).
