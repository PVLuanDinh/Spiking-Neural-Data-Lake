# G10 generated family the bare learner fails and growth can solve: CONTRACT (DRAFT r1, 2026-12-06)

> **r1:** folds in the reviewers' additions, relayed Dec 6 01:10Z as their union, before r0 was read: certificate
> screen first; both halves shown on fixture seeds; reused words with conflicting answers; co-primaries frozen
> up front; selectivity and learning speed as reports; which PORT rows each read needs; scope. They are marked
> (A), (B) or (A+B).
>
> **Status: DRAFT r1, text only. Nothing is built, nothing is run, and no seed is claimed.** It goes to reviewers
> A and B, then to G2's author. A new family is an addition to G2's frozen text, so G2's author writes its
> dated line on PR 19 once both reviewers confirm. UNCERTIFIED.
>
> It extends the generator contract (`g10-generator-contract-DRAFT-2026-12-05.md`, r2.2; "the v1 contract"
> below). Every point there holds unless this file says otherwise. Asked for by the coordinator (Dec 6 01:09Z),
> after the testbed closed the reused-words line. Item 4 of G10's next-rung list: "a generated family the bare
> learner FAILS but growth can solve, class declared and proven".

## 1. Why, and what it is for

- The capacity screen and the protected certificate (signed Dec 5) showed that stream B is SEPARABLE, even
  under protection. The frozen readout can already solve it, so growth on stream B is the wrong test. The
  bare learner "slows" there but never needs a unit.
- Growth is the rung G10 owes next (growth with real binding). The rung needs problems where growth is the
  only way to a solve. The fair test is a problem the frozen readout **provably cannot** solve at any cost, and
  that a small set of grown units **provably can**.
- Precedent: registered `i.S0C1` is the capacity class (stage 0: the bare learner unsolved on 8/8 seeds), and
  G3's C16 port positive control solved it with grown units. This family generates many problems of that
  class, so one problem per generation and fresh problems per stream become possible.

What it is for: G10's growth rung (Part 2 of the testbed plan's amendment 5, "the rung on problems the bare
learner fails") and, later, the growth stream that v1's named floor waits for ("compounding and rung 1 proper
wait for a stream whose classes need growth").

## 2. The class, declared

**Class: CAPACITY.** Every item is a two-word probe text, a labelled word then a context word (as v1). Each
problem has four words, `a`, `b` (labelled) and `c`, `d` (context), and four items, placed XOR:

| text | label |
|---|---|
| a c | L0 |
| a d | L1 |
| b c | L1 |
| b d | L0 |

L0 and L1 are the two labels of the family's answer pair (v1's pair, GOAL/GREET, unless A+B choose another).
No word decides the label by itself; only the pair does. Row 3 met this placement by chance on seed 11
({bag bet, ear act} against {bag act, ear bet}). This family makes it the rule.

**The class is not assumed from the table. It is proven per id, on the learner's real encoder, with the
existing certificate:**

1. **The frozen readout cannot solve it (proof, not a run).** For every id of every world:
   - `capacity_certificate.diagnose` on the incumbent's frozen code and the problem's items returns CAPACITY;
   - i.e. `contradiction_count` is 0 (no two items share a key with different labels; otherwise the problem is
     DATA, not capacity) and `farkas_witness` returns a witness;
   - the witness is checked by the proof rule already built for the protected certificate (`judge_proof`,
     tolerance 1e-9).

   The keys come from `text_features` and `encode`, not from trained weights. So this is a property of the id
   and the encoder, computed once per world from ids alone, every id, never sampled. An id whose layout is
   separable after encoding (word position can make a pair separable) is not served: the generator's first-fit
   search moves to the next layout, and the refusal is recorded.
