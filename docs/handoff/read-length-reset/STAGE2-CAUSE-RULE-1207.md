# Read-length reset: stage-2 cause rule (written before any stage-2 outcome is read), 2026-12-07

Scope: the cause suffix for the stage-1 CANDIDATE HARM labels printed by `read.py` at `9ca30081`
over the answers re-read run (PR 31 91f36d0f, `docs/handoff/answers-reread/`): one-turn K1 vs R1 and
one-turn K2 vs R1. The text (READ-LENGTH-RESET-PREDATA-DRAFT-1205.md, "A CANDIDATE label gets a cause
suffix") names the suffixes but no count rule; this file is that rule. Proposed by the PR 48 owner,
confirmed with amendments by C and D (relayed 2026-12-07 06:01Z), before any stage-2 record was read.
Records: stage1-records.tar.gz sha256 45eaf1c9...3ada, stage2-records.tar.gz sha256 e29473ec...a8ed.

Unit = (problem, brain seed, learner seed) in the one-turn group (ii.xor, ii.twin, aii, c1d, ac1d).
"Solved" = the stage-1 predicate as read.py applies it. Counts use drive.py's own `label()` and its
constants MIN_DISCORDANT 5, MIN_MARGIN 3, MIN_BRAINS 3 (drive.py at 9ca30081); no new numbers.

1. **Twin** (per cell K in K1, K2). Lead evidence is a per-unit table: for each stage-1 harm unit
   (R1 solved, K intact not), does K-ZERO (taught and read on zeroed recurrence) solve it?
   - **RECURRENT** only if K-ZERO solves at least 6 of 8 harm units AND `label(R1, K-ZERO)` reads NO SIGNAL.
   - **NOT RECURRENT** if `label(R1, K-ZERO)` still reads CANDIDATE HARM.
   - If a cell's harm-unit count is not 8, the 6-of-8 clause as signed does not fit it: that cell's
     counts are printed and the suffix goes back to C and D, not decided here.
   - **UNDETERMINED** otherwise, MIXED included (C: MIXED means noisy, not a cause). Counts printed,
     no suffix.
   - Printed beside it: K-ZERO vs K intact discordant counts. If zeroing also changes units outside
     the harm set, the suffix carries "(zeroing also changed N other units)".
   - D's expectation, written before the read: NOT RECURRENT (one-turn reads are HELD BY STRUCTURE;
     K's harm is from carried state).
2. **Order** (K1, K2). K-shuffled vs K intact, discordant units counted as in `label()`: at least
   MIN_DISCORDANT 5 from at least MIN_BRAINS 3 brain seeds reads **ORDER-DEPENDENT** (the text's
   LEAK; renamed per D, since "leak" means split leakage). Fewer: no order suffix. Counts printed.
3. Suffixes stack (e.g. NOT RECURRENT + ORDER-DEPENDENT); each is printed.
4. enc0_vs_r1 CANDIDATE HARM takes no suffix: encoder-zero is the positive control (text, control 3:
   it must not solve), so HARM there is the control working. Stage 2 ran no ENC0 twin.
5. Labels stay CANDIDATE HARM whatever the suffix; stage 2 creates no label and is not a second look.
   Read once. Nothing goes to Luan until the result note is signed by C and D.
