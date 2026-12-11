# Forcing rule, fourth and last gate: bar-sized plant, pre-data DRAFT r0 (Dec 11)

Drafted on C+D's joint terms of 07:46Z. Not frozen; nothing is built or run before both reviewers
confirm this text.

**Disclosure first.**
- This is the **fourth gate** on this question.
  - Stage 2 FAILed (b70c8440, signed).
  - Gate 2 FAILed (eefabdda, signed).
  - Gate 3 was VOID by rule (ad7a320b, signed 07:46Z): its x3 plant did not fire against the shadow
    reference.
- **Gate 3's values were seen.** They are report-only and inform nothing here. Both candidates passed
  every mark there as run, within -.017 to +.015 of the shadows at 4,096.
- **Only the plant changes, for this reason:** x3 scaling of balanced joiner rows mostly adds
  variance. On 50423 it moved p90 by about .04, below the fixed .05. So the gate could not show that
  it sees a breach of its own size.
- **This is the last gate on this question (pre-committed).** If gate 4 VOIDs or FAILs, the limit
  stays 1,024 and the question goes to a design note, not a fifth gate.

JOIN_GROWTH_LIMIT stays 1,024. Neither amendment is in effect, joins stay off, the coin stays held,
and each live join is Luan's yes.

## 1. Plant (replaces gate 3 section 4's x3)

- **What it does.** For a shift δ (in units of the weight bound w = 0.25), every **signed-pre entry**
  e of every joiner row gets e ← clip(e + δ·w, lo, hi).
  - Signed-pre entries are the entries whose pre is a signed joiner, the joiner's own self-entry
    included. Entries from born (unsigned) pres are untouched.
  - [lo, hi] is the entry's Dale interval inside the arm's bound:
    - E pre: [0, w].
    - I pre: [-4w, 0] under MAG_RMS (amendment A2) and [-w, 0] under PRES.
- **Why this keeps the laws.** Dale and the bound hold by construction. The shift is excitatory and
  is the same rule for both candidates.
- **Reds.**
  - Dale holds on every planted pool.
  - The bound holds on every planted pool.
  - Born rows are byte-equal.
  - The planted pool differs from the unplanted pool only in joiner signed-pre entries.
- **Report-only:** the realised mean shift per arm (after clipping) and the share of entries that
  were clipped.

## 2. Sizing (before any gate seed)

- **Seeds and arms.** 4 fresh dev seeds outside every earlier gate block, claimed by the coordinator.
  Both candidate arms, mark 1,024 only, under the shadow reference exactly as gate 3 (same code).
- **Grid:** δ ∈ {0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.60, 0.80, 1.00}.
- **Rule.** δ* is the smallest δ on the grid for which the planted overall gap vs the shadows is at
  least **2x the fixed slack** on **every sizing seed and both candidates**:
  - rank1 at gain 1.0: at least .10;
  - multi at gain 0.1: at least .05.
- **If the multi cell is insensitive.** That is, no grid δ meets multi .05 on every seed and arm while
  rank1 is met. Then δ* is sized on **rank1 alone**. This is stated in the freeze, before any gate
  seed. The gate's VOID rule still asks the plant to FAIL on both streams (section 4).
- **If no grid δ meets rank1.** Gate 4 is not run. That counts as a VOID under the last-gate rule
  (design note).
- **Freeze.**
  - The sizing file (sizing-*.json, every grid cell) and its sha256 are committed.
  - δ*, its basis (both streams, or rank1 alone) and the plant function's source sha are written into
    this line's frozen r1.
  - Only then are gate seeds claimed.

## 3. Everything else as gate 3 (frozen fd1a4a51 + 07:31Z folds)

- Shadow reference, reds (i)-(v), and two-sample nulls for overall and band cells.
- Dedup, exact c(M_m), cumulative by mark, and the two-phase order guard.
- Multi gated wherever born p90 < 0.95 on every seed.
- BASE must FAIL rank1 at gain 1.0 at one mark or more, else VOID.
- 48487 anchor; fresh seeds, 8 gated + 1 plant; marks, bands, lift_to and the choice rule.

## 4. VOID rule

- On the plant seed, each candidate's δ*-planted pool must FAIL at 1,024 on **both** streams (an
  overall breach, or a band count above c(M)), against that seed's own shadows. Otherwise that arm is
  VOID.
- This holds even when δ* was sized on rank1 alone. C+D's terms ask for both streams, and the line
  keeps that.

## 5. Report-only

- **PRES's hub ratio.** The PRES/BASE max-I out-degree ratio per mark (gate 3: 3.66 / 3.73 / 3.69).
  If it rises past 4,096, the choice reopens (as signed).
- Shadow p90 - born p90 per seed, stream and n; born-reference gaps beside every shadow gap.
- Autapses per arm; the plant's realised shift and clip share.

## 6. Build (after confirm)

- plant_shift(pre, w, signs, arm, δ) in feed_readout, with its reds.
- force_arm_pool(..., plant=δ) takes a float. x3 stays for the earlier gates' reproduction.
- gate4_size.py for the sizing; gate4_read.py on the gate-3 layout with the new plant.
- Sizing runs on the 4 dev seeds; then freeze r1; then the 9 gate seeds.
