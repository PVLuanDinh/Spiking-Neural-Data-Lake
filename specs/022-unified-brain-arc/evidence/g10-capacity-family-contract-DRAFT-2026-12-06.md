# G10 generated family the bare learner fails and growth can solve: CONTRACT (r3, FROZEN 2026-12-06)

> **r1:** folds in the reviewers' additions, relayed Dec 6 01:10Z as their union, before r0 was read: certificate
> screen first; both halves shown on fixture seeds; reused words with conflicting answers; co-primaries frozen
> up front; selectivity and learning speed as reports; which PORT rows each read needs; scope. They are marked
> (A), (B) or (A+B).
>
> **r2:** folds in round 1 (A+B, both read r1 in full, relayed Dec 6 01:16Z). cap4r's "opposite orientation"
> rule is dropped as empty. The draw rule is pinned. GROW vs BARE is a positive control. The open points are
> ruled. A's C3 (transfer) and B's "compounding impossible by design" are written together. Section 5 and FLOOR
> are fixed. Round 2 (01:16Z, M signed by both): two reference arms, YOKED (judged contrast) and FIXED-K. Still
> OPEN for A+B: how to read a non-zero transfer count (3e).
> Record note: the round 2 commit 9d5e83e5 carries a wrong Claude-Session trailer. The correct session is
> https://claude.ai/code/session_01TeA2yYzWX1RkEcTDVzrRe8. This was disclosed and accepted by A+B; there was no
> force-push.
>
> **r3, FROZEN (A+B confirmed r2 at 9d5e83e5 as the frozen text once these edits were folded; relayed Dec 6
> 01:18Z):** a non-zero transfer count is FORWARD TRANSFER (T from both; A withdrew F), with A's two pins and B's
> label (3e). The unscoped "impossible by design" sentence is rewritten, and B's unscoped form is recorded as a
> losing position. Text only: nothing runs until gates 1 and 2 are met.
>
> **Status: DRAFT r2, text only. Nothing is built, nothing is run, and no seed is claimed.** It goes to reviewers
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
   - **selectivity (row 3's input; ruled):** each unit is silent at every step on every text of every OTHER id
     in the same world and on filler-only text. On `cap4r`, where context words are reused, this forces the
     witness to be conjunction-only: a unit may fire only when this problem's own labelled-position word is
     present;
   - k is the batch size read from code (ruled); the smallest k the LP finds is reported beside it.

   The witness proves a never-forget-compatible fix exists. It does not prove the loop will find it.
   Units that meet the witness's selectivity rule are silent on later problems' texts and cannot help them.
   Units the loop admits are not bound by that rule (3e). (Losing position: B's withdrawn unscoped form,
   "Compounding through units is impossible BY DESIGN on this family".) Section 5's ban on claiming
   "compounding" stays.
3. **Floor and positive control on dev seeds** (written in the G10 pre-registration before the read):
   - FLOOR: on a fresh bare learner the problem is unsolved at the presentation cap on every dev seed. It is
     implied by 1 for the frozen code. It is read to catch an encoder or reader mismatch, and to guard any
     learnable part outside the frozen code that the proof does not cover (A). **If FLOOR solves on any seed,
     that contradicts the proof: it is an instrument fault, the run stops, and nothing is read as data (B).**
   - POSITIVE CONTROL A: with the witness units installed and their outputs planted, the problem is solved at
     one pass. This checks the witness on the real path.
   - POSITIVE CONTROL B (the one that matters): the growth loop AS BUILT solves the problem on fixture seeds 7
     and 8900, within G2's budget, on the engine's real binding (T6b `pose_taught`, ledger path, copy homes).
     Its sham twin (the same admissions with outputs held at 0) does not solve it. The larger dev read rides
     the rung's pre-registration with its own pass line frozen first: at least 7 of 8 problems solved, sham 0
     of 8. It is read and passed before any judged seed is claimed (ruled).
   - If B fails, the family stays a certified capacity family that growth as built cannot use. That is
     recorded as a finding about the loop, not the family, and nothing is read on it.

## 3. Ids, codes and streams

- **Id:** `gen.cap4r.v1.w<world>.i<index>` and `gen.cap4.v1.w<world>.i<index>`, as the v1 contract's point
  B. The family fixes every content-changing number. New family names are needed because a home refuses a
  second family (v1 r2.1), so one home holds one of the two, never both.
- **Codes:** four distinct buckets per problem, at or above 8 (B1), drawn from the world's track as v1 draws
  them.
- **Two sub-families, both v1.**
  - **`cap4r` (the judged stream): reused context words.** r1's "opposite orientation" rule is DROPPED as
    empty (A and B, independently): under XOR every word carries both labels inside its own problem, so no
    word carries an answer and orientation is only a renaming. What reuse does stress is interference through
    shared features, and unit selectivity: a held unit that reads a reused context word must stay silent on the
    new problem's texts that contain it. **"Conflicting" means only that selectivity pressure. This family
    never claims "conflicting answers".**
  - **Draw rule (pinned, A):**
    - Problem 0 takes 4 new codes.
    - Every later problem takes 2 NEW codes for its labelled positions (`a`, `b`) and 2 REUSED codes for its
      context positions (`c`, `d`).
    - Reused codes are drawn from the codes that appear in exactly ONE earlier problem of the same world.
      Earlier labelled-position codes ARE eligible, as well as earlier context codes.
    - A code appears in at most TWO problems.
    - The draw comes from the world's string-keyed stream (version + world + family, as v1's track), never an
      integer that could equal a registered seed.
    - The eligible pool stays at 4 codes after every problem (4 + 2 - 2), so 44 codes give 21 problems per
      world.
    - Every pair of codes is met at most once, so no text appears under two ids (v1's text red still runs).
  - **`cap4` (the reuse control): all-new codes**, 11 problems per world, no code shared between problems. It
    separates the cost of reuse from the cost of the class.
  - Where no selective (conjunction-only) witness exists for an id, that id is not served and the refusal is
    recorded. The count of refused ids is printed by the self-check, never typed.
- **This family cannot reopen the closed 7x slowness line.** That cost lived on words that carry answers, in a
  separable class. Here no word carries an answer. B withdrew its earlier condition "must include reused words
  with conflicting answers".
- Not on the conveyor in r2. The conveyor alternates labels along its track and hands a problem a block of one
  code per label, but in this class no word carries a label. KEEP, REDRAW and EXAM slots are refused (closed
  id set) until a dated amendment gives this class its own block rule. The streams are TRAIN only. Scoreable (ruled), but no score is read before both fixture halves in 3a.2
  pass.
- Named for later, not generated: a STATE family (needs history; G2's 2.4 STATE path), with its own proof and
  controls.

## 3a. Order of reads (A+B)

1. **Certificate-only screen first (B).** Before any run on the family, a screen reads the stream under
   `combined` at every sitting with the PROTECTED certificate (the plain one is blind to `combined`'s held
   lines; signed Dec 5). The loop may grow only on a CAPACITY diagnosis from the protected certificate.
   - Screen label SAYS CAPACITY: at least 21 of 24 sittings are Farkas-proven NOT SEPARABLE UNDER
     PROTECTION.
   - Otherwise nothing runs, and the family returns to A+B.
   The per-id proof (section 2, point 1) is on the fresh incumbent. This screen is the carried learner under
   protection, so it may differ. Its job here is to check the protected certificate's wiring on this family
   (A). In the runs, gating is per sitting, on each arm's own learner (A's C3).
2. **Both halves on fixture seeds before any judged seed is claimed (A).** On fixture seeds 7 and 8900, on a
   testbed or copy home:
   - the bare learner fails (the class as declared, points A to K). This half runs on the testbed and needs no
     PORT rows (A);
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
  - GROW: the loop as built, admitting only on a protected CAPACITY diagnosis of its own learner, per sitting;
  - BARE: no growth;
  - YOKED: copies GROW's admission count per seed and per sitting, through the same admission and the same
    never-forget bound;
  - FIXED-K: k = batch size on every problem, through the same admission and bound (the reference for an
    unconditional count; not judged);
  - SHAM: GROW's admissions with outputs held at 0 (a check).
- **The judged contrast is GROW vs YOKED** (cost and solved rate; ruled M, signed by both, Dec 6 01:16Z). It
  isolates the loop's own choice of which units to add and when. Without a win the sentence is "units help",
  never "the loop's decision helps".
- **Expected result, written before any data:** a tie, i.e. "the gate adds nothing on a pure capacity family".
  Showing what the gate is worth needs a later mixed stream (capacity plus separable problems), named here for
  later and not generated.
- Losing positions: A's FIXED-K-only form; B's yoked-only form.
- **GROW vs BARE on solved rate is a positive control, not a contrast** (BARE is 0 by proof). Against BARE only
  zero loss is informative (both).
- **Reported, not judged, and never tuned (A+B):**
  - selectivity, two reports (A): silent on held texts (the judged report); silent on later texts (report
    only);
  - forward transfer (3e): the count of sittings that meet 3e's two pins. Beside it goes 3b's "silent on later
    texts" report, labelled "carried units that fire on a later problem's texts";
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

## 3e. Transfer (A's C3) and "compounding impossible by design" (B), written together

- **A's C3:** a carried learner can become separable. Earlier grown units add features, so a later problem may
  be diagnosed SEPARABLE and solved without growing. That is transfer, reported as its own count (3b).
- **B's point:** units that meet the witness's selectivity rule (silent on every other id of the world) are
  silent on every later problem's texts, so they add no feature there and cannot cause transfer.
- **Which holds under the rule as written.** The selectivity rule binds only the WITNESS (section 2, point 2).
  It does not bind the loop's admissions, whose only admission rule is silence on HELD texts (the existing
  silence rule), and that rule never sees later problems. So a loop-admitted unit may fire on a later
  problem's text.
