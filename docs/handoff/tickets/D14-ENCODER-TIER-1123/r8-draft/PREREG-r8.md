# PREREG-D14-ENCODER-PILOT r8: harm and variance pilot on the ENCODER tier, with the planted-instrument
    control

## CHANGELOG r7 -> r8 (every changed clause; old text, then new text; this list is complete)

C1 Title and STATUS. OLD: "# PREREG-D14-ENCODER-PILOT r7: harm" and "STATUS: DRAFT r7 (r6 + AM-15..AM-18; AM-11 closed). Not frozen."  NEW: the r8 title and the STATUS line below the changelog.
C2 2.7 (flow control), pin seed. OLD: "So P0 must show on seed 6990 that u_seq_sha, phi sequence hash and endpoint all DIFFER from P6, and feed_ticks = percept_calls > 0 (READ arm_valid)."
   NEW: "So P0 must show on the chosen pin seed (2.9) that u_seq_sha, phi sequence hash and endpoint all DIFFER from P6 (both endpoints must exist: differs() fails a null endpoint, so a missing endpoint FAILS this clause; the 2.9 seed rule requires both P0 and P6 arm-valid, so both are expected to exist), and feed_ticks = percept_calls > 0 (READ arm_valid)."
   (the endpoint-differs clause is KEPT and not relaxed: pin_check.differs() is False when either value is None, so a null endpoint FAILS the clause; the seed rule supplies existing endpoints.)
   (later changed by C12: the present 2.7 text continues after "so both are expected to exist" with the fold 4a sentence quoted in C12 (5c); the NEW quote above is the r8 first-draft text, not the present body; see C12.)
   (owner citation, fold 7, D-639 (owner words, verbatim: "r8, option A"; launcher relay, D-599 form): the row decides that r8 keeps the endpoint-differs clause ("the endpoint-differs clause kept") and chooses the pin seed by a validity rule ("pin seed 6992, else the next of 6993-6999 in order, at most three tries, chosen on validity alone"). The remark that a null endpoint FAILS the clause restates r7 behaviour of pin_check.differs(); no owner row is cited for any further part of this entry.)
C3 2.9 (pin check). (a) OLD: "PIN seed 6990, LIVE, 800 ticks. Children:"
   NEW: "PIN seed chosen by a fixed rule (below), LIVE, 800 ticks. PIN SEED RULE (r8): each try runs P0 AND P6 on one seed. Tries: 6992, then the next of 6993..6999 in order, at most 3 tries (so the reachable set is 6992-6994). A try is accepted when BOTH P0 and P6 are arm-valid, each read from its arm_valid reason ALONE, before any tier, value, key or flow rule is read; a rejected try moves to the next seed. The accepted seed is the pin seed; the other seven children (P0b, P1-P5, P7) run ONLY on it. Three rejected seeds in a row, or a CHILD_FAILED P0 or P6 (no arm_valid verdict), is a HALT of the seed rule, not a pass. A HALT of the seed rule stops the row (D4a) and is reported, and its line is written to the PIN output. A seed is never chosen on anything but arm_valid. 6990 and 6991 are SPENT and never pin seeds. The pin seed never joins the pilot and no ZEROTAIL child runs on it (the 4.6 identity seeds are 6997-6999, disjoint from the three pin tries). Children:"
   (later changed by C12: the present 2.9 text has one more sentence between "disjoint from the three pin tries)." and "Children:", quoted in C12 (5b); the NEW quote above is the first-draft text, not the present body; see C12.)
   (b) OLD: "PASS: P0 shows the registered tiers and the 2.7 flow, P0b equals P0, P6 is stdlib, every refusal and red fires as named. Any failure stops the row. 9 children, 6 min; seed 6990 never joins the pilot."
   NEW: "PASS: P0 shows the registered tiers (the r7 2.5 classes only: value, sha, tier, keys, snn_names, home, caller_snn; arm_valid is REPORTED for pin children, not judged) and the 2.7 flow, P0b equals P0, P6 is stdlib, every refusal and red fires as named. Any failure stops the row. 9 children on the chosen seed plus up to 4 rejected-try children (9 to 13 children, 6 to 10 min). The r7 PIN.jsonl (seed 6990, FAIL) stays a FAIL, is kept and cited, and is never re-read for a verdict."
   (owner citation, fold 7. (a) the seed set, 3 tries, validity alone: D-639 (owner words, verbatim: "r8, option A"; launcher relay, D-599 form), sentence "r8 changes only the pin check (pin seed 6992, else the next of 6993-6999 in order, at most three tries, chosen on validity alone; ...)"; "6990 and 6991 stay SPENT" and "PIN.jsonl stays a FAIL on record" are in the same row. "Each try runs P0 AND P6 on one seed; a try is accepted when BOTH are arm-valid": D-640 (owner words, verbatim: "accept a and b"; launcher relay, D-599 form; (a) = the write-identity seed is the first arm-valid of 6997, 6998, 6999, (b) each pin try runs P0 AND P6 and a seed is accepted only when both are arm-valid), item (b). That the three rejected seeds in a row, or a CHILD_FAILED P0 or P6, is a HALT that stops the row (D4a): no owner decision cited; proposed by this draft, decided by the owner's re-freeze of this text. (b) the child counts "9 to 13" and "6 to 10 min": item (b) of D-640 is the cause (an extra child per try); the numbers are arithmetic of this draft (DERIVED, up to 2 rejected tries x 2 children = 4 extra); no owner row states them.)
C4 3.1 (fresh block). OLD: "Pilot 6000-6039; pin 6990; equivalence 6991; control 6040-6049. Checked unused (READ):"  NEW: "Pilot 6000-6039; pin 6992-6994 by the 2.9 rule (at most 3 tries; 6990 SPENT by the r7 pin check; 6991 SPENT by E0); write-identity 6997-6999 by the 4.6 rule; control 6040-6049. Checked unused (READ):"
   plus an appended note after the rg line, NEW: "    r8: 6992-6999 lie in the 6900-6999 block checked fresh above; the same rg over the same folders (with its positive-control hit counts) is HYPOTHESIS-until-rerun for 6992-6999 and must be re-run, counted and recorded before launch."
   (owner citation, fold 7: pin 6992-6994 by the 2.9 rule: D-639 (owner words, verbatim: "r8, option A"; launcher relay, D-599 form), same sentence as C3; 6990 and 6991 SPENT: D-639, "seeds 6990 and 6991 stay SPENT"; write-identity 6997-6999 by the 4.6 rule: D-640 (owner words, verbatim: "accept a and b"; launcher relay, D-599 form; (a) = the write-identity seed is the first arm-valid of 6997, 6998, 6999, (b) each pin try runs P0 AND P6 and a seed is accepted only when both are arm-valid), item (a). That 6997-6999 is disjoint from 6992-6994 is a consequence of the two rows, not a separate decision.)
C5 4.6 and AM-16 (write-identity seed moved, review condition 1; seed 6990 was unsound for it because child B's
   write needs refits[19], and 6990 gave 19 refit rows on both tiers). OLD: "    ZEROTAIL children (8 min) plus 2 children of the write-identity check on seed 6990 (1.5 min) that write their final buffer (only these change; owed: endpoint and hashes equal with and without the write on seed 6990)." and "AM-16 (write-identity check, ZEROTAIL, seed 6990, run first so a stop saves the 10 children): the DIAGOUT"
   NEW: "    ZEROTAIL children (8 min) plus 2 to 4 children of the write-identity check (1.5 to 3 min; seed rule at AM-16) that write their final buffer (only these change; owed: endpoint and hashes equal with and without the write on the identity seed)." and "AM-16 (write-identity check, ZEROTAIL, run first so a stop saves the 10 children). IDENTITY SEED RULE (r8): child A (the unmodified launcher) runs on 6997, then 6998, then 6999; the first whose child A is arm-valid, read from its arm_valid reason ALONE, is the identity seed and child B runs on it (the write needs the 20th refit row, so a refit-short seed cannot carry the check). Three arm-invalid seeds, or a CHILD_FAILED child A, HALT 4.6 only (no control child runs; the row is read per 4.6). The identity seeds are disjoint from the pin tries 6992-6994. The DIAGOUT"
   (later changed by C13, C14, C15: in the present body the text after 'HALT 4.6 only:' of this NEW quote, "(no control child runs; the row is read per 4.6)", reads "no control child runs; 4.6 is not run and yields no counts; disposition D4c applies; the pilot sections 1-3 are still reported (owner D-650, option (i))."; see C13.)
   (owner citation, fold 7: identity seed = first arm-valid of 6997, 6998, 6999, child A read from its arm_valid reason: D-640 (owner words, verbatim: "accept a and b"; launcher relay, D-599 form; (a) = the write-identity seed is the first arm-valid of 6997, 6998, 6999, (b) each pin try runs P0 AND P6 and a seed is accepted only when both are arm-valid), item (a). "HALT 4.6 only" on three arm-invalid seeds or a CHILD_FAILED child A: not decided by "accept a and b" (D-640 says in its own text that the draft says HALT of 4.6 only and that the owner was shown both); its consequence is decided by D-650 (owner words, verbatim: "Q1i Q2A Q3A", Q1 option (i) "section 4.6 stops and pilot sections 1-3 are still reported", scope limited to the identity-seed HALT). "2 to 4 children" and "1.5 to 3 min": arithmetic of this draft (DERIVED, up to 3 child A runs plus child B); no owner row states them.)
C6 6.3. OLD: "(only P6 pairs a no-encoder child, on seed 6990)"  NEW: "(only P6 pairs a no-encoder child, on the chosen pin seed)"
   (owner citation, fold 7: "the chosen pin seed" follows from the pin seed rule: D-639 (owner words, verbatim: "r8, option A"; launcher relay, D-599 form), "pin seed 6992, else the next of 6993-6999 in order, at most three tries, chosen on validity alone".)
C7 7.1. OLD: "pin check 9; control 10 + 2 write-identity (N5)."  NEW: "pin check 9 to 13; control 10 + 2 to 4 write-identity (N5)."
   (owner citation, fold 7: "pin check 9 to 13": D-640 (owner words, verbatim: "accept a and b"; launcher relay, D-599 form; (a) = the write-identity seed is the first arm-valid of 6997, 6998, 6999, (b) each pin try runs P0 AND P6 and a seed is accepted only when both are arm-valid), item (b), count DERIVED by this draft; "control 10 + 2 to 4 write-identity": item (a) of the same row, count DERIVED by this draft. No owner row states the counts.)
C8 THIS CHANGELOG and the section WHAT HAS BEEN SEEN below are new text (not in r7).
C9 Not text but derived: the pin check halts and the identity seed rule are tested only by planted cases
   (PIN-CHECK-DIFF.md); a HALT writes a {"kind": "halt"} line.
C12 fold 4a (2026-11-23): conditions 5, 6 of R8-CONFIRM3. It added three body sentences (quoted from the present body, whitespace-normalised):
    (5a) WHAT HAS BEEN SEEN, last bullet: "A rejected try stores its full LIVE record and reasons as a "pin-try" line (pin_check.py record_try, line 331); choose_seed (pin_check.py lines 114-125) runs P0 AND P6 on every try, so a rejected try stores BOTH children's records as written, and either endpoint may be null or non-null (a P0 refit-short rejection stores a null P0 endpoint, as all nine r7 children show; a P6-only rejection stores a non-null P0 endpoint); no ZEROTAIL child runs in a pin try, so no d exists for it. (R8-CONFIRM3 condition 5; R8-CONFIRM-6 condition 1.)" (this quote and 5b were corrected by C17; fold 4a had written "a rejected try does not store a null endpoint", which was false.)
    (5b) 2.9, after the PIN SEED RULE sentence ending "disjoint from the three pin tries).": "The stored pin-try lines are reported, never read back by any choice or analysis (the seed choice reads each try's arm_valid reasons in memory, as the rule above says); no ZEROTAIL runs on a pin try (R8-CONFIRM3 condition 5)."
    (5c) 2.7, inside the parenthesis of C2 after "so both are expected to exist": "READ in code: arm_valid (d14_acc_dir.py acc.arm_valid) requires 20 trajectory rows, each float(r[2]) (a None crashes the child as CHILD_FAILED), so an arm-valid arm has a non-null endpoint; caveat: that endpoint can be NaN, which is non-null" (the sentence is joined to the C2 text by a period before "READ").
    Fold 4a left R8-CONFIRM3 condition 7 (the identity-seed HALT consequence) open; it was closed by C13 (owner D-650, option (i)), so "condition 7 open" no longer holds.
C13 4.6 / AM-16 identity-seed HALT consequence (owner D-650 option (i); numbered C13 because C10-C12 are taken). New disposition D4c.
    OLD: "(no control child runs; the row is read per 4.6)"
    NEW: "no control child runs; 4.6 is not run and yields no counts; disposition D4c applies; the pilot sections 1-3 are
    still reported (owner D-650, option (i))." Also added: the D4c entry in 5.3, and after the sibling sentence of AM-16
    "(row consequence of this stop: OWNER QUESTION OPEN, asked 2026-11-24; not covered by D-650)". (fold 4b text;
    replaced by C14.)
C14 fold 4c (2026-11-24): AM-16 sibling sentence consequence (owner "r8: same", launcher relay per D-599, about 01:42).
    OLD: "(row consequence of this stop: OWNER QUESTION OPEN, asked 2026-11-24; not covered by D-650)"
    NEW: "(owner 2026-11-24, launcher relay, "r8: same": the SAME consequence as the HALT above: 4.6 is not run and
    yields no counts; disposition D4d applies; the pilot sections 1-3 are still reported; the row is NOT stopped)."
    Also added in AM-16: one sentence that a "difference" does not tell the wrapper changing behaviour from the
    unmodified launcher not repeating; and the D4d entry in 5.3 (new disposition, one cause: the check ran and failed).
