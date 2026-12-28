# G9 path arms: what A1, A4, A0c, A3c, A0a and A3a are as built (DRAFT r1, 2026-12-28)

Status: NOT SIGNED. Reviewers C and D accept points 1 to 3 as code readers and ask for a dated line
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
3. **Limit on a null (P8).** The brain's percept grower has never been taught text. A null on A0c or A0a
   says little about transport as such.
4. **A prerequisite the plan does not name.** A freshly made brain's percept grower holds no unit, so all
   four transport arms refuse (`G9_<ARM>_NO_UNITS`). The plan must say which percepts the brain meets
   first, the same for A0. Until then these arms cannot be read.
5. **A4 cannot be read under the signed pose.** S1's units have one return row, from `EXPLORE`, a label no
   problem teaches. The return is already silent, so A4 would equal A0, and A4 and its shuffled control
   refuse (`G9_A4_NO_RETURN`). A4 needs a pose whose return starts at a taught label.
6. **A1's reader sees the units directly.** With the reservoir gone, line j is 1 when unit j fired, and one
   line is always 1, because the event reader refuses a read in which nothing fired. That line carries
   nothing about the text. A1 loses the pool and also the 256-line format; A2 is its control.
7. **A4-shuf, A4's control.** Each lesson sends a random one of the last 32 answers (one epoch), and
   each answer is sent once. The first 32 lessons send nothing, and the last 32 answers are never sent.

## What each arm refuses

Every arm checks its own switch after the teaching and refuses the row by name when it did not take:
`G9_A1_RESERVOIR`, `G9_A4_RETURNED`, `G9_A4-shuf_UNSENT`, `G9_WEIGHTS_NOT_CARRIED`, `G9_DRIVE_UNCHANGED`,
`G9_RATES_BLIND` (the units answer every text the same), `G9_A3A_LABELS`. The live home refuses any
changed path at bind, at replay and at carrier restore (`G9_PATH_LIVE`).
