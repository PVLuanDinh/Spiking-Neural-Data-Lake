# G10 rung C: feasibility probe of the composition family on the proof incumbent (2026-12-06, report only)

Not a measurement and not a criteria change. A construction probe made before writing the `comp` generator, to see
whether rung C r2's proofs can pass on the testbed encoder. Scratch scripts in /tmp (not in the repo). Code: PR 44
c3c461e5, `capacity_family.incumbent()` (PROOF_SEED 11, untaught, stack-ON), `capacity_family.witness` (the
row-3 PC LP, planted outputs), `capacity_certificate.diagnose` (out_eligible set True on Q's two new labels).
No learner taught, no seed read, no lake.

## What was tried

- Parts: served ids gen.cap4.v1.w0.i0 (A) and i10 (B), each XOR on 2-word texts; witness units for each (3 + 3),
  silent on filler only. Q: the 16 texts "A-text B-text", NEW labels INTEROCEPT/MEMORY, answer AND or XOR of the
  two parts' answers.
- Try 2: part A's witness built on 4-word texts "A-text C-text" (C = id i20, so never a Q text), to tune A's units
  to A's words in the earlier positions; B as before.

## What came out (every read CAPACITY, so every id would be refused by proof 2)

| Q | fresh | union A+B | A only | B only |
|---|---|---|---|---|
| AND (try 1) | CAPACITY | CAPACITY | CAPACITY | CAPACITY |
| XOR (try 1) | CAPACITY | CAPACITY | CAPACITY | CAPACITY |
| AND, XOR (try 2) | CAPACITY | CAPACITY | CAPACITY | CAPACITY |

## Why (read from the code and the latencies)

1. **The frozen code is a whole-text rank code with recency.** `text_features` gives later words larger values
   (last word 1.23, the one before 1.13, earlier words lower), and `encode` ranks the lines by value. In a 4-word
   text the last two words take ranks 0-1 and the first two drop to ranks 2-3.
2. **The witness units read ranks 0-1 only.** On Q texts, part A's units (first in the text) are silent on all 16
   items; part B's units (last) still fire on their own items. Reversing the order flips it (A fires, B silent).
3. **The witness units are per-item detectors, not part-answer features.** The PC LP builds one unit per item the
   incumbent reads wrong (3 of 4 per part), each tied to that item's whole code. Built on 4-word texts (try 2),
   A's 8 units fire only with C's words in the suffix, never on Q's. A unit that says "part A's answer is GOAL" for
   any context does not come out of this construction.

## What it means for rung C (for A+B)

- Rung C's proof 2 needs carried units that fire on Q's texts and carry the part's answer. On this encoder and
  with the PC witness, the parts' units do neither by construction. A `comp` generator built now would refuse
  every id, and the refusals would be about the encoder and the witness, not about composition.
- Ways forward, for the debate (none chosen):
  - (a) Q keeps each part's words where that part's units read them. With the probe's units, which fired only at
    ranks 0-1, two parts cannot both sit there; whether other units can read ranks 2-3 was not probed.
  - (b) Parts taught on texts that already carry varied context in the other slots (many suffixes), so units
    must generalise over context. The PC LP picks per-item units, so this needs a different witness (one unit
    per part answer, silent across contexts), and is an LP the builder has not tried.
  - (c) Compose through the readout, not the code: Q's input is a pair of part texts presented as two separate
    reads, and Q's answer is read from the parts' answer drives. That needs a two-read posed form the testbed
    lacks.
  - (d) Accept that on this encoder composition only reaches C2-like forms through linked units (PR 45), where a
    new unit reads the parts' units directly, not the text.
- This sits beside N-A/N-B's finding: there, carried units with only a one-step timing contrast became an answer
  bias. Both say the testbed's grown units are item-tied, which is the opposite of the reusable pieces rung C
  needs.