2. **Grown units can solve it (constructive witness).** For every id of every world, an LP witness, built as
   PC-1's units were built in row 3:
   - at most k grown units, where k is the growth batch size read from code (`column_batch.batch_size`, as the
     extra-units look read it), never typed;
   - each unit is a `GrownUnit` with in-range weights and a threshold, firing inside its window;
   - together with the frozen code, the units make every item of the problem right through the REAL reader,
     with grown drives (`route_text` plus `chat_grown_drives`);
   - **selectivity (row 3's input):** each unit is silent at every step on every text of every OTHER id in the
     same world and on filler-only text.

   The witness proves a never-forget-compatible fix exists. It does not prove the loop will find it.
3. **Floor and positive control on dev seeds** (written in the G10 pre-registration before the read):
   - FLOOR: on a fresh bare learner the problem is unsolved at the presentation cap on every dev seed. It is
     already implied by 1, and read to catch an encoder or reader mismatch.
   - POSITIVE CONTROL A: with the witness units installed and their outputs planted, the problem is solved at
     one pass. This checks the witness on the real path.
   - POSITIVE CONTROL B (the one that matters): the growth loop AS BUILT solves the problem on fixture seeds 7
     and 8900, within G2's budget, on the engine's real binding (T6b `pose_taught`, ledger path, copy homes).
     Its sham twin (the same admissions with outputs held at 0) does not solve it. A larger dev read (at least
     7 of 8 problems solved, sham 0 of 8) rides the rung's pre-registration.
   - If B fails, the family stays a certified capacity family that growth as built cannot use. That is
     recorded as a finding about the loop, not the family, and nothing is read on it.

## 3. Ids, codes and streams

- **Id:** `gen.cap4r.v1.w<world>.i<index>` and `gen.cap4.v1.w<world>.i<index>`, as the v1 contract's point
  B. The family fixes every content-changing number. New family names are needed because a home refuses a
  second family (v1 r2.1), so one home holds one of the two, never both.
- **Codes:** four distinct buckets per problem, at or above 8 (B1), drawn from the world's track as v1 draws
  them.
- **Two sub-families, both v1** (B: "the family includes reused words with conflicting answers, since that is
  where the 7x cost was found"):
  - **`cap4r` (the judged stream): reused context codes with conflicting answers.** Each problem's two
    labelled words are new codes. Its two context words are codes met in earlier problems of the same world.
    Each reused context word appears in the new problem in the OPPOSITE orientation: if it gave L0 with the
    first labelled word of its earlier problem, it gives L1 with the first labelled word here. 44 codes give 21
    problems per world after the first problem's 4. No text may appear under two ids (v1's text red), so no two
    problems hold the same pair under different labels (that would be DATA, not capacity).
  - **`cap4` (the reuse control): all-new codes**, 11 problems per world, no code shared between problems. It
    separates the cost of reuse from the cost of the class.
  - The unit witness's selectivity clause (section 2, point 2) has to be met on `cap4r` too, where it is
    harder: a unit may read a reused context word only together with this problem's new labelled word.
    Where no selective witness exists for an id, that id is not served and the refusal is recorded. The count
    of refused ids is printed by the self-check, never typed.
- Not on the conveyor in r1. The conveyor alternates labels along its track and hands a problem a block of one
  code per label, but in this class no word carries a label. KEEP, REDRAW and EXAM slots are refused (closed
  id set) until a dated amendment gives this class its own block rule. The streams are TRAIN only.
- Named for later, not generated: a STATE family (needs history; G2's 2.4 STATE path), with its own proof and
  controls.

## 3a. Order of reads (A+B)

1. **Certificate-only screen first (B).** Before any run on the family, a screen reads the stream under
   `combined` at every sitting with the PROTECTED certificate (the plain one is blind to `combined`'s held
   lines; signed Dec 5). The loop may grow only on a CAPACITY diagnosis from the protected certificate.
   - Screen label SAYS CAPACITY: at least 21 of 24 sittings are Farkas-proven NOT SEPARABLE UNDER
     PROTECTION.
   - Otherwise nothing runs, and the family returns to A+B.
   The per-id proof (section 2, point 1) is on the fresh incumbent; this screen is the carried learner under
   protection, so it may differ.
2. **Both halves on fixture seeds before any judged seed is claimed (A).** On fixture seeds 7 and 8900, on a
   testbed or copy home:
   - the bare learner fails (the class as declared, points A to K);
   - the growth loop as built solves it, as the positive control (section 2, point 3, control B).
   If either half fails, the rung can only read "blind" and no seed is claimed.
3. **The judged rung**, on board seeds from the coordinator, with the co-primaries below frozen in its
   pre-registration before any judged seed is read.

## 3b. Co-primaries, frozen up front (A)

- **Zero loss** on held problems, at the end and at the worst epoch. The seed count is fixed for the bound
  wanted: 59 seeds for a 5% bound (0.95^59 < 0.05 with zero failures; the board then claims 59).
- **Solved rate at a fixed tick budget B**, counted outside the brain by PR 40's TickBudget. B's rule is
  written in the pre-registration.
- **Arms:**
  - GROW: the loop as built, admitting only on a protected CAPACITY diagnosis;
  - BARE: no growth. Its solved rate is 0 by proof; it is kept as the floor and to read retention;
  - FIXED-EXTRA: k units admitted unconditionally at each problem, the same count as GROW's mean, through the
    same admission and the same never-forget bound;
  - SHAM: GROW's admissions with outputs held at 0.

  GROW is judged against BARE and against FIXED-EXTRA. SHAM is a check.
- **Reported, not judged, and never tuned (A+B):**
  - selectivity: the share of admitted units silent on every held text;
  - learning speed: cost against the J+O-style oracle on the same sitting.
  These go in as admission design inputs for a later row, never as knobs moved during this read.

## 3c. Which PORT rows each read needs (stated for A and B to settle)

| read | problems per learner | PORT rows it needs |
|---|---|---|
| fixture positive control (3a.2) | ONE problem per sitting | PORT-GENERATED-PROBLEMS (generated ids through the engine binding); not PORT-SHARED-LEARNER |
| protected certificate screen (3a.1) | the stream, certificate only, on the testbed learner | none (testbed instrument; no engine port) |
| judged rung (3a.3) | MULTI-problem: held problems on one learner | PORT-SHARED-LEARNER, PORT-ADMIT-SHARED, PORT-GENERATED-PROBLEMS, and PORT-READER-CELLS (`combined` on the engine's reader) |

The author's reading: the first engine read is one-problem, so it needs only PORT-GENERATED-PROBLEMS (B's
position). The judged rung is multi-problem and needs all four (A's position applies to it).

## 3d. Scope (A)

G3's beta amendment and T6b may be built in parallel. Every run stays on testbed or copy homes. The first use
of the port on a Brain, or any live use, is Luan's decision.

## 4. Against G2's author's points A to K (only what differs from v1)

- **A (one mechanism):** unchanged. Same `Problem` class and `gen` kind; the registered digest and the golden
  digest reds stay; `cap4r` and `cap4` each get their own golden digest.
- **B (identity):** unchanged. The canonical string, version and bounds reds apply.
- **C (splits):** unchanged. Teach, validation and future present the same four items, so "future" here is
  not generalisation (as v1).
- **D (solved predicate) and E (budget):** unchanged.
- **F (construction checks):**
  - B1 unchanged.
  - **B2 changes:** for this family, B2's single-setting witness through `route_text` must FAIL. It is replaced
    by section 2's Farkas proof (frozen code) and the unit witness (frozen code plus at most k units). Each has
    a planted red: a separable layout must be caught by the proof check, and a non-selective unit by the
    witness check.
  - B12 unchanged.
- **G (class declared and proven):** section 2. This family is the "capacity class, named for a later version"
  of the v1 contract's point G, which asked for "the incumbent-fails reading and a sized control". The proof
  gives the first and positive control B the second; B's sample size is sized in the pre-registration.
- **H (channel), J (digest), K (house rules):** unchanged.
- **I (seeds):** a dev block from the coordinator, never proposed here.

## 5. What may be read, and what may not

- Allowed: "solves problems the frozen readout provably cannot, by admitting units". It names the testbed or
  engine path it ran on, and comes with zero earlier items lost (P4b).
- Not allowed: "reasoning", "recursive", "compounding" (until a growth stream of fresh problems reads
  carried against amnesic), "never forgets", "generalises".
- Cost on this family is read only against the sham twin and the amnesic twin. There is no fresh bare-learner
  cost to compare: the bare learner never solves it.

## 6. Gates before any learner touches a `cap4r` or `cap4` problem

1. G2's stack repair landed (no arm result means anything before).
2. T6b binding carried by PR 40/23 and re-merged into PR 44's EngineBinder.
3. G3's beta amendment: today a home refuses a second growing problem (beta None).
4. Both reviewers confirm this contract; G2's author's dated line on PR 19.
5. The dev block claimed by the board thread.
6. The family is built with every red above seen to fire, and the per-world proof plus witness passes on every
   served id.
7. The PORT rows of section 3c for the read in question.
8. The order of section 3a: screen, then both fixture halves, then judged seeds.

## 7. Open for A+B

1. Scoreable or testbed-only for r1's TRAIN-only streams. The author recommends scoreable: it is the growth
   rung's real problem set, and the closed id set already refuses KEEP and EXAM.
2. The answer pair: v1's GOAL/GREET (the author's recommendation, nothing else changes) or another pair.
3. k for the witness: the batch size read from code (recommended), or the smallest k the LP finds, reported
   beside it.
4. Selectivity in the witness: silent on every other id of the world (recommended) or on held ids only. Every
   other id is stricter, and with all-new codes it costs nothing.
5. Whether positive control B's larger dev read needs its own sized pre-registration or rides G10's
   growth-rung pre-registration. The author recommends that it rides the rung's.
6. `cap4r`'s orientation rule ("opposite orientation for each reused context word") as the meaning of
   "conflicting answers", or another rule.
7. Section 3c: which PORT rows gate which read.

## Sample size (P1)

This contract reads no data and sizes no claim. The proofs in section 2 are exact per-id checks, not samples.
- Measured SD: none (no generated capacity problem has been taught).
- Effect: positive control B's lines (fixture seeds 7 and 8900; later at least 7 of 8 solved, sham 0 of 8) are
  pass lines, not tested effects; their sizing is OWED in the pre-registration that reads them. The judged
  rung's zero-loss co-primary is sized here as a bound: 59 seeds for 5%.
- Target: 2 fixture seeds, then 8 dev problems for positive control B; every id for the proofs; 59 seeds for
  the judged rung.
- Looks: one per dev read.
- Spending: none.
- Futility: positive control B failing records "growth as built cannot use this family"; no second read on the
  same seeds.
- Cap: the dev block's size, fixed when it is claimed.
