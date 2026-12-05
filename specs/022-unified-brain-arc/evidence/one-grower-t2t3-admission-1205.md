# One grower T2 + T3: percept admission at adoption (dated record, 2026-12-05; nothing built yet)

Status: DRAFT, for the confirming read of cloud reviewers A and B. Design: docs/handoff/ONE-GROWER-DESIGN-1016.md (PR 21),
rows T2 (Brain-owned ledger) and T3 (labelled, ticketed percept admission). Owner rulings in force: O-B yes (Luan,
2026-12-05 01:19Z, "I approve all as recommended": the Brain-owned grower keeps its growth records in THE lake, with the
design's safeguards; D-716's date moves to 2026-12-31). O-C and D-1 are NOT ruled; T5 is out of scope here.
Unchecked: GAP4's own plan (r11 section 12 steps 5-6, the "grower.py admission body") is not in the repo. It is to be
read when pushed, and this record stops if it contradicts the reading below.

## 1. The reading (reviewer-level call, reviewers A and B, 2026-12-05)

**Grown = entered the active network. Computation inside the fit is not a birth.** `NGSNN.fit` builds candidate rows on a
scratch instance (greedy blocks, then the held-out cut, then `_refit`'s earn-your-place prune). Only the rows the engine
ADOPTS are admitted: labelled by `place_labeled`, gated by `require_admissible`, journaled as birth rows, and installed by
one admission function. This matches G3's "losing candidates are never admitted and never journaled" (amendment
2026-12-05 V3) and the birth invariant of #3423. Admitting per block inside the fit (option A) was refused for three
reasons: it would journal immortal rows for units the same refit discards (P3, and P0's admitted count); it breaks #3423;
and it restructures `fit` against T1's byte-identical percept requirement.

## 2. Guards, each with a red planted BEFORE T3's build commit

1. **One writer.** The admission function is the only code that writes the live model's weight rows (W, b). `fit` runs on
   a scratch NGSNN and returns a candidate; an identity check refuses a `fit` handed the live instance. Static gate rule
   (unit_label_gate): any assignment of grown rows to brain-reachable state outside the named admission function fails.
   Reds: `_refit` adopting `fit`'s model directly; adopting before its prune; one planted assignment elsewhere.
2. **Every active row is a journaled admitted row.** At each adoption and at each restart, every row of the active W
   byte-equals a journaled, unpruned birth row. They are matched by a row digest stored in the birth row (grown input
   rows stay frozen after admission). Count check: live unit count = birth rows pending or kept for the percept problem.
   Reds: one row more than the tickets cover; a row changed after its ticket was issued; a row installed by a path that
   skips admission.
3. **Write-ahead.** Birth rows are durable before the model is installed (B4's rule). Reds: install-then-journal order;
   a crash injected between journal and adoption leaves no live unit without a row. (The reverse, a row with no live
   unit, is a disclosed crash window that `batch_reconciler` names.)
4. **Candidate computation is counted.** Candidates drawn and scored by `fit` are reported beside admitted spend, as in
   G3 2.6.
5. **A narrow exemption.** The gate names exactly one candidate-computation function (`NGSNN.fit` on a scratch
   instance). The two `KNOWN_UNGATED_ROW_GROWTH` rows become that one named exemption, with a stale-row red like the
   existing debt rows. `KNOWN_UNGATED_CREATION_SITES["..._refit"]` retires when `_refit` calls the admission. The
   `restore_growth_state` row retires when restore classifies rows from the journal (T2).

## 3. T2 in this build

- **Binding.** The Brain binds the grower's ledger as `Ledger._over_owner_store(<the Brain's owner GoalStore>)`, the
  store G9LIVE already opens over THE lake under the cross-process writer lock. A Brain with `persist=False` has no such
  store: its grower has no ledger and writes no row (red: such a Brain grows and the lake holds no "unit" row).
- **Restart.** Fold the ledger (`batch_reconciler` refuses gaps), then rebuild the active set from births minus committed
  prunes. Then load the growth blob and check its W against the birth rows (guard 2); a mismatch is REFUSED and named,
  never repaired (red: a planted blob/rows divergence). Fresh-process read-back, as `tests/test_brain_growth_restart.py`.
- **Test-ledger isolation unchanged.** Every other Ledger still takes an explicit path and refuses the live home (2.12a).
- **GAP4's slot.** The admission function is the production caller of GAP4's "post" admission slot and of `record_units`'
  `encoder` keyword (GAP4 J2), which closes their D-716 dispositions.

## 4. OPEN values this build needs (not ruled anywhere found)

- **Map site, centre and tangential density for live percept units.** `place_labeled` has no defaults for them by
  design ("G4's Part B records" the density). `tools/g4_t3_campaign.json` holds no density field. Every caller today
  passes fixture values: site (0.5/14, 1.5/4), centre (0, 0), 2.7e4 per mm^2 (G4's projection, G7 D6).
  Options: (a) adopt those three as the live percept values, disclosed as provisional until G4's Part B records a
  density; (b) wait for Part B. The gate reads the region from the site, so the site must resolve to cortex.
- **The percept problem's id** in the ledger and the resolver: the design names it `self.next_percept`; proposed literal
  "percept" (one standing problem).
- **Birth-row body for an NGSNN unit.** The input row W[j] (64 floats) and bias b[j] (frozen after admission). The
  readout column beta[:, j] is re-solved every refit, so it is NOT frozen and not stored as a birth weight; it stays in
  the growth blob. Encoder keyword: "multimodal percept n=64".
- **Non-persisting brains.** They label and gate (the ticket is still consumed, with known ids held for the instance) but
  journal nothing. So guard 2 runs only when a ledger is bound.

## 5. Verification owed on the operator's machine

T1's byte-identical percept fingerprint and the T0 five-arm comparison ("fingerprint unchanged except label fields") are
pinned to the operator's machine; they fail in the cloud container even on the untouched base branch.
