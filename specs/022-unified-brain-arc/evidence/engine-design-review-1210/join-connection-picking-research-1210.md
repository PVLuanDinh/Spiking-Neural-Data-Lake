# Connection-picking when a new neuron joins the reservoir: research note

2026-12-10, DRAFT r2.3, after two debate rounds and two senior reviews. Asked by Luan in the project chat at 21:03Z
(3:03 PM CST) and relayed to this thread by the coordinator:
"Research the best method for connection-picking using /webgrab". The coordinator added the scope: the join's draw,
weighed against growth to millions of neurons and against never-forget. Nothing here is decided. This thread ran no
project code and changed none.

**What r2.2 corrects.** r2.1 said that nothing about the join had been measured. That was wrong. This thread had read
a copy of the join design that sat on another branch. The join thread's own branch (pull request 31) held far more:
a frozen contrast, a decision not to run it on one-turn problems, and pool-level reads from 2026-12-05. The join
thread then acted on r2.1 within hours. It checked the note's arithmetic on the project's own pool, its two reviewers
signed rules for the note's proposals, and it ran three new reads. So this revision does three things.

1. Section 3 is rewritten from the join thread's own records, each cited with the commit it was read at.
2. Each recommendation in section 9 now says what the join thread did with it. Where the join thread wrote its own
   signed text, that text is the authority, and this note's proposal is withdrawn in its favour.
3. Debate round 2 is folded. Its report is `debate/join-round2-note-critic.md`, and `debate/d2-round2-fold.md` has
   one row per finding (N1 to N16). Its one blocking finding held: the sentence in R5 (a) that the dose read needed
   "no change to project source" was wrong and is withdrawn.

**What r2.3 adds.** r2.2 passed three points to the join thread unsigned: whether the P8 clause on a measured harm
applies to the coin, whether re-pointing is the owner's drawn connection 2, and a phrase that read backwards. The join
thread's two reviewers answered all three within minutes, in a dated record on their branch, with a wording fix and a
new refusal in the live join (Z46 to Z50, read at 20:19 CST). Their answers replace this note's open points in
section 0 (items 4 and 5), sections 3.2, 3.3, 5.2, 5.3 and 5.4, R2 in section 9, section 10 and section 11. They also
corrected one status line of r2.2: the reason the contrast cannot be read today. Nothing else changed.

Every statement below about another thread's record means: as read at the pull request and commit named in section
3.1. Those branches are not on `main`, they are uncertified, and the join branch was still moving while this was
written. The owning thread's record is the authority. A later commit there replaces what is said here, and only the
owning thread can confirm a status line. A debate round cannot: round 2's reviewer could not see the join branch
either.

Debate round 1: two reviewers read the evidence, one of them without ever seeing this note. Their reports are saved
word for word in `debate/join-round1-accuracy.md` and `debate/join-round1-independent.md`, and
`debate/join-round1-fold.md` has one row per finding. All five blocking findings and all seven notes were upheld and
are folded in below, with seven points from a senior review of the fold. The main recommendation of r1 changed
(section 9, R2). A second senior review read r2 as committed and added six points (the same ledger, rows T1 to T6).
Two of the six were gaps, in the branches of R2 and in the red that R5 (b) owes. r2.1 folded all six.

Every claim carries one tag:

- **[RECORD]** a project record or code read today. Byte-exact excerpts with line numbers are in three files:
  `pack/EXCERPTS-join-picking-1210.md`, cited as (A1) to (E2); `pack/EXCERPTS-after-d21-1210.md`, cited as (Y1) to
  (Y33); and `pack/EXCERPTS-sweep-1210.md`, cited as (Z1) to (Z50). A record on a branch that is not `main` is cited
  with the commit it was read at (section 3.1).
- **[DERIVED]** my own arithmetic, checked against a throwaway replica (`pack/join-law-replica-1210.md`). The accuracy
  reviewer re-derived D1 to D3 and the mean line of D5. Not a project measurement.
- **[SOURCE a]** an outside source states it. **[SOURCE b]** my inference from a source. Numbers in brackets are entries
  of `SOURCES.md`.
- **[UNSIGNED]** my own reading or proposal, or a reviewer's. Not decided by anyone.
- **[LUAN]** the owner's own call.

## 0. The answer in short

1. **No picking rule has been measured as best.** [RECORD] In the records this thread read, no picking rule does
   better than a random draw. The one instrument built to test a wiring rule downstream was refused as insensitive
   before it could read anything. The one counted comparison between a designed target and a random draw was about
   births, not connections, and the random draw won it (section 8). What has been measured is narrower: what one of
   the join's three picks costs a readout that is already fitted (item 4).
2. **The project answered this question once already.** [RECORD] On 2026-10-29 it was researched, argued by two
   advocates and ruled by the lane integrator, and the 2026-12-05 join design kept that ruling's draw (section 3).
   Today's research filled only the gaps those records named (section 7).
3. **A join makes three picks at random, and only one of them changes an existing connection** (sections 2, 5, 6).
   - *Who the new neuron listens to* (8 sources, uniform over every unit). Keep it. It changes no existing connection
     and costs 16 random draws at any pool size.
   - *Which existing connections are re-pointed so that they now come from the new neuron* (a coin over every existing
     connection, about 8 per join). This is the only pick that changes what an old neuron receives, and the only one
     whose draw gets more expensive as the pool grows. [DERIVED] Under a one-sided sign mix it is also the pick that
     makes the pool's top eigenvalue rise as the pool grows (D5, D6). [DERIVED] With the mix the project's test uses
     for grown units, 8 excitatory to 1 inhibitory, 71% of the born pool's positive-weight connections have been
     re-pointed by the time the pool has doubled, and 92% by the time it has quadrupled.
     A join also retires the unit's feed column, whatever it picks. That separate risk, to the unit's own problem, is
     in section 5.3.
   - *The weights.* Keep as ruled.
4. **What is now measured, and what the join thread ruled** (section 3; pull request 31, not on `main`). [RECORD]
   - *Ruled, 2026-12-11.* Re-pointing is off on the live path until a read shows that it earns its place:
     `REPOINT_RULE = "OFF 2026-12-11 (C+D): no live re-pointing until a read attributes a gain to it"` (Z8).
   - *Measured, the cost on a frozen readout.* With seed-law joiners and a readout fitted once on the born pool,
     re-pointing read "HARM in all four cells", and "At 1,024 units, re-pointing removes about half of rank1's memory
     and about a third of multi's." The same joins without re-pointing left the read exactly unchanged (Z1, signed by
     reviewers C and D).
   - *Measured, the repair.* Refitting that readout on its own full training data "RECOVERS (NO-HARM in all four
     cells)" (Z40, signed). A follow-up read found that the refit needs all of that data: "only the full training
     half recovers within the margin on both streams", and with half of it or less "a refit holds no more than
     leaving the readout frozen" (Z43, Z45; signed).
   - *Ruled after r2.2, 2026-12-11 at about 02:13Z* (Z50; built at Z47 and Z48). The reviewers applied the P8 clause
     on a measured harm to the configurations that were measured: "Retired permanently: the coin with a frozen
     readout, and the coin with a refit on fewer rows than features. The live path allows the coin only with a
     full-coverage refit." The live join now refuses the coin otherwise, and the record adds that "no live
     full-coverage refit exists". The coin's code "stays as a dev arm only". Their line for Luan ends: "deleting it
     is your call."
   - *Not measured.* What re-pointing buys. The arm that would show it is signed as an amendment to a contrast that
     is on hold (Y28). The join thread's record gives the reason nothing can be read there today as "no grown
     population" (Z50). By the same records, grown joiners are not measured (Z1), every posed problem's answers are
     labelled NOT READ (Z33), no join has been live (Y5), and "The drift past 1,024 is still unruled" (Z50).
5. **Where this note's recommendation stands** (section 9). r2.1 recommended that no live join re-point an old
   connection until a read shows the re-pointing itself earns it, and proposed two reads. The join thread's reviewers
   made the first their own signed rule and wrote both reads as their own signed texts. One of the two has run. This
   note adds nothing to those texts. A join that re-points nothing was a candidate in r2.1. It is now how the live
   caller is built to join, so its costs (section 5.4) are costs of the form a first live join would take. The
   reviewers' own reading of that form, after r2.2: "a coin-off join has NO connection 2 at all". Their
   recommendation to Luan is "no live join until the NOCOIN contrast reads" (Z50).
6. **The anatomical rule cannot do the picking today** (section 4). [RECORD] POLICIES P4d says "wiring follows rules
   (layer target × distance kernel × shared-partner bonus)". The reservoir's 256 born units have no position or layer,
   and the distance record that rule needs was refused on 2026-12-05. [LUAN] Decision 7, as written, asks whether that
   rule must hold in the first slice. Whether it applies inside the reservoir at all is a separate question, which two
   project records answer differently (question S).
7. **Which family of rule is allowed at all depends on Luan's open decision 2, and its option (a) can be read two
   ways** (section 5.3). The dose read's record sends the trade there in these words: "Under decision 2, a retention
   cost of re-pointing is Luan's trade." (Z1).
8. **For millions of neurons** (D3, D4). [DERIVED] The coin as built on `main` spends one random draw per sign-matched
   existing connection at every join: about 2 x 10^12 draws to reach a million units. A skip sampler follows the same
   law with about 9 draws per join. [RECORD] The join thread confirmed the note's drift arithmetic on the project's
   pool, signed a rescaled coin, and put the skip sampler later (Y4 to Y6). [UNSIGNED] A larger cost is not in any
   count this thread read: a join commits only after earlier problems have been re-read.

## 1. Terms, each used one way in this note

- **The pool, the reservoir**: `Brain.reservoir`, the recurrent pool of 256 units ([RECORD] the owner's ruling of
  2026-12-05, C2).
- **Born unit**: one of the first 256. **Joined unit, joiner**: a grown, fed unit that has become pool unit N, with
  N at or above 256.
- **Entry**: one input connection of a unit, a pair (source, weight). Every unit's **row** has exactly k entries
  (k = 8 at the tuned configuration). **Old row, old entry**: one that belongs to a unit already in the pool before
  the join in question.
- **Re-point**: change an entry's source to the joiner and keep its weight. **The coin**: the per-entry random choice
  of which entries are re-pointed. **Sign-matched**: an entry whose weight sign equals the joiner's Dale sign.
- **JOIN-NOCOIN**: a join that re-points nothing. The new unit gets its row and its encoder row, and its feed column is
  retired, exactly as in the join as built. The list of re-pointed entries is empty. The join thread's signed
  amendment uses the same name for its arm, and **FEED-KEPT** for a join that also keeps the feed column, "instrument
  only, never a live design" (Y28).
