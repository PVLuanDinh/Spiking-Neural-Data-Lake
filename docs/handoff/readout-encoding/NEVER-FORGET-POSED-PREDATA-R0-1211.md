# Never-forget on posed problems: pre-data text r0 for the judged read (2026-12-11)

Owner: T131 thread. Status: **FROZEN 2026-12-11 (r0 with A and B's merged folds, relayed by the coordinator 10:09Z; both reviewers freeze
on these folds, no further round). Nothing built, nothing run, no seed claimed.**
Finding and dev evidence: NEVER-FORGET-POSED-STACK-1211.md, sections 1-6. The arm set merges A's and B's positions as
the coordinator relayed them (Dec 11 09:58Z).

## 1. Learner, procedure, pairs

- **Learner:** `taught_problems.canonical_incumbent(seed)` (9 response neurons, rank code, n_in 52). Each arm replaces
  only `unit.stack`.
- **P1 set (fixed before data, per seed and per arm):** every posed problem (all 11) that the arm's learner, fresh, solves
  to `STABLE` within 40 epochs. A seed with an empty P1 set under an arm gives that arm no opportunity on that seed, and
  this is reported.
- **Pair run:** teach P1 to `STABLE` (cap 40 epochs). Then teach P2 for 40 epochs of its teach split (the **P2 phase**).
  At every P2 epoch end, read P1's validation split and P2's validation split.
  - **P1 lost:** P1 is not `solved` at any P2 epoch-end read.
  - **P2 learned:** P2 reaches `STABLE` within the P2 phase.
- **Label conditions:** **shared** means P2 is taught as built (GOAL/GREET). **New** means P2's labels are mapped
  GREET to INTEROCEPT and GOAL to MEMORY. The two are read separately everywhere.
- **Self-teach sham:** P1's own teach stream continued for the same number of events as the median P2 phase on that
  seed. It is a pair run with P2 := P1.
- **Clean and correction pairs:** the exclusion rule of §6.3 in the finding note. It is computed from the generators
  before teaching and written into the run's first row. Correction pairs are reported in their own table and never
  counted.

## 2. Arms

All candidates run **with Decision 2's backstop ON**, and the refusal count is reported. Each candidate also runs with
the backstop OFF, report-only.

| arm | stack | role |
|---|---|---|
| ANCHOR-DEF | live default `PlasticityRuleStack(n, seed)` | anchor (expected: loses on shared) |
| ANCHOR-NONE | `stack = None` | anchor (expected: loses on new) |
| C1 | `PlasticityRuleStack(n, seed, ei=False, homeostatic=False)`: no E/I trim, no base homeostatic scaling; keeps short-term gain, intrinsic plasticity, metaplastic gate, consolidation | **reference only** |
| C2 | full default stack, with the E/I trim and the base scaling made **share-weighted** (§3) | candidate |
| C1+C2 | E/I trim removed; base scaling share-weighted (§3); the rest as default | candidate |
| C3 | new labels get their own input lines | **OWED: not built here** (§4) |
| C2+C3 | | **OWED: not built here** (§4) |

The anchors run with the backstop OFF, because they are the finding. A backstop-ON ANCHOR-DEF runs as a report row, so
that the refusal count of the live stack itself is known.

## 3. C2's "share", defined before any data

For a deposit on neuron i, let w be the row before the R-STDP update, and δ the update the learner actually added this
step (the local delta plus any NACA correction, so w + δ = the row passed to `stabilize`). A multiplicative stabilizer
(the base `_HomeostaticScaling`, or `_EIBalance`) would return f · (w + δ), elementwise, with a scalar f in (0, 1].

For line j, the deposit share is:

  s_j = |δ_j| / (|w_j| + |δ_j|),  with s_j := 1 when |w_j| + |δ_j| = 0.

The share-weighted stabilizer returns, per line:

  w'_j = (w_j + δ_j) · (1 − (1 − f) · s_j).

