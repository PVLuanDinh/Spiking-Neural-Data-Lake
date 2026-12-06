# Grown output band: a magnitude bound on grown output weights, and G3's `band_margin` (DESIGN r0, 2026-12-06)

**Status: DESIGN TEXT ONLY. UNCERTIFIED. Not reviewed.** For reviewers A+B (via the coordinator). No code in this
commit. The code waits for the posed trial fork merge on PR 23 (`claude/project-thread-sc86l2`), and PR 23's
code (`posed_problem.py`, `capacity_certificate.py`, `grown_code.py`) belongs to the G3 runners thread.
**Turning the bound on in any live learning path (the live brain, a Brain-owned posed reader, chat) is Luan's
call, asked once, after A+B confirm the build.** Arm-path experiments may use it only under a prereg A+B have
confirmed.

Cut from PR 23 at 33f259db. Two owed rows:

- **Row (a)**: bound grown output weights inside the label-weight band, `|w| <= w_max` on label inputs AND grown
  outputs, for every grown unit (frozen or not), without changing what earlier problems read (P4b).
- **Row (b)**: G3's report-only `log["band_margin"]`, judged with that same bound. This is the precondition for any
  margin or deficit claim (G10 N-A result, N-B criteria).

## 0. The finding (map checked against the code at 33f259db)

Signed by A+B, PR 28, `g10-capacity-why-not-learned-na-RESULT-2026-12-06.md` (section "Grown output weights"):
on the 64 TARGETED G10 runs, max |grown out| was 11.4 to 72.2 (median 30.4) against w_max 4.0, including the 3
solved runs (43.0, 45.8, 17.2).

Checked in the code:

