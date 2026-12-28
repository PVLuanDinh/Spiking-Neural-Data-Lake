# G9 path arms: what A1, A4, A0c, A3c, A0a and A3a are as built (DRAFT r3, 2026-12-28)

Status (2026-12-28): reviewer B SIGNED all seven points at r3. Reviewer A SIGNED 1, 3, 4, 5, 6 and 7 at r2; A's
word on point 2, and on point 5's new pointer to R1.26, is open. The live-home count, 19 to 22, is signed by both. Reviewers C and D accept points 1 to 3 as code readers and ask for a dated line
signed by A and B before any arm is read. Nothing here changes S1 to S10, and no seed is claimed.
Code: `readout/posed_path.py` (the changed signal), `instruments/g9_path_arms.py` (the arms).

## For A and B to sign

1. **Where the transport lives (replaces R1.15).** A0c, A3c, A0a and A3a change the drive of one posed
   problem's own copy of the reservoir, not THE reservoir. A swap on THE reservoir would change every
   earlier problem's read, and the boot refuses swap rows. The claim narrows to: transport into this
   problem's drive. It says nothing about THE reservoir.
2. **A3a changes meaning.** The plan says "brain drive time-shuffled". A posed text is one read, so there
   is no time course to shuffle inside it. As built, each lesson is driven by another text's rates:
   every epoch uses the same set of drives, no text keeps its own, and the share that keeps its label is
   within 0.1 of chance. A read uses one fixed permutation inside its own list of texts.
   **A3a is reported and decides nothing (A).** It sits at chance by construction, so A0a > A3a would hold
   for any units that tell texts apart. The deciding contrast for the activity form is **A0a > A3a-rand**:
   the right text, through the brain's own units with each unit's 64 weights shuffled over the inputs, so
   count, weights, norms, biases and constants match. A3a-rand takes A3a's place in leg L8 (its alpha does
   not move) and in the damage check (A).
   A control whose units answer every text alike is a scored result, not a refusal. Both rows print the
   mean firing rate (A).
   **Fallback, fixed now (B).** Shuffled weights will often be silent. If on development seeds the
   control's mean rate is off from the brain's own by more than a factor of two, each control unit's bias
   is shifted until its mean rate over the TRAIN texts equals its own unit's. No label is used. The
   factor of two is judged on the mean over units, seed by seed, and one development seed outside it is
   enough to trigger the shift (B). If that fails too, the arm is NOT TESTED. The shift is not built; it is needed only if the trigger fires.
3. **Limit on a null (P8).** The brain's percept grower has never been taught text. A null on A0c or A0a
   says little about transport as such. So no result of these arms lapses transport, and neither does an
   equivalence on both forms, while the percept grower has not learned the texts. Such a result reads
   "not tested with a taught percept grower".
4. **A prerequisite the plan does not name.** A freshly made brain's percept grower holds no unit, so all
   five transport arms refuse (`G9_<ARM>_NO_UNITS`). They are NOT TESTED until a signed text says what the
   brain meets first (`g9-path-arms-OWED-TEXTS-DRAFT-1228.md`, text 1).
5. **A4 cannot be read under the signed pose.** S1's units have one return row, from `EXPLORE`, a label no
   problem teaches. The return is already silent, so A4 would equal A0, and A4 and its shuffled control
   refuse (`G9_A4_NO_RETURN`). A4 needs a pose whose return starts at a taught label.
   A4 is NOT TESTED until it can be read (text 2 of the same file). What that does to leg L6 (A0 > A4) and
   to MET is ruled in one place, R1.26 of the pre-registration draft (PR 235), and not here.
6. **A1's reader sees the units directly.** With the reservoir gone, line j is 1 when unit j fired, and one
   line is always 1, because the event reader refuses a read in which nothing fired. That line carries
   nothing about the text. A1 loses the pool and also the 256-line format; A2 is its control.
7. **A4-shuf, A4's control.** Each lesson sends a random one of the last 32 answers (one epoch), and
   each answer is sent once. The first 32 lessons send nothing, and the last 32 answers are never sent.

## What each arm refuses

Every arm checks its own switch after the teaching and refuses the row by name when it did not take:
`G9_A1_RESERVOIR`, `G9_A4_RETURNED`, `G9_A4-shuf_UNSENT`, `G9_WEIGHTS_NOT_CARRIED`, `G9_DRIVE_UNCHANGED`,
`G9_RATES_BLIND` (the units answer every text the same), `G9_A3A_LABELS`,
`G9_A3A_RAND_NOT_SHUFFLED`. The live home refuses any
changed path at bind, at replay and at carrier restore (`G9_PATH_LIVE`).