- **Bystander problem**: a saved problem none of whose units is joining.
- **Decision C** here means only the owner's organizing-unit decision of 2026-09-25 (grown columns on an anatomical
  map). The join design's encoder-row choice is called **option (c)**. **Decision 7** is quoted as the review of 12-10
  wrote it (section 4). **Question S** is new in this note: whether decision C's wiring rule applies to connections
  inside the reservoir.
- **Labels.** (A1) to (E2) in brackets are blocks of the excerpt pack. The 10-29 records use some of the same letters
  for their design options. In this note an option is named in words, and its 10-29 name appears only inside a quote
  or after the word option. Option A1 turns the feed column into extra output edges. Option A3 gives a new unit zero
  output edges at birth. Option A4 is the coin. The option called A1-swap is the takeover chosen by activity. Option
  B1 is the uniform row, and option B2 a row of zero weights.
- **Two more labels that could be confused.** D1 to D6 with no other word are the numbered results of section 6; a
  block of the pack's part D is always written pack D1 to pack D8. R1 to R6 are this note's recommendations
  (section 9); an item of the join design's second round is written as the design's R0 or the design's R2.

## 2. What a join picks today

[RECORD] `reservoir/recurrent_pool.py::KernelLsmPool.draw_join` on main at 6380fd807 (B1, B2). On the join branch the
coin's chance has since been rescaled and the live caller passes the coin off (Y5, Y9, Z8). The table is `main`.

| Pick | Law | Random draws | Does it change an existing unit's input? |
|---|---|---|---|
| **P-in**: row N, the joiner's k inputs | source = `randrange(N + 1)`: uniform over every existing unit and itself | 2k = 16 | no |
| **P-out**: the coin, the joiner's outputs | every existing entry whose weight sign equals the joiner's sign moves to source N with probability 2/(N+1), weight kept | one per sign-matched entry, about N x k / 2 | yes, about k entries per join |
| **P-w**: the weights | `uniform(-w, w)`; from a joined (signed) source, `sign x abs(u)`; a re-pointed entry keeps its weight | drawn with P-in | no |

- Not drawn at the join: the joiner's sign (its write-once Dale sign), the random stream (`join_stream`, a
  `random.Random` over the string `g3-join|<join_seed>|<n>`), and the encoder row (an argument; the join design chose
  the unit's own trained input row, option (c), with a fallback: C6, r3 item 5).
- Fixed by construction: every row keeps exactly k entries. A row with no entry of the joiner's sign gives it none:
  "counted, never forced" (B2).
- Tuned values: k = 8, w = 0.25 (A1 item 4).

## 3. What the project has decided, and what has run

### 3.1 Where each record was read

[RECORD] Only `main` is the project's own state. The other rows are draft pull requests that their owners were still
changing.

| Owner | Where | Commit read | Fetched (CST, 2026-12-10) |
|---|---|---|---|
| The lane of 2026-10-29 (research, debate, ruling) | files outside git, copied into the pack with their hashes (A1 to A5) | | |
| The project | `origin/main` | 6380fd807 | 19:41 |
| Join thread | pull request 31 | bea314b3a for Z46 to Z50; eeb06db64 for Z45; 5b483172f for Z40 to Z44; e8739c2e5 for Z1 to Z9 and Z33; f55cbc925 for Y3 and Y5 to Y33; c919c1839 for Y4 | 20:19 |
| Battery-owed thread (plan and policy pointers) | pull request 66 | 4e11567cd | 19:41 |
| Steps 6 to 8 thread (carried state against reset) | pull request 48 | ae2306a69 | 19:41 |

The join branch gained nine commits between 19:26 and 19:42 CST while this revision was being written. The last one
added the reviewers' signature and a note for Luan to the replay-coverage result (Z45). Two more followed at 20:11
and 20:14 CST, in answer to r2.2: a wording fix, and the reviewers' round-2 ruling with a new refusal in the live
join (Z46 to Z50). Anything after bea314b3a is not in this note.

At 20:06 CST a script compared every copied excerpt with the newest commit of its source branch, and again at 20:26
after the join branch's two new commits (the script and its output are in `pack/freshness-sweep-1210.md`, third and
fourth checks). Of the 49 blocks now copied from pull request 31, 45 are still there word for word at bea314b3a.
Three of the other four hold lines that the wording fix changed (Y6, Y9, Z8): this note quotes the fixed lines from
Z46 and Z47, and its other quotes from Y6 were checked against the newer file and stand there. The fourth is a code
excerpt (Y7), which this note does not cite. Two blocks this note does cite were copied from an older snapshot on a third branch and have a newer version on their owner's
branch: the first draft of the contrast (C7; blocks Y19 to Y21 are its current text) and the filtered-births design
(E2). What this note quotes from each was checked against the newer version, and it is unchanged there.

### 3.2 Decisions, in date order

[RECORD] The authority of each step is named, because they differ.

- **2026-10-29, research (A2).** "The literature supports **B1 + C (drawn row) + D1**, but only if option A keeps the
  fixed fan-in k." On re-pointing at random: "Cost: about k old edges change per join, so it does not preserve
  function." Gaps it named: for the growing echo-state network, "Whether its new sub-reservoirs couple to the old ones
  is unknown", and "No source found that adds units to an ESN or LSM while it runs."
- **2026-10-29, ruling (A1).** By the lane integrator `claude-engine-1024`, "For the launcher's overrule", accepted by
  the launcher with conditions (D-86, D-89). It is not a ruling by Luan. It quotes the owner's words on the growth
  target: "Grow steadily to build new neurons to eventually gain cognition and consciousness". It rules the coin
  (item 1), the uniform row (item 2), no normalisation (item 4), the feed column retired at the join, "One identity,
  one path (no A2)" (item 5), and "No cap anywhere" (item 7).
  - Its reasons for the coin are three. It is the control the reserved activity criterion needs, so it "is built
    first on either path". "A4 claims only that the drawing law is kept; its debt is small". And matching signs
    removes the wrong-signed outputs and the drift both advocates computed.
  - Rejected: zero-init, which is a new unit with zero output edges at birth (option A3) or with zero-weight inputs
    (option B2), because "nothing writes the compiled table ..., so a zero edge stays zero
    (P3 dormancy; both advocates)". The launcher's condition: "zero-init was rejected on a STATIC read only, and it is
    the only function-preserving option", so a runtime test was ordered. That test is on main and asserts that such
    edges stay zero (B3). I did not run it.
  - Reserved: an activity-based choice of which entries to take over. "A1-swap's promotion ... is RESERVED as a later
    pre-registration", with its reds, its controls and its null rule.
  - Its own abandonment test: "**A4-first is wrong if** `retention_ok` ..., measured per join on already-solved
    problems, breaches f_bound under A4 while a feed-kept twin at the same N stays inside it. Then function
    preservation is load-bearing and the criterion is built first".
  - Amendment 1: weights from signed sources are sign-forced, and the deciding comparisons "each owe a Sample size (P1)
    section ... before either can decide; until then one twin pair is descriptive only."
  - D-89: sign-forcing moves the mean weight, so the spectrum is to be measured at N = 257 and 512; a crossing "is a
    FINDING for the growth arc (reported, with the outlier), never a reason to drop Dale's sign."
- **2026-10-29, the owner's growth target (Y2, Y3).** The G3 pre-registration on `main` carries a dated addendum for
  the arm in which a fed unit becomes a reservoir unit. Round r8 of the join design describes it: the addendum
  "records the owner's answer verbatim" and "the launcher's binding reading: steady growth, no ceiling on N; tested N
  values are measurement points; the pool's determinism red re-runs at every tested N." r2.1 quoted the owner's words
  from the ruling and missed this addendum. The review of 12-10 asked Luan, as its decision 5, a question this
  addendum had already answered.
- **2026-12-05 01:19Z, Luan (C2).** Luan's words, on the coordinator's item asking whether the every-tick reservoir is
  the reservoir: "I approve all as recommended". The handoff note that records the ruling reads it as: THE reservoir is
  `Brain.reservoir`, and the feed "grows THIS pool". That last sentence is the handoff note's, not Luan's.
- **2026-12-05, join design (C3 to C6).** Decided at reviewer level by reviewers C and D and reported to Luan after.
  A unit joins at the first sleep review that keeps it. A leave restores the re-pointed entries. "The join is applied
  first on a copy inside the sleep transaction and commits only if the solved predicate and the retention bound on
  earlier problems hold." The encoder row is option (c). The join is staged behind a contrast: "If the join shows
  nothing, it is not built into the live path (P8)." "First run on the live brain stays Luan's own yes."
  - It names the cost: "At 10^6 units this is out of reach" (F6).
  - Its second round named what a joined unit inherited as built then, "**the id and the Dale sign only**", and said
    "The judged object is not the saved object." (C5, the design's R0). r3 answers part of that with the encoder row
    of option (c). The outputs stay a random re-pointing.
  - It names the gap this note was asked about (r6): "P4d says wiring follows rules (layer target, distance, shared
    partners), but `KernelLsmPool.draw_join` draws a uniform random row with a sign and no layer."
  - r7 listed two owner-level items between the decided design and a live join, and r8 withdrew the first (the growth
    target, above). What is left, in r8's words: "Item 2 (the layer-blind draw against P4d's wiring rules) stands."
    r7 says of both items: "Neither blocks the dev-seed contrast." (Y3).