- **RULED (T from both; A withdrew F): a non-zero count is FORWARD TRANSFER.** Pins:
  1. A sitting counts as forward transfer only if the fresh-code proof says CAPACITY for that id AND the
     carried learner's protected certificate says SEPARABLE (A).
  2. The certificate is re-run with the arm's grown units masked and must return CAPACITY, which attributes
     the change to the grown units. If the masked run still says SEPARABLE, that is a fired check (instrument
     fault), not transfer (A).
  3. The figure beside the count is 3b's "silent on later texts" report, labelled "carried units that fire on
     a later problem's texts". It is NOT "overlap with held texts": admitted units pass the held-silence check,
     so that overlap is 0 by construction and says nothing (B).
  Reported, not judged. Losing position: A's withdrawn F, "expected 0, non-zero = a fired check".
- (Amendment 2, points 4 and 5f) NOT MEASURABLE on stack-ON learners and on the multi-problem port: never 0.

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

- Allowed: "solves problems the frozen readout provably cannot, by admitting units, on generated two-word XOR
  capacity problems, testbed or copy home" (A). It names the path it ran on and comes with zero earlier items
  lost (P4b).
- Not allowed: "reasoning", "recursive", "compounding" (until a growth stream of fresh problems reads
  carried against amnesic), "never forgets", "generalises".
