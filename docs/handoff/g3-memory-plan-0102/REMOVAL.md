# Removal of the autapse and the dendritic memory cells (r2, 2027-01-02)
By A's and B's rulings on RESULT-SECOND.md and RESULT-COUNT.md. alif passed the counted run today, so the two kinds go.

**Why (B's words).** "Removed because the order fixed beforehand chose alif and they had no job of their own, not because they failed. On 'two, xor' both solve 48 of 48 where alif solves 19, with shuffled twins at 2 and 0."

**What must be read beside it (A).** The verdict on a job depends on the number of lessons. At 1,600 lessons, the signed rule, the autapse's gap to alif on "two, xor" is 0.083 (lower bound 0.072), under the 0.10 that a job needs. At 480 lessons, the number that the
counted run used, it is 0.123 (0.112) for the autapse and 0.122 for the dendritic kind, over the 0.10. All of this is offline, on used seeds and without noise.

**How they come back.** If a problem that hangs on two cues is posed and alif fails it, the autapse or the dendritic kind may come back from f9fccb6de, by a new text. It then needs the word drive of 1.1: at that commit its units sit exactly at the threshold, and any noise breaks them (A).

## What goes
- `neuron_zoo.MEMORY_KINDS`: `autapse`, `autapse.cut`, `dendritic`, `dendritic.cut`, and the branch of `MemoryCells.step` that fed the dendritic cells by the turn's role. `step` still takes `role`, which no cell reads now.
- `growth_loop.MEMORY_SOURCES`: every source of the two kinds, and version 1 but for one. So `alif.shuffled`, `alif.random`, `lif` and `static` of version 1 go, with the code in `memory_batch` that only `random` and `static` used.
- **Kept of version 1:** `memory.alif.v1`, to 2027-04-30. Amendment (r) names it as the source for memory units beside other kinds. It goes sooner if (r) moves to version 2.

## What stays
The neuron models `autapse_neuron.py` and `dendritic_neuron.py`, which the zoo and others use. The three version 2 sources and their date, 2027-06-30.

## Saved brains
A saved unit of a removed kind is refused as `MEMORY_KIND_REMOVED`, with the commit of main that still has it (f9fccb6de). Checked on homes that the code before this commit wrote, one per kind: the brain opens, the one problem with such units is refused alone, and what it
carried is kept. The brains of the run of December 29 held such units, in throwaway homes. The living brain never did: a growth fix is refused there (`GROWTH_FIX_LIVE`).

f9fccb6de opens homes written up to it. A home with such units that a later version wrote may hold records it can't read; for those, take the last commit of main before this removal (named here when it lands). The old arms of version 1 and the records of December 29 are
rebuilt from f9fccb6de too, and the two look programs of January 2 (`look.py.txt`, `look2nd.py.txt`) run there. A pose that names a removed source is refused as `GROWTH_FIX_UNKNOWN`, with the name (B).

## Receipts
`posed_problem.SEAL_FILES` loses `autapse_neuron` and `dendritic_neuron`, since no saved answer's read runs through them any more. `growth_loop`, `grower`, `grown_cascade`, `neuron_zoo` and `posed_problem` change, so a receipt or a seal that covers them changes once, as with any landing that touches them. The
pinned capacity table has no faults.

**Term (B):** this lands only with a batch that changes the receipts anyway.

## Checks
- Used seed 9901 through the counted run's program (with the one line that RESULT-COUNT.md names): every row of all five arms equals the row from before the removal.
- test_g3_memory_units (its alif tests now run on version 2), test_g3_mixed_kinds, test_old_answer_seals, test_r2_kind_dispositions, test_phase_b_models and the two dormancy tests pass. The claim gate and the dormancy gate are OK.

Signed: reviewer B (15:38Z) and reviewer A (15:47Z), 2027-01-02, on r1, with their lines put in above.
