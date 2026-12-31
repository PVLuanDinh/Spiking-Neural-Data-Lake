# Grown output band: a magnitude bound on grown units' label outputs, and G3's `band_margin` (DESIGN r1, 2026-12-06)

**Status: DESIGN TEXT ONLY. UNCERTIFIED. SETTLED at r1 128217e8 + B's wording fold (A CONFIRMS 08:16Z, B CONFIRMS
08:17Z, via the coordinator).** r0 (4ef899fc): A and B both CONFIRM WITH CHANGES (08:13Z, via the
coordinator). r1 folds every change; the list is in section 8. For A+B to re-read. No code in this
commit. The code waits for the posed trial fork merge on PR 23 (`claude/project-thread-sc86l2`), and PR 23's
code (`posed_problem.py`, `capacity_certificate.py`, `grown_code.py`) belongs to the G3 runners thread.
**Turning the bound on in any live learning path (the live brain, a Brain-owned posed reader, chat) is Luan's
call, asked once, after A+B confirm the build.** Arm-path experiments may use it only under a prereg A+B have
confirmed.

Cut from PR 23 at 33f259db. Wording rule (A+B): results say "grown units' label outputs", never "grown weights
bounded" (return port and feed weights stay unbounded, section 1 item 3). Two owed rows:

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

### 2.3 Switch (r1: one value per population, fail-closed, immutable)

- Opt-in, default OFF. **One `out_band` value per POPULATION**, not per actor (B HIGH 1: units are shared through
  `_join`, `posed_problem.py:1316`). It is carried in the population carrier (`Population.state`, `:949`, whose
  exact field set becomes `g9.posed.population.v2` with `out_band`) and, for an unshared actor, in the posed
  factory's exact field set. `_join` between a population and an actor with different values is **refused**
  before any write.
- **Immutable after the first grown-output deposit** on that population: a later attempt to change it is refused.
- OFF: byte-identical to today (golden and port traces). A carrier written with the bound OFF keeps schema v1 and
  today's field set, so nothing about existing carriers changes.
- **One-way door, fail-closed (r0 said "no one-way door"; B HIGH 2, corrected).** Restore loads recorded `out`
  values (`units_from_rows`, `:891-903`; journal op `"out"`, `grown_code.py:198-202`), but event replay recomputes
  every deposit (`_deposit` -> `chat_grown_deposit`, `interaction_learning.py:544`). An older build replaying a
  bound-ON carrier would recompute unbounded deposits and drift silently. So `out_band` sits in the exact field
  sets: an older build refuses a bound-ON carrier (an unknown field or schema v2), like the fork tags. The cost:
  a bound-ON carrier cannot be read by builds older than the bound. That is the intended refusal.