- Cost on this family is read only against the sham twin and the amnesic twin. There is no fresh bare-learner
  cost to compare: the bare learner never solves it.

## 6. Gates before any learner touches a `cap4r` or `cap4` problem

1. G2's stack repair landed (no arm result means anything before). Applies to every engine read.
2. T6b binding carried by PR 40/23 and re-merged into PR 44's EngineBinder. Applies to every engine read.
3. G3's beta amendment: today a home refuses a second growing problem (beta None). Applies to the judged rung
   only (multi-problem); the one-problem fixture read does not need it.
4. Both reviewers confirm this contract; G2's author's dated line on PR 19. MET 2026-12-06: the line is at
   PR 19 bf7c5b2c (reworded in place from 7900193b, A+B confirmed). Its scope, word for word: "It satisfies
   contract gate 4 ONLY. It does not set `CAP_IN_SET` and does not make any id scoreable. It opens the testbed
   fixture half (criteria r1) once A+B confirm r1 (the run itself waits on A+B confirming its driver sha); it
   opens no engine read. Still binding: gates 1-2 (every engine read), gate 3 (the judged rung), gates 5-8 as
   they apply to each read (seeds, the per-id proof and witness, that read's PORT rows, the order in contract
   amendment 1), gate 9, and gate 10, which holds PC-B on the real binding and the port screen NOT READABLE
   until the certificate reads the taught learner (G3: `CanonicalGrowthAdapter.for_brain` certifies the chat
   learner, not the actor's Part D learner; PR 23 `0295aebf`). Any change to the family's output is a new
   version and needs a new line."
5. The dev block claimed by the board thread.
6. The family is built with every red above seen to fire, and the per-world proof plus witness passes on every
   served id.
7. The PORT rows of section 3c for the read in question.
8. The order of section 3a as amended (amendment 1): both fixture halves, then the screen on the port's carried
   GROW learner (after positive control B), then judged seeds.
9. (Amendment 2, 5c) The stack-ON carried certificate, for the judged multi-problem rung only.
10. (Amendment 2, points 7 and 8) The certificate reads the code the posed read uses, and the diagnosed
    learner is the taught learner (G3 design row + red, PR 23 023c532f): for positive control B, the port
    screen and the judged multi-problem rung.

## 7. Ruled in round 1, and still open

Ruled (A+B, Dec 6 01:16Z):
- scoreable, TRAIN only, no score read before both fixture halves pass;
- answer pair GOAL/GREET;
- k = batch size read from code, with the smallest LP k reported beside it;
- the witness is silent on every other id of the world (with B's plain statement);
- PC-B rides the rung's pre-registration, with its pass line frozen first and passed before any judged seed;
- section 3c as read: the first engine read is one problem (PORT-GENERATED-PROBLEMS); the judged rung needs
  all four PORT rows; the fixture "bare fails" half needs none;
- "conflicting" = selectivity pressure only.

Ruled in round 2 (M, both): YOKED is judged and FIXED-K is a reference (3b).

Ruled at r3 (T, both): a non-zero transfer count is forward transfer, under 3e's pins. Nothing is open.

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

## Dated amendment 1 (2026-12-06, A+B, relayed 01:20Z; A's wording): where the 3a.1 screen runs

A learner carried across solved cap problems exists only once growth solves them: the bare learner never solves
one, and the testbed has no cross-problem carry (removed, PR 44 86bab948). So:
- The protected-certificate screen runs on the port's carried GROW learner, on fixture seeds, AFTER positive
  control B and BEFORE any judged seed is claimed. It keeps the 21-of-24 line.
- The testbed keeps one planted red for the certificate's wiring. On a learner with planted held lines, the
  protected certificate must return NOT SEPARABLE where the plain certificate returns SEPARABLE.
- Section 3a's order becomes: the fixture halves (3a.2), then the screen on the port, then judged seeds.
- Section 3c's row for the screen now reads: on the port's carried GROW learner, multi-problem, so it needs the
  judged rung's PORT rows.

## Dated amendment 2 (2026-12-06, A+B, relayed 01:33Z and 01:36Z): exact check, population, smallest k, NOT MEASURABLE

1. **Exact check replaces `judge_proof` in section 2, point 1 (both accepted).** The CAPACITY proof is
   `capacity_certificate.check_farkas`, an exact rational check of multipliers y over the multiclass
   constraints (item i, competitor c != y_i): y >= 0, y != 0 (sum > 0), and A^T y = 0 coordinate-wise on the
   (label, key) one-hot lift, in `Fraction` arithmetic. Every entry of A is +1 or -1 from integer keys, so no
   tolerance is involved. Why `judge_proof` does not apply: the system is weight-free and homogeneous (strict
   margins, no offset), so lam.b = 0 exactly, which sits inside `judge_proof`'s boundary band (1e-9 x scale) and
   can never be certified there. Planted red (PR 44 962023b0): the XOR id's exact multipliers, offered for the
   same four texts under a separable labelling, are refused, the LP finds none for the separable labelling, and
   a copy nudged by 1e-9 is refused.
2. **Population (sections 2 and 5).** Served ids are the XOR layouts the frozen rank code provably does not
   separate (provable as CAPACITY on the real encoder). Claims cover only that population. The refused count
   per world is printed: cap4r 34 (w0) and 85 (w1), cap4 18 (w0) and 13 (w1), at PR 44 f2a8453e (unchanged at
   962023b0). Selection uses encoder keys only, never a learner run, so it has no outcome bias. The self-check
   prints refusals per world and the served vs refused code-band distribution side by side.
   **Finding about the encoder:** the rank code adds features (it reorders background lines by which buckets
   fire), so about 40-80% of plain XOR layouts are separable after encoding and are not capacity problems here.
3. **Smallest k (owed, not needed before the fixture half).** The per-item count of the witness (at most 4,
   against k = 9) is reported under the name "upper bound on the smallest k". The smallest-k search is a dated
   owed line, due before the judged rung's pre-registration freezes.
4. **3e on stack-ON learners.** Until a stack-ON carried certificate exists, 3e reads "transfer NOT MEASURABLE
   on stack-ON learners: certificate UNRESOLVED with units", never 0 (both). `masked_reading` returns the label
   "NOT MEASURABLE (stack ON)" for a carried UNRESOLVED without a proof (PR 44 962023b0, red first). Owner of
   that certificate: G3 runners (PR 23), its own reviewed design, after G2's stack repair (owed row logged with
   G3).
5. **Stack-ON UNRESOLVED (DECIDED by A+B, round 2, relayed 01:37Z; both read capacity_certificate.py
   463-490).** Code fact: `diagnose` tries the exact lift Farkas witness with the units included first; while
   it exists the diagnosis is CAPACITY and growth continues batch after batch; only when the units remove the
   witness does it reach `grown_separator`, which returns None on stack-ON, so UNRESOLVED; a solve during the
   A_MAX = 3 idle attempts stands. (The builder read the same from PR 44's base: growth_loop.py GROWTH_KINDS
   line 59, run() lines 773-788, capacity_certificate.py lines 453-455.) G3 confirmed from code (PR 23
   8a4191ad, 01:37Z): on the arm path a new problem's first diagnosis runs with units=() (ArmLearner passes
   only this arm's segment; a port holding another problem's units is refused at construction), so it is not
   the stack-ON grown branch. G3's sentence: the gap loses the SEPARABLE / LEARNING_RULE_DEFICIT reading after
   growth; it does not stop growth while a shortfall is certified. **Multi-problem port (A+B, 01:41Z, on G3's
   trace at PR 23 d0b41eac, growth_loop.py 1262-1300, posed_problem.py 1689-1704):** CanonicalGrowthAdapter.diagnose
   reads the operated actor's OWN segment only, refuses (LedgerError) when the chat context is another
   problem's, and passes units=() only before any growth. Gate 9's scope is unchanged. Ruled:
   - (a) Positive control B: a solve after any number of batches counts.
   - (b) A terminal UNRESOLVED after any admission on a stack-ON learner reads **"REFUSED (instrument cannot
     read units on stack-ON; carried certificate owed)"**. It is never a learner failure, and the futility line
     ("growth as built cannot use this family") must not fire on it. The terminal row carries the
     certificate's reason (G3's side).
   - (c) The stack-ON carried certificate (PR 23 owed row 8a4191ad): the owed row is enough for testbed and
     copy work now. It is gate 9 of section 6, for the judged multi-problem rung only.
   - (d) The port screen (amendment 1): a sitting that reads UNRESOLVED counts as not proven. If the screen
     misses its 21 of 24 because of UNRESOLVED sittings, it reads REFUSED, not "the family returns to A+B".
   - (e) Stated limit on every stack-ON growth result: "growth after the units remove the lift witness is
     unmeasured on the stacked learner".
   - (f) Transfer (a carried learner reading SEPARABLE) is unreadable on stack-ON; point 4's label stands. On
     the multi-problem port, transfer is NOT MEASURABLE: the certificate reads the operated actor's segment
     only, and it cannot read units on stack-ON. Fixing only the stack-ON certificate would not make transfer
     measurable there (A+B, 01:41Z). The testbed's masked_reading stays as is.
   Losing positions: A's label "NOT READ (stack-ON carried certificate owed)"; A's gate before the port screen
   as well; A's first-batch-only reading and the claim that a carried learner reads UNRESOLVED on the first
   diagnosis of every later problem (both withdrawn on the code).
