# One grower T2 + T3: percept admission at adoption (dated record, 2026-12-05; nothing built yet)

Status: CONFIRMED by cloud reviewers A and B at da285670, with the additions folded in r2 below (section 6). Design: docs/handoff/ONE-GROWER-DESIGN-1016.md (PR 21),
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
   G3 2.6. Red: a fit that draws candidates without reporting them fails the count check against the scratch instance's
   own draw count.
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

## 6. Additions folded in r2 (reviewers A and B, 2026-12-05)

- **Provisional placement is option (a), a reviewer-level provisional, under four locks** (birth rows are permanent):
  1. *Marked in the row.* Each birth row carries `placement_source = "provisional: G7 D6 fixture"` and the exact inputs
     (site, centre_um, density_per_mm2), so it can be re-derived and is never read as a measurement.
  2. *Superseded, never edited.* When G4's Part B records a density, a dated "placement_revision" row is appended per
     provisional unit, and restart takes the latest label. Red: a fold that returns a provisional label while a revision
     row exists. Once Part B lands, a new birth still using the fixture fails the gate.
  3. *No consumer while provisional.* The gate reds any reader of position, x_um, y_um, site, region or membership on a
     provisional-marked unit.
  4. *Dated expiry.* A shrink-only debt entry names the provisional placement, expiring 2026-12-31 (D-716's renewed
     date). A battery past that date stays red until Part B lands or the owner extends it.
  - Disclosed: with the site fixed, the label gate's region check always passes for percept units, so it gives no
    evidence about them until Part B.
- **Problem id "percept" is PROVISIONAL.** With one standing id, G3 2.6's K = 3 budgets per problem lifetime would stop
  percept growth for good after three budgets, against the owner's no-ceiling target. That is settled with D-1 at T5;
  this build does not waive the cap. T2 + T3 write no budget rows for the percept problem, only births.
- **Inherited rows.** Before the build, a T1-fixture check shows existing input rows survive a refit unchanged (fit's
  grow-on-top init_W path). CI0's presize path (`presize=`, drawn at the first refit) is NOT on this base (PR 18); it is
  on the CI-IN/CI0 stack (PR 14/16). Under reading 1, presized units enter the active network at the first adoption, so
  they pass the same admission, with no exemption. If T3 lands on main before CI1's data, CI1's A-section must re-read
  the grower path (inferred, not traced in the presize code).
- **A refused restart fails safe, as R2 does.** A blob W that differs from the birth rows refuses the growth restore: the
  engine boots with no grown model and growth closed (the refusal is named in state and a fault counter), no repair row
  is written, and the lake is untouched.
- **Non-persisting brains** run guard 2 against the tickets' row digests held in memory. At least one guard-2 red builds
  a persisting brain.

## 5. Verification owed on the operator's machine

T1's byte-identical percept fingerprint and the T0 five-arm comparison ("fingerprint unchanged except label fields") are
pinned to the operator's machine; they fail in the cloud container even on the untouched base branch.

## 7. Additions folded in r3 (reviewers A and B on 5585b59e, 2026-12-05; no guard changed)

- **GAP4 r11 section 12 / r21-FROZEN read** (PR 18 at 25c4cbcc, docs/handoff/gap4/). It confirms option B: OPEN-2 (a)
  puts the post-fit ask after the prune and survivor re-index and before scoring, a refusal returns before adoption,
  and "the post-fit ask does labels only". This build writes NO budget rows and builds no budget refusal (that is
  GAP4 step 10); r21's starvation disposition (a never-grown engine refused whole by the budget) cannot fire here.
  Step 6 ("the grower.py admission body") requires first ONE named density fixture constant used by the three src
  sites and the tests, then a STATIC source red (no numeric density literal outside that constant). This build lands
  both. Not closed here: the post slot (`engine.admission`) still has no production setter (that is the budget half);
  its D-716 disposition stays open and is not claimed. The `record_units(encoder=)` keyword gets its production
  caller (the percept admission), which closes that one.
