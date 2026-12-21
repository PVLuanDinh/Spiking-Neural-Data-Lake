# G3 instrument pieces: a TOST helper, a `margin:` field, a retention matrix (DESIGN r0, 2026-12-21)

Status: DESIGN r0, then reds' intents, then the build (branch b-retmx, based on d4829a963). Instrument pieces
only: nothing here runs a seed, reads an outcome on a seed, or counts toward any G3 claim. Source: the Dec 21
research round, SUMMARY-1221.md items 1 and 2 (detail TESTING-METHODS.md). Lenses A and B are owed (the
builder could not spawn reviewers).

## 1. Decisions

D1. `paired_statistic.tost(name, diffs, margin, bar=T_BAR)` returns `Equivalence(name, margin, lower,
upper, non_inferior, equivalent)`. `diffs` are arm minus reference per seed (a loss is negative). lower =
`contrast` on d + margin (H0: mean <= -margin); upper = `contrast` on margin - d (H0: mean >= +margin).
EQUIVALENT only when BOTH halves are MET at `bar`; NON-INFERIOR is the lower half alone. One statistic (P2):
each half IS `contrast`, so its exact sign-flip FPR rides beside it and a zero-variance half reads by its
common value (ruling 9a, the non-inferiority reading). The margin has no default; a bool, a non-real, NaN,
<= 0 or inf is refused (ValueError). No sample-size rule is added (n is the P1 section's business), the same as
`contrast`.

D2. Known-answer reds (hand-computed, E = [.01, -.01, .02, -.02, 0, 0, .03, -.03], sd .02): a true zero passes;
a planted loss of 1.5 x margin fails (degenerate and with E); E at margin .05 passes with both t = 5*sqrt(2);
a mean of exactly 0 with sd .2 fails (t = 1/sqrt(2): "no loss found" is not equivalence); a shift of +1.2 x
margin is non-inferior but NOT equivalent, and its mirror is neither (the BOTH-halves red). The C11 identity:
`tost("C11", [-F], delta).lower` equals `growth_campaign.non_inferiority(name, [delta - F])` field for field
but the name.

D3. `sample_size_gate` gains one red, R-MARGIN: a COMPLETE Sample size (P1) section whose text names an
equivalence, TOST or non-inferiority reading (`\bTOST\b|\bequivalence\b|\bnon[- ]?inferior`) and carries no line
`margin: <...a number...>` in that text. It is read only after R-NO-SECTION/R-FIELD pass, never for a
grandfathered or statused file (the `sized` meaning of a status is unchanged), and a deferred file defers it
like its other problems. The trigger is narrower than the research's "no loss / unchanged / dormant": those
words occur in 29 of the 32 files carrying a section (scan 2026-12-21), mostly as vocabulary.

D4. MARGIN_EXEMPT: a closed list, by name, of the three current files the red would fire on, each with its
quoted reason (a prose margin, margins owed in another section, margins owed before a pilot). No stale check
inside the gate (a stale entry would red every temporary test tree); a live-tree test pins that each entry
still needs its exemption, so the list only shrinks. The live tree's --assert, --census and --self-check
output stays byte-identical to d4829a963 (diffed in the build); the LIMIT line is unchanged.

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
built.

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
row (BWT, FWT, min_acc None); the carried READ path is fixture-only until the multi-problem port. On the
carried path the retention commit already refuses any committed held loss, so BWT on committed rows cannot be
negative there by construction; the informative part is the trial probes' minimum. The matrix reads the TEACH
split; C11 reads the FUTURE split: BWT is never compared with F_bound or delta_NI.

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