6. **Section 6, added gate.** 9. The stack-ON carried certificate exists and is reviewed (G3, PR 23 owed row
   8a4191ad). Applies to the judged multi-problem rung only (5c).
7. **Gate 10 (A+B, 01:41Z): the certificate reads the code the posed read uses.** Covers BOTH the port screen
   (amendment 1) and the judged multi-problem rung, beside PORT-READER-CELLS. Soundness gap recorded: on the
   port every unit drives every posed read, but the certified keys hold only the operated actor's segment and
   are read on brain._ixn, not the actor's OwnedPartDReader; so the certificate can license growth the real
   reader may not need, and the "not separable" proof is about a code the learner does not read. Owner of the
   fix: G3. The decided red is STRUCTURAL: the certified learner IS the actor's reader learner, and the
   certified unit ids EQUAL the units driving the posed read (G3 at PR 23 023c532f: the red goes through the
   real adapter built by `for_brain` with the diagnose arguments recorded; preconditions are plain passing
   tests; a one-actor variant is a strict xfail; expiry 2026-12-31; P8 finding record
   gate10-certificate-chat-learner-FINDING-1206.md). Losing positions: B's fold into gate 9 (judged rung
   only); A's assert-the-difference red; the earlier "certified keys equal the posed read's keys" wording.