C15 fold 5 (2026-11-24): conditions 1-4 of R8-CONFIRM-4c-opus (no seed, bar, alpha, schedule, stop rule or sample size changes).
    (1) 5.3 D4d: each cause has its own true record sentence (a difference; a missing or failed write or a CHILD_FAILED child B).
    (2) 5.3 D4c: added "the row is not stopped"; D4c and D4d: "sections 1-3 are still reported" in place of "H and S may still be reported".
    (3) AM-16: "a CHILD_FAILED in either child" is now "a CHILD_FAILED child B" (child A before a seed exists is D4c).
    (4) STATUS: states that nothing of r8 runs before the owner's TYPED re-freeze of this text and its shas (D-599).
C11 Deleted text, not a rule: the duplicate sentence "Nothing is run from this text ..." was deleted from the STATUS block, one copy kept (it stood at line 52 of the file at fold 3; later reworded by C15 (4): the STATUS block now carries the sentence beginning "Nothing of r8 runs until an Opus review agrees AND the owner TYPES the re-freeze", and the old wording "Nothing is run from this text ..." no longer appears in this file).
C10 7.2 (wall time). OLD: "+ E0 1.5 + pin 6 + control 9.5: about 67 to 82 min."  NEW: "+ E0 1.5 + pin 6 to 10 + control 9.5 to 11: about 66 to 84 min" (the new child counts of C3 and C7; arithmetic shown in 7.2).
   Also in this fold, not a rule change: 2.7 states that a null endpoint FAILS the differs clause; 2.9/3.1/AM-16 state that the pin tries are 6992-6994 (reachable set), disjoint from 6997-6999.
    (owner citation, fold 7: no owner decision cited; proposed by this draft, decided by the owner's re-freeze of this text. The 66 to 84 min figure is arithmetic of the child counts of C3 and C7 (themselves cited above to D-640 (a) and (b)); no owner row states a wall time.)
C16 fold 6 (2026-11-24): CHANGE LIST ONLY (this CHANGELOG, the header and the STATUS mention of the entry range); no body sentence below the STATUS block changed, no seed, bar, alpha, schedule, stop rule or sample size changed. Cause: a launcher check found that NEW quotes of C2, C3 (a) and C5 (AM-16) no longer equal the body (later body text from fold 4a and from C13-C15), that C12 said "condition 7 open" after C13 closed it, and that C11 quoted the old STATUS sentence at an old line number. Fix: a dated "(later changed by ...)" remark under each unequal quote (the quotes themselves are kept as first written); C12 now quotes the three fold 4a sentences and says C13 closed condition 7; the C11 pointer is corrected; this entry added; "C1-C15" became "C1-C16" in the STATUS line.
C17 fold 7 (2026-11-24): conditions 1, 2, 3 of R8-CONFIRM-6-wholefile-opus (no seed, bar, alpha, schedule, stop rule, sample size or disposition changes). (1) WHAT HAS BEEN SEEN, last bullet, and C12 (5a): the false sentence "a rejected try does not store a null endpoint" is replaced by the true one (a rejected try stores BOTH children's records as written; either endpoint may be null or non-null; no ZEROTAIL child runs in a pin try, so no d exists for it), read from pin_check.py choose_seed (lines 114-125) and record_try (line 331); the reference "rule (b) of 2.9" is dropped (2.9 has no such label). (2) Owner citations added under C2, C3, C4, C5, C6, C7 and C10 (each quotes the owner words as D-639, D-640 and D-650 give them, and says where no owner row covers a change). (3) 2.9 sentence 5b now reads "The stored pin-try lines are reported, never read back by any choice or analysis (the seed choice reads each try's arm_valid reasons in memory, as the rule above says)"; the C5 remark says "the text after 'HALT 4.6 only:'" in place of "parenthesis"; C12 (5a) and (5b) quote the new body sentences; the STATUS mention is C1-C17.
NOT CHANGED (checked by search of the r7 text): the pilot seed block 6000-6039, E0 seed 6991, control seeds
   6040-6049, N_VALID, TICKS, every bar, analysis, stopping rule, disposition table (except the added D4c, D4d, C13, C14, C15),
   section 9 questions and the rest of sections 4.x. Sections 9 and 10 are r7 text: their answers (D-632) were given for r7; whether they
   carry to r8 is the owner's word.
CODE (see PIN-CHECK-DIFF.md): ref/pin_check.py and ref/ctl_run.py change (drafts in r8-draft/). pilot_common.py is
   byte-identical (pilot_common.PIN_SEED = 6990 becomes an unused constant, left in place on purpose), so NO
   ctl_child.FROZEN entry changes. ctl_run.py is not in ctl_child.FROZEN.

## WHAT HAS BEEN SEEN (stated before any r8 child runs)
- NO encoder-tier endpoint exists: all nine r7 pin children (seed 6990) are LIVE with a null endpoint (20th
  refit missing, on both tiers alike, READ PIN-FAIL-READ-opus.md). No encoder-tier ZEROTAIL has run, so nothing
  about H, S or d on the encoder tier has been seen.
- One no-encoder d exists: E0 seed 6991, endpoints 0.7867 and 0.8267 (difference 0.04, DERIVED), on a seed
  outside the pilot and on the wrong tier. It is not a prior and changes no bar.
- r7 PIN.jsonl is a FAIL (D4a); it stays one. Seeds 6990 and 6991 are spent.
- Validity: 1 refit-short seed of 2 fresh seeds (6990 invalid on both tiers, 6991 valid on the no-encoder
  tier). No estimate of the encoder-tier invalid rate; the pilot's 40-attempt cap (3.4) handles it. That the
  refit shortfall is tier-independent in general is HYPOTHESIS. Whether seed 6990's ZEROTAIL child is also
  refit-short is not seen (inferred from the nine LIVE children): HYPOTHESIS, the reason the identity seed moves.
- Selecting the pin and identity seeds on validity cannot bias the pilot: neither joins it, and no seed carries
  both an encoder-tier LIVE and an encoder-tier ZEROTAIL record (pin tries 6992-6994, identity 6997-6999).
  A rejected try stores its full LIVE record and reasons as a "pin-try" line (pin_check.py record_try, line 331); choose_seed (pin_check.py lines 114-125) runs P0 AND P6 on every try, so a rejected try stores BOTH children's records as written, and either endpoint may be null or non-null (a P0 refit-short rejection stores a null P0 endpoint, as all nine r7 children show; a P6-only rejection stores a non-null P0 endpoint); no ZEROTAIL child runs in a pin try, so no d exists for it. (R8-CONFIRM3 condition 5; R8-CONFIRM-6 condition 1.)

STATUS: DRAFT r8 (r7 + the changes C1-C17 of the CHANGELOG above, nothing else). NOT APPROVED, NOT FROZEN: the
    owner decides. r7 (sha256 e938fadb5077, frozen by D-633) is not edited. r7 line was: "STATUS: DRAFT r7 (r6 +
    AM-15..AM-18; AM-11 closed). Not frozen." Folds REVIEW1 and CONFIRM1 (N1-N7).
    r1 and r2 untouched. Nothing of r8 runs until an Opus review agrees AND the owner TYPES the re-freeze of this
    text and its shas and gives the GO of section 9; a launcher relay does not cover a freeze (D-599).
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
    909-914 or 921-936, re-tunes or reinterprets any D14-DIAG, A43 or FIX reading, or calls any arm inferior
    or harmful.