- **Guard 2 matches pairs, not a multiset.** Each active row i is matched by (unit id at position i, row digest)
  against the birth row of that id; identical rows are tolerated only because two ids may carry the same digest. The
  count check stays. Extra reds: drop one of two identical rows; swap two different rows (rows reordered against the
  blob's readout columns). The duplicate-row count is reported at each adoption.
- **Cause of the identical rows (reviewer B's suspicion, CONFIRMED by code read, not changed):** `NGSNN.__init__`
  seeds `torch.Generator().manual_seed(seed)` and `_refit` builds `NGSNN(seed=self.seed)` at every refit, so every
  refit replays the same candidate stream; a candidate equal to an earlier adopted row can win again. A duplicate adds
  no capacity but counts as admitted under P0. Fixing it changes the percept fingerprint and is out of T3's scope;
  it is reported for the owner, not fixed.
- **Legacy migration (pre-ledger growth), one function, copies only.**
  - Rows: origin "legacy" (never "born"), ticket an explicit null, problem id `"legacy-pre-ledger"` (distinct from
    the live `"percept"`), the sha256 of the growth blob and its lake record position, the code commit (read from
    the package's git HEAD when available, else "unknown") and the UTC time of the migration, placement absent (no
    `place_labeled` is run to invent one). Legacy units are reported apart as pre-ledger units and never count toward
    the admitted figure or any problem's budget spend.
  - What stops reuse: runs only from the restart path and only inside the one named migration function (static gate
    rule); only when the ledger holds no percept birth row and no `legacy_migration` marker, and only for a blob
    written before the cutover. Lake order is PROXIED by the blob's format: every blob written after the cutover
    carries a `unit_ids` array, so a blob with `unit_ids` and no birth rows is refused, never migrated (disclosed: the
    proxy, not a lake-position comparison). Writes every row of the blob in one batch (count and digest list equal to
    the blob's W) plus one `legacy_migration` marker row. A dated expiry (2026-12-31) is a shrink-only debt row.
  - Reds: a second legacy batch after the marker; a legacy row after any gated birth; a legacy call from any other
    function; a count mismatch or an extra row; a post-cutover blob with no birth rows refused, not migrated.
  - HARD STOP. The migration writes permanent rows into the operator's real lake once and cannot be taken back. It is
    built and tested on copies only. It runs only when the Brain is constructed with an explicit
    `migrate_legacy_growth=True`; without it, a ledger-bound restart that finds pre-ledger growth fails safe (no grown
    model, growth closed, named fault, lake untouched). The first restart on the live lake needs the owner's go-ahead
    and a backup of brain_lake.bin first. Nothing in this build passes that flag.

**The migration is OUT (2027-01-02, A + B; replaces the legacy bullet above).** The living brain's one neuron without ids
is, at its last save, no better than a guess (accuracy 0.4833, its majority floor), so it is not brought back. Its record
stays in the lake. A growth record without unit ids is refused and closes growth, as before. A home with one starts
growth fresh, with the owner's yes, by one appended record with no units (test_after_a_record_with_no_units_growth_is_a_new_brains).
Rows of the migration exist on trial copies only and are refused; f9fccb6de still opens those.

## 8. As built (2026-12-05), with what changed from the text above (for reviewers A and B)

- **Guard 2 at a restart is a SUBSET check, not equality (GUARD CHANGE, needs a reviewer read).** Brain saves the
  growth blob at sleep entry and on close (`_flush_growth`), while refits run during sleep, so the blob always lags
  the ledger by the refits since the last save. An exact check would refuse every ordinary restart. As built
  (`grower.check_restored`): every blob row pairs by position with a journaled unit of the same (id, digest) (births
  ever written, plus migrated legacy units), ids unique; journaled units absent from the blob are the lag window,
  COUNTED (`engine.last_restore["lag_units"]`), never refused and never repaired. Reds kept: changed row, swapped ids,
  unknown id, post-cutover blob with no births. Lost: a unit retired after the blob was saved comes back live (it is
  in the blob); units born after the save are lost at restart and stay "born, never retired" in the ledger. The
  alternative (save the blob after every adoption, then check exactly) changes Brain's save cadence and lake growth;
  not taken without a ruling. Guard 2 at adoption (`check_active`) is exact as written.
- **Placement byte-identical.** `place_labeled(roles=None)` with the incumbent seed gives exactly the old `place`
  draw. Measured in the cloud: growth fingerprint and placement equal to the base branch at every 20-tick checkpoint,
  seeds 7 and 9000-9002, 600 ticks (relative check; the absolute T0/T1 pins are the operator's machine's).
- **D-716 dispositions.** Closed: `record_units(encoder=)` now has its production caller. NOT closed: the post slot
  (`engine.admission`) still has no production setter (the budget half, GAP4 step 10).
- **Gate tables.** Creation debt 2 -> 1 (the refit row retired; the restore row stays for blobs that predate
  placement). Row-growth debt 2 -> 0: `NGSNN.fit` is the one named CANDIDATE_COMPUTATION exemption; ng_snn's
  `_novelty_control` moved to the out-of-scope list (a self-check harness arm, never adopted). GROWN_SEGMENTS'
  percept admit point is `grower.admit_percept` (ticket spent first); the taught segment keeps `admit_rows`.
  KNOWN_PROVISIONAL holds the two dated rows (placement, legacy migration), red past 2026-12-31 or when stale.
  New static rules: density literals (GAP4 r21 6.4), one writer of the engine's `_model` / `_unit_ids`.
- **Found by the one-writer rule:** `instruments/readout_staleness._plant_once` (L1b-STALE's PLANTED control)
  rotates a throwaway engine's W on purpose. Listed as a reviewed write; guard 2 now refuses that engine's next
  adoption, so a re-run of that arm fails closed. Disclosed, not worked around.
- **Lock 3 (no reader of a provisional placement)** is not enforced at runtime in this build: today no code reads
  a percept unit's position or region (growth_coverage_gate's disclosure line), and the dated debt row reds on
  2026-12-31. A runtime refusal in `labels_by` is owed before any reader is added.
- **STOP: a frozen arm conflicts with the label gate.** T0's five-arm baseline (g3-t0-baseline.md, its
  `neuter_place` arm) and the placement null (s1-placement-null.md, `test_placement_charge_null`) replace
  `placement.place` with the constant (0.5, "Layer 2", 1). Depth 0.5 is Layer 3's band, so the label gate now refuses
  every such unit and that arm grows nothing; `test_placement_charge_null` reds in the cloud, and T3's own acceptance
  check (the T0 five-arm comparison on the operator's machine) will red on that arm. Not changed here, because both
  arms are recorded. Recommended: a dated amendment to both records that makes the constant gate-consistent,
  (0.2, "Layer 2", 1); checked in the cloud, the null test then passes unchanged in its claim (placement still
  moves no downstream key).
- **Persisting Brain with no owner store.** If R2's boot leaves `_g9_store` None, the grower runs with no ledger;
  the next ledger-bound restart then refuses its blob (no births). Fails safe, disclosed.
- **Duplicates measured.** Identical rows appear (seed 7: 2 at the last adoption of 600 ticks); counted in
  `state()["admission"]["duplicate_rows"]`.

## 9. Reviewers' read of 12bc7fa9, folded (r4, 2026-12-05)

- **Restart check: watermark, exact up to it (supersedes section 8's subset check).** Each growth save records
  `ledger_watermark` = the ledger's row count at the save. At a restart, the blob's (id, digest) pairs must be
  EXACTLY the units active at the watermark (births minus retirements up to it, plus completed legacy units): a
  missing unit, an extra unit, or a unit retired by then refuses. After the watermark: a retirement is honoured (its
  row is dropped, never brought back); a birth is REINSTALLED from its birth row (frozen input row and bias; readout
  and instrument columns zero until the next refit re-solves them). So ledger and brain agree after every restart.
  A blob with ids and no watermark, or a watermark past the ledger's end, refuses. Reds: a save that dropped a row; a
  unit retired before the watermark still in the save; the same retirement after the watermark honoured; watermark
  missing or beyond the ledger. Not taken: saving growth after every admission (no change to Brain's cadence). The
  restored `acc` is the blob model's until the next refit (disclosed).
- **The gap premise (reviewer B), answered by code read, no live data read.** `close()` runs `_close_rest`, which
  calls `_flush_growth`; the daemon (engine/learn_daemon.py) reaches `close()` through `_shutdown` both on its
  restart-for-a-new-commit path and through `atexit`. So a clean exit leaves a zero gap. A gap remains after a hard
  kill (atexit does not run on SIGKILL or a Windows TerminateProcess), after a crash, and when `_flush_growth`'s bare
  `except` swallows a save failure; that swallow is silent today (its own docstring says so). With the watermark, a
  save that dropped rows now refuses instead of reading as lag. Which of these happens on the operator's machine is
  NOT measured; it needs the live daemon's exits read there.
- **Legacy migration: marker first, idempotent completion, lake order.** The `legacy_migration` row is written
  FIRST with the full plan (count, unit ids, row digests, blob sha256 and position, commit, time), then the rows. A
  crash after row k leaves a k-row prefix: the fold refuses it as incomplete, and a re-run with the owner's go and
  the same blob writes rows k+1..n and nothing else; a re-run after completion writes nothing. A different blob
  refuses. The blob's lake position must precede the first percept ledger row (Brain computes it, only on the
  migration path, with `home.first_goal_row_position`). Reds: crash after row 2; extra unplanned legacy row; a
  legacy row after a gated birth; a blob after the ledger's first row.
- **Lock 3 is now a static red.** `unit_label_gate.label_reader_findings`: every src function reading a placement
  label key (position, site, region, x_um, y_um, membership, placement_inputs) by constant subscript or `.get` is
  listed in KNOWN_LABEL_READERS with why it does not read a provisional percept placement (16 rows: the gate's own
  checks, laminar depth reads, the birth-row copy, taught-segment wiring, H01 instruments); a new reader reds; stale
  rows red. Blind spots disclosed in the table's comment.
- **Placement inputs store the number** (2.7e4) and `density_source` (placement.DENSITY_FIXTURE_SOURCE; no
  versioned fixture record exists).
- **Expiry test:** `test_the_battery_goes_red_after_the_provisional_expiry` (the gate's `--assert` returns 1 when the
  date is past 2026-12-31).
- **Placement-null depth 0.5 -> 0.2:** dated amendments appended to s1-placement-null.md and g3-t0-baseline.md;
  both tests carry the new constant. Condition: the T0 `neuter_place` arm reproduces its recorded growth fingerprint
  on the operator's machine, label fields aside.
- **Duplicates:** fixed in its own commit and row (section 10).

## 10. PRE-REGISTERED ROW (written before the change is measured): per-refit candidate seed

Sample-size status (dated 2026-12-10): DEV_MEASUREMENT, section 10

2026-12-10: dev seeds, no counted claim.

**DATED 2026-12-10 (A+B compose ruling at 45a73a1f3): DEV_MEASUREMENT, no claim.** This section measured a
mechanism on DEV seeds (7, 9000-9003, 600 ticks); it has no sample-size statement and is not a counted row. The
"Before"/"After" tables and the "Read" line below are dev measurements, not a result; text citing this section says
"dev seeds". If a claim is ever made from it, a sized row (Sample size (P1)) is owed at that freeze.

- **Defect.** `_refit` builds `NGSNN(seed=self.seed)` at every refit, so every refit replays the same candidate stream
  and a candidate equal to an already-adopted row can win again (identical units: no capacity, counted as admitted).
- **Change.** The fit's seed becomes `zlib.crc32(f"ngsnn-refit:{seed}:{batch}")`, batch = the admission's batch id
  (the ledger's next batch id when bound, else the engine's counter, carried in the growth blob as `next_batch`):
  durable and deterministic across restarts. Placement seeding is unchanged. CI1's frozen grower is not touched.
- **Prediction.** Identical rows at adoption fall to 0 on the dev stream (seeds 7, 9000-9003, 600 ticks); growth
  fingerprints change on every seed (so T0/T1 must be re-pinned on the operator's machine). No claim about accuracy.
- **Red.** After the change, two consecutive refits draw different candidate pools (a test compares the first
  drawn candidate row of two refits).
- **Before (cloud, head 0c99e9c8; [fingerprint, units, accuracy] at 200 / 600 ticks; max identical rows at one
  adoption; refits with any):**
  7: [1636660599, 8, 0.5667] / [1080397879, 19, 0.7167]; 2; 5.
  9000: [791671197, 11, 0.7] / [3117961899, 12, 0.7667]; 1; 1.
  9001: [3600928827, 7, 0.65] / [4088206644, 15, 0.6333]; 0; 0.
  9002: [3161071071, 10, 0.6] / [3151752556, 14, 0.7833]; 2; 6.
  9003: [1005031349, 7, 0.5833] / [196569952, 21, 0.7833]; 0; 0.
- **After (cloud, same stream and checkpoints; measured once the change was in):**
  7: [2777378561, 7, 0.6667] / [193508816, 27, 0.7167]; 0; 0.
  9000: [4067203800, 7, 0.7167] / [2643938590, 9, 0.75]; 0; 0.
  9001: [1253253905, 6, 0.6] / [417022654, 13, 0.6333]; 0; 0.
  9002: [2329612558, 9, 0.7] / [1447872635, 20, 0.75]; 0; 0.
  9003: [2930927942, 12, 0.5167] / [761903924, 20, 0.7167]; 0; 0.
- **Read (DEV seeds only; dated 2026-12-10: a dev measurement, no claim).** The prediction held: no identical rows at any adoption on any of the five seeds; every fingerprint moved. Unit counts and accuracy moved both ways (no claim). The batch cursor advances at every admission (zero-birth refits too) and never falls below the ledger's next batch id. Found while testing: a ledger-less engine could reuse a retired unit id (its id high-water mark was never advanced); fixed. T0/T1 and every pinned percept fingerprint must be re-pinned on the operator's machine.
- **Test touched by the seed change:** two GAP4 slot reds (`test_gap4_refit_admission_slot.py`, red 3 and red 8)
  asserted `growth_fingerprint` unchanged across refused refits. The fingerprint covers `acc`, which a refused refit
  legitimately re-measures on a fresh slice; it matched only by coincidence on the old stream. The reds now assert the
  SUBSTRATE frozen (same model object, W/b/beta bytes, units, placement), which is their stated claim.

## 11. r5: reviewer A's C1 on 729333e3 (restore fails closed), and two noted items

**C1, folded.** `restore_growth_state` is now a wrapper over `_restore_growth_state`. When the restore does not
install (no blob, foreign format, missing array, shape mismatch, or ANY exception in the rebuild) on an engine whose
ledger holds an active percept unit, it sets `growth_refused` (guard 2, named reason); an unreadable ledger at that
point also closes growth. `restore_percept` turns any exception in the ledger-bound rebuild (KeyError, strict zip,
reshape) into `_refuse`, whose reason now names the exception type. Brain's `except Exception: pass` around the
restore is left as it was: nothing reaches it from this path any more. Reds: `test_restore_fails_closed_when_the_
ledger_holds_units_and_the_blob_does_not_install` (missing, corrupt, wrong format, missing array, shape mismatch, a
planted KeyError in the rebuild; each: growth closed, 200 further ticks, no row written). Control:
`test_restore_with_no_blob_stays_open_on_a_first_boot_and_without_a_ledger`. The legacy crash-after-row-2 test now
reads the crash as a refusal (growth closed) rather than a raise; the re-run still completes the batch. The
unit-label gate's creation-site debt key follows the body to `_restore_growth_state` (same row, same reason).

**Noted, not changed.** (a) Watermark read after the model snapshot in `growth_state_bytes`: an admission between the
two makes the next restart refuse, which fails safe; on the live brain the refit (`_sleep_tick -> neuro.tick`) and
the save (`_flush_growth` from `_enter_sleep`) run on the tick thread, and `close()` at exit is the one other caller;
no lock is added. (b) Scale: each save and each refit walk the ledger rows (`rows()`, `next_batch_id`), and a restart
folds them twice, so these are O(lake). At millions of units this needs the watermark to be a lake position that
journal piece 2's consolidation keeps stable, plus an incremental fold; logged for piece 2, not built here.
(c) Reviewer B's item: `_flush_growth`'s bare except stays silent; a counter is left to the brain's owner (no
reader exists to consume it).

- DATED 2026-12-06 (lock 3 amendment; A+B relay 11:21Z; trace in g3-t0-baseline.md "neuter_place trace"): lock 3 names
  the SIGN as a provisional-path field CONSUMED by T4's Dale bound (never "non-consumed"). Its source, from the code, is
  H01's measured `cortical_prior.LAYER_E_FRACTION` (conditioned on the H01-occupancy layer), not the G7 D6 fixture; the
  fixture sets only x_um/y_um. The red "every sign draw reads the registered fraction" holds by construction today
  (`placement.assign_sign` is the only sign draw for cortex `place`/`place_labeled` roles=None). OPEN for A+B: the
  relay's expiry "when G4 Part B records a real density and E/I share" assumed a fixture E/I ratio; Part B records
  density, which moves x/y, not signs. Whether the sign gets its own expiry is theirs to say.
- DATED 2026-12-06 (lock 3 sign status; A+B relay 11:25Z, objection-only): the sign inherits the status of the layer
  draw. place()'s layer probabilities are `cortical_prior.LAYER_OCCUPANCY`, a measured, registered H01 entry
  (goog14r0s5c3_e_i_ratios_feb_2023.csv, 13,833 cortical neurons; accuracy bound = H01's layer assignment, 91.95%
  adjacent-layer agreement), read by `place` through `DEPTH_BANDS`/the occupancy weights; it takes no site, centre or
  density input. The sign's own fraction is `cortical_prior.LAYER_E_FRACTION` (same source). Both are measured, so the
  SIGN HAS NO EXPIRY and the disclosure drops "provisional" for the sign. The provisional fixture's expiry (G4 Part B)
  covers x_um/y_um only; Part B moves no sign.

- 2026-12-14 (dated pointer): section 10's key was replaced by `refit_seed(seed, batch, tick)` in the
  oracle FIX ROW step 3 (a271c38f4, ORACLE-BLOCK-RESULT-1212.md dated line of 2026-12-14): a refit the
  slot refused after the fit advanced no batch id, so the (seed, batch) key replayed one stream.
