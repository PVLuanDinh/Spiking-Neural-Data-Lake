# Posed reader: PA-I projected onto the band (`reader_teach: "pa1_band_v1"`)

Dated 2026-12-07. Design r0, NOT BUILT. It ships dormant. Author: G3 thread (PR 23).

Luan (20:57Z): "Then solve the bottleneck". The coordinator relayed A and B's joint order (20:57Z): step 0
install check, step 1 bound, step 2 PA-I projected onto the band (B withdrew the diminishing-step rule in
favour of A's PA-I), and step 3 sleep consolidation only as its own design. Everything is report-only on
dev seed 0. Seeds 50190-50197 stay unread.

## 1. Steps 0 and 1 (done, report-only; `posed-reader-pa1-step01/`)

**Step 0, install check.** I installed the certificate's separator into a reader copy and ran the real
held read at dev seed 0's staged state (PR 23 head 9b2586e1 merged with PR 58 02f46ea5).
- The certificate is SEPARABLE_IN_CONE, margin 0.37719. The separator's max |w| is 4.0, so clipping to the
  band changes 0 entries.
- Held read: **8/8 right, 8/8 ahead by D1, min lead 0.37719, max |w| 4.0.** The two items that sit at the
  margin are GOAL 0.37719 and GREET 0.37719; the other leads are 0.377 to 2.20.
- There is no out term (a plain actor). `posed_keys`' Q4 check passed (KEY_MISMATCH 0).
- **The space matches. The miss is the rule's**, not a definitional gap in the certificate.

**Step 1, bound** in margin-perceptron form: (R^2 + 2 D1) ||w*||^2 / gamma^2.
- Kesler gives R = sqrt(2) max||phi|| = 2.6536. Every code has ||phi|| = 1.87638, because the rank code
  is a permutation.
- The other inputs are ||w*||^2 = 797.46, gamma = 0.37719 and D1 = 0.21125.
- **Bound: about 41,837 steps**, against the 3,200 teach events actually spent at the cap. That is about 13
  times more.
- Wording (A+B): the error-gated unit-step rules have **no guarantee of reaching** a band-edge margin
  within the per-problem cap. This is not "cannot reach". The bound also counts from w = 0; the reader
  starts at its bind-time weights.

## 2. The rule (step 2)

It uses a new `reader_teach` marker, `pa1_band_v1`, in the label_1a family, so it is gated and allowed with
`teach_key: cold_v1`. On each teach event, using the cold pass's features (cold teach r1):
1. `code = encode(phi)`. The drives are `z_k` for every label, with the out term excluded (as in v1's gate).
   `y` is the taught label. `r` is the strongest competitor, the largest `z_k` for k != y, with the lowest
   index on ties.
2. **Gate on the cold pre-teach read:** `loss = max(0, D1 - (z_y - z_r))`. If `loss == 0` there is no step;
   the gate runs off the margin, as v1's does.
3. **PA-I step, two-sided:** `tau = min(C, loss / (2 ||phi||^2))`. Then `w_y += tau phi` and
   `w_r -= tau phi`. Through the one deposit body this is `_deposit(y, code, +tau/lr)` and
   `_deposit(r, code, -tau/lr)`. Each deposit moves weight i by lr x d x e_i with e = phi (a_plus 1,
   eligibility kernel = PSP kernel, both pinned by `reader_d1`'s own check). `_remember` is called as v1's
   interact does.
4. **Projection onto the band:** the existing reader-band ratchet at the end of `_deposit`, |w| <= max(w_max,
   |prior|). For a fresh reader, which starts inside the band, this is the box [-w_max, w_max]. A weight
   already over the band can only shrink (the ratchet's one-way property).
5. **C = w_max / max||phi|| = 4.0 / 1.87638 = 2.13174**, fixed pre-data from the reader's own kernels and the
   canonical w_max. That is 35.53 in deposit units (C / lr).

D1, T and the cap are unchanged. A full step (tau < C) brings that event's lead exactly to D1 before
projection. Other items move by Cauchy-Schwarz <= 2 tau ||phi||^2.

## 3. Doors and dormancy

- The bind factory carries `reader_teach: "pa1_band_v1"` with `m_r = D1` and the registered `teach_cap`, as
  v1 does. `reader_band` is required (no band, no projection), and `teach_key: cold_v1` is required: the
  rule is defined on certified keys.
- One-way door: older builds refuse the marker. Replay uses the journaled teach rows, so the deposits are
  re-derived from the same cold features.
- Dormant: a live-home bind with the marker is refused by name (PA1_RULE_LIVE). Live use needs Luan's yes.
- The rule touches no PR 59 pinned function. It runs inside `_reader_label_1a` (unpinned), on a new branch
  selected by the marker.

## 4. Reds (own commit before the build)

1. The step equals the formula: one event with a planted lead gives `tau = min(C, loss/(2||phi||^2))`,
   computed by hand, on y and r only.
2. Right and wide (lead >= D1): no deposit. Right and thin: a step. Wrong: a step against the strongest
   competitor, not against the answer when they differ.
3. After an unclipped full step, that item's lead equals D1 to within 1e-12.
4. C bound: a huge loss gives tau == C exactly.
5. Projection: no |w| > max(w_max, |prior|) after any step (property over 200 random events).
6. Doors: the marker without the band or without teach_key is refused; the older build refuses it; the
   live home is refused (PA1_RULE_LIVE); other markers are byte-identical to before.
7. Static: the branch calls `_deposit` only (one deposit body) and never reads the producer.

## 5. Dev gate (report-only, dev seed 0; nothing claimed)

- Bar (unchanged from cold teach 12.1 item 1): a fresh reader on dev seed 0's staged units, taught through
  the built cold path, reaches **8/8 ahead by D1, in band and within the cap, by epoch 400**.
- Report: the epoch it is first reached, the held min lead, the share ahead by D1, max |w|, the count on
  the band, steps taken, and the steps capped at C.
- **Still converging at the cap is a cost, not a pass.**
- If it passes, it goes to its own intents on fresh seeds (claimed then). If it fails, the order returns to
  A+B. The fallback is step 3, sleep consolidation, which needs its own design.

## 6. Step 3 (not this row): sleep consolidation, only as its own design

B's five conditions, recorded here so they are not lost:
1. It is labelled "certificate-installed, not learned".
2. Every other actor's held digest is byte-equal across sleep (red).
3. It is journaled, so replay equals live and older builds refuse it.
4. Scale row: one LP per unsolved reader per sleep. Over budget, the reader stays unsolved.
5. Only the exact certificate kind SEPARABLE_IN_CONE allows an install. CAPACITY_IN_BAND must never
   allow one.

B records this option as the losing one.

## 7. Scale line

The rule costs one drive read per label (as v1's gate) and at most two deposits per teach event, which is
O(labels x n_in) per event, as v1. There is no new state.

## 8. Questions for A+B

- Q1: Should the gate use v1's drives with the out term excluded? Recommended: yes, it matches v1 and
  the certificate's reader-only separator.
- Q2: Should the projection be the existing ratchet (an over-band weight shrinks only), not a hard box?
  Recommended: yes. It is one band implementation, and it equals the box for a fresh reader.
- Q3: Should the competitor be the strongest wrong label even when the answer is right but thin?
  Recommended: yes (it is two-sided).

## 9. r1: folds from A+B (2026-12-07 21:04Z, relayed by the coordinator)

- **Steps 0 and 1 signed (B).** Unit correction to sec 1: the bound counts steps in deposit units. With
  D1 / lr = 3.52 the figure is about **78,900** steps, not 41,837, against 3,200 teaches. The bound stands
  as its own finding: "no guarantee of reaching" within the cap. It does not say the rule cannot reach.
- **Q1 (A, narrowed):** the gate reads the reader's own drives with the out term excluded, and the rule is
  bound only where the held read carries no out term.
- **Fold 1 (B): `PA1_OUT_TERM`.** A bind with `pa1_band_v1` is refused where the held read carries an out
  term (a composite, or `answer` out_v1).
- **Fold 2 (B), dev gate report adds:** per-epoch leads of the two at-margin items of the step 0
  separator (one GOAL, one GREET), a cycle flag (a teach sequence that repeats its weights), and the count
  of steps capped at C.
- Q2, Q3: as recommended.

## 10. Build (PR 23, after the reds commit b6501239)

- `posed_problem.READER_TEACH_PA1 = "pa1_band_v1"`, in `READER_TEACH_GATED`. `posed_source`: allowed on any
  factory; refuses `PA1_NEEDS_BAND`, `PA1_NEEDS_COLD_KEY`, `PA1_OUT_TERM`; `m_r` and `teach_cap` are
  required as for label_margin_v1. Construction checks `m_r == reader_d1(learner)` and sets
  `reader.rule`, so the probe reads the reader in label form, as with v1.
- `PosedActor._pa1_step`, called from `_reader_label_1a` after the warm-pass guard: it runs on the cold
  pass's features only. `|phi|^2 = D1 / lr` (reader_d1's own kernels), `C = w_max / |phi|` with `w_max` =
  the learner's band. On a step: `_remember` as v1's interact, then `_deposit(y, +tau/lr)` and
  `_deposit(r, -tau/lr)` under the event's neuron mask. Nothing else is touched.
- `Brain._g9_door`: `PA1_RULE_LIVE` refuses the marker on the live home (checked before
  `COLD_TEACH_LIVE`).
- **Build finding (red r3 corrected, disclosed).** Sec 2's "a full step brings that event's lead exactly
  to D1" holds for the lead over r, the competitor the step is taken on. A third label within reach of r
  can become the strongest once r drops. Seen on the r3 fixture: before the step y GREET 2.2691, r EXPLORE
  2.3539, MEMORY 2.2903; after, y 2.4171, r 2.2059, so the lead over r is D1 but the lead over all is
  0.1268. Red r3 now pins `z_y - z_r == D1` (and that the event stepped). The rule is as designed (y and r
  only, as in multiclass PA-I); only the sentence was wrong.
- Reds: tests/test_posed_reader_pa1.py 13 pass. Mutant (PA-I branch removed, so v1's label step runs):
  r1, r3, r4 fail. r2 does not tell v1 from PA-I apart on which labels move (both pick y and the strongest
  wrong label, lowest index), only r1 pins the values. Related: 250 pass across the posed, gate 10,
  feed-path and alpha-route files; 1 pre-existing fail
  (`test_stack_on_certificate::test_r_form_the_derived_rule_forms_are_unchanged`, already sent for the
  battery-owed log).