## 1. The question: two estimands on the encoder tier
1.1 Definitions BY REFERENCE: d = E(ZEROTAIL) - E(LIVE), positive = harm (READ D14-DIAG-DESIGN.md section 4;
    PREREG-D14-DIAG.md section 3). E = grower held-out accuracy, mean of refits 11 to 20 (READ
    PREREG-D14-DIAG.md section 2; d14_acc_dir.py endpoint). Validity = A43 arm_valid per arm; a seed counts
    when both arms are valid (pairwise, PREREG-D14-DIAG section 4). Tree e0958ec3, 800 ticks, CPU, LIVE then
    ZEROTAIL, one throwaway home per child.
    A seed counts when both arms are valid (arm_valid and the env and tier rules) and both endpoints are
    present; acc.seed_valid is stored beside, not judged (AM-14; pilot_driver.pilot: ok = both reasons lists
    empty and both endpoints present).
1.2 Estimand (i): H = mean of d over valid seeds, with a 90 percent interval.
1.3 Estimand (ii): S = the sample SD of d (n - 1) with its chi-square 95 percent interval (3.2; assumes normal
    d). Beside it, DESCRIPTIVE only: the skew of d and one percentile bootstrap interval of S (F19). No
    decision reads them.
    Analysis constants (registered, AM-6; checked against ref/analysis.py): percentile bootstrap resamples d
    with replacement, np.random.default_rng(0xD14E00B5), B = 10000, SD with ddof 1, percentiles 2.5 and 97.5
    (95 percent level); skew = adjusted Fisher-Pearson (scipy.stats.skew, bias=False). analysis.py is hashed
    into the freeze, refuses a pilot file that does not end in its summary line or that holds a halt line, and
    is run only after the pilot stops.
1.4 The no-encoder readings are NOT priors. Scale only, with contrasts: 0.1289 = A43 SD of E(ZERO) - E(LIVE)
    (READ D14-DIAG-DESIGN.md section 5); 0.1249 = A43 harm (READ D14-FIX2-CANDIDATES.r1.e581229c64fb.md line
    14). Other D14-DIAG SDs (0.119213, 0.087605, 0.144962) are other contrasts and are NOT used (F12).

