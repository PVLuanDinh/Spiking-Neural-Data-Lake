# G3 instrument pieces: a TOST helper, a `margin:` field, a retention matrix (DESIGN r0, 2026-12-21)

Status: DESIGN r1 (branch b-retmx, based on d4829a963): r0, its reds' intents (4ec1d4498) and the build
(fb8f9e64d); then lenses A (claim integrity) and B (code as built), both CONFIRM WITH CHANGES, folded in
section 5 (reds c0c5b7700 first, then the fix cbe490b16). Instrument pieces only: nothing here runs a seed,
reads an outcome on a seed, or counts toward any G3 claim. Source: the Dec 21 research round, SUMMARY-1221.md
items 1 and 2 (detail TESTING-METHODS.md). Lines changed in r1 say so in place.

## 1. Decisions

D1. `paired_statistic.tost(name, diffs, margin, bar=T_BAR)` returns `Equivalence(name, margin, lower,
upper, non_inferior, equivalent)`. `diffs` are arm minus reference per seed (a loss is negative). lower =
`contrast` on d + margin (H0: mean <= -margin); upper = `contrast` on margin - d (H0: mean >= +margin).
EQUIVALENT only when BOTH halves are MET at `bar`; NON-INFERIOR is the lower half alone. One statistic (P2):
each half IS `contrast`, so its exact sign-flip FPR rides beside it and a zero-variance half reads by its
common value (ruling 9a, the non-inferiority reading). The margin has no default; a bool, a non-real, NaN,
<= 0 or inf is refused (ValueError). No sample-size rule is added (n is the P1 section's business), the same as
`contrast`, except (r1 F4) that fewer than two seeds is refused, an all-tied sample is flagged `degenerate`,
and a degenerate half records its exact sign-flip FPR.

D2. Known-answer reds (hand-computed, E = [.01, -.01, .02, -.02, 0, 0, .03, -.03], sd .02): a true zero passes;
a planted loss of 1.5 x margin fails (degenerate and with E); E at margin .05 passes with both t = 5*sqrt(2);
a mean of exactly 0 with sd .2 fails (t = 1/sqrt(2): "no loss found" is not equivalence); a shift of +1.2 x
margin is non-inferior but NOT equivalent, and its mirror is neither (the BOTH-halves red). The C11 identity:
`tost("C11", [-F], delta).lower` equals `growth_campaign.non_inferiority(name, [delta - F])` field for field
but the name (r1 F4: and, on an all-tied sample, the FPR).

D3. `sample_size_gate` gains one red, R-MARGIN: a COMPLETE Sample size (P1) section whose text names an
equivalence, TOST or non-inferiority reading (`\bTOST\b|\bequivalence\b|\bnon[- ]?inferior`) and carries no line
`margin: <...a number...>` in that text. It is read only after R-NO-SECTION/R-FIELD pass, never for a
grandfathered or statused file (the `sized` meaning of a status is unchanged), and a deferred file defers it
like its other problems. The trigger is narrower than the research's "no loss / unchanged / dormant". r1 (F6):
r0 said those words "occur in 29 of the 32 files carrying a section", counting WHOLE files; inside the P1
sections only "unchanged" occurs, in 5 of the 32, all as vocabulary, and "no loss", "no worse" and "dormant"
in none. r1 adds "no loss", "loses nothing" and "no worse" to the trigger (no live section changes);
"unchanged" and "dormant" stay out. r1 (F2): the `margin:` line's VALUE must start with a number.

D4. MARGIN_EXEMPT: a closed list, by name, of the three current files the red would fire on, each with its
quoted reason (a prose margin, margins owed in another section, margins owed before a pilot). No stale check
inside the gate (a stale entry would red every temporary test tree); a live-tree test pins that each entry
still needs its exemption, so the list only shrinks. The live tree's --assert, --census and --self-check
output stays byte-identical to d4829a963 (diffed in the build); the LIMIT line is unchanged. r1 (F1, F2): each
entry is `executed` (exempt for good: the ORACLE fresh block alone) or `draft` (the A1 and G9 drafts: exempt
only until a line of the file matches FREEZE_RE); the LIMIT line now names R-MARGIN's blind spots, the one
change to the live --assert output (its reds are still the same 7 R-NO-SECTION).

D5. `RetentionMatrix(problems, seed)` in instruments/growth_campaign.py (no new module). Columns: every
problem's taught split for the seed (`taught_items`, ArmLearner's own construction; an arm whose items differ
from its column is refused). Every read is THE held read, `ArmLearner.held_read` (item by item,
`route_text`, learning OFF), of EVERY column, digest-checked before and after (a read that moves the learner
raises, as the solve snapshot does): a start row b before the first run, a row after each problem's run on
the committed learner, and a probe at every epoch end of a watched run (`_validation_solved` wrapped by
`mock.patch.object`, restored after the run), flagged `trial` when the arm reads a trial copy. One matrix
reads one learner object.