8. **Positive control B and the port screen: NOT READABLE until gate 10's fix lands (dated 2026-12-06; A+B,
   relayed 01:48Z; A's option (a)).** G3's answer from code (PR 23 9df4b061): T6b `pose_taught` binds through
   CanonicalGrowthAdapter.for_brain, so the certificate reads brain._ixn, the Brain's 52-input text-feature
   chat learner, while posed teaching teaches the actor's own Part D learner on the reservoir's lines. Rule
   (A): a result is readable only where the diagnosed learner is the taught learner. So PC-B as written ("on
   the engine's real binding, T6b `pose_taught`") and the port screen are gated by gate 10 too. Losing
   position: run PC-B on the arm path and rename it (not taken: the arm path already has its result, and
   growth with the real binding is the point of the rung). Not reached by this rule: arm-path reads
   (ArmLearner diagnoses and teaches the same learner), i.e. the G10 testbed reads and row 3, pending G3's
   per-record confirmation. Gate 10 references G3's design row and strict xfail red (PR 23 0295aebf, expiry
   2026-12-31), which also carries: the capacity certificate is derived for the 52-input text-feature code;
   a Part D learner on reservoir lines needs its own certificate or a proof of transfer.

## Dated amendment 3 (2026-12-06, A+B, relayed 02:58Z): smallest k, and an owed line for the judged rung