So a line whose weight is all this deposit's (s = 1) is scaled exactly as today. A line the deposit barely moved
(s ≈ 0) is left almost as it was. f is computed exactly as today, from the same drive.
- **Order:** the base scaling's f is applied first. The E/I trim's f is then computed from the share-weighted row, with
  s_j unchanged.
- **Consolidation and the metaplastic gate:** unchanged.

Reds owed with the build:
- s = 1 everywhere reproduces today's stabilizer byte-for-byte.
- δ = 0 leaves the row unchanged.
- f = 1 is the identity.

## 4. C3 and C2+C3: owed, with the reason

C3 ("new labels get their own lines") needs input lines added to a label neuron when a new label is taught. On this
learner that is the growth path, which is not built here:
- T131's growth row g1. Its block 50090-50109 has run on Luan's PC and is not yet read.
- G3's grown-unit path into the chat learner (`chat_grown_drives` / `chat_grown_deposit`).

Building C3 in this row would duplicate one of those two. **C3 and C2+C3 are recorded as owed.** They join this
pre-data text by a dated amendment once g1 is read and signed, before any C3 seed.

## 5. Decision 2's backstop (operational form, for A and B to confirm)

- **Saved answers:** P1's validation-split answers at the moment P1 reached `STABLE`.
- **Each teaching event:** apply the event to a deep copy of the learner, then read every saved answer on the copy.
  - If any answer differs, the event is **refused**: the live learner is not changed, and the refusal is counted.
  - Otherwise the copy becomes the live learner.