D6. Reductions (fractions of each column's items): ACC = mean over tasks of the last row; BWT and FWT are
GEM's (Lopez-Paz & Ranzato 2017; b is the start row, not a random init); min_after[task] = the lowest
accuracy on its column over every read after its own row (trial probes included); min_acc = their mean
(De Lange et al. 2023, end-of-task read excluded). A reduction with nothing to average is None. WC-ACC is not
built. r1 (F10): min_after and min_acc read the COMMITTED reads only (after-run rows, probes with trial
False); trial_min_after and trial_min_acc, over the trial probes alone, are reported beside them.

D7. Wiring: `run_held_arm(..., matrix=None)` and `sequence_outcome(..., *, matrix=None, **run)`. With a
matrix, the outcome gains ONE key, "retention_matrix" (its report); without one the outcome dict is the same
object built the same way (a red pins the keys and the bytes). sequence_outcome reads b before the first run,
watches the first run and the carried second; a second arm on its own learner is not read.

## 2. The three questions the task asks

Q1. Does it count toward any claim? No. `report()` carries `counts_toward_claim: False`; nothing reads it;
no ledger row is written; no gate reads the matrix.

Q2. Which margin is named where? The helper names none (a required argument). A registration names its
margin in its own Sample size (P1) section, as a `margin:` line (D3). C11's delta_NI stays where D7 of
g3-growth-loop.md puts it (max(F_bound, one item), fixed on dev seeds). The matrix names no margin.

Q3. Amendment (h) and the C11 bound. The matrix is NOT (h) point 4's owed retention read nor the beta draft's
section 6 read: it decides no break and no MISS. With BETA None, a real sequence stops at BETA_UNSET with one
row (BWT, FWT, min_acc None): the carried READ path is unreachable first because BETA is None. Past that, the
one-problem port blocks it only when the first problem solved WITH grown units (a second ArmLearner on that
learner is refused at construction), and the multi-problem arm port is being built on a sibling branch (r1
F9; r0 said "fixture-only until the multi-problem port"). r3 (lens A A4): the arm port is merged here; the
carried route is blocked by H5 (`growth_campaign.CARRIED_CHECK_OPENED` None) and by BETA (None). On the carried path the retention commit already
refuses any committed held loss, so BWT on committed rows cannot be negative there by construction; the
informative part is the trial probes' minimum. The report itself now says so (r1 F5). The matrix reads the
TEACH split; C11 reads the FUTURE split: BWT is never compared with F_bound or delta_NI.

## 3. Questions for reviewer A (claim integrity, never-forget / P4b first)

A1. Is the narrow trigger (D3) right, or must "no loss / unchanged / dormant" claims be caught too?
A2. Exempt by name (D4) rather than asking three authors to add a `margin:` line?
A3. A degenerate TOST half reads by its common value (9a): a one-seed or all-tied sample can read EQUIVALENT.
A4. min_after includes probes of discarded trials (states that never committed): report them, or split?
A5. Could any reader take BWT >= 0 on the carried path as retention evidence (it holds by construction)?

## 4. Questions for reviewer B (code as built)

B1. `ArmLearner.held_read` called unbound on a column namespace (reuse) instead of a second comprehension.
B2. ArmLearner.__init__ is not folded onto `taught_items` (avoids a clash with the arm-port branch); the
runtime column check and a red tie them.
B3. Events keep item lists per probe: at E = 400 epochs the report is large.
B4. In sequence_outcome the row after each run is read after the run's outcome (its future read); in
run_held_arm alone, right after `grower.run`. Both reads are learning OFF.
B5. Inline TOST copies stay (metacognitive_monitor b4, a data-derived Delta; sleep_pruner_census R4): migration
owed, not done.

## 5. r1 lens folds (lenses A and B, 2026-12-21: CONFIRM WITH CHANGES; all folded)

Order kept: the reds first in their own commit (c0c5b7700: 32 red of 74, i.e. 29 new tests and three r0
tests whose assertions moved or grew; 12 new pins already green), then the fix (cbe490b16: 74 of 74). No seed
was read; nothing counts.
Labels: F1-F13 are the folds in the order the lenses' findings were relayed. The r0 questions map as: A1 -> F6,
A2 -> F1 and F3 (kept by name, a draft's entry now ends at its freeze), A3 -> F4, A4 -> F10, A5 -> F5; B2 ->
F12, B3 -> F11; no change was asked on B1 or B4; B5 (the inline TOST copies) is still owed.

F1 (A, HIGH). r0's exemptions never ended, and two of the three are unfrozen drafts. MARGIN_EXEMPT is now
name -> `executed` | `draft`: a draft's exemption ends when any line of its file matches FREEZE_RE, and R-MARGIN
then fires with the reason (planted: R-MARGIN frozen-draft). Only the ORACLE fresh block is `executed` (blocks
2 and 3 ran; its margin 0.03 is in prose at its lines 31-32 and 244), exempt for good. No draft matches
FREEZE_RE today, so the live tree is unchanged.

F2 (A+B, MED). r0's `margin:` line accepted any digit, so "margin: OWED ... (2026-12-31)" and "margin: see 2.3"
passed. MARGIN_RE is B's form: the value starts with a number, bare or named
(``^\W*margin\s*:[\s*_`]*(?:[^\W\d]\w*\s*=\s*)?[-+]?(?:\d+(?:\.\d*)?|\.\d+)``); OWED, TBD and "see" are refused.
Both owed forms are planted self-check reds (R-MARGIN owed-dated, R-MARGIN see). The red says "a number" and
shows the accepted form; the LIMIT line names the blind spots: a negated mention ("we run no TOST") still owes
a margin, a reading named only outside the section is not seen, and "Margin (delta_NI): 0.03", "**Margin**:
0.03" and a table row such as "| Margin | 0.03 |" are not accepted (a cell that itself starts "margin: 0.03"
is).

F3 (A, MED). G9's r0 reason was stale: its R1.11 (pre-data, lines 680-681) fixed delta = 0.05 for EVERY leg,
equivalence and non-inferiority included; only its P1 table row (line 245) still says OWED. The comment
quotes both; a test checks that every quote in the exemption comments is verbatim in its file.

F4 (A, MED; FPR LOW). One seed with |d| < m read EQUIVALENT with no error control. `tost` refuses n < 2 and
carries `degenerate` (a zero-variance half; an all-tied sample makes both). A degenerate half now records its
exact sign-flip FPR (`permutation_fpr`, the module's one definition: [0.05] x 8 gives 8/256 = 0.03125, checked
against a 2^n brute force), where `contrast` records 0.0; `contrast` is unchanged (no re-pin), so on an
all-tied sample the lower half equals C11's `non_inferiority` record but its name and that FPR (pinned,
disclosed).
Disclosed: counting the observed all-tied flip as ruling 9a decides it (MET when its value is > 0) would add
1/2^n (9/256 at n = 8); the recorded figure counts flips whose t exceeds the bar, as everywhere else.
OPEN QUESTION (A+B's call, not decided here): ruling 9a (g3-growth-loop.md lines 375-378) reads a degenerate
sample by its common value for NON-INFERIORITY bars only. `tost` applies `contrast`'s rule to the upper half
too, so an all-tied sample with |d| < m still reads EQUIVALENT (flagged `degenerate`). Whether 9a extends to
the upper half, or a degenerate upper half reads NOT MET as ruling 9 reads superiority, is the reviewers'.

F5 (A, MED). The report itself says it: "BWT on a held column is >= 0 by construction" (each after-run row
re-reads the retention commit's own criterion with the same reader, and that commit refuses any held loss);
the matrix is NOT the retention read owed by amendment (h) point 4 (beta rule r3 section 6, section 12 item 3)
and must not be cited as closing it (report key `note`).

F6 (A, MED; question A1). Answer folded: "unchanged" and "dormant" stay out; "no loss", "loses nothing" and "no
worse" join the trigger (planted: R-MARGIN no-worse); D3's count corrected in place. Disclosed, the LOCATION
GAP: the trigger reads only the P1 section, and G10's draft registration (its P1 section is its section 6,
line 546) states a retention margin outside it, at its lines 506 ("solved rate NO WORSE"), 512 ("margin m
(OWED)") and 1376 ("margins m (retention) and d (solved rate, no worse by)"). Proposed next step, NOT built: a
whole-file trigger, satisfied by a `margin:` line in the P1 section. Simulated on the live tree today it would
red five files outside MARGIN_EXEMPT: d1-readout-staleness.md, G10's draft registration,
rsi-top-goal-amendment-DRAFT-2026-12-05.md and the GAP4 standing-problem registration in docs/handoff/gap4
(r11, and r21-FROZEN, which is frozen and would need an exemption of its own), so it waits for A+B.

F7 (B, LOW). A lapsed deferral whose only problem is R-MARGIN said "write the section": the todo now names the
code ("write its `margin:` line (R-MARGIN)"; "write the section (R-NO-SECTION)" keeps the old words). Three
tests pin D3's grandfathered, statused (sized unchanged: R-STATUS-COUNTED, no R-MARGIN) and deferred paths.
`census`'s docstring said "no list" while MARGIN_EXEMPT applies: it says so now (output unchanged).

F8 (LOW). `run_held_arm` refuses `matrix=` on a claimed run, before any row or read (`sequence_outcome`
passes no `claimed`: `run_arm` takes none).

F9 (LOW). Q3's line on the carried READ path corrected in place (BETA None first; the port blocks only a first
problem solved with grown units; the arm port is on a sibling branch). r3 (A4): merged here; the carried
route is now blocked by H5 (CARRIED_CHECK_OPENED None) and by BETA.

F10 (question A4). min-ACC over committed reads only; the trial probes' minimum beside it (D6, in place).
The two r0 assertions that read the refused trial's dip (0.75) as min_after now read it as
trial_min_after; min_after is 1.0 there. The third r0 test gained assertions (no trial: trial_min_after is
empty; probe counts and row item lists).

F11 (lens B's findings 5 and 6). `watching` checks the columns before it binds a learner (a refused arm binds
nothing); a problem id given twice and a seed outside G3's block (ArmLearner's own check) are refused; probes
keep per-column right-counts, item lists stay on the start and after-run rows (question B3's report size).

F12 (question B2). ArmLearner.__init__ reads its texts and labels through `taught_items` (B showed it merges
with the arm-port branch); the runtime column check in `watching` stays, and a test spies the call.

F13 (merge prep). The scripted `_Learner` carries `_g9_context = None` and `_Arm` carries `held_arms = ()`, so
the test file survives the arm-port merge; no assertion changed.

Self-review (after the folds; owner's lenses owed on r1, the builder cannot spawn reviewers): `read` bound
the learner before refusing an unknown column or a second start row, the order lens B's finding 5 fixed in
`watching`; red first (0642795f3), then fixed with this line. The LIMIT line's table-row blind spot is now
exact: "| Margin | 0.03 |" is not accepted, a cell that itself starts "margin: 0.03" is.

Gates at cbe490b16 (re-run at the self-review fix, the same): the 11 bookkeeping gates exit 0; sample_size_gate --assert reds exactly the 7 pre-existing
R-NO-SECTION files (its output differs from d4829a963 only in the LIMIT line), --census is byte-identical,
--self-check OK. Not done: r0 question B5's inline TOST copies (metacognitive_monitor b4, sleep_pruner_census
R4) are still not migrated; the whole-file trigger (F6) and 9a's reach (F4) wait for A+B.

## 6. r3 lens folds (2026-12-21; lenses A and B round 2: CONFIRM WITH CHANGES on 079aa39cd)

Order: the reds' intents first (this section and the reds, xfail strict, in their own commit), then the build,
then the doc folds. No seed is read; nothing counts.
- **B2 (B, LOW).** A degenerate half's "exact" FPR rode float rounding: `permutation_fpr([0.05] * 3)` is 0.125
  where the exact figure is 0 (a flip with all signs the same has zero variance and no t, yet float spread made
  one); [0.05] x 12 was off by 1/2^12; `tost([0.025] * 3, 0.05)` gave unequal halves for one set of flips.
  Intent: the all-tied FPR is decided by rule: the k in {0, n} flips (zero variance) never count, and each
  other k counts C(n, k) when its t, a function of n and k alone, exceeds the bar in exact arithmetic.
  `contrast` and `permutation_fpr` are unchanged. Reds: equal to a fractions.Fraction brute force for n = 2 to
  16 on several tied values, and equal halves on a symmetric input.
- **Ruling 9a's reach (A, F4's open question): RULED here, fail closed.** 9a reads a zero-variance sample by its
  common value for NON-INFERIORITY bars only; it is NOT extended to the upper half. A degenerate upper half
  reads NOT MET (as ruling 9 reads superiority) until A+B rule otherwise by a dated line, so an all-tied sample
  is never EQUIVALENT; the lower half keeps 9a (the non-inferiority reading). Red: tied samples read NOT MET on
  the upper half, a spread sample unchanged. Two r1 assertions on a degenerate upper half (the true-zero
  vector, the flat planted loss) move from MET to NOT MET with the build: a stricter reading, disclosed.
- **B6 (B, LOW).** MARGIN_RE accepted "margin: 2026-12-31 (owed)", "margin: 0" and "margin: -0.03". Intent: the
  value is a positive number and not a date (a token with "-" or "/" between digits refuses); the live
  --assert still reds exactly the 7 pre-existing R-NO-SECTION files. Reds: dates, zero and negatives, bare and
  named.
- **A3 (A, LOW).** The report's `note` covers BWT only. Intent: say min_after and min_acc on held columns are
  bounded by construction too (each committed read re-reads the retention commit's criterion), and that
  trial_min_after / trial_min_acc are the informative read.
- **A4 (A, stack-1 part).** Lines in sections 2 (Q3) and 5 (F9) say the arm port is "on a sibling branch".
  Intent: it is merged here; the carried route is now blocked by H5 (CARRIED_CHECK_OPENED None) and by BETA.
- **A5 (A).** growth_campaign.py changes in this stack, so `harness_sha()` changes: stated.

**As built (r3; reds 1fbe2f47d, build 11446c7c1).** `paired_statistic._tied_fpr(n, bar)` is the rule (Fraction
compare of m^2 (n - 1) with bar^2 (1 - m^2), k = 1 .. n - 1); `tost` records it on a degenerate half and reads
a degenerate upper half NOT MET. The r1 pin [0.05] x 8 = 8/256 is unchanged. The two r1 assertions named above
moved (true-zero all-tied: upper NOT MET, not EQUIVALENT, with a spread true zero added that is; flat planted
loss: upper NOT MET). `sample_size_gate`: MARGIN_RE captures the value token and `_margin_line` requires it to
be a positive number (a trailing '.' dropped; "-" or "/" between digits refuses); the live --assert and
--census are byte-identical to 079aa39cd (the 7 pre-existing R-NO-SECTION reds), --self-check OK. The matrix
`note` carries A3's two sentences. `harness_sha()` changes (growth_campaign.py and growth_loop.py changed).