## 2. Tree, harness and environment pin
2.1 PAIRING (F1, the one chosen). Tree lanes/d14-nab-e0958ec3 at e0958ec3, UNCHANGED. Harness = a COPY in a
    NEW folder lanes/d14-encoder-pilot-1123 (precedent READ: draft 32 section 2, "the frozen folder is NEVER
    edited; the new campaign uses COPIES in a new folder, with new pins") of the D14-DIAG launcher
    ref/d14_diag.py, sha256 b9d5b6af7ec682e995e79e5c9055d8804ef31e990094de0a83768397d3899ba9 (READ: the
    campaign copy and the D14-FIX-RESEARCH copy hash equal, 12018 bytes). The copy differs ONLY by additive
    record and env code: the make_brain wrapper also stores the brain; the record gains env_assets (the five
    values the child saw), env_snn_names, env_keys_sha (sha256 of the sorted env keys), asset_sha (sha256 of
    each named file) and perception (the four tier attributes, 2.5); the child env is an ALLOWLIST (2.4). No
    line of the arm logic, the percept wrapper or acc.child_main changes. d14_acc_dir.py is untouched and
    still loaded by full hash d681d91f6acca2ca803c91667de29c54c3dadc7286d719ddf8ee8ca193ff38aa (READ
    PREREG-D14-DIAG.md section 2). A thin NEW pilot driver (LIVE then ZEROTAIL per seed, arm_valid, env and
    tier rules, one fsynced JSON line per seed) is the only other new file. Both are named by sha256 at freeze
    and carry unit tests with reds (build item; size HYPOTHESIS, not drafted). WHY NOT the fix-row harness.
    READ: its d14_diag.py (sha256 56f5d41c...) imports snn_data_lake.growth.gate_config (diag_child, line
    302); e0958ec3 growth/ has no gate_config.py. Pairing (b), the fix2 tree with GATE None, changes the tree
    head with the tier; READ draft 32 8.6(h) shows GATE "L" = GATE None inside the fix2 tree, not fix2 tree =
    e0958ec3. Pairing (a) changes the registered instrument least: same tree, child computation and acc file.
    The copy also changes one line, _ACC, to the absolute path of the same hash-checked d14_acc_dir.py (the
    full-hash check is unchanged); its diag_arm signature also gains a 7th argument, snn, and the three env
    lines are replaced by the allowlist of 2.4 (CODEREVIEW1 section 1; AM-1).
2.2 EQUIVALENCE CHECK E0 (before any pilot seed; seed 6991, throwaway homes, under the lock). Four children:
    the ORIGINAL launcher b9d5b6af7ec6, unedited, driven by a fresh caller script e0_caller.py (new folder;
    imports diag_arm from the hash-checked tickets/D14-FIX-RESEARCH/d14_diag.py by path; run with -B and a
    temp PYTHONPYCACHEPREFIX, because the original main accepts only --child) with a caller env that has no
    SNN_* (READ ENV-FINDING item 3; the launch records it), arms LIVE and ZEROTAIL; and the NEW harness with
    all five SNN_* set to "", same arms. Required: endpoint, trajectory, phi and u hashes, refit rows
    BYTE-EQUAL per arm. A mismatch stops the row. After E0 both d14_diag.py copies and the frozen
    d14-diag-campaign-1118 folder are re-hashed and must equal their pre-E0 hashes (N4). E0 tests the additive
    port, the allowlist and "unset = empty" at once; about 1.5 min.
    E0 also requires the new-harness children to carry exactly the harness-kind reasons value: and sha: for
    the five variables and the four tier: labels, and no keys, snn_names, home or caller_snn label. arm_valid
    is reported, not judged: E0 tests equality with the original, not validity (AM-7; e0_caller.harness_set).
    PRECONDITION (AM-12, placed here and read before everything in 2.2): a child-free env-key probe
    (e0_caller.py --probe: a python -I -B child that only prints its sorted env keys, under the allowlist env
    with all five SNN_* empty) must show exactly the allowlist keys; any addition is registered before E0
    (2.4).
2.3 CORRECTION of r1 (F2). READ: e0958ec3 models/ holds nmnist_pack.npz and shd_pack.npz, sha256 EQUAL to the
    main checkout's (9863a50e..., 295eef17...); only eprop_*.pt and pc_cortex_nmnist.json are missing. READ
    _model_asset: unset = <imported checkout>/models/<file>, "" = no asset. A pack variable left UNSET would
    load the worktree pack and pass the tier attributes; only the value rule catches it (red P7, 2.9). All
    five are set.
2.4 ENVIRONMENT (F5). The child env is an ALLOWLIST: SystemRoot, PATH, TEMP, TMP, the five SNN_*,
    CUDA_VISIBLE_ DEVICES=-1, PYTHONUNBUFFERED=1, PYTHONPYCACHEPREFIX, throwaway NORD_HOME, NORD_PERSIST=0.
    READ: diag_arm passes the caller env minus NORD_*; the venv has sndl_doc_audit.pth and a1_coverage.pth
    (env-triggered; -I does not stop them); OMP_*, MKL_*, TORCH_* pass. An addition needed to start a child is
    registered BEFORE E0. Records carry the sorted key list and sha256; a key outside it is INVALID. Guard
    (READ): -I ignores PYTHONPATH and d14_acc_dir.py line 214 asserts snn_data_lake.__file__ starts with src.
    Python .venv-lake, -I -B.
    Env and key checks use upper-case key names (Windows); the registered name is the single token
    CUDA_VISIBLE_DEVICES (the space in the list above is a typesetting break) (AM-9).
2.5 THE FIVE VARIABLES: explicit absolute paths under D:/AI-project/spiking-neural-data-lake/models; sha256
    READ by me 2026-11-23 (the reviewer's sha256sum agrees), re-taken at freeze and carried per child:
    (SNN_ EPROP_CKPT, EPROP_AUDIO_CKPT, PERCEPTION_PACK, SHD_PACK, PC_CKPT map to the files below in order)
    eprop_nmnist.pt  9b471619e39acfa03731b5817e324218ec2eac525844ab9dd528dc2f872cf9d3
    eprop_shd.pt     6b32f9eb38beeca391e8e95cfa3f3821f1213e1a286f2301066d6816f04b97d5
    nmnist_pack.npz  9863a50ead6190ae94673c9687284b834a3e2de8aea2cb0c2c8d60faf06d385d
    shd_pack.npz     295eef1755e2993ab5a77dcfb8f7f8cf3624181b50772d1fe4ca1bfc66e87c3a
    pc_cortex_nmnist.json  c7a78a12f8dbaec9a1459877e62e31c4438f8b0f15483d647ddb224b33e46815 READ: the first
      two prefixes equal ENC in rpe_charge.py. REGISTERED NOW (F4): perception_tier "eprop-snn",
      perceiving_real True, perceiving_audio True, pc_cortex_tier "pc-cortex" (READ brain.py: the file
      existing sets it). A child is INVALID if any value, hash, tier attribute, key list or SNN_* name
      differs, or NORD_HOME is not throwaway. HYPOTHESIS: perceive_pc() never runs in a tick (rpe_charge.py
      PCPIN comment); P5 only describes it.
2.6 RETRY RULE (F13). A child is re-run once, on a NEW throwaway home and pyc prefix, ONLY for CHILD_FAILED
    (timeout 900 s, rc != 0, no DIAGOUT line) or an infrastructure failure. An arm_valid failure is FINAL: the
    seed is invalid and counted. An env or tier rule failure is a harness fault: the run HALTS and is
    reported, no retry. (Reason: a retry on a non-bit-deterministic failure would select seeds by their
    outcome.)
2.7 FLOW CONTROL (F6). READ (brain.py pack-load comment): perceiving_real can be True while every frame fails
    at the door. So P0 must show on the chosen pin seed (2.9) that u_seq_sha, phi sequence hash and endpoint all
    DIFFER from P6 (both endpoints must exist: differs() fails a null endpoint, so a missing endpoint FAILS this
    clause; the 2.9 seed rule requires both P0 and P6 arm-valid, so both are expected to exist. READ in code: arm_valid (d14_acc_dir.py acc.arm_valid) requires 20 trajectory rows, each float(r[2]) (a None crashes the child as CHILD_FAILED), so an arm-valid arm has a non-null endpoint; caveat: that endpoint can be NaN, which is non-null), and feed_ticks = percept_calls > 0 (READ arm_valid).
    READ: brain._perc_seen (set in
    Brain._perceive_real, brain.py of e0958ec3) is incremented only after a frame is validated and
    classified, so it counts real percepts actually produced (_real_ptr counts attempts) (AM-5).
2.9 PRE-RUN PIN CHECK (memory file: one child with and without each variable). PIN seed chosen by a fixed rule (below), LIVE, 800 ticks.
    PIN SEED RULE (r8): each try runs P0 AND P6 on one seed. Tries: 6992, then the next of 6993..6999 in order, at
    most 3 tries (so the reachable set is 6992-6994). A try is accepted when BOTH P0 and P6 are arm-valid, each
    read from its arm_valid reason ALONE, before any tier, value, key or flow rule is read; a rejected try moves to the
    next seed. The accepted seed is
    the pin seed; the other seven children (P0b, P1-P5, P7) run ONLY on it. Three rejected seeds in a row, or a
    CHILD_FAILED P0 or P6 (no arm_valid verdict), is a HALT of the seed rule, not a pass. A HALT of the seed rule
    stops the row (D4a) and is reported, and its line is written to the PIN output. A seed is never chosen on
    anything but arm_valid. 6990 and 6991 are SPENT and never pin seeds. The pin seed never joins the pilot and
    no ZEROTAIL child runs on it (the 4.6 identity seeds are 6997-6999, disjoint from the three pin tries).
    The stored pin-try lines are reported, never read back by any choice or analysis (the seed choice reads each try's arm_valid reasons in memory, as the rule above says); no ZEROTAIL runs on a pin try (R8-CONFIRM3 condition 5).
    Children: P0 all five set; P1-P4 one of EPROP_CKPT, EPROP_AUDIO_CKPT, PERCEPTION_PACK, SHD_PACK empty; P5
    PC_CKPT empty; P6 all five empty; P0b a repeat of P0; P7 both packs UNSET (keys removed, 2.3). The record
    shows EACH refusal reason. REQUIRED: P1 tier reason (stdlib); P2 and P4 perceiving_audio False; P3
    perceiving_real False; P5 pc_cortex_tier "stdlib" (INVALID by construction, F4; endpoint vs P0
    DESCRIPTIVE); P6 tier reason; P7 the VALUE rule with tier attributes passing. Each child differs in value
    too, and P7 also trips the key-list rule, so each record must INCLUDE the stated reason among its reasons
    (N6). PLANTED REDS (pre-launch, no child): r-sha a pack path naming a byte-different copy; r-extra
    SNN_FOO=1 in the caller env; r-key a key outside the allowlist; each must read INVALID by its own reason.
    PASS: P0 shows the registered tiers (the r7 2.5 classes only: value, sha, tier, keys, snn_names, home,
    caller_snn; arm_valid is REPORTED for pin children, not judged) and the 2.7 flow, P0b equals P0, P6 is
    stdlib, every refusal and red fires as named. Any failure stops the row. 9 children on the chosen seed plus
    up to 4 rejected-try children (9 to 13 children, 6 to 10 min). The r7 PIN.jsonl (seed 6990, FAIL) stays a
    FAIL, is kept and cited, and is never re-read for a verdict.
    PASS also requires P0 real_counters.perc_seen > 0 and P3 perc_seen == 0 (perc_seen = brain._perc_seen,
    READ Brain._perceive_real in brain.py, counted after a frame is validated and classified) (AM-5).

## 3. Seeds and sample size (P1)
3.1 FRESH BLOCK. Pilot 6000-6039; pin 6992-6994 by the 2.9 rule (at most 3 tries; 6990 SPENT by the r7 pin
    check; 6991 SPENT by E0); write-identity 6997-6999 by the 4.6 rule; control 6040-6049. Checked unused (READ):
    D14-DIAG-RECORDS.jsonl 4000-4186; PREREG-D14-DIAG.md section 8: 100-123, 200-338, 901-906; fix row
    909-914, 921-936, 5000-5322 (5000-5499 forbidden), 20262121 up. INSTRUMENT CHECK (F20): my seed-context rg
    over DELEGATED-DECISIONS-1028.md and the D14 ticket and lane folders hit 80 times for 4000, 156 for 5000
    (used) and 0 for 6000, 6020, 6040, 6990. LIMIT: other lanes not searched; NOT verified project-wide.
    r8: 6992-6999 lie in the 6900-6999 block checked fresh above; the same rg over the same folders (with its
    positive-control hit counts) is HYPOTHESIS-until-rerun for 6992-6999 and must be re-run, counted and
    recorded before launch.
3.2 WHAT THE PILOT BUYS. 95 percent interval of the true SD: [s sqrt(df / chi2(0.975, df)), s sqrt(df /
    chi2(0.025, df))], df = n - 1. DERIVED (exact; the reviewer's rows agree): n=24 0.777 s to 1.403 s; n=29
    upper 1.3525 s; n=30 (chi2 45.72, 16.05) 0.796 s to 1.344 s; n=40 (58.12, 23.65) 0.819 s to 1.284 s.
    Campaign-size factor = SD ratio squared: 0.63 to 1.81 at n = 30.
3.3 CHOICE (F16): n_valid = 30, the smallest n with a 95 percent upper limit at most 1.35 s: n = 29 gives
    1.3525, n = 30 gives 1.3443. A campaign size uncertain by under a factor 1.85 upward is acceptable because
    the campaign cap is re-derived from the 80 percent upper bound, s x 1.136 at n = 30 (DERIVED, chi2(0.2,
    29) = 22.475). n = 40 buys 0.06 for about 15 min: declined.
3.4 STOPPING. Seeds in order from 6000; stop at 30 valid pairs or 40 attempts, reading validity only, never d
    (no look at d, H or S). The cap is not raised; if short, report n reached. DERIVED with BORROWED
    no-encoder r = 0.8633 (A43, 120 of 139): expected valid of 40 = 34.5, SD 2.17, P(< 30) about 1 percent.
    Encoder-tier validity UNKNOWN; below about 0.75 the cap binds.
3.5 WHAT H CAN SHOW. DERIVED (t(0.95, 29) = 1.699, t(0.80, 29) = 0.854): the smallest harm detectable against
    zero (one-sided 0.05, power 0.8) is 2.553 S / sqrt(30). SCENARIO S (not data): 0.09 gives 0.042; 0.1289
    gives 0.060; 0.17 gives 0.079. All exceed M = 0.03: the pilot cannot establish absence of harm at M
    (section 5).

## 4. POSITIVE CONTROL for the planted instrument (binding, D-619 item 3)
4.1 WHAT IS PLANTED (READ draft 32 8.6(d); pilot_a.py plant, planted_d): the first 16 tail columns become the
    class indicator (j mod n_cat) plus N(0,1) noise x s (s = pooled within-class SD of the 64 percept
    columns); the ladder gate_a.run_ladder(GateA("CAL", f, 16, A_TOL(f))) is read at rungs[0]["d"]; ADMITTED
    when d > A_TOL(f).
4.2 WHY OWED (READ D14-FIX-CLOSE-DIAGNOSIS.md Q3): 8.6(d) (20 buffers, >= 16 of 20) was registered and NOT
    FOUND in the tree; the 9.1 figure (no-encoder) has no positive control behind it and is not re-read.
4.3 THE CHECK (F7, N1-N3). CODE UNDER TEST (N3): the planted ladder is gate_a code that exists only in the
    fix2 trees, not in e0958ec3. Tree lanes/d14-fix2-verify-46c3d084 (head
    46c3d084f7a8e508512f8873a40c7d47695df557, the D-616 kept location). READ sha256 (me, 2026-11-23):
    growth/gate_a.py daf76dab849d7719aaee432536f87de7a7bda7825714b0ea6689cc3f0434b28a; growth/ng_snn.py
    170a33c6b569d9e77a68a51a70155b4134529d97ee05720cb58606e117feaaf9; growth/gate_config.py (imported by
    gate_a) edc5229c87e8327b00500636487d18c5bd0354262767ddc1cee8c939b689a809. Helpers from
    lanes/d14-fix2-campaign-1120: pilot_a.py cb8b9b20cbf115eff7bbed0d39e47e13f5d739b625d575fb049fd1aa6a0b3482
    (plant, pooled_within_sd, tree_env, conformal_k), pilot_c_timing.py
    6a52df53c74930f5651a1aeb09ab2377e9d4aef0fb7259e301a6b9efac74ad59, refit_short.py
    f62afb952cc44c13f3f9a1d4fb3878e6b923f7f020ba05a8b8458432b15fda56 (both imported by pilot_a, READ its lines
    49-50). The control tests THAT code, not the pilot tree; torch and numpy versions are recorded.
    The 46c3d084 tree has a clean src (git status --porcelain -- src empty) and is imported under a throwaway
    NORD_HOME, NORD_PERSIST=0 and CUDA_VISIBLE_DEVICES=-1 (AM-13; ladder_control.load_env, which carve_check
    also uses).
A_TOL(f) = the conformal rank k = ceil(19 (n + 1) / 20) = 20 (n = 20): the largest rung-1 d over 20
    CALIBRATION null buffers (role 1) at that f. DIFFERENT FROM the arm-A pilot (READ pilot_a.py a_tol_of:
    from NOISE CHILDREN's d); acceptable for a UNIT check on synthetic buffers (reviewer ruling F7d); the
    encoder-tier version is owed later (4.7).
GENERATOR, ONE FIX (N1, chosen: more rows, not fewer classes, so n_cat 5, 7, 9, 10 stay covered). Each buffer:
    300 rows; n_cat cycles 5, 7, 9, 10 over buffers 0-19; e_ids = the last 60 rows, held = min(60, 300 // 3) =
    60, so n_tr = 240; labels of the 240 training rows balanced within one row and those of the 60 held rows
    balanced within one row (each a seeded permutation); 64 percept columns N(0,1) + a class offset N(0,
    0.25^2) per (class, column); 256 tail columns zero except the 16 below; row meta n = 300, refit = 14;
    planted columns draw from pilot_a.plant's own SeedSequence (ENTROPY_BASE, plant seed, refit 14, tag); role
    4 (weak plant) uses the same construction with tag 2 and noise x 3 s; every other draw uses
    SeedSequence([0xD14E0001, index, role]) (AM-4).
ROLES (N2; the 16 columns are tail columns 0-15; s = pilot_a.pooled_within_sd on the training rows): role 0
    PLANTED EVAL: pilot_a.plant (indicator of class j mod n_cat + N(0,1) x s), plant seed 1000000 + index.
    Role 1 CALIBRATION and role 2 NULL EVAL: the 16 columns are N(0,1) x s with NO indicator. Role 3
    PERMUTED-STAKE EVAL: fresh planted buffers (plant seed 4000000 + index); carve runs on the true labels,
    then the labels of the stake rows are permuted among themselves (SeedSequence role 5) and run_ladder
    scores against those labels. Role 4 WEAK PLANT: the role 0 construction with noise x 3 s (own code,
    PLANT_TAG 2). Roles share no buffer. Engine constants for make_model: l_max None, eps_tol 0.28, T 15, seed
    7 (READ neurogenesis_engine.py __init__ defaults in 46c3d084; HYPOTHESIS the brain builds it with the
    defaults; the 4.6 children record the real values).
CARVE ARITHMETIC (DERIVED from gate_a.carve at 46c3d084; marginal_holdout read in growth/ng_snn.py). carve
    works on the n training rows: P = marginal_holdout(y, max(8, int(0.2 n))); R = the rest; n_s = ceil(f n)
    stake rows from R; ok iff every class with >= 2 rows has a stake row AND len(stake) >= 2 n_cat AND
    len(trial) > 0. marginal_holdout takes a floor of 1 row per class with >= 2 rows and exactly n_val rows in
    total.
  r2 generator (192 rows, held 60, n = 132): n_s = 14, 27, 40 at f 0.10, 0.20, 0.30. Need 2 n_cat = 10, 14,
    18, 20 for n_cat 5, 7, 9, 10. At f 0.10: 14 < 18 and 14 < 20, so the n_cat 9 and 10 buffers (10 of 20) are
    REFUSED. N1 confirmed. f 0.20 and 0.30 pass.
  r3 generator (300 rows, held 60, n = 240): P = 48, R = 192; n_s = 24, 48, 72 at f 0.10, 0.20, 0.30 (a float
    that rounds up by one would not change any verdict); trial = 168, 144, 120 > 0. Largest need is 2 x 10 =
    20 <= 24, so len(stake) passes at every (f, n_cat). Class coverage: per-class training rows 48, 34-35,
    26-27, 24 for n_cat 5, 7, 9, 10; P takes about a fifth, so R keeps >= 19 per class and the floor of 1
    stake row per class holds because n_s >= n_cat.
CONSTRUCTION CHECK (reads no d, runs no ladder): carve ok on every role-0..4 buffer at every f. It MAY run
    before the freeze and is disclosed; a refusal is reported and the generator is fixed by the carve
    arithmetic above, never by an admitted count. The ladder test file is hashed in the PREREG and is NOT run
    before the freeze; an earlier run is disclosed with its counts and sets no parameter.
AGGREGATION AND STOP RULE (registered ONCE here; 4.4, 4.6, 4.7, 4.8 refer to it, N1b). Green and every red are
    judged PER f. A carve-refused buffer counts as NOT admitted, the denominator stays 20, and the refused
    count is reported per role and f. If any CALIBRATION buffer is refused at f, that f cannot be calibrated
    and is UNLICENSED. An f is LICENSED iff its GREEN, R-a, R-b and R-d all pass. The control PASSES if R-c
    holds at every f and at least one f is licensed; the instrument is then licensed at the licensed f only,
    and 4.6 runs at the licensed f only. The row STOPS at section 4 (D4b) iff R-c fails at any f OR no f is
    licensed. An unlicensed f is reported, never retried, and is not a stop by itself.
4.4 GREEN AND REACHABLE REDS, per f (aggregation in 4.3); each red must be shown to fail before the green
    counts. DERIVED: under a shared conformal threshold the count c of 20 independent null test values above
    it has P(c >= m) = prod over i < m of (20 - i)/(40 - i): m=3 0.1154, m=4 0.0530, m=5 0.0236, m=6 0.0101
    (REVIEW1 printed 0.0206 for m=5; the product is 0.0236, CONFIRM1 agrees). GREEN: role 0 admitted >= 16 of
    20.
    R-b NULL PLANT (role 2, independent of calibration): admitted <= 4 of 20; false-RED 0.0236.
    R-a PERMUTED-STAKE (role 3): admitted <= 4 of 20; HYPOTHESIS permuted d is exchangeable with null d. (The
      8.6(d) bound 2.95 assumed independent 0.05 tests.) Union false-RED of R-a and R-b at most 0.047
      (DERIVED).
    R-c CHECKER RED: admission reversed, or A_TOL = +infinity: 0 of 20 and the checker reports FAIL.
      R-c reading registered (AM-3; ladder_control.judge_f: r_c = inf_n == 0 and not checker_green(inf_n) and
      (rev_n is None or not checker_green(rev_n))): R-c HOLDS at f when the checker reports FAIL both at A_TOL
      = +infinity (0 of 20) and under reversed admission (reversed count below 16). It fails if anything is
      admitted above +infinity, or if the reversed count reaches 16 (that is GREEN <= 4: at most 4 of the 20
      planted d exceed the largest calibration null d, so the plant is not seen at that f). By the 4.3 stop
      rule a failure at any f stops the row (D4b); this is stricter than GREEN alone, which with 5 to 15 of 20
      only leaves that f UNLICENSED.
    R-d WEAK PLANT (role 4, noise x 3 s; F9): read ONLY when the 1 s count is in [16, 20]; requires the 3 s
      count <= the 1 s count - 3; a saturated 3 s count (>= 16) reads FAIL. HYPOTHESIS: false-RED risk
      unknown; if it fires, that f is UNLICENSED (4.3 rule).
4.6 ORDER (F10). Runs only AFTER the 4.3 stop rule has passed, at the licensed f only. Seeds 6040-6049: 10
    ZEROTAIL children (8 min) plus 2 to 4 children of the write-identity check (1.5 to 3 min; seed rule at
    AM-16) that write their final buffer (only these change; owed: endpoint and hashes equal with and without the
    write on the identity seed). Run the 4.1 ladder at the 4.3 A_TOL, count k of 10 per f: DESCRIPTIVE, no bar. LIMIT: ZEROTAIL
    buffers have 240 zero tail columns, unlike arm-A NOISE buffers. HYPOTHESIS: the child can write the
    buffer; not verified.
    AM-15 (4.6 children, named): ref/ctl_child.py runs the unmodified d14_diag_enc.py through runpy.run_path
    with the same 8-argument vector (its own command line adds the buffer path), stdout captured and
    re-printed unchanged; before the launcher runs it imports only the stdlib modules contextlib, hashlib, io,
    json, math, random, runpy, sys and pathlib. Only AFTER the DIAGOUT line (rc 0) does it read the engine
    from the closure of the hashed acc wrapper on ng.marginal_holdout, run the refit check, write the engine's
    _buf_x and _buf_y and the held-out indices of refit 20 (index 19), and print one extra CTLOUT line (no
    file is written unless the checks hold). ref/ctl_run.py launches it under the allowlist env and
    ref/ctl_ladder.py consumes it. All three are hashed into the freeze; no pinned file changes, so E0 and the
    pin check stand.
    AM-16 (write-identity check, ZEROTAIL, run first so a stop saves the 10 children). IDENTITY SEED RULE (r8):
    child A (the unmodified launcher) runs on 6997, then 6998, then 6999; the first whose child A is arm-valid,
    read from its arm_valid reason ALONE, is the identity seed and child B runs on it (the write needs the 20th
    refit row, so a refit-short seed cannot carry the check). Three arm-invalid seeds, or a CHILD_FAILED child A,
    HALT 4.6 only: no control child runs; 4.6 is not run and yields no counts; disposition D4c applies; the pilot
    sections 1-3 are still reported (owner D-650, option (i)). The identity seeds are disjoint from the
    pin tries 6992-6994. The DIAGOUT
    record of ctl_child equals that of the unmodified launcher over the union of keys except env_nord_home and
    nord_home_arg, AND child B's write happened (path, refit checks a, b, c, baseline copy, RNG states
    unchanged); a difference, a missing write or a CHILD_FAILED child B stops 4.6
    (owner 2026-11-24, launcher relay, "r8: same": the SAME consequence as the HALT above: 4.6 is not run and
    yields no counts; disposition D4d applies; the pilot sections 1-3 are still reported; the row is NOT
    stopped). A "difference" between ctl_child and the unmodified launcher does NOT tell apart "the wrapper
    changed behaviour" from "the unmodified launcher is not repeatable run to run": child A runs once per seed
    and no mechanism here separates the two. Each control child
    must also pass the refit check: recomputed train, heldout and hist of refit 20 equal the record's, the
    held-out baseline (majority, persistence) equals refits[19]["baseline"] exactly, and width 320, zero tail
    and buffer_cap hold; otherwise it is INVALID and reported, not replaced.
    AM-17 (consumption): before any child, ctl_run.py takes the 4.3 record and refuses unless it is a PASS
    with a licensed f, a finite A_TOL(f) and own_shas equal to the frozen hashes; ctl_ladder.py refuses a
    ctl_run record whose header own_shas differ from the ctl files on disk and re-runs the launcher's
    reasons() on every control child. The planted ladder runs on the refit-20 training rows of each valid
    control child, at the licensed f only, at the 4.3 A_TOL(f) and the 4.3 engine constants (the child's own
    constants are recorded and compared; its seed differs by design and is not used; plant seed 2000000 +
    control seed). k is reported as k of m valid children, a refinement of "k of 10" (invalid children are
    reported, not replaced); a refused carve or plant counts as not admitted. Descriptive, no bar.
    AM-18 (null count): beside k, 4.6 reports the null count c of m on the same buffers (tail columns N(0,1) x
    s from SeedSequence([0xD14E0001, seed, 6]), same A_TOL) with its exchangeable-rank p-value P(C >= c) =
    prod over i < c of (m - i)/(20 + m - i) for the m reached. Descriptive; no label and no threshold.
4.7 LICENCE (F10b). The 4.3 stop-rule pass (at the licensed f) is NECESSARY, not sufficient: D-619 item (3)
    asks a positive control before the arm is judged, and a synthetic-buffer control does not show sensitivity
    on encoder-tier buffers. The later arm row must carry an encoder-tier positive control WITH a bar, planned
    from 4.6's counts (owner question Q3).
4.8 IF THE CONTROL STOPS (D4b, by the 4.3 stop rule only): the instrument is not used and the row stops at
    this section, reporting counts, refused buffers, reds and sha256s. Sections 1-3 do not use the planted
    instrument and may still be reported. No threshold moves and no buffer set is re-drawn after a count; a
    fix is a new change.
4.9 ANALYSIS-ROUTING CHECK (renamed, F11c): a ZERO clone filed under another name must read d = 0 and a LIVE
    clone d = H. True by construction, so it tests only the analysis script's arm routing, not the harm
    instrument. A real second-child clone (6 children) is DECLINED: P0b already runs one arm twice as real
    children.

## 5. Controls and dispositions
5.1 Controls that are not the method itself: ZEROTAIL (READ PREREG-D14-DIAG.md 3); P6, the no-encoder child of
    the same seed (environment control); the 4.9 routing check (script only). No NOISE arm (size vs content is
    another question).
5.2 Reading rule for H against M = 0.03, used here as the D14-DIAG no-encoder registered margin, AS A READING
    SCALE ONLY (F18; 7.2 means M for arms, not set here): LCB = mean - 1.699 SE, UCB = mean + 1.699 SE, SE = S
    / sqrt(n), t at the n reached (df 29 at n = 30).
5.3 DISPOSITION TABLE (each row a causal claim; trusts: A43 endpoint, 2.9, E0, 4.9, arm_valid):
    D1 LCB > M. "On the encoder tier, zeroing the 256 pool columns raised the grower's held-out accuracy by
      more than M on average over this block." Licenses a campaign plan (6.1), no fix, no removal.
    D2 UCB < M. "The mean contrast is below M on this tier; sensitivity to a harm of size M is NOT SHOWN
      here." Licenses nothing until a sensitivity control exists (F11a: the D14-DIAG NOISE-tail arm, not run
      here).
    D3 otherwise, or n < 30 at the cap: INCONCLUSIVE, "underpowered to place the harm either side of M", with
      the 3.5 mde and interval; not a null; scale listed (n, SD, mde, tier), P8 amendment item 1.
    D4a pin or E0 failed: NO reading of H or S. "The pin does not control the tier, or the new harness is not
      the old instrument." Instrument: tier attributes, refusal reasons, E0 equality.
    D4b planted control stopped (4.3 stop rule): NO use of the planted instrument. "It cannot see a clean
      plant, or admits noise." Instrument: R-c and the 4.4 reds. H and S may still be reported.
    D4c identity seed not obtained (AM-16 HALT: three arm-invalid seeds or a CHILD_FAILED child A): 4.6 is NOT
      run; NO use of the planted instrument and no 4.6 counts. "No identity seed carried the write check."
      Instrument: the three child A arm_valid reasons or the CHILD_FAILED record. The row is not stopped; sections 1-3
      are still reported.
      In that case the later arm row's positive control cannot be planned from 4.6's counts (4.7: "planned from
      4.6's counts (owner question Q3)"), because 4.6 yields none.
    D4d write-identity check ran and failed (AM-16: a difference, a missing write, or a CHILD_FAILED child B; a
      CHILD_FAILED child A before an identity seed exists is D4c): 4.6 is NOT run; NO use of the planted
      instrument and no 4.6 counts; the row is not stopped. Record sentence by cause. A difference: "The wrapper
      changed behaviour, or the unmodified launcher is not repeatable run to run; this check does not say which."
      A missing write, control_valid false, or a CHILD_FAILED child B: "Child B's write did not happen or failed
      its checks." Instrument: the differing keys, or the missing-write record, or the CHILD_FAILED record.
      Sections 1-3 are still reported. As for D4c, the later arm
      row's positive control cannot be planned from 4.6's counts (4.7).
    S is always reported with its chi-square interval and has no disposition of its own.
    Analysis constants are registered in 1.3. The D4a gate (E0 and pin PASS) is stated in the report;
    analysis.py cannot see it (AM-6).
5.4 Words: "harm" only for D1, as that contrast; no arm is called inferior or harmful. An invalid rate above
    10 percent (FLAG_RATE, READ campaign_settings) is reported as a finding about the tier.

## 6. What the pilot licenses next, and what it does not
6.1 LICENSES a SEPARATE pre-registration of a sequential encoder-tier campaign (looks, alpha spending,
    futility bound, hard cap, P1 amendment), sized from the 80 percent upper bound of S. S is the SD of
    E(ZEROTAIL) - E(LIVE) (F17): it sizes a harm-replication campaign directly and only PLANS a fix-arm
    campaign, whose contrast E(X) - E(ZEROTAIL) has an SD not measured here and must be re-estimated at looks.
6.2 LICENSES nothing about arms: M, A_BLOCK, f and A_TOL(f) on this tier are not set here.
6.3 DOES NOT LICENSE: a landing, push, daemon start, change to a D14 constant, reading of any arm, tier
    comparison (only P6 pairs a no-encoder child, on the chosen pin seed), or reopening D-616 (fix row closed, incumbent
    kept).

## 7. Cost
7.1 Children: pilot up to 80 (expected about 64); E0 4; pin check 9 to 13; control 10 + 2 to 4 write-identity (N5).
    Ladder tests are fits only.
7.2 READ 46 s per LIVE child with assets (seed 936, 800 ticks; ENV-FINDING item 2, SMOKE-RECORD), 20 s
    without; ZEROTAIL with assets NOT measured (HYPOTHESIS about 46 s). Wall DERIVED, one child at a time:
    pilot 64 x 46 s = 49 min (worst 80 x 46 = 61) + E0 1.5 + pin 6 to 10 + control 9.5 to 11: about 66 to 84 min
    (low 49.1 + 1.5 + 6 + 9.5 = 66.1; high 61.3 + 1.5 + 10 + 11 = 83.8). Peak
    memory READ 1138 MB (FIXC), 1137 MB (LIVE) with assets (SMOKE-RECORD); ZEROTAIL not measured; peak memory
    is not recorded; free memory before and after each seed is (seed line fields free_mb_before and
    free_mb_after) (AM-8).
7.5 LOCK (F15). READ draft 32 "HEAVY-RUN.lock: halt, never wait (D7)": the lock rule is HALT. The lock is the
    DIRECTORY lanes/engine-1024/HEAVY-RUN.lock (READ memory feedback-heavy-lock-is-engine-1024-dir-1107); the
    pilot takes it while running (HYPOTHESIS: by creating it) and releases it. Free-memory floor 8.6 GB =
    pilot_c_timing.MIN_FREE_MB = 8644 MB, the figure the fix2 harness uses (READ D-585), checked before each
    seed: below it wait, re-check each 60 s, halt after 30 min (MY choice, not
    READ). No daemon, no live lake, no brainstem file.
    The unit control (4.3, 4.4) also runs under the lock and the memory floor, unless the owner's answer to Q2
    exempts it (AM-10; ladder_control.run takes heavy_lock and wait_memory).

## 8. Raising-ambition record
8.1 Rung picked: measure the harm and its SD on the tier the daemon runs, with a pinned, recorded environment
    and a working positive control. 8.2 Next rung up: the encoder-tier fix campaign, ruled out now by P1 (no
    measured variance on this tier). 8.3 Outside judge: fresh seeds plus the positive control's reds (4.4) and
    E0.

## 9. OPEN QUESTIONS FOR THE OWNER, and CLAIMS NOT VERIFIED
Q1. Pair a no-encoder child on the same 30 seeds (60 children x 20 s, about 20 min) to measure the tier
    difference on the same seeds? Drafted NO: tier comparison is not the question.
Q2. GO (F14c): D-585 covers the fix row's pre-campaign checks and campaign only (READ draft 32). May E0, the
    pin check, the unit control and the pilot run under the heavy-lock and 8.6 GB rule?
Q3. D-619 item (3) (F10b): is the synthetic-buffer control (necessary) plus an encoder-tier control with a bar
    owed by the later arm row (4.7) what the owner means, or must the encoder-tier control come first?
Moved out of the owner list: r1 Q2 (A_TOL rule: reviewer ruling F7d, now 4.3); r1 Q3 (folder: new folder by
    the
draft 32 precedent; D-619 item 2 keeps d14-fix2-campaign-1120 as is).
CLAIMS NOT VERIFIED:
V2. That e0958ec3 with the five variables reaches "eprop-snn", True, True at runtime; only P0 settles it. (r1
    V1 is closed: the reviewer READ d14-nab's _model_asset and encoder blocks; I READ its pc_cortex_tier
    lines.)
V3. ZEROTAIL time and memory with assets; encoder-tier validity rate. V4. Whether SNN_PC_CKPT moves the
    endpoint.
V5. Whether marginal_holdout rounding departs from the 4.3 arithmetic (construction check owed); whether the
    control child can write its buffer (4.6); whether a counted real-percept field exists (2.7); whether the
    allowlist suffices to start a child (2.4).
V6. Seed freshness outside the D14 files (3.1). V7. The new driver and the additive copy are not drafted. V9.
    HYPOTHESES in 4.3: the brain builds the engine with its defaults (l_max None, eps_tol 0.28, T 15, seed 7);
    role 3 "permuted-stake" means permuting the stake rows' labels after carve (8.6(d) does not define it).
V8. The reviewer's READs (.pth files, d14_acc_dir.py line 214, gate_config absence, models/ contents, pack
    hashes) I re-read: confirmed. His 0.0206 was wrong (4.4).
PRE-FREEZE RUNS, DISCLOSED (orchestrator, 2026-11-23): all six --self-check commands RC=0 (no child, no fit);
e0_caller --probe: ok, extra [], missing [] (the allowlist keys reach a child exactly; an empty SNN_*
survives); carve_check: CARVE OK, refused 0 of 20 at every (role 0-4, f 0.10/0.20/0.30), n_s 24/48/72, trial
168/144/120 (record CARVE-CHECK-prefreeze.json; reads no d, runs no ladder). No child with a brain, no fit, no
seed was run.
Nine --self-check commands RC=0 after AM-11 (still no child with a brain, no fit).

## 10. FOLD TABLE (finding | FOLDED or DECLINED | where in r3; F1-F21 are as in r2 and stay CLOSED per
    CONFIRM1)
F1-F21 (REVIEW1) | FOLDED in r2, CLOSED by CONFIRM1 | unchanged except 2.2, 2.9, 4.3, 4.4, 4.6, 4.8, 7
N1a generator vs carve | FOLDED: 300 rows, carve arithmetic per (f, n_cat), construction check | 4.3
N1b aggregation, stop rule | FOLDED: per-f judgement, one stop rule, refusal = not admitted | 4.3, 4.8
N2 null buffers undefined | FOLDED: roles 1, 2, 3 defined | 4.3
N3 code under test | FOLDED: tree 46c3d084, sha256 of gate_a, ng_snn, gate_config, pilot_a and helpers | 4.3
N4 E0 caller | FOLDED: e0_caller.py, -B, pyc prefix, re-hash after | 2.2
N5 7.1 omitted children | FOLDED | 7.1, 7.2, 4.6
N6 P7 wording | FOLDED | 2.9
N7 R-a exchangeability | DISCLOSED as r2 (HYPOTHESIS, per f) | 4.4

## 11. AMENDMENT TABLE (AM, final list, BUILD-NOTE-r3 | APPLIED or DECLINED | section)
AM-1 _ACC absolute path | APPLIED, extended to the 7th argument and the env lines | 2.1
AM-2 floor = MIN_FREE_MB 8644 | APPLIED | 7.5
AM-3 R-c reading (corrected wording) | APPLIED | 4.4
AM-4 plant draws vs generator draws, role 4 | APPLIED | 4.3
AM-5 perc_seen flow rule; 2.7 HYPOTHESIS closed | APPLIED | 2.7, 2.9
AM-6 analysis constants, finished-file refusal, D4a gate | APPLIED | 1.3, 5.3
AM-7 E0 matches harness-kind labels only | APPLIED, placed in 2.2 (E0), not 4.3 | 2.2
AM-8 peak memory not recorded | APPLIED | 7.2
AM-9 upper-case key names | APPLIED, reworded for the typesetting break | 2.4
AM-10 unit control under lock and floor | APPLIED | 7.5
AM-11 4.6 control children (open build item) | CLOSED by AM-15..AM-18 | 4.6
AM-12 child-free env-key probe before E0 | APPLIED, at the END of 2.2 (a prepend would reflow it) | 2.2
AM-13 control tree clean src, throwaway env | APPLIED | 4.3
AM-14 seed validity wording | APPLIED | 1.1
AM-15 4.6 child named: ctl_child.py, ctl_run.py, ctl_ladder.py (stdlib-only import list) | APPLIED | 4.6
AM-16 write-identity check (also needs child B write) and refit check | APPLIED | 4.6
AM-17 consumption, 4.3 gate before any child, header own_shas, reasons() re-run | APPLIED | 4.6
AM-18 null count with exchangeable-rank p-value, no label | APPLIED | 4.6