- **2026-12-05, the contrast (Y18 to Y20).** r2.1 quoted only its first draft, which said "Nothing is frozen and
  nothing has run." The join branch held the rest. The text was decided by reviewers C and D in two rounds and frozen
  the same day, with two amendments. Its arms are FEED, JOIN, JOIN-RAND and JOIN-PERM. Its null rule replaced the
  first draft's deletion clause: "A null writes a NULL-RECORD with scale axis **m = joined units** and owes ONE 10x
  retest on that axis before any deletion proposal". The freeze record says: "No pilot or deciding seed has run."
  Its FEED-only pilot did not give a population to read (attempt 2: "A solved on 0/8 seeds, 0 admissions, every seed
  ended LEARNING_RULE_DEFICIT"). A pre-data line of 2026-12-06 holds every counted seed until the problem pair is
  screened again on the taught learner, with the reader that the readout-encoding row adopts. A hold note of
  2026-12-11 adds that "the contrast cannot run on any pool above 256 units without its own dated amendment, signed
  by C and D."
- **2026-12-05 11:33Z, reviewers C and D, "three rounds, both signed" (Y21).** On a one-turn posed problem a joined
  unit's recurrent connections cannot deliver before the read. So: "JOIN vs FEED is NOT run there.", and "a one-turn
  null never counts toward dropping the join." In the record's plain words: "With the join held back, grown units do
  not enter the live reservoir at all: fed units get no wake-tick feed, and the posed path reads a reset fork. The
  join is the only designed route for a grown unit into the live reservoir, and it is unmeasured, not rejected."
  And: "The join stays unwired on the live path until a contrast exists." The contrast was split into two rungs.
  Rung 5a reads pools on continuous streams and "cannot by itself license the live join as a benefit". Rung 5b is
  the posed rung on three-turn problems. Of the build as it stood that day, the same record says: "no JOIN arm
  reader exists."
- **2026-12-10 21:03Z, Luan.** "The reservoir may grow past its current 256 units when new neurons join it". This came
  through the project chat, relayed by the coordinator. The battery-owed thread has since written it into plan row G3
  beside the 10-29 addendum, on pull request 66 (Z26; a draft, not on `main`).
- **2026-12-11 (UTC), reviewers C and D on r2.1 of this note (Y4 to Y6, Z5, Z8).** The join thread checked the note's
  arithmetic on the project's own pool (the numbers are in section 6), and its two reviewers ruled:
  - *Re-pointing is off on the live path.* The constant reads
    `REPOINT_RULE = "OFF 2026-12-11 (C+D): no live re-pointing until a read attributes a gain to it"`, and the owed
    log says "the live caller (join_in_transaction) joins with the coin OFF and each row carries REPOINT_RULE".
  - *The coin's rate is rescaled* by a signed amendment, built with its reds. Its own disclosure: "the rescale
    restores the EXPECTED COUNT of re-pointed entries, N k / (N + 1), not the per-entry law."
  - *Live joins hold at 1,024 units* until a ruling on the drift that the sign rule causes. The hold is "a dated
    safety hold on the live join path only", "never a capacity bound".
  - *The spectrum test runs past 512*: "the spectrum finding test runs at 1,024 / 2,048 / 4,096 too".
  - *Two reads were ordered* from this note's R5, each under its own signed pre-data text (Y27, Y28). The skip
    sampler was put later.
- **2026-12-11 at about 02:13Z, reviewers C and D, round 2 (Z46 to Z50).** Asked by this thread through the
  coordinator after r2.2. The record's head names its authors: "C+D; D's Q1 precision folded, merged by C".
  - *The P8 clause on a measured harm.* "Item 4 binds the MEASURED CONFIGURATIONS, not the branch." The coin is
    retired "with a frozen readout" and "with a refit on fewer rows than features". The live join "REFUSES coin=True
    unless refit_coverage is 1.0", and "no live full-coverage refit exists, so the live caller passes neither".
    "The coin=True code stays as a dev arm only."
  - *The owner's drawn connection 2.* "Re-pointing is connection 2 (the joiner's projection into the born
    reservoir). A join retires the unit's feed column (retired_feed_crc), so a coin-off join has NO connection 2 at
    all. Whether it earns its place is the NOCOIN contrast's question".
  - *Their recommendation to Luan.* "(a) no live join until the NOCOIN contrast reads. FEED-KEPT is instrument-only,
    and full coverage cannot be met live while sleep replay keeps no percept records in the lake."
  - *The wording.* "a coin-off joiner keeps its own k drawn inputs (row N); what it lacks is any existing entry
    re-pointed at it, so no born unit hears it."

### 3.3 What has run

[RECORD] In date order. None of these records describes a run on the live brain, and the join thread's amendment
says in passing: "no join has ever been live" (Y5).

- **The comparisons the 10-29 ruling named.** Its build report listed them as "NOT run; descriptive until a P1
  section sizes them" (A5). This thread read no later record that runs them in that form.
- **The leave reds.** Reported as run on the join branch: "Fixed, each with a red that fails on 8df6b749 and passes
  after" (C6, r5).
- **Rung 5a, 2026-12-05 (Y23 to Y26).** Pools only, on two synthetic memory streams. The joiners follow the seed
  law (they are not grown units), the coin is on, and every pool's readout is fitted on that pool after the joins.
  - 32 joins, 43 seeds: NO-HARM on both streams. "As stated up front, this reads only as: **32 joins cost less than
    10% of capacity on two synthetic streams.**"
  - 320 joins, 165 seeds: NO-HARM on both streams. "**320 joins (a pool mostly rewired through joined units) cost the
    born units less than 10% of capacity on two synthetic streams, on the five-gain mean and at gain 1.0.**" Its
    limit: "A real loss of up to 0.026 at gain 1.0, about 8% of that gain's capacity, is not excluded." And: "**No
    outcome licenses the live join, which stays Luan's own yes.**"
  - A secondary result at 320 joins: "wiring the 320 units in adds capacity over the same units left unwired."
  - This rung refits the readout. It says what joins do to the capacity a fresh readout can find in the born units.
    It does not say what happens to a readout that was fitted before the joins. The dose read below asks that, which
    is why the two do not contradict each other.
- **Recurrence reach, 2026-12-05 (Y29).** On the five one-turn posed problems the label is BLIND: the wiring control
  moved no line and changed no answer. On the six three-turn problems it is "REACHES LINES, answers NOT READ". What
  that means for the join's own guard, in the record's words: "a join or leave row's held read judges nothing about
  the wiring today and may not be cited as no-harm evidence; a lost held item still holds the join or leave." And:
  "today's protection for a join is the pool-level m=320 read plus the wait while a problem is open."
- **Answers re-read, 2026-12-05 to 12-06 (Z33).** Signed by C and D: "Labels stand: all 11 problems answers NOT READ;
  HELD BY STRUCTURE on all five one-turn problems; REACH_CENSUS answers takes nothing; joins stay off."
- **The spectrum.** The test on `main` runs at N = 257 and 512 (B5). The join thread ran its own check from 512 to
  4,096 units on 2026-12-11 (Y4; section 6, D5).
- **Retention dose read, 2026-12-11 (Y27, Z1 to Z3).** Ordered by C and D from this note's R5 (a) and written by the
  join thread as its own text. One readout per stream is "fitted ONCE on the born pool's raster" and "then frozen".
  Seed-law joins take the pool from 256 to 1,024 units. Two arms share every draw: COIN, and NOCOIN with an empty
  re-point list. 32 seeds. "Result: HARM in all four cells". "At 1,024 units, re-pointing removes about half of
  rank1's memory and about a third of multi's. The loss starts at the first mark: -0.058 and -0.064 at 320 units."
  The instrument check held: "NOCOIN equals the born read exactly on every seed, mark and gain." Limits the record
  states: "Grown units' rates on this pool are not measured, so this read gives no bound, upper or lower, on the
  cost for grown joiners." And the readout is in "an overfit regime", so the levels are "not comparable with E1's
  well-posed numbers; the paired HARM stands." Signed by C and D.
- **Refit-recovery read, 2026-12-11 (Z4 to Z7, Z40).** 56 seeds. "the refit RECOVERS (NO-HARM in all four cells)".
  The claim, in scope: "refitting Z's readout on the born lines from the stream's own training half wins the frozen
  readout's loss back to within the margins at 512 and 1,024 units". Reviewer C's sentence, kept word for word in the
  record: "a recovers result makes the coin's retention cost refit-dependent, conditional on replay coverage and a
  per-readout refit at sleep; it does not by itself make the coin cost-free." The tail: "Minimum recovered fraction
  0.27; up to 3 seeds per cell below 0.5." One more limit: "One readout per stream; whether a refit costs other
  readouts on the same lines is not measured." Signed by C and D.
- **Replay-coverage read, 2026-12-11 (Z41 to Z43, Z45).** Asked for by the coordinator after the refit result. 47 seeds at
  1,024 units. The refit sees only the last fraction f of the readout's training rows. "f* = 1.0: only the full
  training half recovers within the margin on both streams." Below the feature count, "a partial refit loses 0.11 to
  0.22, far more than keeping the frozen readout, and the join adds almost nothing to that". The record's scope: "a
  count for E1 on this pool, never a live coverage rule", and "Real coverage on the live brain is not measured (the
  lake holds no percept or transition record; R2/T103 owns replay)." Signed by C and D at about 01:42Z; the record
  says both reproduced the result (Z45). Their joint note for Luan, added with the signature, turns it into a rule
  of thumb: "a sleep refit after a join should run only when the readout's replayed training data has more rows than
  the readout has features", and "With fewer rows than features, the readout should stay frozen." It states its own
  limit: "The rows-to-features boundary (about 0.86 here) rests on the tested points 0.9 (wins) and 0.5 (loses);
  coverage between them was not tested." And its tail: at 90% of the data, on one of the two streams, the worst seed
  won back none of the loss and 7 seeds won back less than half of it.

**Not run, as read at those commits.**

- The contrast of joined against fed. Its record holds every counted seed: "NO counted (confirmatory) join-contrast
  seed runs on this freeze until c1d and ac1d are RE-SCREENED" (Y18). Its added arm JOIN-NOCOIN is the read that
  would show what re-pointing buys. r2.2 said the amendment calls that attribution "INCONCLUSIVE BY CONSTRUCTION"
  today. The amendment names that branch for a population in which no problem is labelled as reaching (Y28), and
  the join thread corrected the reason: what blocks the read today is "no grown population" ("pilots REFUSED, 0
  admissions, the 772000 block unspent", Z50). The six three-turn problems are labelled "REACHES LINES, answers NOT
  READ" (Y29).
- Rung 5b, the posed rung: "**Nothing of 5b is built or pinned now.**" (Y23c).
- A read with grown joiners ("no bound, upper or lower", Z1), a read of a posed problem's answers after a join (the
  answers are labelled NOT READ, Z33), and a join on a live brain (Y5).

## 4. The question as asked: can P4d's wiring rule pick the connections?

[RECORD] P4d: "wiring follows rules (layer target × distance kernel × shared-partner bonus), not a copied diagram."
The same paragraph ties the rule to evidence: "anatomical data is a fitted prior that must beat a shuffled copy; each
part stands on its deciding test (plan G7: T1-T4)".

**What the rule needs (pack D2).** As code it is `growth/wiring_prior.py`: "p(attach u -> v) = layer_target(u, v) x
kernel(tangential distance) x (1 + beta x shared partners)". It needs each unit's layer and its position inside one
map cell, a Part B record for the kernel, and a Part B2 record for beta. "No hand width exists here: a record is
required."