1. **The smallest k is k\* = 1** on every served id of both families on worlds 0 and 1, unrestricted and
   restricted (silent on the world's other served ids and on filler), from the smallest-k search
   (evidence/g10-capacity-smallest-k/report.json, PR 44 617d4a41). This replaces "upper bound on the smallest k"
   in amendment 2 point 3. PC-A's 4 units give full cover for margin; 4 is not a minimum. "Needs growth" is
   unchanged: zero units provably fail and one is enough. Nothing here claims the family needs a 4-unit
   structure.
2. **What the family tests:** whether the source DRAWS a lifting unit. GROW vs YOKED reads draw quality.
3. **OWED (a dated pre-data amendment before the judged rung's pre-registration freezes; not for the arm-path
   look):**
   - add a FIXED-K reference arm at K = 1;
   - either set the judged rung's batch size to 1, or report excess over k\*;
   - state that a batch larger than k\* builds over-growth into the first admission, so the more-than-4 harm
     bar is lenient for this family.

   FIXED-K at the batch size stays a reference arm only.

## Dated amendment 4 (2026-12-06, A+B, relayed 04:57Z): 3e on stack-ON learners after PR 23's carried certificate

Pre-data: no 3e read has been made on any learner. This replaces amendment 2, point 4.

1. **Why:** PR 44 now carries PR 23's stack-ON carried certificate (f14fb5e2, merged at PR 44 649c04ba). On a
   stack-ON learner the carried read can return SEPARABLE with the label "a separator exists in the stack-ON
   reachable superset, not reached". That is a weaker statement than a stack-OFF SEPARABLE: the separator is in
   a superset the learner could reach, not a weight vector the learner holds.
2. **Labels (`masked_reading`, PR 44 e2585d2a, reds first):**
   - stack-ON with protected lines (`effective_held` not None): **"NOT MEASURABLE (stack ON with protected
     lines: basis not derived)"**, whatever the certificate returns. The certificate refuses closed there
     (STACK_HELD_WHY).
   - stack-ON, no protected lines, fresh CAPACITY, carried SEPARABLE, masked CAPACITY: **"transfer (stack-ON
     reachable superset, not reached)"**. Never plain "transfer".
   - stack-ON, carried SEPARABLE, masked SEPARABLE: "instrument fault" (as before).
   - carried UNRESOLVED: "NOT MEASURABLE (stack ON)" (as before).
3. **Never pooled:** stack-ON transfer counts are reported in their own row and never added to stack-OFF counts.
4. **OWED (G3 is the certificate's owner):** derive the stack-ON basis with protected lines, so that a protected
   stack-ON learner becomes measurable. Until then a protected stack-ON 3e read stays NOT MEASURABLE. Owed line
   logged here; the build is G3's.

## Dated amendment 5 (2026-12-14, PROPOSED for A and B; pre-data): the `cap4r` stream block rule and worlds 100-123

Asked for by the G10 pre-registration's pilot start condition 8e E5.8 (a)-(d) (`g10-prereg-DRAFT.md`, frozen
2026-12-14 as a pilot protocol). It lifts section 3's "KEEP, REDRAW and EXAM slots are refused" for `cap4r` on
the STREAM worlds only. Nothing here has run on a learner; no seed is read. Code: branch
`claude/project-thread-47j6si-cap` (off draft PR 44 `46094d50`); the sha of the folded build is in the
commit that carries this text. Reviewed by two lenses (protocol, code-as-built) on the first cut; both
CONFIRM WITH FOLDS; the folds are in this text and in the code (A1-A6, B1-B5 below).

1. **Worlds.** `cap4r` stream worlds are 100-123, world = 100 + the seed's position in the pilot block
   53000-53023 (8e E1). Every one is committed in `readout/capacity_table.json`, the reserve worlds 116-123
   too; no world is swapped. Worlds 0 and 1 stay TRAIN only and are unchanged in content (G2's golden table
   and set digests stand). `cap4` has no stream worlds.
2. **Ids and slots (family-scoped).** On a stream world an id is `gen.cap4r.v1.w<world>.i<10 g + slot>`:
   TRAIN 0, KEEP 1-3, REDRAW 4-6, EXAM 9 (K = 3). Slot 3 is KEEP here; in v1's conveyor it is REDRAW. Any
   other slot is refused by the parser; any index the committed role map does not hold is refused at resolve
   (generations past G, and KEEP/REDRAW of the last generation, which takes no decision). On every other
   world any slot but 0 is refused, as before.