- **P3:** while it is OFF everywhere, the `band` path is dormant. It carries a dated exemption row: reason
  "awaiting Luan's yes for a live learning path", owner G3, date 2026-12-06, expiry 2026-12-31. At expiry it is
  either wired (Luan's yes) or retired.

### 2.4 Earlier problems (never forget, P4b)

- **Switching it on changes no stored weight** (2.1). **Disclosed (A+B):** a legacy over-band weight may stay over
  band for good, because it only moves when a deposit lands on it. Today such weights exist only in arm-path
  pickles; the Dec 5 scan found no live posed carriers. Restore and journal replay (`apply_unit_row` op `"out"`,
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

**Steel-man of "no bound at all":** the 3 solved runs needed outputs of 17 to 46. One grown output also competes
with 52 label lines on each item (B LOW 5), so 4.0 per grown synapse may be tight. A bound at 4.0 may stop the
rule from solving what it solves now. The real fault might be the band's scale rather than the outputs. This
is not settled by argument. It is why the bound stays opt-in, why row (b) asks first whether an in-band
separator even exists, and why section 4 measures bound ON vs OFF before anyone asks Luan. If in-band
separators are missing on the solved runs, the question becomes w_max itself (one shared value for label and
grown outputs). That is a value for A+B and Luan, not for this row (section 4, the w_max row).

## 3. Row (b): `band_margin`

The owed follow-up (PR 28 NA-CRITERIA, "Owed follow-up"): opt-in, report-only, judged result byte-identical
when off.

### 3.1 Program

A **separate LP call** beside the certificate's (the certificate's own LP and its result are untouched:
R-BM-OFF-IDENTICAL). It is the same program as `grown_separator` stack ON (`capacity_certificate.py:395-576`), with
three changes. Every other line is the same:

1. Grown output variables: `[0, w_max]` (E) / `[-w_max, 0]` (I), with w_max from `label_band(learner)`, in
   place of the box. Silent or ineligible outputs stay fixed at their current values, as now.
2. The margin variable is **free** (no cap, no lower bound). The program is bounded because, with the flag on,
   every other variable is bounded: grown outputs in `[0, w_max]` (by sign) or fixed; basis coefficients
   `b_kj` in `[0, 1]`; cone label coefficients `c_kx` inside the 1e4 box, with every effective label weight
   `|w_ki| <= w_max`. A negative value is the size of the shortfall: no in-band separator exists, by that much.
3. The label constraint `|w_ki| <= w_max` stays as it is.

### 3.2 Logged (under `log["band_margin"]`, a dict; absent when the flag is off)

- `w_max` (from the accessor) and `stack_w_max_equal` (accessor == `log["w_max"]`);
- `margin`, and `normalised = margin / (w_max * scale)`, as in N-A rule M-M (A), with the same `scale` as the
  certificate. The log text states (B): "negative sizes compare across runs only as `normalised`, and only at
  equal `scale`";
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

## 4. Measuring plan (report only; after the build; its own prereg; item 1 gates item 3)

1. **Reads on existing pickles (no new learning):**
   - (a) `band_margin` on the 51 N-A lift runs' pickles, flag ON in the reader only.
   - (b) Report only (A+B, item 3): max |w| on the return port's learned rows and on the feed weights over the 64
     N-A dumps, against w_max. This must exist before any first live-use ask.
2. **Gate:** if all 3 solved runs read a negative `band_margin`, item 3 does **not** run. A **w_max row** opens
   instead. Rules for that row:
   - No second, grown-only band picked by argument (B: P2, one constant).
   - A separate grown band may still be right (A). It needs its own design with a derivation, chosen by a prereg,
     never tuned on these runs, confirmed by A+B.
   - Any live use is Luan's call.
3. Otherwise, including when 1 or 2 of the 3 solved runs read negative (the result sentence then names which
   runs): the 64 TARGETED runs re-learned with `out_band` ON, on fresh seeds claimed in SEEDS.md first.
   Record, ON beside OFF:
   - solved count;
   - max |grown label output| (must be <= 4.0);
   - held items lost;
   - `band_margin`;
   - units admitted per run, and admissions to solve (A C2).
4. Outside judge: the solved count and held items lost, bound ON against OFF, on the same problems. Adoption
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
- **R-BAND-SITES** (planted; B MEDIUM 3, A C3): a static scan lists every place that constructs a unit's `out=`
  or replaces it (`replace(..., out=...)`, `GrownUnit(...)` with an `out` argument, `units_from_rows`, `_join`,
  population and actor snapshot/restore). Each site is either **bounded** or on an **exempt list with its
  reason**. An unlisted site reds.
  - Bounded: `chat_grown_deposit` (the only post-admission deposit).
  - Exempt: `apply_unit_row` and `units_from_rows`, plus snapshot/restore (restore and replay load recorded
    values and must stay band-free, 2.4); `_join` (moves units, writes no value); `column_batch.as_column` (Dale
    sign at column build, out all zero); unit construction at birth (out all zero).
- **R-BAND-POPULATION** (B HIGH 1): `_join` of a bound-ON population with a bound-OFF actor is refused before any
  write. On a shared bound-ON population, every actor's deposits stay inside the ratchet.
- **R-BAND-DOOR** (B HIGH 2): a bound-ON carrier is refused by today's `from_state` / factory checks (planted
  older-build reader). Changing `out_band` after the first deposit is refused.
- **R-BM-OFF-IDENTICAL**: `band_margin` flag off, so the certificate log and diagnosis are byte-identical. With the
  flag on, the certificate's own LP result is also unchanged (separate call).
- **R-CATALOG** (B LOW 4): checked, `plasticity/rule_composer.py:756` holds an adjudication TEXT for
  `chat_grown_deposit` ("then clips to its Dale sign"), not a signature pin. The same goes for `posed_problem.py`'s
  `GRADIENT_CLAIM` text. The build updates both texts to name the band and runs the census gates
  (`gradient_claim_gate`, the rule-composer census) green.