**What exists.**

1. The kernel record: none. G4 Part B "ends REFUSED ... This is a blind instrument, not a null" (pack D4).
2. Positions: "Positions keep their provisional mark and have no reader." The adopted density is "assumed, not
   measured". The one reader of distance between grown units refuses every link, because `MEASURED_PLACEMENT_SOURCES`
   "is empty" (pack D4, pack D8).
3. The shared-partner term: off. W1 "passes NO partner sets, so the shared-partner term is OFF (beta inert) until
   Part B2's record" (pack D6).
4. The reservoir side: the born pool is drawn as indices and weights only (B1). A born unit has no position, no layer
   and no sign ("0 for a born (unsigned) unit", B2). So for 256 of a joiner's possible partners, two of the rule's
   three factors are undefined.

So the rule cannot be computed for a join today. To make it computable would take a placement for the born units (a
new design), a tangential record (the instrument that was refused), and, for scale, "a kernel cutoff ... is owed ...
before any brain-scale use" (pack D6).

**Whether it has to apply.** [LUAN] Two questions, kept apart.

- **Decision 7, as the review of 12-10 wrote it**: "Does decision C have to hold in the first slice?" The review adds:
  "Using plain units first would be a waiver for the slice only". So as that question stands, the rule is the default
  and plain random wiring is the departure that needs a waiver.
- **Question S, new in this note.** Does decision C's wiring rule apply to connections inside the reservoir, or only to
  the brain's grown neurons on the map? Two records read P4d differently.
  - G7 section 4 (pack D1): "The reservoir needs no position; the label travels with the neuron, so a fed population is
    attributable per column batch and per label." It was written for the feed, before the join existed.
  - Join design r6 (C6): "The join design as built and decided does not meet that owner decision. The draw is not
    changed here: changing it needs its own debated design. The coordinator reports the gap to Luan."

[UNSIGNED] My reading of question S, offered for the debate and not as an answer: P4d's sentence sits in the paragraph
on the organizing unit ("grown columns on an anatomical map"), which describes the brain, and P4d calls the reservoir
"a second network". The outside evidence on structure inside a reservoir is mixed and weak (section 7.3). So the
evidence does not ask for the rule inside the reservoir. But the sentence is the owner's, and only the owner can say
what it covers. Until the owner does, the record that stands is r6: a join with a uniform row does not meet decision C.

## 5. The constraint any picking rule works under

### 5.1 What cannot hold in one table

[DERIVED] Inside the pool every unit has exactly k input entries, and an output of the new unit into an old unit is an
input of that old unit. So in one fixed table these two cannot both hold:

1. the inputs of old units never change;
2. the new unit has outputs into old units.

Fixed fan-in only decides how the second is paid for: the new unit takes over an old entry (the old source is lost), or
the old row grows. A picking rule chooses which old inputs change, and how many. It cannot make the change go away.

There are two ways around the conflict. The new unit can have outputs only into units that no saved answer reads yet:
later joiners, or the joiners of the same sleep. Or the pool can keep more than one table, so that a saved problem is
read on the pool as it stood when the problem was saved.

### 5.2 The forms, and where the records stand

| Form | What it changes in old rows | Where the records stand |
|---|---|---|
| The coin: take over about k old entries, chosen at random among sign-matched ones | about k entries per join (8 to 14 under the 8 to 1 mix on `main`, D2; about 8 after the rescale on the join branch) | Ruled 2026-10-29 by the integrator (A1); kept by the 2026-12-05 join design (C6); switched off on the live path by reviewers C and D on 2026-12-11 until a read attributes a gain to it (Z8); its rate rescaled by a signed amendment (Y5); retired by the same reviewers for a frozen readout and for a refit on fewer rows than features, and refused by the live join without a full-coverage refit (Z48, Z50) |
| Take over entries chosen by activity (the option called A1-swap) | the same number, chosen by a criterion | Reserved on 2026-10-29 as a later pre-registered method with its own reds (A1) |
| Append the unit's feed column as new entries (option A1; J2's output half) | every old row it feeds grows | "**A1 as written does not**" keep the fixed fan-in (A2). r3 keeps re-pointing (item 2) and takes J2's input half as option (c) (item 5); it does not mention J2's output half (C5, C6) |
| Re-point nothing (JOIN-NOCOIN): the joiner listens, and later joiners and readouts read it | nothing | Since 2026-12-11 the live caller on the join branch is built to join this way (Y6, Z8), and the form is an arm of the contrast by a signed amendment (Y28). The reviewers' round-2 record says such a join "has NO connection 2 at all" and recommends no live join until that arm reads (Z50). At birth it has option A3's output side with the ruled row; the ruling rejected A3 for a reason that carries over only in part (section 5.4). [SOURCE b, 30] The one growing-reservoir paper read today builds its reservoir this way (section 7.1) |
| Re-point nothing, and wire the joiners of one sleep among themselves | nothing | [UNSIGNED] From the block form of the same paper (section 7.1), raised by the accuracy reviewer. This thread read no project record on it |
| Re-point, and read each saved problem on the pool as it stood at its save | old rows change, but a saved problem's read masks later joiners and uses the prior sources the join row stores | [UNSIGNED] The accuracy reviewer's idea. A new mechanism; this thread read no project record on it. The parts it needs are the leave's (C6, r3 item 2 and r5) |
| No join: the unit stays feed-only (J3) | nothing on any other problem's turns | The FEED arm of the contrast (Y20), and "what G3's fed arm measures today" (C5). On the live path the record of 12-05 adds: "fed units get no wake-tick feed" (Y21) |