**F1 (RULED by A and B):** the backstop checks the same split that bar (i) reads, so with the backstop ON bar (i)
holds by construction. Two claims are therefore made:
- **System claim (backstop ON):** a candidate passes on (i), (i'), (ii) and (iii) (section 6), with the refusal count
  beside them. (i') reads P1's `future` split and counts only P1s solved there at the start of the P2 phase.
- **Mechanism claim (backstop OFF):** bar (i) is judged on the OFF variant, with its own seed bound, **for wording
  only**. "C2's stabilizer keeps P1 without the backstop" may be written only if OFF passes. Otherwise the wording is
  "zero loss held by the backstop, with N refusals per pair".

**Backstop scale line (named, not a fail):** each event costs one copy of the learner plus a read of every saved
answer. That is O(saved problems) per event, which grows without bound against the millions-scale target. The
result states this line beside the refusal count.

## 6. Bars (co-primary; each reported with its opportunity count n)

- **(i) Zero solved P1 lost**, over clean pairs. Read separately for **shared** and **new** labels. n = clean
  (P1, P2) pairs in the arm across seeds. **Answering a never-taught label counts as a loss** under (i) and (i').
- **(i') Zero P1 lost on P1's `future` split** (backstop-ON system claim). Counted only for P1s solved on `future` at
  the start of the P2 phase. Same conditions and n reporting as (i).
- **(ii) P2 still learned.** Every clean pair whose P2 the ANCHOR-NONE learner learns (on that seed, after the same P1)
  is still learned under the candidate, to `STABLE` within the P2 phase. n = those pairs.
  - **Report-only:** P2 epochs-to-stable under the candidate, against a fresh learner of the same arm on the same seed
    (median ratio and IQR).
  - **Scale line 7x: chosen; named in the result, not a fail** (confirmed by A and B). ANCHOR-DEF's ratio is reported
    beside each candidate's.
- **(iii) The self-teach sham keeps P1** under the candidate (zero lost). n = P1s across seeds.
- **Report-only, drive bound:** for each arm and each P2 epoch, max|w| over all rows and the row drive on P1's probes,
  against the band (w_max 4.0, the consolidation bound). Any breach is named in the result.
- **Report-only, P1 sets:** each arm's P1 set per seed, and the paired subset common to all arms, with bars (i) and
  (ii) also read on that paired subset.

A candidate **passes** (system claim) if (i), (i'), (ii) and (iii) all hold with the backstop ON. The claim states:
- the loss-rate bound at 95% with its unit;
- the platform;
- "posed problems the incumbent solves today".

It never says "never forgets".

## 7. Seeds and sizing

- **Unit:** the seed. A seed "loses" under an arm if any counted opportunity on it loses. Bar (ii) is read per seed
  too (a seed fails (ii) if any counted P2 is not learned).
- **Bounds per condition:** the seed bound is given separately for shared and new labels, and separately for the
  backstop-OFF mechanism read.
- **Bound:** with zero losing seeds out of S, the one-sided 95% Clopper-Pearson upper bound on the per-seed loss rate is
  1 − 0.05^(1/S). This is B's sizing rule.
  - At **S = 24**, the bound is about **12%**, and the claim states it.
  - S = 8 gives about 31%, which is the minimum the coordinator set.
- **Proposed: 24 fresh seeds**, claimed on the SEEDS.md board by the coordinator after the freeze. Never 8000 or 8900.
  No seed number is proposed here.
- **Where it runs:** Luan's PC under HEAVY-RUN.lock, per the standing long-run choice.
  - **Rough cost:** about 300 pair runs per seed. Backstop-ON runs cost about 40 s each, the others about 4 s. That is
    about 1.5-2 h per seed on one process, about 10 h for 24 seeds at 4 processes.
  - A timing check on exposed seed 8000 pins the cost before the block. It reads no bar.

## 8. Order

1. A and B freeze this text (done 2026-12-11, folds above).
2. Build C2 and C1+C2 (share-weighted stabilizers, behind a stack flag, off by default) with the reds of §3, plus the
   backstop and the driver with its own pin. A and B review the build.
3. Timing check on 8000. Then the coordinator claims the block, and the block runs on the PC.
4. One read, then the result note goes to the coordinator for A and B first. Nothing goes to Luan before they sign.

Nothing in this row changes the live stack. A live change ships only as a reviewed recommendation at a restart, with a
verified backup first, and is reported to Luan after.

## Amendment 1 (dated 2026-12-11, before any block seed; A and B's merged positions, relayed by the coordinator 10:19Z)

**Why:** as frozen, bar (ii) was close to vacuous. A backstop that refuses every P2 event would pass it.
**Disclosure (B):** this amendment is informed by the exposed seed 8000's timing pairs (timing-8000/README.md: no
timed P2 reached STABLE, ANCHOR-NONE included). Seed 8000 is not in the block.

1. **Bar (ii) reference (B), replaces section 6's (ii).** P2 reaches `STABLE` within the P2 phase wherever a fresh
   learner of the **same arm** on the same seed does (the fresh learner's cap is the P2-phase cap). n = all counted
   clean pairs whose P2 the fresh learner of that arm learns, read per condition and per seed (about 48 per condition
   over 24 seeds, bounding the per-seed failure rate near 6%).
2. **P2 phase cap (B).** The P2 phase is 160 epochs (4 x 40), and the fresh learner's P2 cap is 160 too. The P1 set
   still uses 40 epochs. Re-timed on 8000 (timing-8000-a1/).
3. **Vacuity rule (A).** If (ii)'s n is below **8 per condition across all seeds** (a chosen number), (ii) reads **NOT
   MEASURABLE**. The candidate then cannot pass, and its result reads **"kept P1, learning not shown"**.
4. **New co-primary (ii') (A): graded learning, paired against ANCHOR-NONE** on the same (seed, P1, P2, condition).
   - The gain is P2's validation accuracy at the end of the P2 phase minus at its start, per condition.
   - d = candidate gain minus ANCHOR-NONE gain. Pairs with d = 0 are ties and are dropped.
   - On the m differing pairs, k = the number with d < -0.1 (the margin 0.1 is chosen).
   - Exact one-sided sign test: p = P(X >= k), X ~ Bin(m, 1/2). (ii') **fails at p <= .05**.
5. **If ANCHOR-NONE itself fails (ii) (B)**, meaning a losing seed and not NOT MEASURABLE, the result reports **"P1
   blocks P2 on this learner"** as a finding. No candidate may then claim zero loss with learning; at most it may
   claim "zero loss, P2 not learned".
6. **Report-only (A):** the refusal share of P2 events per arm. A share of 0.9 or more is named in the result.
7. **Red (A), built:** a planted all-refusing backstop (`PLANT-REFUSE-ALL`, not a block arm). On real rows (seed 8000,
   ac1d <-> i.S0C0, both conditions), (ii') fails and (ii) reads NOT MEASURABLE or fails
   (tests/test_never_forget_share_stack.py).
8. **Future src/ build (A and B):** before C2 moves into src/, δ is defined at the deposit site (not as "row in
   minus the row last returned"), with its own red.

The system claim now passes on (i), (i'), (ii) and (ii') per condition, plus (iii), with the refusal count and share
beside them.

### Amendment 1, dated line (2026-12-11, before any block row is read; A and B, relayed 10:37Z)

The (ii') sign test takes B's form; A conceded. d = candidate gain minus ANCHOR-NONE gain.
- Pairs with |d| <= 0.1 are ties and drop out. m = #(|d| > 0.1); k = #(d < -0.1).
- (ii') fails when P(X >= k) <= .05, with X ~ Bin(m, 1/2).

This replaces item 4's "d = 0 ties". Item 5 stands as built: it fires only on a real ANCHOR-NONE losing seed, not
on NOT MEASURABLE. Reds:
- 10 pairs at d = -0.05 plus 2 at d = -0.2 give m = 2, k = 2, p = 0.25: no fail.
- 5 pairs at d = -0.2 plus any within-margin pairs fail at p = 1/32.
- The planted all-refusing backstop still fails.

### Amendment 1, dated line 2 (2026-12-11, before any block row is read; A and B's final joint form, relayed 10:39Z)

**This line supersedes dated line 1 above (the band-drop form, 08d8b762).** A's and B's messages had crossed. Their
final joint form for (ii') is A's shifted test:
- d = candidate gain minus ANCHOR-NONE gain, and d' = d + 0.1.
- Exact ties (d' = 0) drop out. The tie test uses exact rational arithmetic over item counts, never a float compare.
- m = #(d' != 0) and k = #(d' < 0).
- Fail when P(X >= k) <= .05, with X ~ Bin(m, 1/2).
- #(d < 0) is reported beside the verdict.

Reds:
- 10 pairs at -0.2 plus 2 at 0 give m = 12, k = 10, p = 79/4096: FAILS.
- 5 pairs at -0.2 alone give p = 1/32: FAILS.
- 5 pairs at -0.2 plus 10 at 0 do NOT fail, with #(d < 0) = 5 reported. This is the known dilution case, kept
  visible.
- An exact tie at d = -0.1 drops out.
- The planted all-refusing backstop still fails.

The 10 x (-0.05) + 2 x (-0.2) red of line 1 is removed.

### Amendment 1, dated line 3 (2026-12-11, before any block row is read; A and B merged, relayed 10:42Z)

(ii') excludes pairs that start already solved. This rests on the shifted test of dated line 2.
1. **Exclusion (B's both-arms rule):** a (seed, P1, P2) pair is excluded from (ii') only if P2 is solved on its
   validation split (accuracy 1) at the start of the P2 phase in **both** ANCHOR-NONE and the candidate. A candidate
   therefore cannot make a pair drop out. A pair solved at the start in only one arm is kept, listed and disclosed.
2. **Reporting:** the excluded pairs and their count are printed per cell. On an excluded pair, if the candidate's P2
   accuracy falls at any P2 epoch-end read, the pair is named in the result (A). That is still forgetting, even though
   (ii') cannot score it.
3. **Floors:** (ii') reads NOT MEASURABLE, never PASS, if fewer than 8 pairs per condition remain (A's floor), or if
   m < 5 in a cell (B: p <= .05 is then unreachable). A NOT MEASURABLE (ii') means the candidate cannot pass, and the
   result reads "kept P1, learning not shown".
4. **Reds:**
   - After exclusion, the all-refusing plant fails on the shared cell when m >= 5, and reads NOT MEASURABLE when
     m < 5. On real seed-8000 rows, the i.S0C0 -> ac1d shared pair is excluded.
   - A pair solved at the start in both arms is excluded.
   - A pair solved at the start in only one arm is kept.