| claim | where | what the code does |
|---|---|---|
| label inputs are bounded | `plasticity/benna_fusi.py:124`, `plasticity_rule_stack.py:209-235`, `readout/interaction_learning.py:533-539` | With a stack that has consolidation, every label deposit goes through `stack.stabilize`; the Benna-Fusi fast beaker clips `u[0]` to `[-w_max, w_max]` and `neuron.w` is that beaker (the certificate checks this, `capacity_certificate.py:379-381`). |
| grown outputs are not | `readout/posed_problem.py:2032-2055` | `chat_grown_deposit` adds the R-STDP delta and applies `clip_to_sign` only (`growth/grown_code.py:165`): Dale's side, no magnitude limit. The stabilizers see the label row only. |
| units are born in band | `instruments/growth_campaign.py:768-770, 873-876`, `growth/grower.py:186` | Every grown unit is admitted with `out` all zero (the grower builds it empty, `()`, and the label width is filled later). So every over-band value was reached by deposits. |
| freeze sets do not cover label outputs | `posed_problem.py:1571-1577`, `:1728-1733` | A solve row's freeze set gates the RETURN PORT's learned rows only. A new unit's label outputs are eligible (`out_eligible` True) and stay so; the only global off switch is port mode (`engine/brain.py:6067-6071`, all False). |
| the certificate bounds outputs by the box | `capacity_certificate.py:489-496`, `READER` at `:231-237` | Grown output variables are `[0, 1e4]` (Dale's side); the margin is capped at 1.0. |

So: the one post-admission writer of grown label outputs is `chat_grown_deposit`, and it has no magnitude bound.

## 1. Assumptions (stated, for A+B to correct)

1. "Inputs" in "|w| <= w_max on inputs AND grown outputs" means the **label row's input synapses** (the
   learner's `neuron.w`), which the stack already bounds. A grown unit's own `w_in` is fitted once at admission,
   never deposited, and sets only its latency. It is **not** in this row.
2. **w_max is the label band in force on that learner**: the consolidation's `_w_max` (4.0 on every G10 row).
   A learner with no stack, or a stack without consolidation, has **no band**. Then the bound does nothing and says
   so. A bound computed from the run (for example the largest label weight at run end) is refused as circular,
   as A+B already ruled for the certificate.
3. The return port's learned rows (`grown_code.py:596`, `ReturnLearned`) and the reservoir feed (`grown_feed.py:61`)
   are also clipped to Dale's sign only. They are **not** in the measured finding, so they are **not** in this
   row. They are listed in section 6 as an unmeasured neighbour.

## 2. Row (a): the bound

### 2.1 Rule (recommended: A, "ratchet clip")

At each grown-output deposit, after Dale's sign:

```
w_new = sign_side(w_old + delta)                      # today's rule
cap   = max(w_max, |w_old|)                           # the ratchet
w_new = sign(w_new) * min(|w_new|, cap)
```

- A synapse inside the band stays inside it (`cap = w_max`): the same clip the label row's fast beaker applies.
- A synapse already above the band (written before the bound existed) **never grows** and may shrink. Nothing
  moves it without a deposit, so **no existing weight changes when the bound is switched on**.
- Property (1-D projection onto a smaller interval that still contains `w_old`): for the same deposit,
  `|w_new - w_old|` is never larger than today's. The bound never moves a synapse further than today's rule.

### 2.2 Where (one function, one constant)

- `clip_to_sign(w, sign, uid=None)` gains one keyword, `band=None`. `None` is today's behaviour, byte for byte. A
  float applies 2.1 with `w_old` taken from a second keyword `prior`. No second clip function (P2).
- One accessor, `label_band(learner) -> float | None`, returns the consolidation's `_w_max` or `None`. It is the
  only place either side reads the band: `chat_grown_deposit` passes it, and row (b) reads it. The certificate's
  `stack_basis` keeps its own `log["w_max"]`, and a red pins the two as equal.
- Only `chat_grown_deposit` changes caller. `column_batch.as_column`, `grown_feed.clip_feed` and the return port
  keep `band=None`.

### 2.3 Switch

- Opt-in, default OFF. The switch is a field on the posed factory/carrier (`out_band: bool`), written once at
  pose and saved with the carrier, so a fresh process knows how the outputs were learned. No global flag.
- OFF: byte-identical to today (golden and port traces).
- Older builds can read rows written with the bound on: the values are valid under today's checks. So there is
  **no one-way door**. A newer build reading an older carrier with `out_band` absent reads it as OFF.
- **P3:** while it is OFF everywhere, the `band` path is dormant. It carries a dated exemption row: reason
  "awaiting Luan's yes for a live learning path", owner G3, date 2026-12-06, expiry 2026-12-31. At expiry it is
  either wired (Luan's yes) or retired.

### 2.4 Earlier problems (never forget, P4b)

- **Switching it on changes no stored weight** (2.1). Restore and journal replay (`apply_unit_row` op `"out"`,
  `units_from_rows`) do **not** check the band, so a carrier with over-band outputs restores byte-equal. A restore
  that refused such carriers would lose solved problems.
- A later deposit onto a unit shared with a solved problem moves that problem's read today too. With the bound,
  each such move is no larger than today's (2.1 property). So the bound does not add a forgetting route.
  It also does not remove one: retention stays the G3 trial-then-commit guard (zero held items lost). The
  bound runs inside the trial, and the commit rule is unchanged.
- The bound covers every grown unit, frozen or not. That includes units outside every freeze set: the units still
  learning, which are where the measured growth happened.

### 2.5 Options considered

| option | for | against | verdict |
|---|---|---|---|
| **A. ratchet clip (2.1)** | same rule as the label row's beaker clip; one constant; no stored weight moves on switch-on; O(1) per synapse at any scale | over-band legacy outputs stay over band until deposits pull them in | **recommended** |
| B. hard clip to w_max | simplest formula | the first deposit onto a 72.0 synapse drops it to 4.0 in one step: a large unasked change to whatever problem reads it | rejected (P4b) |
| C. rescale all outputs once at switch-on | band holds at once everywhere | changes every solved problem's read; on the live brain it is a lake migration | rejected; Luan's call if ever wanted |
| D. route grown outputs through the label stack (Benna-Fusi cascade per output) | one bounding mechanism for every readout synapse (P2 merge) | new state per output; changes the certificate's stack basis and the carrier schema; much larger | not now; a later P2 row if A is adopted |
| E. soft bound (delta scaled by distance to w_max) | known smooth form in the STDP literature | a new learning rule rather than a bound (P8 cost: own controls) | not requested; rejected |

**Steel-man of "no bound at all":** the 3 solved runs needed outputs of 17 to 46. A bound at 4.0 may stop the
rule from solving what it solves now. The real fault might be the band's scale rather than the outputs. This
is not settled by argument. It is why the bound stays opt-in, why row (b) asks first whether an in-band
separator even exists, and why section 4 measures bound ON vs OFF before anyone asks Luan. If in-band
separators are missing on the solved runs, the question becomes w_max itself (one shared value for label and
grown outputs). That is a value for A+B and Luan, not for this row.

## 3. Row (b): `band_margin`

The owed follow-up (PR 28 NA-CRITERIA, "Owed follow-up"): opt-in, report-only, judged result byte-identical
when off.

### 3.1 Program

The same LP as `grown_separator` stack ON (`capacity_certificate.py:395-576`), with three changes. Every other
line is the same:

1. Grown output variables: `[0, w_max]` (E) / `[-w_max, 0]` (I), with w_max from `label_band(learner)`, in
   place of the box. Silent or ineligible outputs stay fixed at their current values, as now.
2. The margin variable is **free** (no cap, no lower bound). Every weight is now bounded, so the program is
   bounded. A negative value is the size of the shortfall: no in-band separator exists, by that much.
3. The label constraint `|w_ki| <= w_max` stays as it is.

### 3.2 Logged (under `log["band_margin"]`, a dict; absent when the flag is off)

- `w_max` (from the accessor) and `stack_w_max_equal` (accessor == `log["w_max"]`);
- `margin`, `normalised` (`margin / scale`, the same `scale` as the certificate);
- `separable`: `margin >= margin_floor * scale` AND the LP's weights read every item right on the real
  `route_text` of a detached copy (the same acceptance as now);
- `over_band_current`: the number of variable outputs whose current |value| > w_max (the learner as it stands
  sits outside the band; the read is then about the in-band set, not the current state);
- `over_band_fixed`: fixed outputs above w_max that fire on some item (these push the read outside the band);
- `box_contact_c`: any label cone coefficient at the 1e4 box (outputs can no longer touch it);
- `why` on refusal: `"NO BAND"` (no consolidation), or the stack premise that failed (as now).

### 3.3 Judging rule (precondition, not a hypothesis line)

- No margin, deficit or "too small" claim is read from the capped certificate margin. Every such claim reads
  `band_margin`.
- `band_margin` is **usable** only with: a band in force, `stack_w_max_equal`, `over_band_fixed == 0`, and
  `box_contact_c` False. Otherwise the row reads "band_margin not usable: <reason>" and carries no claim.
- `over_band_current > 0` (every G10 row so far, all learned with the bound OFF) is allowed and **labelled**
  "band read on an over-band learner": it answers "does an in-band separator exist", not "is this learner in
  band".
- The hypothesis lines themselves (G10 N-A follow-up, N-B) are written in their own dated follow-up, which A+B
  confirm. This row fixes only the precondition.

## 4. Measuring plan (report only; after the build; its own prereg)

1. `band_margin` on the 51 N-A lift runs' existing pickles (no new learning; flag ON in the reader only).
2. The 64 TARGETED runs re-learned with `out_band` ON, on fresh seeds claimed in SEEDS.md first: solved count,
   max |grown out| (must be <= 4.0), held items lost, `band_margin` beside the OFF rows.
3. Outside judge: the solved count and held items lost, bound ON against OFF, on the same problems. Adoption
   (and the one ask to Luan) waits for that.

## 5. Reds owed with the build (G3 thread builds; listed so A+B can review them now)

- **R-BAND-OFF-IDENTICAL**: `band=None` / `out_band` False byte-identical on the golden, port and posed traces.
- **R-BAND-RATCHET** (property, exhaustive over a grid of w_old, delta, sign, w_max): sign kept;
  `|w_new| <= max(w_max, |w_old|)`; `|w_new - w_old| <= |clip_to_sign(w_old + delta) - w_old|`.
- **R-BAND-NO-RETRO**: a carrier with outputs at 72.0 restores byte-equal with the bound ON; reads unchanged until
  a deposit.
- **R-BAND-ONE-CONSTANT**: the accessor equals `stack_basis`'s `log["w_max"]`; a static scan finds no other
  band literal on the deposit path.
- **R-BAND-NO-BAND**: stack OFF or no consolidation, ON behaves as OFF; the row says `"NO BAND"`.
- **R-BAND-SITES** (planted): a static scan lists every write of `unit.out` (`replace(..., out=...)`); an
  unlisted site reds. Today's list: `chat_grown_deposit`, `column_batch.as_column`, `apply_unit_row`.
- **R-BM-OFF-IDENTICAL**: `band_margin` flag off, so the certificate log and diagnosis are byte-identical.
- **R-BM-BOUNDED**: planted fixture where the box separator needs outputs of 20: the capped certificate reads
  SEPARABLE with box contact; `band_margin` reads a negative margin, `separable` False.
- **R-BM-INBAND**: planted fixture separable inside the band, so `band_margin` is positive, separable, accepted on
  `route_text`.
- **R-BM-NO-BAND**: stack OFF, so `"NO BAND"`, no margin.

## 6. Not in this row

- Return port learned rows and reservoir feed weights (Dale's sign only, unmeasured). A measured check of
  their magnitudes on the same dumps is the first step if anyone wants them bounded.
- The value of w_max (2.5).
- Turning the bound on anywhere live (Luan).
- Any change to the five brainstem files, `main`, or the live brain: none.

## 7. Self-applied checks (SNDL Protocol)

- **Raising ambition (altitude):** picked rung = design row + `band_margin` + the measuring plan that would make
  the ask to Luan evidence-based. Next rung up (build and run it now) is ruled out by scope: code waits for the
  fork merge, and PR 23's code belongs to G3. Outside judge: section 4 item 3.
- **Pre-mortem (it is Dec 20, the bound failed):**
  - (1) It stopped solving. Gate: section 4 before any ask.
  - (2) A solved problem changed when it was switched on. Gate: the ratchet plus R-BAND-NO-RETRO.
  - (3) The deposit's w_max and the certificate's w_max drifted apart. Gate: R-BAND-ONE-CONSTANT.
  - (4) A second write site bypassed it. Gate: R-BAND-SITES.
  - (5) It sat dormant. Gate: the P3 expiry, Dec 31.
- **Map vs territory:** every claim in section 0 was read in the code at 33f259db, not taken from the result
  text.