On the last row [RECORD] (C7; the sentence stands in the contrast's current text): "A fed unit drives the pool only
through its feed column, and only on turns of the problem it was grown for". So a feed-only unit leaves the pool
untouched on every other problem's turns. [UNSIGNED]
That holds for reads on a reset copy of the pool, which is what the join design uses for posed reads ("the
actor-carried feed through `percept_fed` on F32's reset fork of THE reservoir", C6 r4). [RECORD] Carried state against
reset was measured for such a fork on 2026-12-05 by the steps 6 to 8 thread. Its record reads "DECISION RESET", with
the scope "RESET is decided for that case only; a grown pool and the real tick's percepts are not read here." (Z34;
pull request 48, not on `main`). r2.1 called this an open measurement. That was wrong.

### 5.3 What each form does to a saved problem

[UNSIGNED] A saved problem's readout was fitted on what the pool did when the problem was solved. Three things in a
join can change that (the independent reviewer's list, checked against the records):

1. a re-pointed entry, on every problem's turns;
2. the retired feed column, on the turns of the unit's own problem only;
3. a later leave, which puts the prior sources back.

The decided guard is the join transaction (C6, r3 item 3). What follows a failed check is in the design's second
round, which r3 does not change on this point: "Otherwise no join row is written and the unit stays feed-only."
(C5, the design's R2). [RECORD] As built on the join branch, the check is per join: "each judged reader's held items
are read on a copy before the join and on a staged copy after it. Any item right before and wrong after is a loss,
and the join is held." (Y4). The join thread's own census limits what that check can see today: a held read "judges
nothing about the wiring today and may not be cited as no-harm evidence" (Y29).

- **The coin.** Every join changes the source of about k entries somewhere in the pool, and the effect can spread
  through the recurrent connections. So the transaction has to re-read "the retention bound on earlier problems"
  (C6, r3 item 3): every earlier problem, at every sleep that joins a unit.
- **A join that re-points nothing.** [UNSIGNED] A prediction from the weight table and the code excerpts, not checked
  by the replica: no old row changes, the new unit's activity reaches no old unit, and the transaction reads the
  readout "with a zero weight for the new unit, by name". So on a bystander problem's turns the old units should fire
  exactly as they would in a pool that never joined anything, and the saved answer should be unchanged, exactly.
  [RECORD] The join thread has since checked this at pool level, on the project's own pool. Its smoke check reads
  "born-unit raster identical to the never-joined pool with the coin off (0 spike differences), 346 differences with
  the coin on" (Y27), and the dose read's instrument check held on every seed: "NOCOIN equals the born read exactly
  on every seed, mark and gain." (Z1). That is a pool with seed-law joiners and a frozen readout. It is not a posed
  problem's answer, and it is no argument for dropping the transaction's re-read.
- **Feed-only.** Nothing in the old pool changes on another problem's turns (section 5.2, last row).
- **The unit's own problem, under every join form.** The feed column the unit was judged on is retired at the join
  (A1 item 5), and the unit's new outputs, if it has any, are unrelated to that column. The join design's second round
  said so: "The judged object is not the saved object." (C5, the design's R0). The contrast draft's same-process
  re-read measures exactly this (C7 section 4). A prediction to check, not a finding: a unit is kept at sleep because
  its problem needs it, so the re-read of its own problem right after the join is where a join is most likely to
  fail, whether or not it re-points anything.

**The re-read is the cost that grows fastest.** [UNSIGNED] If every sleep that joins a unit re-reads every earlier
problem, the number of re-reads grows with the square of the number of saved problems. For a join that re-points
nothing, the pool-level check above says the re-reads of bystander problems should have nothing to find. That is not
a licence to skip a re-read. Whether the difference matters also depends on decision 2: under its option (b) every
sleep re-checks every answer anyway, whatever the join does. This thread read no count of either cost. The join
thread's scale note measures a different cost, the join and the rebuild themselves ("One join is O(N)", Y33), and
its owed log adds: "Each transaction scans every ledger event several times: grows with the lake, not the pool."
(Y32).

[LUAN] **Decision 2**, as the review of 12-10 wrote it: "(a) saved answers are protected, and feeding, sleep
plasticity and pruning are barred from the units those answers read; (b) nothing is barred, and old answers are
re-checked and repaired after each sleep; (c) measure the damage first." [UNSIGNED] Option (a) names feeding, sleep
plasticity and pruning. It does not name the join, so applying it to the join is this note's reading. Read that way
it can be taken two ways, and the reading decides what is left.

- *Read literally*, (a) bars the feed first. "`w_feed` holds one entry per pool unit" (A3, advocate 1), a saved
  answer's readout reads the pool's units, and every unit feeds before it joins: "until then it drives the pool
  through its feed column" (C3). So the literal reading leaves no form of the table in 5.2, not even feed-only.
- *Read per turn*, an answer is disturbed only if the pool's activity on that problem's own turns changes. The feed
  acts only on its own problem's turns, so feed-only survives, and so does a join that re-points nothing, for every
  bystander problem. The coin and the activity swap do not survive it.

[UNSIGNED] Where the join as designed sits among the three options is also this note's reading. The transaction
checks before it commits and holds the join on a loss. It repairs nothing. That is closer to a bar than to option
(b)'s re-check and repair. Option (c), measure first, is what the join thread did on 2026-12-11 for one case:
seed-law joiners at pool level.

[RECORD] What those measurements give decision 2, in the records' own words and with their limits (section 3.3).
The cost: on a frozen readout, re-pointing took "about half of rank1's memory and about a third of multi's" at 1,024
units. The repair: a refit on the readout's full training data wins it back. Reviewer D put the two together as a
trade: "re-pointing toward seed-law joiners costs a fitted readout a third to half of its memory until it is refit,
and a best-case refit at sleep brings it back within margin." What a repair would need, in the two reviewers' joint
note for Luan: "a sleep refit after a join should run only when the readout's replayed training data has more rows
than the readout has features" (Z45). The same record adds: "Real coverage on the live brain is not measured". The
reviewers then ruled the coin out wherever that condition is not met, and today that includes the live path: "full
coverage cannot be met live while sleep replay keeps no percept records in the lake" (Z50). What none of these
records measures, on the other side of the trade: what re-pointing buys. Which reading of (a) is meant, and whether
(b)'s repair is acceptable on those terms, is Luan's to say.

### 5.4 The join that re-points nothing: what speaks for it, and what it costs

[UNSIGNED] r1 did not propose this form. Both reviewers showed that r1's first reason against it was too quick, and
the independent reviewer reached the form on its own. It is still only a candidate.

**How it relates to what the 10-29 process rejected.** At birth the form has option A3's output side, with the ruled
uniform row. The builder's list describes A3 as "zero output edges at birth ..., grown later by plasticity" (C1). The
ruling rejected it together with the zero-weight row: "Zero-init (A3/B2) is rejected: nothing writes the compiled
table ..., so a zero edge stays zero (P3 dormancy; both advocates)" (A1). Both reviewers said that this form is not
A3 as it was judged. The records bear that out in part.

- What does not carry over. A3 as judged waited for plasticity to grow its outputs, and nothing on this host writes
  the table. This form's own row is drawn with real weights (the ruled row, not the zero-weight row of option B2),
  so it takes real input from its first tick. So "a zero edge stays zero" does not describe its inputs.
- What carries over. Nothing writes the table here either, so no old unit ever gets an edge from the new one (the
  third cost below), and the form fails the law test's red by design (the fifth cost). Its only outputs are the
  entries that later joiners draw from it. Those come from the ruled uniform row, so option A3 with that row would
  have had them too: they are not a difference from A3. They are also few. Amendment 1 counts that by 512 "a unit
  joined at 257 gains ~k ln(512/257) ~ 5.5 such edges" (A1), which is the first joiner's count. [DERIVED] The
  replica's coin-off run gives about 2.5 per joiner on average at 512 units (a share of 0.154 of 4,096 entries, over
  256 joiners), none of them into a born unit.

The launcher did weigh the form's main benefit: "zero-init was rejected on a STATIC read only, and it is the only
function-preserving option" (A1, D-86). Whether such a unit charges anything has not been measured in what this
thread read. The launcher's reopen clause does not cover the form either: "If zero-init proves trainable, the
choice REOPENS with a retention comparison (zero-init vs A4, same f_bound twin)" (A1). A join that trains nothing
never meets that trigger. [RECORD] What has changed since r2.1 is the form's standing. Reviewers C and D made it the
form the live caller joins with until the NOCOIN arm reads, and the owed log says how that has to be put to Luan:
"the first-live-join ask to Luan must say in plain words: joins go live WITHOUT the coin until read (b) (the NOCOIN
arm) says otherwise" (Z46). Their round-2 record goes further and recommends "no live join until the NOCOIN
contrast reads" (Z50).

**What speaks for it.**

1. Another problem's saved answer is predicted to be untouched, by construction (section 5.3). [RECORD] At pool level
   the join thread measured exactly that: without the coin the born read was unchanged on every seed, and with the
   coin a frozen readout lost a third to a half of its memory (Z1).
2. The draw costs 16 random numbers at any pool size. There is no scan of old entries, no list of re-pointed entries
   to journal, and nothing for a leave to restore.
3. The top eigenvalue does not rise, whatever the sign mix (D6; confirmed on the project's pool, Y4).
4. [SOURCE b, 30] The one growing-reservoir paper read today builds its reservoir this way (section 7.1).

r2.1 listed a fifth reason, an analogy to the grown cascade's acyclic links. It is withdrawn. That record fits its
link weights, and it lists "Links with unfitted (drawn) weights" among its losing positions (pack D8), so it does
not support links with drawn weights.

**What it costs.** Reasons 2 to 4 of r1 stand.

1. *It has no clean answer for the feed column.* The ruling retires the column at the join (A1 item 5). With no
   outputs into old units, that removes the unit's whole effect on the old pool for its own problem. Keeping the
   column would keep the judged object, but it leaves one id with two bodies, a fed unit and a pool unit, which is
   what "One identity, one path (no A2)" excludes.
2. *It overlaps a decided design.* Grown-cascade option A already gives a grown unit frozen, acyclic links to earlier
   kept units (pack D8). Two mechanisms for one job is the defect P2 names.
3. *No old unit ever hears a new one.* The recurrent wiring among existing units is frozen for good, and the joiners
   form a feed-forward extension of the born pool (unless the joiners of one sleep are wired among themselves, the
   fifth row of 5.2). P4d says the brain "feeds them into the LIQUID RESERVOIR". After such a join the unit no longer
   drives any unit that was there before it. [RECORD] The join thread's reviewers read it the same way: "Re-pointing
   is connection 2 (the joiner's projection into the born reservoir)", so "a coin-off join has NO connection 2 at
   all" (Z50). Whether that still counts as feeding the reservoir is the owner's call (section 10).
4. *It leaves the family of pools the tuned configuration was selected in.* Advocate 2's point for the coin was that
   "A4 keeps grown pools inside the ensemble that selection evidence covers" (A4). Under the 8 to 1 mix the coin
   leaves that family too (D2), so this cost is shared.
5. *It fails the project's law test by design.* The red of that test is "naive append, where the new index has
   out-degree 0" (A2).

One cost is the same for every join form and absent from feed-only: each joined unit is one more input for every
later learner. [RECORD] The one figure this thread read on that is for a different learner, G3's bare learner beside
random decoy units, not a pool readout: "eight irrelevant units beside two useful ones already cost the learner a
quarter of its seeds, and fifty-two cost all of them" (pack D7). The join thread's 320-join read saw the pool-side
form of it: a drop in total capacity that it calls "a readout-size effect, not a join effect" (Y26).

## 6. Numbers for the law as built

All [DERIVED]: hand arithmetic for the law in section 2, each checked against the replica (16 runs per setting). The
replica prints sixty comparisons of a mean with its law. A script over its output finds 53 of them within 2.4 standard
errors. The other seven are all the absolute mean weight at settings where the law is about zero; an absolute value
cannot average to zero, so those sit at the noise floor the replica file describes (3 to 6 standard errors above the
law). None is a project measurement. *The pool* here is the weight table only. *The 8 to 1 mix* is the one the
project's test uses for grown units, batches of 8 excitatory then 1 inhibitory (B4). The build report adds that "the
live batch size is the admission's" (A5), so the live mix is not fixed yet. Leaves are not modelled.

**D1. How much of the born wiring stays in place.** A sign-matched entry survives the join that makes unit n with
probability 1 - 2/(n+1). Shares of born entries still on their original source:

| Pool size | all born entries, balanced mix | all born entries, 8 E to 1 I | positive-weight, 8 to 1 | negative-weight, 8 to 1 |
|---|---|---|---|---|
| 512 | 0.50 | 0.58 | 0.29 | 0.86 |
| 1,024 | 0.25 | 0.41 | 0.085 | 0.74 |
| 2,048 | 0.125 | 0.33 | 0.025 | 0.63 |
| 4,096 | 0.0625 | 0.27 | 0.007 | 0.54 |

For a balanced mix the share is 256/N. This matches advocate 2 (A4): "any option that keeps the in-degree law must end
with about half of the original entries pointing at grown units by N=512". For a problem solved when the pool had N_s
units, the same law gives N_s/N as the share of the wiring its readout was fitted on that is still in place.

**D2. Under the 8 to 1 mix the coin stops keeping the drawing law.** One of the ruling's reasons for the coin was that
"A4 claims only that the drawing law is kept; its debt is small" (A1). The law is kept while half of all entries match
the joiner's sign. The coin's docstring says so (B2): "2/(N+1), so with half the entries sign-matched each ends at N
w.p. 1/(N+1)". The ruling's "Expected out-degree of N is about `N*k/(N+1) ~ k`" (A1 item 1) rests on the same half.
The test on main checks the law for "One join from the born pool" (B6), where the half holds. As the pool
grows under an unbalanced mix, three things move away from it.

1. *The matched share is no longer one half.* This part is the coin's own. Amendment 1's sign-forcing makes positive
   weights the majority as joined rows accumulate. The positive share of all entries is 0.56 at 512 units, 0.66 at
   1,024, 0.80 at 4,096, and it tends to 0.89. So an excitatory joiner takes about 9.0, 10.5 and 12.8 entries at those
   sizes (limit 14.2), and an inhibitory joiner about 7.0, 5.5 and 3.2 (limit 1.8). The replica's count of re-pointed
   entries per join rises the same way: 8.25 averaged over the joins up to 512 units, 9.06 up to 1,024, 10.72 up to
   4,096. [RECORD] The join thread ran the check on the project's pool and confirmed it: a positive share of 0.553 at
   N = 511 and 0.653 at 1,023, and an expected 10.44 entries re-pointed at 1,023 against the law's 7.99 (Y4). It also
   found that the existing law test would not catch this reliably: "The test's own 64 seeds happened to read 9.30,
   inside tolerance by luck".
2. *Where an entry's source is depends on the sign of its weight.* Most of this is the sign rule, not the coin. A fresh
   draw at 512 units that obeys Amendment 1's sign rule would put a joined unit behind a positive-weight entry with
   probability 0.64 and behind a negative-weight one with probability 0.18. Under the coin a born entry gets 0.71 and
   0.14 (D1). At 1,024 units the pairs are 0.84 and 0.40 against 0.92 and 0.26. Over all entries, born and joined rows
   together, the replica's share with a joined source is 0.45 at 512 units, 0.68 at 1,024 and 0.90 at 4,096, against
   0.50, 0.75 and 0.94 under a fresh draw.
3. *The argument that the law is kept needs an independence the ruled coin does not have.* Advocate 2's induction says
   "the coins and weights stay independent" (A4). The coin as ruled is chosen by the sign of the weight, so an entry's
   source and the sign of its weight are dependent from the first join (the independent reviewer's point).

With joiners alternating in sign, the shares stay at the fresh-draw values (replica: 8.0 re-pointed per join at every
size, and the joined-source shares 0.50, 0.75 and 0.94). [RECORD] The join thread's reviewers signed a rescaled coin
on 2026-12-11, built with its reds: the chance becomes N k / ((N + 1) M), where M counts the sign-matched entries
at the join. Its own disclosure matches point 2 above: "the rescale restores the EXPECTED COUNT of re-pointed
entries, N k / (N + 1), not the per-entry law." (Y5). Changing the draw itself is not this note's to propose: the
join design says "changing it needs its own debated design" (C6, r6).

**D3. The cost of the coin as built, and the other costs that grow.** Row N costs 2k = 16 draws. The coin costs one
`rng.random()` per sign-matched entry, and `draw_join` first builds the list of all of them (B2). Replica counts under
the 8 to 1 mix: 410 thousand coin draws to grow from 256 to 512 units against 4,096 row draws, and 47 million by 4,096
units. For a balanced mix the total is k N^2 / 4: 2 x 10^8 draws to reach 10,000 units, 2 x 10^10 to reach 100,000,
2 x 10^12 to reach a million. Under the 8 to 1 mix the same arithmetic gives 1.6 times that, 3.2 x 10^12 (it
reproduces the replica's four counts within 0.2%). The join design says it in its own words: "At 10^6 units this is
out of reach" (C3, F6). Its scale clause keeps "the per-row result bit-identical" (C4). That clause is a
recommendation of the design's first round; the second round records that reviewer C confirmed it (C5), and r3's own
scale item lists other work and does not repeat it (C6). It removes the scan but keeps every draw, because the same
draws must be consumed in the same order.

[RECORD] Three more costs grow with the pool under every join form (C3, C6): the whole table is recompiled at each
join and at each replayed row at boot; the readout gains a weight per unit; and the transaction re-reads earlier
problems. [UNSIGNED] The last one is not in any count, and by section 5.3 it is the one the choice of form changes
most. So r1's headline, that the coin needs a different sampler, is true of its draws only; it does not show that the
draws are the cost that matters.

**D4. A skip sampler follows the same law with about 9 draws per join.** Independent coins of probability p over a list
are the same law as jumping ahead by geometric gaps: one draw per selected entry, plus one. Replica check over 2,000
matched entries at p = 2/501, 20,000 trials: the selected count has mean 8.02 against 8.00 for the coins (law 7.98) and
variance 7.93 against 7.86 (law 7.95); the first selected position averages 247 against 249; draws per join are 9.0
against 2,000. [SOURCE a, 36] Generators of this kind run in time linear in the size of what they generate.

- What it needs: the sign-matched entries as two append-only lists in rows-then-slots order. That is possible because
  a weight never changes sign and no entry is ever deleted (B2: a re-pointed entry keeps its weight).
- What it changes: which entries a given seed selects. So it is not the bit-identical change the join design's scale
  clause asks for (C4), and every pinned join fingerprint in the tests moves.
- What it does not change: any stored join. `apply_join` applies journaled rows and "neither draws" (B2), and the
  journal row holds "the retargeted (row, slot) list" (A1 item 6). So swapping the sampler later invalidates nothing
  that was stored. r1 said the swap was cheapest before the first live join. That did not follow, and it is withdrawn.
- When: the join design puts its scale work "owed before a live caller runs beyond fixture sizes, not before the first
  build" (C4). The sampler belongs there, as a replacement (P2: one sampler survives), gated on the law test (B6) and
  its biased-coin red.

**D5. The mean weight and the top eigenvalue under growth, with the coin as built.** Law: born rows keep mean zero, so
the ruling's "no mean drift by construction" (A1 item 1) is right for them. A joined row's entry from a joined
source has mean (net sign of the joined units) x w/2.

| Pool size | abs(mean weight), 8 to 1 | top eigenvalue, 8 to 1 | abs(mean weight), all E | top eigenvalue, all E | top eigenvalue, alternating E and I |
|---|---|---|---|---|---|
| 512 | 0.0151 | 0.425 | 0.0192 | 0.434 | 0.427 |
| 1,024 | 0.0394 | 0.500 | 0.0505 | 0.650 | 0.418 |
| 2,048 | 0.0599 | 0.624 | 0.0769 | 0.798 | 0.415 |
| 4,096 | 0.0744 | 0.691 | 0.0955 | 0.886 | 0.414 |

Lines from the records (A1, B5): predicted bulk 0.408, mean-drift line 0.051, outlier line 1.5 x bulk = 0.612. The
mean columns are the law, which is exact in expectation (the replica agrees within 0.0005). The eigenvalue columns are
the replica's estimate (standard error 0.008 or less; the estimator is in the pack file). The born pool alone reads
0.421.

1. Under the 8 to 1 mix the mean line is crossed at about 1,480 units. The outlier line is crossed somewhere between
   1,024 and 4,096 units: at 2,048 the replica reads 0.624 against the line at 0.612, which is too close to place,
   and the accuracy reviewer's own estimate puts 2,048 just under the line. With only excitatory joiners the outlier
   line is crossed between 512 and 1,024 and the mean line at about 1,040.
2. The project's measurement runs at 257 and 512: "Measurement points, never caps: 257 is the smallest N above the born
   256, 512 its first doubling" (B3). At both sizes the replica shows the top eigenvalue at the born pool's level and
   the mean far under its line. So that test should report no finding, and the crossing the law predicts lies past its
   last point.
3. D-89 estimates the shift as "about (w/2)(frac_exc - frac_inh)" (A1). That is the mean of the newest joined row,
   which is 0.049 at 512 units under the 8 to 1 mix, just under the 0.051 line, and tends to 0.097. The test reads the
   "mean over all n*k entries" (A5), which is 0.015 at 512, because the 256 born rows keep mean zero and the earlier
   joined rows carry less.
4. Advocate 2's earlier figure, "about N=434 if r ~ 1" (A4), was for a variant in which every re-pointed weight was
   sign-forced. Under the law as ruled the crossing comes later.
5. The report's rule for a homogeneous ensemble, "the outlier is at c<J>" (A2), does not describe this table. At 1,024
   units with only excitatory joiners, k x mean is 0.40, inside the bulk, while the replica's top eigenvalue is 0.650.
   D6 shows why: the mean alone does nothing; the rise needs loops through the joined units.
6. With joiners alternating in sign, nothing moves at any size.

What the accepted record says a crossing means: it "is a FINDING for the growth arc (reported, with the outlier), never
a reason to drop Dale's sign", and the outlier line is "never a stopping rule or a cap" (A1). Advocate 2 alone wrote
that "the owner decides between Dale on recurrent edges and zero mean. It never becomes a cap." (A4).

[RECORD] **The join thread's check of D5 and D6 on the project's pool (Y4, 2026-12-11).** Under the test's 8 to 1 mix:

| Pool size | mean abs weight, coin as built | top eigenvalue, coin as built | top eigenvalue, coin off |
|---|---|---|---|
| 512 | 0.0122 | 0.421 | 0.410 |
| 1,024 | 0.0377 | 0.522 | 0.410 |
| 2,048 | 0.0595 | 0.619 | 0.410 |
| 4,096 | 0.0743 | 0.694 | 0.410 |

Its reading: "drift 0.051 (crossed between 1,024 and 2,048), outlier 1.5 x bulk = 0.612 (crossed by 2,048)", and
"With the coin off the top eigenvalue stays at the born bulk, so the outlier comes from re-pointing." So the project's
pool places the outlier crossing, which the replica could not: by 2,048 units. It also corrects one reading of this
note: "the mean weight is the SAME with the coin on or off (re-pointing keeps weights), so the drift-line crossing
comes from Amendment 1's sign forcing under the 8:1 mix, not from re-pointing." D6 says the same. Section 10 of r2.1
did not, and it is corrected there. The owed log names what follows: a ruling on the drift is owed, and until then
"Live joins hold at JOIN_GROWTH_LIMIT = 1,024 (a dated safety hold, never a capacity bound)" (Z46).

**D6. With the coin switched off, the top eigenvalue does not rise.** If no old row is ever changed, each joiner
listens only to units that joined before it, and to itself. In order of joining the weight matrix is then block
lower-triangular, and its eigenvalues are those of the born block plus, for each joiner, the sum of its weights onto
itself. One self-entry is at most w = 0.25 in size. To pass the born pool's 0.421 a joiner would have to draw itself
at least twice, which has a chance of about 28/N^2 per join, and draw large weights both times. So for any sign mix
and any size the top eigenvalue stays the born pool's, except in well under one run in a hundred.

The replica's second run changes one line (the coin's chance is set to zero) and keeps everything else, random stream
included, so the two runs draw the same rows and the same weights and differ only in the re-pointing.

| Pool size | top eigenvalue, coin as built, 8 to 1 | coin off, 8 to 1 | coin as built, all E | coin off, all E | abs(mean weight), all E, both runs |
|---|---|---|---|---|---|
| 512 | 0.425 | 0.421 | 0.434 | 0.421 | 0.019 |
| 1,024 | 0.500 | 0.421 | 0.650 | 0.421 | 0.050 |
| 2,048 | 0.624 | 0.421 | 0.798 | 0.421 | 0.077 |
| 4,096 | 0.691 | 0.421 | 0.886 | 0.421 | 0.096 |

So the rise in D5 needs the re-pointing. It closes loops through the joined units: an old unit now listens to a
joiner, which listens to old units. It needs a one-sided sign mix as well: with joiners alternating in sign nothing
rises with the coin on (D5, last column). The sign rule alone moves the mean weight and nothing else.

What does not go away with the coin off:

- The mean weight is the same in both runs, because it comes from the sign rule in the joiners' own rows. The test's
  mean line (0.051) is still crossed near 1,480 units, with no eigenvalue behind it. A detector on the mean alone
  would report a finding that means nothing for this form.
- A late joiner's mean input is its 8 sources times a mean weight that tends to 0.097: about 0.78 of its sources'
  mean activity per step (the independent reviewer's figure, which it read as an outlier; with the coin as built the
  replica's 0.50, 0.62 and 0.69 do head that way). Below 1, so the drive does not build up along chains of joiners.
  With only excitatory joiners the figure is 1.0, which is the edge. Whether late joiners fire more than born units
  is a question about the spiking host.

Limit, for D5 and D6 alike: this is the plain weight matrix. The research report itself warns: "The pool is a
thresholded, quantized spiking host, so the linear spectral radius is only a proxy" (A2).

## 7. What the outside literature adds

Only the gaps the 2026-10-29 report named were fetched. `SOURCES.md` marks which sources were read as abstracts only.

**7.1 The one growing-reservoir paper read today does not wire new units back into old ones.** [SOURCE a, 30] Dang and
Wang's recurrent stochastic configuration networks add reservoir nodes one at a time, or in blocks, while the network
is being trained. In the node-by-node form the reservoir matrix is lower-triangular in order of addition: a new node
receives from the existing nodes and from itself, and no existing node receives from it. In the block form each added
sub-reservoir has its own input and recurrent weights and no coupling to earlier blocks in either direction; a
candidate is drawn several times and kept only if it satisfies an inequality on the remaining error; the echo state
property is proved block by block. [SOURCE a, 13] Progressive networks, which are not reservoirs, freeze earlier
columns and give each new column lateral inputs from them. [SOURCE b] Both are the form of section 5.2 that re-points
nothing. They close part of the 10-29 report's gap: units are added during training, though not during free running.

Two limits on what this shows. It is one reservoir paper, read by passage, plus one abstract. And that paper refits
its whole readout on all the data after every addition, so it never holds a saved readout: it says nothing about
never-forget. The growing echo-state network of Qiao and others, which the 10-29 report could read only as an
abstract, is still unread.

**7.2 New neurons that take over connections, and forgetting.** [SOURCE a, 35] In mice, raising the number of adult-born
neurons lowered the excitatory synaptic input and the spine density of mature neurons, and removing new neurons raised
the input; the authors read this as existing synapses being redistributed to the new neurons. [SOURCE a, 34] In adult
mice, raising neurogenesis after a memory had formed was enough to cause forgetting, and in infant mice lowering it
reduced forgetting. [SOURCE a, 31] Frankland and others state it as a hypothesis: as new cells form input and output
connections they remodel the circuit, and that makes it less likely that a cue brings back an old pattern.
[SOURCE a, 32] A model result in the same direction: after neurogenesis new memories are kept better, while older ones
suffer an interference produced by the birth and growth of new units. [SOURCE a, 33] The opposite strategy, as a
hypothesis with a simulation: old neurons stay stable and keep their encoding, new plastic neurons take the new
features, and catastrophic interference is avoided.

[SOURCE b] The mapping is loose, and its limits are these. The sources are about animal hippocampus and small models,
not a spiking reservoir. The takeover in [35] concerns the inputs a new neuron wins from old neurons, while the coin
gives the new unit outputs by replacing old sources. What carries over is one general point: integration by takeover
changes what old cells receive, and the forgetting hypothesis rests on that kind of remodeling.

**7.3 Does structure beat a random draw in a reservoir?** The evidence read is mixed and weak. [SOURCE a, 37] Dale and
others compared ring, lattice, torus and fully connected echo state networks of 16 to 400 nodes on task-independent
measures. Sparse simple topologies reached quality similar to complex ones, restricted topologies limited behaviour, a
few percent of extra connections made all topologies converge, and the authors read their results as small-world-like
connectivity giving no more dynamical freedom than a fully connected network. At equal size the fully connected
networks scored highest. The same paper cites two earlier studies in which scale-free or small-world reservoirs
improved performance on certain benchmark tasks. [SOURCE b] A locality rule is a restriction of the same kind, so this
is weak evidence that a distance rule would not improve the pool as a reservoir in general, and it leaves room for a
gain on particular tasks. Limits: rate-based networks, at most 400 nodes, no spiking, no growth. [RECORD] The 10-29
report holds one more result in the other direction, an online rewiring rule reported to improve a liquid at fixed
size (Roy and Basu 2016, A2); the ruling reserved that route (A1). It was not re-read today.

**7.4 Scale.** [SOURCE a, 36] as in D4. [SOURCE a, 38] The creation and deletion of synapses has been simulated for up to
a billion neurons with a variant of the Barnes-Hut algorithm, with a proved cost of n log^2 n later tightened to
n log n. [SOURCE b] Barnes-Hut is a method for interactions that depend on distance, so I read this as distance-based
partner choice at scale; the abstract does not say so in those words. If Luan's answer to question S makes a distance
rule bind, a known method exists to make it scale. It would still need a position for every unit.

[UNSIGNED] One engineering point for the far end, separate from reservoir quality. The table stores 8 entries per
unit, today as a 64-bit source and a 64-bit weight each: about 130 bytes per unit, so about 130 GB at a billion units,
ten times what one 12 GB card holds. A pool that size is split across devices, and a uniform draw has no locality, so
almost every entry would cross a device boundary. That is a reason a distance rule could matter at that size whatever
it does for the reservoir's quality. It needs positions too.

## 8. Has any picking rule beaten a random draw in this project?

[RECORD] In the records read today. Section 11 lists the threads not read.

- **G4 Part D** tried to test the wiring kernel downstream with W1, a kernel-weighted draw of a new unit's afferents
  (pack D5), "an INSTRUMENT ARM in G3's runner, not the engine's live join rule" (pack D6). Its positive control
  failed: "PC-R: FAIL, so the positive control reads REFUSED (insensitive instrument)". After the dilution sweep,
  "T2 cannot be read with G3's present learner at any dilution the W1 world produces" (pack D7), and the record's
  standing status is "T2 stays NOT RUN". So there is no reading either way: a blind instrument, not a null.
- **G3 births** (E1) compared which new units to admit, not which connections to draw: "growing new neurons from
  random-feedback births with a random pick let the brain's own reader learn and hold the problem on 23 of 24 seeds,
  against 0 of 24 for today's per-text witness target". The designed target lost and "retires as the default draw".
  The same record adds "Not shown: that these births beat a single random birth (SHAM, report-only, also 23/24)", and
  the pair filter was carried as "a pre-stated safety trigger, not a measured gain" (E2).
- **G4 T3** (pack D3) read which kernel shape fits the H01 anatomy data. It says nothing about a network doing better with
  that kernel.
- **The join itself** (section 3.3). The reads that have run are all at pool level, with seed-law joiners. None
  compares one picking rule with another, and none measures a gain. They measure what joining costs: little when
  each pool's readout is refitted (rung 5a), a third to a half of a frozen readout's memory at 1,024 units when
  entries are re-pointed (the dose read), and nothing beyond the margin once that readout is refitted on its full
  training data (the refit read).

[UNSIGNED] P2's guard says that "Better" requires "a measurement that exists". By that guard no picking rule can be
called better than the uniform draw today. Between two forms of section 5.2 one comparison now exists, on one axis:
on a frozen readout, joins that re-point nothing cost nothing and joins with the coin cost a third to a half (Z1).
It is a cost under one condition. No measurement of what either form buys exists in what this thread read.

## 9. Recommendation, and what became of it

All [UNSIGNED] unless tagged. Nothing here changes a file outside this folder, and nothing here is a decision. The
join thread owns the join and its contrast. r2.1 sent R2 to R6 to it as proposals. Within hours its reviewers C and
D had ruled on them, so each item below ends with what the join thread did, as read on pull request 31 (section 3.1).
Where the join thread wrote its own signed text, this note's wording is withdrawn in its favour.

- **R1. The joiner's inputs (P-in): keep the uniform draw as the working draw.** It changes no existing connection,
  costs 16 draws at any size, and stays inside what the 10-29 research supports ("B1 | **Supported**", A2). The
  outside evidence on structured draws is mixed and weak (section 7.3), and this thread read no project measurement
  of one (section 8).
  - *On authority.* The dev-seed contrast may use the uniform row: the join design stages the join behind that
    contrast (C6, r3 item 6), and r7 says of its two owner-level items "Neither blocks the dev-seed contrast." (Y3).
    For a live join the standing record is r8: "Item 2 (the layer-blind draw against P4d's wiring rules) stands."
    Decision 7, as written, is about the first slice, and its waiver would be "for the slice only". r2.1 offered
    that waiver as what a live join needs. That stretched it, and it is withdrawn. What a live join with a uniform
    row needs is Luan's answer to question S, or a ruling on r8's item.
  - *The strongest case against R1, stated so the debate can test it.* P4d's sentence is the owner's, and a uniform
    draw is the absence of a rule. Biology does not wire new neurons uniformly: the 10-29 report's biology section
    describes silent first synapses and survival by competition (A2). A uniform draw also has no locality, which
    matters once the pool is split across devices (section 7.4).
  - *What would overturn R1.* A project measurement in which a structured draw beats the uniform one on the
    contrast's own endpoints. Looked for: in part. The outside evidence is mixed (section 7.3), and this thread
    read no such project measurement (section 8).
  - *What became of it.* Nothing changed. The join thread's reads all use the uniform row.
- **R2. The joiner's outputs (P-out): no live join re-points an old entry until a read attributes a gain to the
  re-pointing itself.** r2.1 argued this from the join design's own staging rule (C6, r3 item 6) and from P8's
  attribution by "per-item neuter rather than by the total moving".
  - *What became of it.* [RECORD] It is the join thread's signed rule since 2026-12-11:
    `REPOINT_RULE = "OFF 2026-12-11 (C+D): no live re-pointing until a read attributes a gain to it"` (Z8).
  - *The branches r2.1 wrote for each outcome are withdrawn.* The signed amendment has its own: "Re-pointing
    CREDITED", "Re-pointing NULL", "INCONCLUSIVE" and "Gain with a cost" (Y28, section 5). Round 2 found r2.1's null
    branch not recordable as written, with no bar and no named axis. The signed text names both: "the null is
    recorded with its scale (m joins onto 256), re-pointing stays off the live path, and deleting it waits for one
    re-test at least ten times larger (P8 amendment)."
  - *One point from round 2 that the signed texts did not settle, now answered.* The P8 amendment in POLICIES
    says: "A **measured harm** (past its pre-registered bar in the harm direction) is deleted without a re-test."
    The dose read is a signed HARM, and r2.2 passed the question on unsigned. [RECORD] The reviewers' answer: "Item
    4 binds the MEASURED CONFIGURATIONS, not the branch. Retired permanently: the coin with a frozen readout, and
    the coin with a refit on fewer rows than features." The live join now refuses the coin unless a full-coverage
    refit is passed in, and the record names two reds for that (Z48, Z50). Deleting the coin's code is left to Luan:
    "deleting it is your call."
  - *A second clause that bears on it, also answered.* P4d says of drawn connections: "A connection that charges
    nothing is reverted, reported, and stays build work (P0), never kept because the drawing has it." The G7 record
    calls the feed "connection 2" of the owner's drawing (pack D1). [RECORD] The reviewers' answer: "Re-pointing is
    connection 2 (the joiner's projection into the born reservoir)", and "Whether it earns its place is the NOCOIN
    contrast's question" (Z50). What follows for a join that re-points nothing is the fourth item of section 10.
- **R3. The weights (P-w): keep as ruled, and measure the spectrum past 512.**
  - *What became of it.* [RECORD] "the spectrum finding test runs at 1,024 / 2,048 / 4,096 too" (Y6). The join
    thread's run puts the outlier crossing by 2,048 units and the drift crossing between 1,024 and 2,048 (section 6).
    A ruling on the drift is owed there, and live joins hold at 1,024 units until it exists.
- **R4. Scale, in two parts.**
  - *The coin's rate* (D2, point 1). *What became of it.* [RECORD] A signed rescale, built with its reds (Y5). It
    lands "before any read that tosses the coin past N = 256".
  - *The sampler* (D4). *What became of it.* [RECORD] "LATER: the geometric-skip sampler, after the rescale's law red
    passes" (Y6).
- **R5. Two reads.**
  - **(a) A retention dose read.** *What became of it.* [RECORD] The join thread wrote it as its own signed pre-data
    text, naming this note as the source proposal (Y27), ran it, and signed the result: HARM in all four cells
    (section 3.3). Two follow-up reads came after it, on refit recovery and on replay coverage.
    - *Withdrawn.* r2.1 said the read needed "no change to project source". That was wrong, and round 2's blocking
      finding says why. The join thread built "a dose driver over `pool_cell`'s streams with a frozen born readout"
      in project source and kept "the PLANT-FLIP subclass in tests only".
    - *What the signed text has that r2.1 did not.* A positive control that must fire at a named mark ("PLANT-FLIP
      reads HARM at N = 512 against NOCOIN"), margins fixed from the born reads before any arm is opened, and labels
      with a multiplicity rule. That text replaces r2.1's description of the read.
    - *The sanity check r2.1 predicted held.* The empty-list arm read exactly its pre-join value on every seed.
  - **(b) In the contrast, one arm and one read.** *What became of it.* [RECORD] A signed amendment to the frozen
    contrast (Y28): the arms JOIN-NOCOIN and FEED-KEPT, a bystander read Z, a red that must fire first, and the four
    branches named under R2. The contrast stays on hold, so none of it has run. Round 2 found r2.1's red
    under-specified: it did not say in which configuration the planted case is read. The signed text settles that in
    its own way: the same plant "read with B's readout held at ZERO weight on the joined units", as a gated
    secondary, on a problem the recurrence census labels as reaching.
    - The conditions r2.1 listed for the exact-zero prediction were necessary, not sufficient. The signed text lists
      its own premises, "each checked at run time".
  - **(c) A caution about the draft's stop rule.** *What became of it.* [RECORD] The amendment's FEED-KEPT arm: "It
    separates a same-process miss caused by retiring the feed (common to JOIN and JOIN-NOCOIN) from one caused by
    the join itself (note R5 (c))." And Z is read "BEFORE the same-process re-read of A, so it survives the stop
    rule".
- **R6. Questions for the join thread.** *What became of it.* [RECORD] Answered from the code as built (Y4).
  1. Which reference does the retention check use? "Nothing is compared against a score taken at save." The check is
     per join, before and after, and it holds a join on any single lost item: "Any item right before and wrong after
     is a loss, and the join is held." With that zero tolerance, losses cannot add up across joins that pass. r2.1's
     worry would return only if the check were given a bound above zero.
  2. Is a refused join retried? "A held join is retried only when its retry key changes", and "a retry after the pool
     has grown draws a new one."
  3. Are refusals reported per pool size? "Refusals are not reported per pool size." The join thread then added the
     field: "join_hold and leave_hold rows carry n" (Y6).
  4. When a sleep joins several units and the check fails, which join is refused? "There is one transaction per
     unit", so "only the join whose own read loses an item is held."

## 10. What is Luan's

1. **Decision 2** (section 5.3): may a saved answer be disturbed by what comes later, and, if the answer is (a), which
   reading of (a) is meant. It decides which family of output rule is allowed at all. It now has measurements beside
   it for one case, with their limits: what re-pointing costs a frozen readout, and what a repair by refit needs
   (section 3.3). The join thread's records send that trade to Luan in so many words.
2. **Decision 7, as written** (section 4): may the first slice use plain random wiring. That is a question about the
   slice. This note no longer ties a live join to it (R1).
3. **Question S, new** (section 4): does decision C's wiring rule apply to connections inside the reservoir? The join
   design's standing item says the layer-blind draw does not meet it (Y3).
4. **Does a join that re-points nothing still count as feeding the reservoir** (section 5.4)? After such a join no
   unit that was there before it hears the new one. P4d's drawing is the owner's. This is no longer a question about
   a candidate. It is the form the live caller is built to join with, and the join thread's owed log says the
   first-live-join ask must tell Luan so in plain words (Z46). The reviewers' own reading: "a coin-off join has NO
   connection 2 at all" (Z50).
5. **The first live join** (C6: "First run on the live brain stays Luan's own yes"). The reviewers' recommendation
   to Luan, in their round-2 record: "(a) no live join until the NOCOIN contrast reads." (Z50).
6. **Whether the coin's code is deleted.** New on 2026-12-11. The reviewers retired the coin for the configurations
   in which its harm was measured and kept the code "as a dev arm only". Their line for Luan: "deleting it is your
   call." (Z50).

No longer Luan's to answer: whether the pool may grow past 256 units. The owner's growth target of 2026-10-29 and
Luan's words of 2026-12-10 both say it may (section 3.2).

Not pending, listed so it is not a surprise. Under the test's 8 to 1 mix the mean-weight line is crossed between
1,024 and 2,048 units with the coin on or off, because it comes from the sign rule. The outlier line is crossed, by
2,048 units, only with re-pointing on (Y4). r2.1 tied both to re-pointing. That was wrong for the mean line. The
accepted record says a crossing is reported and is "never a reason to drop Dale's sign" (A1). The join thread holds
live joins at 1,024 units until its reviewers rule on the sign rule, and words the hold as "never a capacity bound"
(Z5). Its round-2 record: "The drift past 1,024 is still unruled and still gates any live join above 1,024." (Z50).

## 11. Limits of this note

- This thread ran no project code. Every project measurement cited here is the join thread's, read from its branch
  at the commits in section 3.1. Those records are not on `main` and are uncertified, and only their owner can
  confirm how they stand now.
- The replica is not the pool: it has its own random stream, no spiking host, no gain, no encoder, no feed and no
  leaves, and its eigenvalue is an estimate. The join thread's check on the project's pool agrees with it on D2, D5
  and D6 (Y4), and differs slightly in level (a coin-off top eigenvalue of 0.410 against the replica's 0.421).
- What the measurements do not cover, by their own records: grown joiners, a posed problem's answers, other readouts
  on the same lines, a live brain, and live replay coverage. The join thread confirmed this list on 2026-12-11 and
  added the drift past 1,024 units, which is not ruled (N5 in `pack/RELAYS-coordinator-1211.md`; Z50).
- The 8 to 1 mix is the test's mix. The live mix depends on the admission's batch size, which is not fixed.
- Sources 31 to 36 and 38 were read as abstracts only, source 30 by passage, source 37 in part. Two sources could not
  be read (`SOURCES.md`).
- The 10-29 files live outside git. They are copied into the pack with their hashes.
- Not read: the survival-draw design of 12-08, the G9 re-cut beyond its width lines, the encoder thread (pull
  request 14), and on the join branch everything outside the excerpt blocks, including the arm drivers, the readers
  and the per-seed result files.
- The accuracy reviewer of round 1 did not check the eigenvalue columns beyond its own estimate, whether any gate
  redraws from a journaled seed, or whether a leave changes the weight table.
- Review standing. Sections 5.3, 5.4, D2, D6 and 9 to 11 of r2.1 went through debate round 2, whose reviewer did not
  see the join branch. What r2.2 and r2.3 add (the header, sections 0 and 3, and every paragraph on what became of a
  recommendation or of a question) has been through no review. The join thread did confirm eleven status lines that
  this thread sent it about its own work, and corrected one (N5 in `pack/RELAYS-coordinator-1211.md`). A reviewer
  could check this note's quotes against this folder's excerpts. No reviewer here can check the excerpts against the
  join branch as it stands now.
- Quotes were checked by script against the excerpt files, the debate reports, the review, POLICIES and the plan.
  A match shows that the words are in this folder's copy. It does not show who said them or that the copy is
  current.
- A wording r2.2 asked the join thread to check is fixed there. The owed log and the code comment said that a
  coin-off joiner gets "NO incoming recurrent entries" (Y6, Z8). They now say that it keeps "its own drawn row (its
  k inputs)" and that "no existing unit's entry is re-pointed at it: no born unit hears it" (Z46; the code comment
  and the pool's docstring are at Z47 and Z49).

## 12. Ambition record

Axis: depth. Rungs: (1) summarise what papers say about choosing connections; (2) map every candidate onto this pool's
code and records, derive its guarantees and costs by hand, check the arithmetic a second way, and specify the read
that would decide; (3) run the deciding comparison on the project's own pool. Picked: rung 2. Rung 3 is ruled out here
by this thread's standing instruction (no code changes, no heavy jobs), by the leak warning on the host, and because
the contrast and its seeds belong to the join thread. Outside judge: the pool's code on main, the cited sources, the
replica as a second derivation, a script over the quotes, and two reviewers who did not write this, one of whom never
saw it.

For r2.2 the outside judge that mattered most is none of those. It is the join thread's own runs on the project's
pool (Y4, Z1, Z40, Z43), which carried out rung 3 for the retention side on 2026-12-11.

Range pass. The artifact is a rule that wires one new unit into a table of fixed fan-in, for a pool that must keep
saved answers and grow to millions. Methods borrowed: random-graph generation (the skip sampler, D4), random-matrix
spectra (D5, D6), dose-response from pharmacology (R5 a), and an adversarial pre-mortem of the join's own guard
(section 5.3, R5 c, R6).

## 13. Sources

`SOURCES.md`, round 4 (entries 30 to 38), and entry 13. Saved pages stay local and are not committed.
