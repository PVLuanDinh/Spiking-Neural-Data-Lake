# G10 stream pilot runner: design r2 (2026-12-15, DRAFT, for lens A and lens B)

Not a pre-registration (2026-12-23): this file is a design; it registers no run, seed or counted read. The pilot's reads are registered in g10-prereg-DRAFT.md.

Asked for by the coordinator (2026-12-15 01:24Z): the cloud-buildable E5 start conditions. This is 8e E5.11's
"pilot runner script, which runs E3's arms in E6's order and prints only what E6 lists, with a red that it
computes no difference between arms", plus E5.5's red that the runner refuses a `readout.learning_rate` range
other than (0.02, 0.20) or a start other than 0.06 (section 9's read-site line). It serves both the `cap4r`
pilot (8e) and the `cap4d` pilot (N31): the family, worlds, G and K come from the amendment, never from a
reading. Nothing here runs a seed, claims a seed or reads a learner.

## 1. What it is

One module, `instruments/g10_pilot.py`, with two commands:

- `run SPEC OUT SEED` runs one seed's arms and writes their rows (JSON lines, one file per seed). Nothing is
  read or printed beyond a done line.
- `read SPEC OUT` reads every seed's rows in E6's order, step by step, and prints only E6's list.

It is registered as AGENTS.md asks for a new module: `REGIONS`, `run_selfchecks.py` (a bare self-check on the
fixture binder), and `gates/dormancy_gate.py` `EXEMPT` with the reason "pilot runner; reached only by the
pilot's command line, no live path by design".

`SPEC` is a frozen dict in the module, one per pilot: `CAP4R` (8e: worlds 100-115, G = 3, K = 3, shift none)
and `CAP4D` (N31: worlds 200-215, G = 20, K = 3, s = 6, decisions 7-12 for w). The seed-to-world map is the
amendment's (world = base + position in the block). The block itself is passed in by the coordinator's board
line, and the runner refuses a seed outside it.

## 2. Arms (E3)

Per seed, on its own throwaway home per arm (the engine binder's `CarriedLakeEngine`, which refuses the live
home), in this order: FROZEN, LOOP, SHAM-SELECT, SHAM-RANDOM (`shadow_keep=True`). Each is `g10_arms.run_arm`
with the SPEC's G. The margin is 0 with strict "lower" (E3, r24).

At every LOOP decision a wrapper around the binder also asks:

- `aa_read(before, g)`: the A/A pair (same settings on both sides, same state and seed);
- `redraw_read(before, after, g)`: the keep-reversal read on redrawn KEEP problems (E6.5).

Both are logged on the row. Neither is asked on another arm. The raw KEEP costs of both sides of every
decision are logged (the binder's `decisions`), so E6.6 can recompute keep rates under E6.5's margin.

**Q1 (to A and B).** E3 says "at every LOOP decision, one A/A fork pair". Is the A/A pair read on LOOP's
`before` values only (rec.), or on both sides?

## 3. Pins checked before anything runs (refusals, with reds)

- `readout.learning_rate`'s range is exactly (0.02, 0.20) and its start exactly 0.06 (8a; E5.5). Any other
  value refuses, and so does a range read from anywhere but the SPEC.
- The chooser's own values are fixed at generation 0 on LOOP (E3).
- The SPEC's world list, G and K equal the amendment's (a red against `capacity_family`).
- The planted forgetting arm (E5.6) is not one of these arms and its rows are refused by `read`.

## 4. Reading (E6 order, each step fail-closed)

`read` walks E6.1 to E6.9 in order. Each step is one function that returns a printed block and a verdict.
A step whose stop fires ends the read: later steps print "NOT OPENED (stop at E6.n)". A step whose instrument
does not exist yet prints "OWED" and also ends the read. That way the runner never skips a stop by accident.

| E6 step | as built in r0 |
|---|---|
| 1 PRICE | seconds and memory per generation per arm, home copy time, one fork, one sitting, home size: from the rows. The coordinator's affordability ruling is a human stop: `read` stops here unless `--priced` names the dated line. |
| 2 POSITIVE CONTROL | the 7-of-8 pooled share and the per-seed share, from the rows. |
| 3 CROSSED CHECK (E8) | OWED in r0 (its own instrument with plants; next row). |
| 4 LIVENESS | OWED in r0 (needs fixed-rate runs; on `cap4d` it is also the shift repeat, N31 E6'(4)). |
| 5 A/A MARGIN, K | from the A/A and redraw rows: the margin rule and the reversal rate at K = 3 only. |
| 6 KEEP RATES | under step 5's margin, recomputed from the logged raw costs; the r11 triggers. |
| 7 B and G | the 0.90 quantiles, with the loose-cap stop. |
| 8 SDs | per co-primary, the paired SD of LOOP minus FROZEN and their correlation; never a mean difference. |
| 9 COUNTS | the weight spread (`g10_arms.weight_spread`, over the SPEC's decisions), menu coverage, run lengths, VOID seeds. 13c's grown-unit counts print NOT MEASURABLE until the routing record exists (E5.10). |

So r0 stops at step 3 on any real run until E8 is built. That is intended: E8 is a start condition (E5.11).

**Q2.** Should the runner refuse to `read` at all until every step's instrument exists (stricter), or read up
to the first OWED step as above (rec., so PRICE can be read early for E6.1's ruling)?

## 5. Reds

1. **No difference between arms.** The SD step computes only the SD of paired differences and the
   correlation. A red plants LOOP rows that are FROZEN's plus a constant and checks the printed output holds
   no number equal to that constant, and a source red checks no function in the module returns a mean of
   paired differences.
2. **Range and start.** A SPEC or binder with range (0.01, 0.20), (0.02, 0.21) or start 0.05 refuses before
   any home is made.
3. **Order and stops.** A planted positive-control fail stops at step 2 and prints steps 3-9 NOT OPENED.
4. **A/A only on LOOP.** On the fixture binder, `aa_read` and `redraw_read` are called once per LOOP decision
   and never on another arm.
5. **Planted forgetting arm refused.** Rows tagged with that arm make `read` refuse.
6. **Seed outside the block refused.**

All reds run on `g10_arms.FixtureBinder` (extended with stub `aa_read` / `redraw_read` / timing), so they run
in the cloud. The engine binder is plugged in at the same calls; its three binder tests fail on PR 44's base
today (`EngineRefused`, "already holds a run's harness sha"), so the real-binding test waits for E5.1's head.

## 6. What this does not make shown

E5.11's runner piece is shown only when it is built, its reds are green on E5.1's composed head, and A and B
confirm. E5.5 needs the read site (2b (a)) on that head too. E8, the planted forgetting arm and LIVENESS remain
OWED. The pilot cannot start before E5.1-E5.4, which are owned elsewhere (the held engine batch, T6b, gate 10).


## 7. r1: folds from lens A and lens B on r0 (2026-12-15; both CONFIRM WITH CHANGES)

Where r1 and sections 1-6 differ, r1 governs.

**Answers.** Q1: the A/A pair is read on LOOP's `before` values only, one pair per decision MADE (a LOOP
generation with no candidate has none) (A, B; E3 "one A/A fork pair"). Q2: `read` refuses real rows until
every step's instrument exists and every start condition has its dated shown line; reading up to the first
OWED step is for fixture rows only, in the reds (A: E5 runs no seed before E5.11's runner and E8 exist, so
there are no rows to price early).

**Stops, per step (A1).** Each step carries one encoded scope:

| step | on fail |
|---|---|
| E6.1 PRICE | HALT until the coordinator's dated affordability line is named (`--priced SHA`) |
| E6.2 POSITIVE CONTROL | HALT (family to A and B) |
| E6.3 CROSSED CHECK | SUPPRESS every EXAM-based SD; continue. On `cap4d` it is computed per phase, and either phase failing suppresses (N31 E8') |
| E6.4 LIVENESS | report; rung 2 reads INCONCLUSIVE; continue to print rung 1's SD |
| E6.5 A/A, K | report; reversal rate above 0.2 is a question to A and B, not a stop |
| E6.6 KEEP RATES | report; r11 triggers are questions to A and B |
| E6.7 B and G | HALT at a loose cap (rerun on the reserve only by dated amendment) |
| E6.8 SDs | refuses unless `--effect SHA` names the 14b claimed-effect amendment and that commit is an ancestor of HEAD (A3) |
| E6.9 COUNTS | report |

**Full lists (A2).** E6.1 adds hashing time, CPU per tick and per replay step, 13c's two prices and the whole
campaign's price at the design instrument's cap. E6.8 adds the seed-to-seed spread of units admitted per
sitting and of TRAINING and SELECTION CPU. E6.9 adds distinct candidates tried; on `cap4r` w is per
generation, on `cap4d` over decisions 7-12 (A10).

**LIVENESS (A4).** It is part of the runner, not a later row: E5.11 is not shown while it is OWED. It is built
as keep-style comparisons between the range ends (0.02 against 0.20) on the arm's own closed state, not as an
arm. On `cap4d` it is also the shift repeat: pre-shift decisions 0-6, post-shift 7 on, at the two rates
E5.13''s signed line names (never from the pilot).

**No-difference red (A5, B6).** Behavioural, primary: plant LOOP = FROZEN + c with c = 0.7317 plus noise, and
LOOP = a x FROZEN + c. The printed output must hold no c, no per-seed difference, no mean(LOOP) - mean(FROZEN)
at the printed precision, and no per-arm co-primary mean (side-by-side means are a contrast under E7). The
positive control is pooled over arms, per-seed share included. The source red, if kept, is an AST check that
only one helper (paired SD and correlation) touches co-primary arrays.

**Range and start (A6, B4).** The SPEC holds `PILOT_RANGE = (0.02, 0.20)` and `PILOT_START = 0.06`. Inside a
save-and-restore context (as `g10_arms.main`), the runner checks the tree pin is None or equal to the SPEC, then
sets `readout.learning_rate` only. `initial` still carries `selfbuild.step_size` and `selfbuild.select_lr`
(LOOP never proposes them). The red also checks the runtime `_SETTINGS` range and every arm's generation-0
value (FROZEN included), and plants `g10_arms.FIXTURE_RANGES`' (0.01, 0.41) / 0.37, the likely leak. The
runner's fixture is a `FixtureBinder` subclass in `g10_pilot` with its best value inside the pilot range.
Citation: 8a, E5.5 and E10 (not section 9).

**VOID seeds (A7, B5).** The binder raises SEED VOID (unjudged candidate, `taught_refusal`). `run` records it
with its reason for the seed (every arm); `read` excludes VOID seeds from every SD, quantile and price and
counts them; a VOID seed is never retaken (E2). SHAM-RANDOM's binder is built with `judged=False`, since its
shadow verdicts are written and never applied (else `unjudged` voids it, B5).

**Planted forgetting arm (A8).** `read` refuses to open unless the arm's dated FAIL line exists (E5.6). Its
rows live under their own file name, so the block's first seed, which is also a run seed, does not collide.

**Labels (A9).** Every printed number carries "stream pilot" (E7) and the family label: "`cap4r`, G = 3, not
for rung 2 sizing" (E1) or N31's "`cap4d`, G = 20, s = 6, pilot; rung 2 sizing at the claim stream's G by N32".
Red: no unlabelled number.

**`lock_in` (A10).** On `cap4d` it is reported at 1/6, 0.15 and 0.2 as fixture reads (3a (ii)), noise set to
the pilot's reversal rate; never pilot arms.

**Seeds (A11, B7).** The block is frozen in the SPEC from the dated board line; `run` refuses a reserve seed
unless a dated amendment names it (E2, E9). The world red checks "the first 16 of `STREAM_WORLDS`", since code
lists 24.

**Call order (B1).** The wrapper forwards `begin` and `cost` (else `run_arm`'s `hasattr` test skips `begin`).
At `keep` it stores `(before, after, g)` and returns the inner verdict; at the start of its `begin(g + 1)` it runs `aa_read(before, g)` then `redraw_read(before, after, g)`, before delegating:
`_ran` is still g and the revert is already written, so no crash window leaves an unreverted candidate on disk.
It keeps the A/A row whole (signed costs and solved counts) for E6.6, which recomputes keep rates with the "no
fewer solved" clause, SHAM-RANDOM's shadow verdicts and the A/A verdicts included (A12). REDRAW problems go to
LOOP's binder only. The runner builds the problem callables from the role slots (TRAIN 10g, KEEP 1-3, REDRAW
4-6, EXAM 10g + 9). Each arm has its own engine root, the score store outside it.

**PRICE fields (B3).** Recorded today: fork ticks; examinee CPU. To add: fork `cpu_s` (the engine returns it,
the binder drops it); per-generation wall and CPU (snapshot `engine.totals()` per generation; a wall clock
around `begin`, training and exam timed apart); home copy time (time one `exam_copy`, as `g10_stage0` does);
home size (walk the home after each `begin`); peak memory (examinee peak RSS through psutil in
`sealed_exam._cpu_seconds`, and `getrusage` around the arm). The A/A and redraw forks (about 2x selection
compute, LOOP only) are priced apart by `forks[].kind` and never counted as LOOP's matched selection compute.

**Known blocker on the real binding (B2), new.** The engine's `keep` unpacks each `sit` result as
`rc, stdout, stderr` (`engine_generation.py`, e99b80a6f, Dec 6); the binder's `sit` returns the `_sit` row
dict (c2a5a0206, Dec 5). On PR 44's tree every `keep`, `aa_read` and `redraw_read` ends in `EngineRefused`.
With the harness-sha error, that is two known failures to re-check on E5.1's composed head. Reported to the
landing batch's owner.

**Also (A12, B8).** E3's red that SHAM-RANDOM's trajectory is identical with keep on and off is added. Loose B,
loose G and `teach_ticks` for E6.7 come from E5.12's line. Registration follows `g10_arms` (`__init__.py`
REGIONS, `run_selfchecks.py`, `dormancy_gate.py` EXEMPT).


## 8. r2: round 2 folds (2026-12-15; A and B both CONFIRM WITH FOLDS on r1)

- **`run` is gated too (A1).** `run SPEC OUT SEED` refuses a real seed until every E5 item except E5.10 and
  E5.11 has its dated shown line (a seed run early is burned: E2 never retakes one). E5.10 and 13c's NOT
  MEASURABLE counts do not trigger Q2's "every instrument exists" refusal.
- **E6.4 (A2).** On `cap4d`, a shift repeat that disagrees makes TUNED-FIXED read INCONCLUSIVE and the read
  continues. The LIVE test uses E6.5's A/A margin, so that margin is computed first; the print order stays E6's.
- **Identity of the named commits (A3).** `--effect SHA` must be an ancestor of HEAD AND its commit must change
  the prereg's 14b claimed-effect row; `--priced SHA` must be an ancestor AND carry the coordinator's dated
  affordability line in the prereg.
- **E6.3 scope (A4).** Both co-primary SDs of E6.8 are EXAM-based, so on an E8 fail only the units-admitted and
  CPU spreads print.
- **No call after the last generation (B1).** `run_arm` makes no decision on generation G - 1, and `begin(G - 1)`
  flushes decision G - 2. r1's "and after the last generation" is struck; instead a post-run assert checks
  nothing is pending.
- **Chooser values are unpinned (B2), OWED.** LOOP also depends on `selfbuild.step_size`, `selfbuild.select_lr`
  and `factor`; 14b lists the selector's starting rate as owed from this pilot, and N31 pins no selector rate.
  The SPEC needs authored, cited pilot values for all three before any seed; until a dated amendment gives them,
  `run` refuses. This is a protocol question for A and B (and an amendment), not something the runner picks.
- **LIVENESS forks (B3).** Their own kind ("live"), named problem ids, forked from the arm's state at that
  generation, never on the last generation, priced apart in `forks`.
- **VOID first (B4).** The wrapper checks `unjudged` and `engine.void` before its A/A and redraw forks.
- **SHAM-RANDOM (B5).** With `judged=False`, an equivalent check stands: every SHAM-RANDOM candidate has its own
  shadow-verdict line (E5.4).
- **Slots (B6).** KEEP and REDRAW ids are 10g + slot, as `CAP_ROLES`.


## 9. Slice 2 as built (2026-12-15; code PR 86 `6722c4f4`, folds `dfbefb62`; lens A and B round 1 CONFIRM WITH FOLDS)

`read(spec, results, priced=, effect=, repo=)` walks E6.1-E6.9 with design 7 A1's scopes. Real rows refuse until
`E5_SHOWN`, `E8_BUILT`, `LIVENESS_BUILT` and `PRICE_BUILT`; fixture rows read to the first OWED or HALT. A
fixture read therefore ends at E6.3 (E8 OWED). The A/A margin is computed before any step (design 8 A2).

Round 1 folds: `--priced`/`--effect` match a fixed dated line form added by the named commit against its own
parent, in a full clone (prereg section 23); paired SD and correlation use the pairwise forms, so no mean of
anything is computed; E6.5 with no A/A rows is OWED; PRICE keeps A/A and redraw CPU apart; the weight spread
prints per decision. 28 reds; nine mutations of the read each killed.

**OWED in E6.7.** G: no producer records replay ticks asked per generation (B3), and three of its readings have
no dated rule: what "trends up" means, which base ticks are "reserved", and whether replay pools FROZEN and LOOP.
E6.7 reads B, then stops OWED.

**Author's readings, for A and B to confirm or replace (each becomes a dated line).**
1. Positive control (E6.2) pools every arm's EXAM, `keep-before` and `keep-after` sittings (not A/A, redraw or
   live), using the run's `solved` flag at the scorer's presentation cap.
2. B (E6.7) pools every FROZEN and LOOP sitting, A/A and redraw sittings included, as E6.7 says "all pilot
   sittings". The alternative is EXAM and KEEP sittings only.
3. The summary window (E6.8) is the last ceil(G/2) generations, numbered from 0; an EXAM row outside 0..G-1 refuses.
4. E6.8's solved rate is the `solved` flag, at the presentation cap. Section 4 says "within the tick budget B",
   and B only exists after E6.7.
5. Selection CPU (E6.8) prints LOOP's examinee-side CPU on KEEP sittings. Fork `cpu_s` is NOT RECORDED (B3).

**Round 2 (2026-12-15; A and B both CONFIRM WITH FOLDS; folded at code `7ce85358`).** The readings, as ruled by A:
1. Confirmed. The dated line names the one operating rate the sittings ran at.
2. Confirmed with the live-knob sittings excluded (filtered by role in code).
3. Confirmed (prereg section 4).
4. Replaced: E6.8's solved rate is `solved` AND `ticks <= B`, with B from E6.7; without B, E6.8 is OWED.
5. Replaced: examinee-side KEEP CPU prints for every selecting arm (LOOP, SHAM-SELECT, SHAM-RANDOM); fork
   `cpu_s` stays NOT RECORDED.
Section 23's forms carry the AFFORDABLE verdict and need both co-primary rows. B's folds: root and merge commits
refuse, the diff's return code is checked, and the correlation is not printed when an SD is rounding noise.
36 reds; every mutation tried in both rounds is killed.


## 10. Slice 3 as built (2026-12-28; NOT RUN: written while no test runs were allowed; for code review)

The three instruments that `read` waited for. No reading rule changes; no seed is spent; `E5_SHOWN` stays False.

**E8, the run half (E6.3).** `e8_run` sits one key's sittings (N35.1, N35.9) through `EngineBinder.fresh_home`: a
home nothing has used, booted, slept and closed, then one problem on a copy at the rate's start value. An error
while the home is made ready is the setup's: nothing is written. A dead examinee is a fault, never unsolved. An
append-only log holds each sitting's start and row: a start without a row is a machine stop, rerun once and
counted; a second miss refuses; a sitting that raises is a fault, ends the run and is never rerun (N35.7). The
log names the source digest, so no other code continues it. A reserve key refuses unless N35.8's trigger is met.
`step_crossed` reads each main key; FAIL, VOID or REFUSED on either phase suppresses every EXAM-based SD, and NOT
READABLE on any main key stops the read. The null p of the cap plant is now printed per world (N35.5).

**LIVENESS (E6.4).** `LiveReads` compares 0.02 with 0.20 on the KEEP problems of every generation but the last, on
the arm's closed state, fork kind "live". On `cap4d` nothing runs: the step prints BLOCKED (N40.6 item 4).

**PRICE (E6.1).** Every generation has a price row (wall and CPU of TRAIN and EXAM, copy, hash, home size, peak
memory, brain ticks and replay steps with their CPU, replay asked). Fork CPU, the wall time of a sitting and of a
comparison, and the examinee's peak memory are kept. E6.8 prints the seed-to-seed SDs that A2 asked for.
**13c's two prices (built 2026-12-29).** At the end of a finished seed, after its four arms are saved (dated 2026-12-29), each price until a seed holds it, `run_seed`
prices one SHUFFLED-TWIN generation (`EngineBinder.twin_price`) and one sitting with silenced units
(`silenced_price`). Seconds and counts, no score: the twin
sits no EXAM, and the silenced sitting's row is dropped (the scorer's store keeps the scored sitting under the role
"silenced"; nobody opens it). A price that
cannot be taken is printed as NOT RECORDED with its reason and costs the seed nothing. `PRICE_BUILT` is True; real
rows still refuse, because `E5_SHOWN` is False.
- The twin (13a, N43.2) is `train_pose` with three changes: the shuffled label of each text in every lesson, the
  same labels where growth reads them, and FROZEN's lessons and units as its limits. Its attempts are still judged on
  the problem's true labels, so a shuffle that keeps most labels could end it early; fewer is recorded.
- The silenced sitting (13b, N43.3 item 4) clears the `active` flag of the units before the problem is posed, on a
  discarded copy, and refuses if one is active again at the end. For the price it silences ALL carried units, so it
  needs no used set and no draw. The counted 13b still goes through `require_logged_used` and `silencing_resits`.

**Readings, as ruled by A (2026-12-29, 01:50Z; B's answer is owed).** (1) The twin's generation is generation 0, the
cheapest home: a lower end. Its lessons and units print beside FROZEN's, and a short twin says that the price is too low
for that reason too. (2) The silenced price is "a sitting with all carried units silent", neither a lower nor an upper end
of the counted sitting's, with the ordinary sitting of the same problem beside it. (3) `cap4r` has no taught pose and no
served sitting, so both print NOT RECORDED there; `cap4d`'s seconds are no price for `cap4r`. (4) True labels, for the
price only. **Owed before a counted twin arm is frozen:** a dated line by which the lesson count alone ends each twin
problem and no verdict may (N43.2: exactly FROZEN's `taught`), and how a twin problem is marked when FROZEN's was solved.

**Author's readings, for the reviewers to confirm or replace.**
1. LIVENESS is read on FROZEN's state: no selection shaped it, and FROZEN sits no KEEP problem otherwise.
2. A seed's move is the size of the difference between its mean KEEP costs at the two ends over its generations
   (not the mean of the sizes, which noise alone would raise); LIVE needs more than half of the seeds.
3. NOT READABLE on one main key stops the read even if another key FAILS (the stricter of the two).
4. The campaign price multiplies the pilot's four arms by `g10_design`'s cap at that file's own worked inputs and
   says so: the claimed effect is owed (14b), so the campaign's own cap doesn't exist yet.
5. The runner's peak memory is the process's so far, so it never falls from one arm to the next.
6. Any exception in an E8 sitting is a fault, running out of memory included.

**Answers of A and B, joint (2026-12-28, 17:49Z and 17:52Z).** Readings 2, 3 and 6: yes. In the code: each
generation's difference is printed with its sign (2); a FAIL keeps its stop beside a key that is NOT READABLE (3); a
`MemoryError` that Python raised is a miss like a machine stop, rerun once in a new process, counted by itself (6,
N35.7's dated line). A dead examinee is a fault in an E8 sitting and in an arm's own EXAM sitting.

**Owed before any E8 seed (F):** one practice sitting on a fresh home with a served `cap4d` id.
