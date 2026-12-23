# Forcing rule, fourth and last gate: bar-sized plant, pre-data r1 (Dec 11)

Drafted on C+D's joint terms of 07:46Z. **C and D confirmed r0 (457363df) at 07:47Z subject to three
merged changes, folded here as r1 (sections 2, 4, 5 and 6).** δ* is frozen with the sizing sha
(section 2) before any gate seed is claimed; that freeze is r2 of this file and changes nothing else.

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
- **Thresholds.** 2x the fixed slack: rank1 at gain 1.0 at least .10; multi at gain 0.1 at least .05.
  A δ "meets" a stream when the planted overall gap vs the shadows is at or above that stream's
  threshold on **every sizing seed and both candidates**.
- **Multi sensitivity (r1 change 1, defined before data).** Multi is **insensitive** if no grid δ
  meets multi. Otherwise it is **sensitive**.
  - Sensitive: δ* is the smallest δ that meets **both** streams (basis "both").
  - Insensitive: δ* is the smallest δ that meets **rank1** (basis "rank1").
  - If no grid δ meets what the basis needs, gate 4 is not run. That counts as a VOID under the
    last-gate rule (section 6). There is no silent fallback from a sensitive multi to rank1.
- **The arm that moves less sets δ\* (r1 change 2).** PRES's I entries reach 0 sooner (bound w, not
  4w), so its realised shift is smaller at the same δ. "Every candidate" means the weaker arm sets
  δ*. The stronger plant on the other arm is accepted and reported.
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

- On the plant seed, each candidate's δ*-planted pool must FAIL at 1,024 (an overall breach, or a
  band count above c(M)) against that seed's own shadows, on the streams the basis names. Otherwise
  that arm is VOID.
  - Basis "both": the plant must FAIL on **both** streams.
  - Basis "rank1": the plant must FAIL on **rank1** only (r1 change 1, one rule for sizing and VOID).
- **Multi insensitive.** The multi cell stays gated under gate 3's rule (born p90 < 0.95 on every
  seed, whatever BASE does, D's signed r1 fold). Its verdict is reported as **"gate without shown
  teeth on this stream"**, and Luan's report says so.

## 5. Report-only

- **PRES's hub ratio.** The PRES/BASE max-I out-degree ratio per mark (gate 3: 3.66 / 3.73 / 3.69).
  If it rises past 4,096, the choice reopens (as signed).
- Shadow p90 - born p90 per seed, stream and n; born-reference gaps beside every shadow gap.
- Autapses per arm.
- **The realised plant (r1 change 2):** per arm and mark, the mean change in signed-pre entries and
  the clip share, on the sizing seeds (1,024) and on the plant seed's structure at every mark.

## 6. What the last gate leads to (r1 change 3, written before data)

- **PASS** (a candidate passes every mark, sound, not VOID, instrument not VOID): the choice rule
  applies. The chosen amendment goes to C and D, then into Luan's report. A lift is bound to the
  largest passing mark, as recorded in gate 3 section 7. The amendment's effect on the live path
  stays Luan's yes.
- **FAIL:** the limit stays 1,024. The forcing rule closes as **not fixed at this scale**.
- **VOID** (the instrument, the plant, or no δ*): the limit stays 1,024. Luan's report puts gate 3's
  report-only pass beside the VOID. Further work needs a new row, not a gate 5.

## 7. Build

- feed_readout:
  - plant_shift(pre, w, signs, arm, δ, bound), with reds for Dale, the bound, born rows byte-equal,
    and "only joiner signed-pre entries move";
  - gate4_sizing_seed, gate4_delta (section 2's rule, with reds) and gate4_realised.
- force_arm_pool(..., plant=δ) takes a float. x3 (plant=True) stays, so the earlier gates reproduce.
- The gate reading takes plant_streams from the basis.
- Drivers:
  - gate4_size.py (dev seeds, then --pick writes sizing-pick.json with every sizing file's sha256);
  - gate4_read.py (gate 3's layout; refuses to run without a frozen δ*; reads
    forcing-gate4/sizing/sizing-pick.json).
- Order: sizing on the 4 dev seeds; then commit the sizing files and pick, as r2 with δ*, basis and
  shas; then claim the 9 gate seeds and run.
