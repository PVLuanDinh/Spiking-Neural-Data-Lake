# Plan row DRAFT r1: sleep can only bring back what the 64-entry replay ring still holds (2026-12-21)

Reviewer A routed this never-forget finding to the sleep owner, which is this thread. r1 folds A's read
(CONFIRM) and B's read (CONFIRM WITH CHANGES). Nothing is built yet.

## Finding (two parts; reviewers A+B)

1. Without replay, a rest loses recent learning. On G2's fixture v1, seed 8000, with the original stack,
   the deposits-off rest and the current runner's night both end with B_priv at 0.0.
2. With replay on, sleep replays only the learner's ring. That ring is `_REPLAY_CAP = 64`, the last 64 wake
   interactions, in `readout/interaction_learning.py`; older entries are dropped by
   `del self._replay[:-_REPLAY_CAP]`.
   - On fixture v0, A came back because the ring still held A.
   - On v1, seed 8000, B's long teaching filled the ring. The night reinforced the newer conflicting task,
     and A did not come back under either REM rule (A's reproduction, docs/handoff/G6-REM-RELAX-ROW-1221.md).
   - So old knowledge outside the ring is kept only by the cascade. A fixed 64-interaction ring covers a
     shrinking share of what a growing brain has learned. At Luan's scale (millions of neurons, lifelong
     teaching), this conflicts with never-forget (P4b).

## Step 1: measure first, change nothing

- Census: for each taught task, report how many interactions ago it was last in the ring, and whether any
  ring entry still carries it.
- Planted red: a task pushed out by 64 newer interactions must read "not covered", with the right recency.
- BUILT 2026-12-28 (exploratory, no read): `g6_mask_binding.ring_census` and `home_ring_census`, with the
  planted red and a real scratch brain's own home as tests. No home has been censused yet.
- Runs on scratch homes or copies of a home only. Automatic replay is retired on the live brain. On the live
  brain, the census reads only a copy of the home.

## Step 2: the option (joint pick of A and B: (c), with (b) as its sampling rule; not (a))

- (c) Replay drawn from the durable lake's episodes. The lake keeps every episode, so the window is the
  whole history at no extra memory. The nightly cost is the presentation budget plus index reads.
  Conditions:
  - The sampled episode ids are written into the bout plan, so R2's redo reads the same episodes. Needs a
    redo-exact red.
  - Sampling is a pure function of `rng_seed` and a lake cursor. The lake is opened read-only.
  - A scale line for the per-night read at 10^6 and 10^9 episodes, covering index size, reads per night and
    wall time.
  - Under option 1 the sampler needs a LATEST-ANSWER index (per learner, exact input key -> the lake-order
    latest episode; keyed by tag plus key under option 3), with a red: an input taught twice replays only the
    latest. The index goes in the 10^6 / 10^9 scale line.
  - It waits on journal piece 2 (the journal-out-of-memory reader, PR 22) and an episode index.
  - The sampling rule gets its own prereg.
  - First live use goes on Luan's restart list.
- BUILT 2026-12-28 (exploratory, in memory, wired to no brain): the sampler, `g6_mask_binding.lake_night` and
  `lake_bout`, with the latest-answer red, the exact-redo red and (b)'s task-first rule. Its prereg draft is
  docs/handoff/G6-LAKE-REPLAY-PREREG-DRAFT-1228.md. Not built: the on-disk index and the persistent payload.
- (b) as (c)'s sampling rule: first pick a task, then pick an episode within it. Every taught task gets
  replay share regardless of age. A stratified ring is not built as a second store: at millions of labels it
  becomes a second store per learner.
- (a) Larger fixed ring: NOT chosen. It only moves the horizon, it is a tuned constant, and it copies what
  the lake already stores.
- Owner question ANSWERED. RULING 2026-12-21 15:08Z, Luan's words: "I approve all as recommended", replying to the coordinator's 07:33Z project-chat post of this question. So: option 1, LATEST ANSWER ONLY (per learner, exact input key, lake order; superseded episodes kept in the lake and counted, never deleted). This flips #2565 for corrected inputs: an old answer returning after a rest is a LOST CORRECTION, not retention. The row's read uses the latest-answer branch:
  retention on an old no-conflict task (task D, or B_priv with no B in the ring); on overlap inputs, "latest
  answer kept" is the expected result.

## The row's own read (after step 1 and the design)

- The success test follows Luan's ruling on the conflict question (/mnt/project-files/g6/
  LAKE-REPLAY-CONFLICT-QUESTION-1221.md). Under the recommended (1), latest answer only: on fixture v1 every
  A input was re-taught with B's answer, so lake replay never rehearses A's original answer and "A returns"
  cannot happen by design; that is the correct behaviour, not a failure (reviewer A). So under (1):
  - Retention is tested on an old task with NO later conflicting answer: B_priv pushed out of the ring by C
    (fixture v1+C), or A in a fixture without the overlap.
  - On the overlap inputs, the expected result reported is "latest answer kept".
- Better (reviewer B): a task D taught FIRST on its own inputs and its own row, never conflicted, so it is
  old and outside the ring; read success on D (or B_priv on seeds whose ring holds no B). A and B_shared then
  check the conflict policy itself.
- Success: that old no-conflict task returns after a replay-on night, and the other tasks do not fall by more
  than one code (1/16) on any seed. Never "A returns". The arms are paired. A bout-seed twin is read first, under the same noise-limited labelling
  as docs/handoff/G6-REM-V2-PREREG-DRAFT-1221.md.
- Report B's overlap answer beside A. On v1, every A input conflicts with B on the same input, so "A returns"
  also means B's newer answer on those inputs is lost.
- Uses its own claimed dev seeds.

- DATED CHANGE 2026-12-28 (reviewer A; B's answer pending), before any night is read: for the lake replay read, "do
  not fall by more than one code (1/16) on any seed" becomes "the one-sided 95% bound on the newest task's mean
  loss is under 2 of 16", because one noisy seed should not decide. The number of seeds losing 2 or more is reported.

- PARKED 2026-12-28 (reviewers A+B's rule), after practice only, no counted read. Lake replay brings old lessons back but
  costs the newest one too much, at 56 inputs (four times what the learner holds) and at 14. Endings:
  docs/handoff/G6-LAKE-REPLAY-PREREG-DRAFT-1228.md and docs/handoff/G6-LAKE-REPLAY-PREREG-2-DRAFT-1228.md. Owner: the G6
  thread, 2027-02-28; the sampler is then deleted unless something uses it. There is no third text.

## When the bound bites

Only once staged sleep runs live. The live sleep tick's consolidator, value replay and structural step do not
replay or relax the readout, so today the ring bound limits staged bouts (instruments, R2's persistent bouts)
only.

## Not touched

- The brainstem files.
- The live brain's ring size and replay schedule. Any change there goes on Luan's restart list.

## Evidence from the REM v2 counted read (2026-12-21, docs/handoff/g6-rem-v2-screen-1221/RESULT.md)

On seed 50647 the ring still held old A entries at bout start, and v1's own replay-on night lost B's correction
(A 0 to .4375, B_shared 1.0 to .25; the twin the same way). One seed, but exactly the case the latest-answer
key would remove.