- **R-BM-BOUNDED**: planted fixture where the box separator needs outputs of 20: the capped certificate reads
  SEPARABLE with box contact; `band_margin` reads a negative margin, `separable` False.
- **R-BM-INBAND**: planted fixture separable inside the band, so `band_margin` is positive, separable, accepted on
  `route_text`.
- **R-BM-NO-BAND**: stack OFF, so `"NO BAND"`, no margin.

## 6. Not in this row

- Return port learned rows and reservoir feed weights (Dale's sign only). They are out of the bound. **Owed row
  (dated 2026-12-06, A+B):** measure them first (section 4 item 1(b)). Then decide in their own design whether
  they need a bound, before any first live-use ask.
- The value of w_max (2.5, and section 4's gate).
- Turning the bound on anywhere live (Luan).
- Any change to the five brainstem files, `main`, or the live brain: none.
- **Owed design text (dated 2026-12-06, coordinator relay 08:26Z; A+B confirm before any bound-ON run):** with
  `out_band` ON, the loop's diagnosis must read the grown outputs with the in-band bounds (`[0, w_max]` by sign),
  not the 1e4 box. Today `grown_separator` keeps the box whatever the population's switch says, so a bound-ON
  learner could be told SEPARABLE on a separator the bound forbids it to learn. Not built: no bound-ON run
  exists, and the switch is OFF everywhere. The form (diagnosis reads the population's `out_band`, or the loop
  refuses a bound-ON diagnosis until it does) is for A+B.
- **Where the bound first matters (dated 2026-12-06, A):** on the port today the chat mask is all off, so no chat
  deposit lands on a shared population; the bound matters first on the arm path that section 4 measures.
  R-BAND-POPULATION runs on a fixture with the mask on (an unmasked context) and two actors sharing one
  bound-ON population (B). **Dated line (B):** the first chat-mask-on use of a shared population re-runs that
  red on the real port.
- **The loop's stop-on-SEPARABLE reads the BOX certificate** (the capped `margin`, outputs in the 1e4 box), not
  `band_margin`. `band_margin` is report only; the loop is a later consumer of it, by its own dated row.

## 7. Self-applied checks (SNDL Protocol)

- **Raising ambition (altitude):** picked rung = design row + `band_margin` + the measuring plan that would make
  the ask to Luan evidence-based. Next rung up (build and run it now) is ruled out by scope: code waits for the
  fork merge, and PR 23's code belongs to G3. Outside judge: section 4 item 4.
- **Pre-mortem (it is Dec 20, the bound failed):**
  - (1) It stopped solving. Gate: section 4 before any ask.
  - (2) A solved problem changed when it was switched on. Gate: the ratchet plus R-BAND-NO-RETRO.
  - (3) The deposit's w_max and the certificate's w_max drifted apart. Gate: R-BAND-ONE-CONSTANT.
  - (4) A second write site bypassed it. Gate: R-BAND-SITES.
  - (5) It sat dormant. Gate: the P3 expiry, Dec 31.
- **Map vs territory:** every claim in section 0 was read in the code at 33f259db, not taken from the result
  text.

## 8. r1 folds (A+B CONFIRM WITH CHANGES on 4ef899fc, 08:13Z)

| item | from | where folded |
|---|---|---|
| ratchet stays; hard clip and rescale rejected (P4b); legacy over-band weights may stay over band, disclosed | A+B | 2.4 |
| free margin: every variable bounded with the flag on; `normalised = margin/(w_max x scale)`; negatives compare only normalised at equal scale; separate LP call | A, B | 3.1, 3.2, R-BM-OFF-IDENTICAL |
| return port and feed out of the bound: owed row + report-only max \|w\| on the 64 dumps; wording "grown units' label outputs" | A+B | header, 4 item 1(b), 6 |
| section 4 item 1 gates item 3; w_max row rules (one constant; a separate grown band only by its own derived, preregistered, A+B design) | A, B | 4 |
| HIGH 1: one `out_band` per population, join between mismatched values refused, red | B | 2.3, R-BAND-POPULATION |
| HIGH 2: replay recomputes deposits, so fail-closed field sets, immutable after the first deposit, red | B | 2.3, R-BAND-DOOR |
| MEDIUM 3 / C3: every `out=` construction site listed, bounded or exempt with a reason | B, A | R-BAND-SITES |
| LOW 4: rule_composer catalog entry is text, not a pin; texts updated with the build | B | R-CATALOG |
| LOW 5: one grown synapse against 52 label lines, so 4.0 may be tight | B | 2.5 |
| C2: units admitted per run and admissions to solve, ON vs OFF | A | 4 item 3 |
| B wording (r1 re-read): item 3 runs when 1 or 2 of the 3 solved runs read negative, and the result names which | B | 4 item 3 |

## 9. Build record (PR 23, G3 thread, 2026-12-06; coordinator relay 08:39Z "go ahead")

Built on PR 23 after the fork merge (d07ff07b), with this design merged in at da0ca128. Nothing runs live; the
switch is OFF everywhere; no seed was read.

- Row (a), commit 869b07c9:
  - `grown_code.clip_to_sign(w, sign, uid, *, band=None, prior=None)`: the ratchet (2.1). `band=None` is
    today's rule.
  - `grown_code.label_band(learner)`: the one accessor (stack consolidation's `_w_max`, else None).
  - The switch (2.3), in `readout/posed_problem.py`:
    - factory key `out_band`, present only as True (a False value is refused: OFF is the absent key);
    - `GrownPopulation.out_band`, set once before the population holds units (a later change is refused;
      bind precedes the first deposit, so this is at least as strict as "immutable after the first
      deposit");
    - population carrier `g9.posed.population.v2` + `out_band: true` only when ON; v1 bytes unchanged when OFF;
    - `_join` refuses a mismatch before any write; `restore_in_place` refuses the other value;
    - the chat context carries `out_band: true` only when ON; `chat_grown_deposit` passes
      `band=label_band(ixn), prior=[out]`. NO BAND (no consolidation) deposits as OFF.
  - Catalog texts (R-CATALOG): `rule_composer._CENSUS_ADJUDICATED` and `GRADIENT_CLAIM` name the band. Gates
    run green: gradient_claim_gate, the rule-composer self-check (census), dormancy_gate, method_dormancy_gate,
    eprop_transport_gate.
  - **P3 dormancy exemption** (2.3): reason "awaiting Luan's yes for a live learning path", owner G3, dated
    2026-12-06, expiry 2026-12-31 (red: `test_the_band_p3_line_has_not_outlived_its_expiry`).
- Row (b), `capacity_certificate.grown_separator(..., band_margin=False)` and `diagnose(..., band_margin=False)`:
  - a second `linprog` call with the same rows; variable grown outputs in `[0, w_max]` by sign; the margin free.
    The acceptance (detached copy, real `route_text`) is one inner function that both calls use.
  - `log["band_margin"]` holds `w_max`, `stack_w_max_equal`, `lp_status`, `scale`, `over_band_current`,
    `over_band_fixed`, `note`, then `margin`, `normalised`, `box_contact_c`, `separable` when the LP solves, then
    `usable` and `label` by the 3.3 rule. Refusals: `{"why": "NO BAND"}` (stack OFF or no consolidation) or the
    failed stack premise. Absent when the flag is off.
- Reds: `tests/test_grown_output_band.py`, 25 tests. They cover every section 5 red:
  - R-BAND-OFF-IDENTICAL: the golden, port and posed suites pass unchanged, and a bound-OFF carrier stays v1;
  - R-BAND-DOOR: the d07ff07b module is the older-build reader;
  - R-BM-OFF-IDENTICAL: flag-off diagnosis byte-equal to the d07ff07b certificate on four fixtures; flag-on
    adds only `band_margin`.
- Readings for A+B (not settled by this build):
  1. (Superseded by 9.1: the contact is not binding.) On C16's c1d witness with labels free, `band_margin` reads +0.649 (normalised 0.184), separable, but a
     label cone coefficient touches the 1e4 box, so it is "not usable" by 3.3. With labels held it reads
     +0.550, usable **[Corrected 2026-12-06 at 4c23eca5, row (ii): read with a held neuron's cascade b free; superseded, see 9.3.]**. The box contact may be a degenerate vertex (c is free along directions where the
     effective weight stays inside `|w| <= w_max`). If so, 3.3's `box_contact_c` would mark most stack-ON reads
     not usable.
  2. R-BM-BOUNDED's fixture plants a fixed GREET output of 20 (over the band), so it also reads "not usable"
     (`over_band_fixed`). The in-band variant (fixed 4.0) reads margin -0.0, separable False. **[Corrected 2026-12-06 at 4c23eca5, row (ii): read with a held neuron's cascade b free; superseded, see 9.3.]**
  3. The 06:40Z amended spec's `max_out_reached` and "unbounded in grown outputs" (NOT INFORMATIVE) were not
     built. The settled design (r1, 3.2) does not list them. `max_abs_out` rides on commit and snapshot rows,
     and `over_band_current` counts the over-band outputs here.
  4. On the port, the published chat mask is all off, so no chat deposit lands on a shared population today.
     The shared-population red drives deposits through an unmasked context.

### 9.1 Folds (A+B CONFIRM WITH CHANGES on f829a0b9, relay 09:01Z)

| item | from | folded |
|---|---|---|
| box binding: when `box_contact_c`, re-solve the band LP once with the cone box at 10 x 1e4; same margin within LP tolerance (`READER["tol"]`, B's, the stricter) -> `box_contact_c_binding` False and usable, else "not usable: box binding"; `margin_box10` and `box10_move` logged; `margin_labels_held` (c = 0) logged as a LOWER BOUND only **[Corrected 2026-12-06 at 4c23eca5, row (ii): read with a held neuron's cascade b free; superseded, see 9.3.]** | A+B | `grown_separator` band block; reds: c1d labels free (move -1.2e-10, non-binding, usable), planted binding (cone box 1e-2, fixture only) |
| `max_out_reached` (largest \|grown out\| in the certificate's own box solution) and `max_out_current` (largest \|current grown output\|), report only, inside `band_margin`; no "unbounded" label text (that belongs to the owed section 6 in-band row) | B, A | band block + after the certificate LP |
| -0.0 margin reads 0.0 | A | `+ 0.0`; red |
| R-BM-BOUNDED in-band variant strictly negative: two fixed GREET outputs of 4.0 (in band) -> box certificate SEPARABLE with box contact, band margin -0.666 **[Corrected 2026-12-06 at 4c23eca5, row (ii): read with a held neuron's cascade b free; superseded, see 9.3.]** (< -1e-6), normalised < 0, separable False, usable; R-BM-INBAND strictly positive and usable | B, A | reds |
| section 6 port sentence; R-BAND-POPULATION fixture cited; dated re-run line for the first chat-mask-on shared population | A, B | section 6 |

Reading after the fold: on c1d (labels free) the box contact is NOT binding (margin unchanged at 10 x the box and
also down to a box of 0.1), so the +0.649 read is usable. `max_out_reached` reads the output box (1e4) on every
fixture here: the capped certificate's separator sits on the output box, as `box_contact` already said.

### 9.2 Row (ii) built (2026-12-06, A+B ruling 19:52Z)

- A held label neuron (`_g9_neuron_mask` False) is held AT ITS CURRENT WEIGHT: c = 0, b_k0 = 1, every
  other b_kj = 0 (`capacity_certificate._basis_bounds`), in `grown_separator` and
  `stack_separating_witness`. The band LP copies the box bounds, so it inherits the pin.
- Reds: `test_r_ii_basis_row_zero_is_the_current_weight_and_a_held_neuron_pins_to_it` (basis row 0
  byte-equal to `neuron.w` on all 9 neurons); `test_r_ii_held_neuron_separator_weight_equals_its_current_weight_and_old_bounds_move_it`
  (each of the 9 held in turn: separator row == current weight; at 40f83977 all 9 move).
- Disclosed: on this fixture each neuron's basis has ONE row, so the old free b could only scale w;
  the zero rows are checked on the bounds alone.
- Readings that moved (every label neuron held, c1d witness 9900): box `held` SEPARABLE -> UNRESOLVED
  ("nothing found under the bounds"); band_margin held +0.550 -> -0.204 (usable); bias20 -> -5.25
  (not usable, fixed over band); two fixed 4.0 -> -1.356 (was -0.666). Labels free unchanged
  (SEPARABLE, +0.649). The 7 tests planted under the old meaning are strict xfail (`ROW_II`) until
  A+B rule a re-plant. PR 23 carries no neuron-mask refusal.

### 9.3 Sweep after row (ii) (2026-12-06, A+B 19:59Z)

Every recorded reading made under a `_g9_neuron_mask` hold on a stacked learner before 4c23eca5 was read
with the held neuron's cascade coefficients b free in [0, 1], so the "held" neuron could move (on the c1d
fixture, by scaling its one basis row). Searched: PR 23 evidence records, tests, src callers; PR 44
(claude/g10-engine-binder-1205) and PR 28 (claude/project-thread-zyf1rq) records.

| reading (where) | status at 4c23eca5 |
|---|---|
| c1d witness 9900, every label held, band_margin +0.550 usable (9 reading 1; relayed to A+B) | SUPERSEDED: re-read -0.204, usable. B's "lower bound" ruling on it is withdrawn |
| c1d witness 9900, every label held, box certificate SEPARABLE (fixture `held`, R-BM-OFF-IDENTICAL; R-BM-INBAND) | SUPERSEDED: re-read UNRESOLVED, "nothing found under the bounds" |
| two fixed GREET 4.0, every label held: box SEPARABLE with box contact, band -0.666 (9.1) | SUPERSEDED: box UNRESOLVED, band -1.356 |
| fixed GREET 4.0 reading -0.0 (9 reading 2; already replaced by 9.1) | SUPERSEDED |
| GREET 20 fixed, every label held: box SEPARABLE, band "not usable: fixed outputs above w_max fire" (R-BM-BOUNDED) | SUPERSEDED: box UNRESOLVED; band -5.25, still not usable for the same reason |
| over-band learner, every label held (R-BM-OVER) and zero-margin red | SUPERSEDED with their tests (strict xfail ROW_II until re-planted) |
| `margin_labels_held` (band LP with c = 0, b free) as a LOWER BOUND (9.1) | WITHDRAWN as "labels held": c = 0 with b free is not held at the current weight. Field kept, report only, until A+B rule its fate |
| band-keyed stop (b03ebb34, 40f83977) | NOT affected: its reds use planted adapters, no neuron-mask read; design sec 4 cost line names the labels-held re-solve only as a cost |
| PR 44 G10-ENGINE-GEN-BATTERY-OWED line 105 | already names the defect; its copy of this record arrives at its next merge of PR 23 |

Gate 10 is NOT on the list: `diagnose_posed` never searches a separator (k = 0 without an exact lift witness
returns UNRESOLVED with PART_D_CONE), so no posed reading is SEPARABLE under any hold; every GrowthLoop/adapter
diagnosis call passes `neuron_mask=[True] * n` (growth_loop.py 1425, 1850-1885), i.e. nothing held. The stack-ON
branches 3/4 reds (test_stack_on_certificate.py) set no neuron mask.

### 9.4 Re-plant of the 7 ROW_II reds: intent written BEFORE any value was computed (2026-12-06)

Fixture fact used (structure only, read before writing this): on C16's c1d witness 9900 the two grown
units (both sign +) fire on every GOAL item (unit 0 only) and on 10 GREET items (both units); 8 GREET items
fire neither unit. So with labels held at a row that is the SAME for every label, those 8 items tie every
label and no grown output can separate them.

Fixture `H(d)`: the c1d witness, stack ON, every label neuron held, each label's current row set to the
constant row r = 1.0 (inside w_max 4.0; no cascade yet, so one basis row) except GREET's row = (1 + d) r.
Intent: the held labels give GREET a fixed lead d * psp(x).r on every item; GOAL items must be lifted by
unit 0's GOAL output; the 8 silent GREET items are read by the held lead alone, so they cap the margin.
Hand check: an independent small LP in the test over the grown outputs only (no c, no b: held means
fixed), with the held drive psp.w computed directly. Planted mutant: `_basis_bounds` returns b in [0, 1]
for held neurons (the pre-4c23eca5 meaning); every re-planted red must fail under it.

| red | expected outcome (written first) | why the mutant must fail it |
|---|---|---|
| R-BM-INBAND on H(d), no fixed outputs | box SEPARABLE; band margin > 0, separable, usable, no label; band margin == hand LP | b free lowers the other labels' rows, so the silent items' margin rises above d p: margin != hand LP |
| R-BM-BOUNDED on H(d), unit 0 GREET fixed 20 | box SEPARABLE (GOAL output up to 1e4 overcomes 20 a); band margin < 0 (GOAL output <= 4 cannot), == hand LP; over_band_fixed 1, not usable | same: band margin != hand LP |
| R-BM-OVER on H(d), unit 0 outputs all 9 (variable) | over_band_current 9, max_out_current 9.0, usable, labelled BAND_OVER_LEARNER; band margin == R-BM-INBAND's hand LP (current values do not enter the band LP) | same |
| R-BM-BOUNDED in-band variant on H(d), units 0 and 2 GREET fixed 4.0 | box SEPARABLE; band margin < -1e-6, separable False, usable; == hand LP | same |
| zero-margin red on H(0) (all rows equal), no fixed outputs | band margin exactly +0.0 (silent items tie every label; all-zero outputs reach 0), normalised +0.0, separable False | b free sets GREET's b above the others: silent items read a positive margin |
| R-BM-OFF-IDENTICAL [held], [bias20] | RETIRED (dated): their purpose is byte identity with the pre-band build d07ff07b, which reads holds with b free; row (ii) changes held reads after it on purpose, so identity is not defined there. Band non-interference stays covered by [witness] and [stack_off] | n/a |

d is chosen after this line only so that d * min p over the silent items clears READER's margin floor; its
value and the hand LP values are written into 9.5 after the run.

### 9.5 Re-plant run and multi-row red (2026-12-06, after 9.4)

- d = 0.1 (the floor rule of 9.4). Every 9.4 expectation held as written; certificate == hand LP within 1e-15:
  INBAND box SEPARABLE 0.39627, band +0.39627 usable; BOUNDED (20) box SEPARABLE 0.39627, band -5.5907 not
  usable; OVER band +0.39627 labelled; in-band variant (two 4.0) box SEPARABLE, band -1.6949 usable;
  H(0) band +0.0. Mutant (b free): band +0.5730 / -2.5972 / +0.5730 / -0.6493 / +0.5730, so every re-planted
  red fails under it (`test_r_bm_replanted_red_fails_under_the_planted_b_free_mutant`, 5 cases).
- ROW_II marker removed: 5 reds re-planted and green as written, 2 params retired (9.4 table).
- Multi-row (item 3): six real `learn_turn` teaching turns on the stacked c1d witness build 6-level cascades on
  neurons 0, 2, 6, 8 (0 and 2 with deeper rows differing from row 0). Red 1: row 0 byte-equal to `neuron.w`
  on every neuron (real teaching path: no finding). Red 2: each multi-row neuron held in turn, separator row ==
  current weight; mutant b_k0 + b_k1 free moves all four.
- FACT for A+B: with b_k0 pinned at 1, the existing `sum_j b_kj <= 1` row and b >= 0 already force every
  deeper b to 0 (mutant freeing b_k1 alone moves nothing, pinned in the red). The explicit zero bounds are
  belt and braces; the pin that matters is b_k0 = 1.
- Until A+B confirm this, held-label band reads stay report-only. PR 44 keeps its neuron-mask refusal until it
  merges at or after this commit.

- 2026-12-06 (A+B 20:07Z): `margin_labels_held` DELETED from the band block (c = 0 with the cascade b free was
  never "labels held"; row (ii), 4c23eca5). It returns only under an accurate name. Held-label band reads may be
  used on stacked learners on any tree at or after 6f2fe35d; line-mask holds stay refused. From now on each
  red's intents get their own commit before the run (B).

### 9.6 Measured cost of the band on N-B (2026-12-07, from S1's signed reading, report only)

- Source: G10 selection S1 (PR 44 46094d50; reading signed by A+B, relay 2026-12-07 00:19Z).
- Under the band on today's tree, N-B's 2 solves are lost: the same 62 runs, 2 runs worse (2 of 64).
- Reading: consistent with those 2 solves resting on box contact (an over-band output). Too small to act on.
  Recorded as a measured cost of the band. No rule or value here changes.
- Carried into the unit-source row's premise (G3), beside "spread half measured (item table)".

- 2026-12-31 (A+B): the switch `out_band` of section 2.3 is RETIRED: off everywhere since it was built, dated 2027-01-31, and
  nobody had a use for it. Its one read (G10 S1, 2026-12-07) solved 0 of 64 in each of three arms, its control among them, so it
  sat at a floor and says nothing about why. Grown outputs taught through `chat_grown_deposit` have NO upper limit. The ratchet
  (`clip_to_sign`), `label_band` and `band_margin` stay: out_v1 answers, the marked posed reader and `composition_family` use them.
  Code that still has the switch: main 1124af875.