3. **One role per served id: IN FORCE.** No served id takes two roles, and none is taught after it was sat.
   EXAM(g) = TRAIN(g+1) (test-then-train) is NOT adopted. So E4's arithmetic stands as written: 2G + 2K(G-1)
   = 18 ids per world at G = 3, K = 3 (E5.8 (d)). A later TRAIN may still share a CODE with an earlier EXAM,
   KEEP or REDRAW id (the draw reuses codes, not ids); any retention reading names this limit.
4. **The rule (`capacity_family.block_roles`), deterministic in the committed served list alone; it reads
   no learner output, is fixed before seed 53000 and is never re-run after a read.** "Parents" of a served
   position = the earlier positions holding its two reused (context) codes (exactly one each under the draw
   rule; None when that holder was end-refused).
   - TRAIN(g), index 10g, g = 0, 1, 2: positions increasing with g (the carried home meets them in draw order).
   - EXAM(g), index 10g + 9 (sat on a copy after TRAIN g): REQUIRED, every parent is a TRAIN id taught
     through g. A world with no such choice gets no roles; the pilot does not start and the world rule returns
     to A and B (E5.8 (b)).
   - Among the choices meeting the requirement, an exhaustive search over every served position takes, in
     order: the most TRAIN(g), g >= 1, with at least one parent taught before g; then the most with all; then
     the smallest tuple (TRAIN(0), EXAM(0), TRAIN(1), EXAM(1), TRAIN(2), EXAM(2)). EXAM(g) is the smallest
     distinct position meeting the requirement for the chosen TRAIN ids. These TRAIN-parent terms are the
     author's choice, written here so that A and B rule on them.
   - KEEP(g) and REDRAW(g), g = 0, 1: the smallest unused served positions in draw order, dealt alternately
     KEEP, REDRAW, KEEP, REDRAW, KEEP, REDRAW (slots 1, 4, 2, 5, 3, 6), so the two sets of a decision
     interleave in draw order and neither is later than the other by construction. They are not paired
     redraws of the same context words as in v1 (v1's REDRAW is "as KEEP, other context words"); E6.5's
     reversal read uses them as two exchangeable draws of the same class, not as matched pairs. A and B to
     accept that reading or ask for pairing.
   - Served ids beyond the 18 are spares: no role, no id, never sat. They stay in every "other served ids"
     silence set (the witness and the smallest-k search read the served table, not the role ids).
5. **Per-world print (E5.8 (a) and (b)).** The self-check prints, per world, served and refused counts by
   reason, end-refused count, and "parents taught: EXAM {all, some, none}, TRAIN(g >= 1) {...}"; it asserts
   one role per id and EXAM all = 3. Result on the committed table (see the commit for the full print):
   every stream world serves 20 or 21 ids (needs 18), end-refused 0, refusals by the proof only; every EXAM
   id has all parents taught on all 24 worlds; per-world proof and witness pass on every served id against
   every other served id. E4 stands (E5.8 (d)).
6. **Reds** (`tests/test_capacity_stream_block_rule.py`): golden digests of the stream table and the role
   map; each refusal checked against the layer that refuses it (parser vs role map vs world); one role per id
   and 18 ids per world; generations are world-aware (3 on a stream world; worlds 0/1 unchanged); a world with
   too few ids, or with no EXAM whose parents are taught, gets no roles; an end-refused position keeps its
   place and its code's parent is None; KEEP/REDRAW interleave; the committed role map equals the rule on the
   committed table.
7. **Not changed:** the draw, the proof, the witness, the end check, the id grammar of worlds 0/1, CAP_IN_SET
   (still False: the family stays outside the registered set until G2's author's dated line), and the order
   of reads (3a). E5.8 is shown only once A and B confirm this text and the code at the named sha.

## Dated amendment 6 (2026-12-14, PROPOSED for A and B; pre-data): `cap4d`, the denser version for rungs 2-3

The G10 pre-registration's freeze scope (r25) and E1 owe "a new family version with more codes" before rungs
2 and 3 can run: `cap4r` serves at most 21 ids per world, which bounds a claim stream at G = 4 or 5 against a
selector lag of about 50 generations at rate 0.02 (8e E4). `cap4d` is OFFERED TOWARD that owed row. It has
more problems, not more codes. It meets the row only if the 14b amendment pins a selector rate whose lag is at
most 25 generations (with REDRAW) or 39 (without); at 0.02 the row stays OWED. Nothing here has run on a
learner; no seed is read; it opens no stream world and changes nothing for the `cap4r` pilot or E5.8.

1. **Why not more codes.** A code is an encoder bucket. The encoder serves 44 (N_IN 52, buckets 8-51,
   `readout/problem_generator.py`), so a version with more CODES would change the encoder, not the family.
   `cap4d` gets more PROBLEMS out of the same 44 codes by reusing them densely. The class (CAPACITY, XOR
   items, per-id proof and selective witness, section 2) is unchanged.
2. **Draw rule (pinned; `readout/problem_generator._dense_candidates`).** String-keyed stream
   `gen.v1.cap4d.w<world>`.
   - Problem 0: four fresh codes (redrawn fresh until one is served).
   - Every later candidate: context codes (c, d) are two codes already in a served problem of the world;
     labelled codes (a, b) are any two other codes, new or used; redrawn until none of its four texts'
     UNORDERED code pairs has been met by a served problem (so no text, in either word order, appears under
     two ids). A code may sit in any number of problems.
   - The stream ends after 5,000 draws in a row meet a met pair, or (as for every capacity family) after 50
     candidates in a row are refused by the proof or the witness.
   - A labelled code may have been met before, as a labelled or a context word. This is the price of density
     and is named in every reading on `cap4d`: unlike `cap4r`, a `cap4d` problem's labelled words are not
     always new to the learner.
3. **Served (committed table, worlds 0 and 1; self-check print in the code commit).** World 0: 195 served,
   496 refused (all by the proof), end-refused 0. World 1: 198 served, 519 refused (proof), end-refused 0.
   Every served id passes the proof and the selective witness against every other served id of its world.
4. **Length it can serve (E4's arithmetic at K = 3, one role per id).** With REDRAW, 8G - 6 ids: G <= 25.
   Without REDRAW, 5G - 3: G <= 39 (world 0) or 40 (world 1). With test-then-train as well (not adopted;
   amendment 5 item 3), 4G - 2: G <= 49. All are short of the lag of about 50 at 0.02 and far past the lag of
   about 5 at 0.20; the claim stream's selector rate and K decide which applies (14b). These counts are for
   worlds 0 and 1 only: fresh stream worlds print their own bound before any 14b pilot.
5. **Ids.** `gen.cap4d.v1.w<world>.i<10 x position>`, TRAIN only, positions 0-99 (the grammar's three-digit
   index). Positions 100 and up are served in the table but reachable only through a dated stream role map
   (as amendment 5's), which the 14b amendment that runs rungs 2-3 brings with its own stream worlds, its own
   pilot, and its own block-rule print. `parents` counts a code as taught when ANY earlier holder is taught
   (under `cap4r` there is only one holder, so amendment 5's role maps are unchanged).
5b. **What section 2's words mean under `cap4d`.** Section 2 says a selective witness fires "only when this
   problem's own labelled-position word is present"; that holds for `cap4r`, whose labelled words are new.
   Under `cap4d` a labelled word recurs, so the witness is conjunctive on the exact word PAIR. The guarantee
   itself is unchanged and is checked, not assumed: every witness is read against every other served id of the
   world (end-refused 0 on both worlds), and no word pair is met twice. "Fresh" in sections 3e and 5 means fresh
   texts (word pairs) under `cap4d`, not fresh words. `cap4d`'s transfer and retention counts are never pooled
   with `cap4r`'s and never compared against them.
5c. **Scope of the code change.** `cap4d` is kept OUT of readout's `CAPACITY` tuple (signed instruments that
   loop over it, `g10_shared_weights` and `g10_why_not_learned`, do not see it; their outputs do not move);
   readout resolves it through `CAP_ALL`. `capacity_family`'s own reports (self-check, table, `record`) now
   cover it. `parents` now returns, for EVERY family, the tuple of all earlier holders of a code (taught when any
   holder is taught); under `cap4r` each code has one holder, the role maps were re-derived and are identical,
   and the role-map golden was re-scoped to `cap4r` alone (amendment 5 item 7 is read with this line).
   `generations("cap4d")` stops at 100, the grammar's reach (positions 100 and up have no TRAIN-only id).
   Latent, disclosed: the self-check's draw check runs on the served list with end-refused entries dropped, so
   a `cap4d` world with an end-refused holder could fail it falsely; no such world exists (end-refused 0).
6. **Out of the registered set** (CAP_IN_SET stays False) and with no consumer: nothing calls `cap4d` but its
   self-check and tests. The dormancy row it rides is the capacity family's (expires 2026-12-31 unless the
   rung's gates open).
7. **Cost, disclosed.** Building the table now takes about 9 minutes in the cloud (was under 1); the equality
   red in `tests/test_capacity_problems.py` rebuilds it, so that test and the module self-check each take that
   long. No reduction was attempted; A and B may ask for one.
8. **Reds** (`tests/test_capacity_dense.py`): golden table digest; at least 150 served per world and the draw
   and text rules; a met unordered pair and a fresh context code are caught; TRAIN-only ids reach positions
   0-99 and nothing past; out of the registered set; a code taught through any of its holders.
