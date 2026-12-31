# G10 alpha (a) RETENTION under other problems' teaching: INTENTS r0 TEXT (pre-data, 2026-12-07, G3)

Written now as text (A+B 04:35Z); runs straight after (c), on (c)'s form, with fresh seeds. No "combines and
remembers" line goes to Luan until this passes. No live home.

## 1. Threat list: every shared channel into Q's held reads

| # | channel | how it can move Q's answer | held by construction? | tested here |
|---|---|---|---|---|
| T1 | grown units / freeze | another problem's teaching changes unit 40 (w_in, theta, out) if units are shared | YES on this fixture: each actor builds its own population (multi_problem_port off); unit 40 is Q's. Under a shared population (port step 2b) the freeze set gates it | report only (fingerprint of unit 40 before/after) |
| T2 | keyed return rows / Q's freeze mask | rows into unit 40 learn on Q's teaches only (Q's port view) | YES: another actor's teach never applies Q's port; Q's freeze mask (population.frozen) is checked | Q's port weights equal before/after |
| T3 | the pool (THE reservoir) | Q's reader reads pool features; any change to the reservoir's structure or weights changes Q's codes | NO: shared. Each event reads a reset fork (reset_carriers, count 0), so carried state is not a threat; structural change is | YES: Q held reads + reader leads after the other problems' teaching; pool fingerprint before/after reported |
| T4 | the reader's feed (w_feed) | feed rows map unit 40 into pool lines | YES for existing lines (rows fixed at bind); a line joined later takes a zero row (join_fed_unit). Pool growth changes n | report only (feed digest) |
| T5 | the parts' own teaching | continued teaching of ii.xor / ii.twin changes their answers -> delivered answers -> Q's afferents | NO in general (piece 2 refuses plain teaching of a solved part and requires every part solved for a composite solve; the fixture plants part answers) | YES: parts taught further on their real path (planted answers off for the parts' reader) and Q read through the parts' real answers |
| T6 | Q's own reader learner | only Q's teaches deposit on it | YES (per-actor learner) | Q reader snapshot equal before/after |

## 2. Protocol (outline; fixed before seeds after A+B read)

- Phase 1 = (c)'s run to epoch 40 on fresh seeds (S-high; PATH SHOWN required to enter phase 2; others reported).
- Phase 2 (other problems' teaching), Q not taught: (i) bind and teach one unrelated posed problem P (proposed
  i.S0C0, not a part, not Q) for 40 epochs; (ii) continue teaching both parts for 40 epochs on their own path.
- Reads after phase 2: Q's held read on all 4 combos (argmax over ALL labels), reader leads vs m_r, the unit's own
  spikes and polytope; T1-T6 digests.
- Verdict: RETAINED = right x4 with every lead >= m_r and the unit's role polytope still passing; RETAINED BELOW
  FLOOR = right x4, some lead < m_r; NOT RETAINED. Each threat's "held by construction" claim that fails its digest
  = INSTRUMENT FAULT.

## 3. Open for A+B

- P's identity (i.S0C0 proposed) and whether P shares the pool only, or also a population (port step 2b).
- Whether phase 2 (ii) teaches the parts with real readers (then the parts' answers may change, T5) or keeps them
  planted (then T5 is untested).

## 4. r1 (2026-12-07 ~04:55Z, pre-data): A+B 04:37Z answers folded, plus two code facts

Code facts found while folding (both checked on build 52dbc85e, report-only probe, no seeds):

- F1. A composite cannot join a shared population: `PosedActor.__init__` refuses it
  ("composite: no shared-population join (alpha route r1)"). Probe on a Brain built with
  multi_problem_port=True: ii.xor and ii.twin bind under the port; Q's bind is refused.
- F2. There is no Brain-level "normal loop with growth" for a posed problem yet (that is T6's posed
  loop on the one grower, still owed). On a Brain a posed problem grows only through the door's admit
  op (`_g9_apply_source` admit), as test_g9_posed_actor._admit drives it.

Protocol r1 (replaces sec 2 where they differ):

- Home: one throwaway Brain with multi_problem_port=True. ii.xor, ii.twin and P share ONE population
  (port step 2b) and the pool; Q shares the pool and keeps its own population (F1). So for Q, T1 is
  held by construction (refusal), reported as such with unit 40's fingerprint before/after; P's growth
  can reach Q only through the parts' answers (T5) and the pool (T3).
- P by a written rule (A+B: "i.S0C0 if it fits, cited"): P = i.S0C0 if it is registered in
  taught_problems.PROBLEMS (it is), is neither a part nor Q, and binds under the port beside the parts
  (checked in preflight; if the bind is refused the run stops, nothing substituted).
- Parts get REAL taught readers (planted answers off): phase 0 teaches ii.xor and ii.twin on their own
  path until each is solved (their own solved rule), cap E_P = 200 epochs each; a part not solved by
  the cap = run VOID (reported, no Q read). Then phase 1 = (c)'s plain S-high run to epoch 40 with Q
  reading the parts' real answers (out born 0, label_1a_margin, m_r 0.2029078); PATH SHOWN at 40 is
  required to enter phase 2, otherwise the run is reported at its phase-1 tier only.
- Phase 2, Q not taught: P runs 40 epochs of its own teaching, then the parts 40 more epochs each on
  their own path. P's growth (F2): at the end of epochs 10, 20, 30 and 40, if P's held read is not right
  on every item, the posed certificate (P's own posed_keys + capacity certificate) is read; CAPACITY
  admits ONE unit through the door's admit op into the shared population, under the existing admission
  gates (ticket, ledger, band OFF as in every run so far). Candidate = the door's existing constructed
  shape (disclosed: not a learned source). Reported: admissions, retire attempts (none are made by this
  protocol; any made by the code are listed), population size before/after, pool fields
  (fingerprint, n), feed digests. 0 admissions = "T1 not exercised" (never "T1 held").
- Reads after phase 2: Q's held read on all 4 combos through the parts' REAL answers, Q's reader leads
  vs m_r, unit 40's spikes and its role polytope; the parts' own held reads; T1-T6 digests.
- Verdicts (A+B): RETAINED = right x4, every lead >= m_r, role polytope passing; BELOW FLOOR = right x4,
  some lead < m_r; NOT RETAINED = otherwise. A part whose answers changed in phase 2 is reported by
  item with Q's read under it (a Q change caused by a part change is "part moved", named apart). A
  "held by construction" threat whose digest moves = INSTRUMENT FAULT.
- Seeds: 8 fresh, claimed after A+B confirm r1 and after the build sha (if any) is sent (B's rule).

Open for A+B (r1):
- Q1. F1: accept Q in its own population (recommended; lifting the r1 refusal is its own design row)?
- Q2. F2: P's growth through the door admit op with the constructed candidate shape (recommended), or
  hold (a) until T6 gives a Brain loop with growth?
- Q3. i.S0C0 is a SEPARABLE cell on the delayed-cue family, so 0 admissions is likely ("T1 not
  exercised"). Add P' = i.S0C1 (needs capacity; dated note 2026-12-21: word-level CAPACITY, posed
  need unread) as a second, beside arm so the population actually grows? Recommended yes, beside only.

## 5. r1 fold (A+B 2026-12-07 04:50Z)

- Q1 answered: take r1 now. P shares the parts' population and Q's pool; Q keeps its own population.
  Report P's admitted units and every changed pool field (A).
- Scope line (B), carried on every quote: "T1 for Q is held by construction because Q has a private
  population; retention of a composite inside a shared population is untested."
- OWED NEXT after (a): the design row that lifts the r1 refusal (composite inside a shared
  population). Scale line: at millions of neurons a composite cannot keep a private population, so
  this row is required before any scale claim. The (a) read is re-run inside the shared population
  once that row lands.
- Q2/Q3 (door admit op with constructed candidate; beside arm P' = i.S0C1) carried as recommended
  unless A+B say otherwise before the seed claim.

## 6. r3 RE-CUT on the port Brain (2026-12-07 ~06:25Z, pre-data; build 8ecbd7a8; A+B 06:00Z Q4)

Label on every quote (A+B): "one part real (twin, label arm), one planted (xor); T5 tested for twin only".
Twin depends on the owed one-rule decision for posed readers (O3 stays composite-only). Scope: retention of
a composite INSIDE the shared population (step 3 (S)); no live path.

Home: one throwaway Brain, multi_problem_port=True. Bind order: ii.xor (planted, units 0-2), ii.twin (real,
RSTDP_D label arm, units 10-11), Q = c1d composite (unit 40, (c)'s q_factory: out born 0, label_1a_margin,
m_r 0.2029078), all in ONE population (step 3). Preflight (no seeds, dev seed 0): the three bind; P binds
after; if any bind is refused the run stops, nothing substituted.

Phase 0 (twin real): ii.twin taught on its own path with RSTDP_D until its held read is right on all 4
items (its own solved rule), cap 200 epochs; then the door's solved op (freeze set written). Not solved by
the cap = run VOID. ii.xor: answers PLANTED exactly as (c) (alpha_learnability's planted respond), marked
solved through the door's solved op (B1: a real xor needs a selective unit; unit-source row).

Phase 1: (c)'s plain S-high run of Q to epoch 40, Q reading twin's REAL answers (door on-demand fill,
part_turns) and xor's planted ones. PATH SHOWN at 40 enters phase 2; otherwise the run reports its phase-1
tier only. After PATH SHOWN, Q is marked solved through the door (every part solved; S4 freezes unit 40).

Phase 2 (Q not taught): P = i.S0C0 binds into the shared population and is taught 40 epochs; beside arm
P' = i.S0C1 (registered, neither a part nor Q, binds under the port: cited in preflight). Growth = door
admit at epochs 10/20/30/40, labelled "growth by door admit at epochs 10/20/30/40, not the brain's own
loop" (Q1 below for the trigger). Each admission row: epoch, certificate kind + why (branch K arm read),
candidate ids, outcome (admitted / refused + reason), composite_refused_not_silent_session_only after it,
population size. Then 40 epochs of plain teaching attempted on each part: solved parts are frozen (the
door refuses a solved learner's teach: G9_SOLVED_FROZEN), refusals counted.

Reads after phase 2: Q's held read on all 4 combos through compose_held_read (twin real, xor planted), Q's
reader leads vs m_r, unit 40's spikes and role polytope; twin's held reads item by item; F5: unit 40's
spike count during every P/P' event and held item (expected 0); the free-check field list (T1 Q unit, T2
Q's keyed rows, T3 pool, T4 Q's feed column, T5 parts' held answers, T6 Q's reader) before vs after.

Verdicts: RETAINED = right x4, every lead >= m_r, role polytope passing ("held by join silence" quoted for
the feed channel, with the refusal count); BELOW FLOOR = right x4, some lead < m_r; NOT RETAINED =
otherwise. A twin answer that changed is reported by item with Q's read under it ("part moved", named
apart). A moved Q carrier field (T1, T2, T4, T6) is a FINDING named by field (no longer held by
construction), never silently passed. VOID: more than 2 of 8 seeds VOID = INCONCLUSIVE.

Seeds: 8 fresh (proposed 50158-50165, above the last spent 50157; repo scan before the claim), claimed
after A+B confirm r3 and after the driver sha is sent (B's rule). Cost: phase 0 up to 200 epochs x 4 items
per seed, plus (c)'s 40 epochs, plus 2 x 40; several minutes per seed and arm.

Open for A+B (r3):
- Q1. Growth trigger: every posed certificate kind that licenses admission today is withheld (branch K's
  CAPACITY kinds return UNRESOLVED with CONE_ADMISSION_WITHHELD; point 6 reads UNRESOLVED), so a
  certificate-gated admit gives 0 admissions ("T1 not exercised"). Options: (i) keep certificate-gated
  (honest, likely 0 admissions); (ii) FORCED threat admits at 10/20/30/40 whenever P's held read is not
  right x4, certificate read and reported beside, labelled "forced growth (threat test), not a certificate
  decision" (recommended: it is the only way the population grows under Q here).
- Q2. Candidate shape: the grower's draw shape (GrowthLoop.grown_source's trace_train call), as the held r2
  driver did. OK?
- Q3. Twin's solved rule: its own held read right x4 (as phase 0 of r1), then the door's solved op. OK?

### 6.1 A+B answers (06:18Z, relayed by the coordinator) and seed claim (pre-data)

- Q1 = (ii) forced threat admits, labelled "forced growth (threat test), not a certificate decision",
  certificate kind beside. Per checkpoint: candidates offered, joined, refused, refusals by actor,
  population size before and after; 0 joined = "T1 pressure all refused".
- Q2 = the grower's draw shape, cited: growth_loop.py GrowthLoop.grown_source, `trace_train([0.1] *
  learner.n_in, 1.0, 12, 8.0, items, 0.05, 20, seed=key)` and `GrownUnit(counter, row, 1.0, 12, sign,
  responses)`; key = candidate_stream_key(seed, problem_id, ordinal). Here sign -1 and out born 0
  ("constructed part": the draw is the grower's, the admission is the door's).
- Q3 = twin is solved by the loop's own predicate (growth_loop.held_items all right, then
  growth_loop.emit_solved). xor and Q are "marked solved by the test (door op), not by its own rule".
- PREFLIGHT FINDING (dev seed 0, no claimed seed; driver f77fedef): the fixture `_bind`'s generic units
  (w_in 0.1 on all 52 lines, theta 0.5) fire on Q's held items, and the composite silence judge refuses
  P's bind. Change (before any claimed seed): P binds ONE unit in the grower's draw shape (ordinal 0;
  forced admits continue at ordinal 1). On dev seed 0 that unit is still refused for i.S0C0 (unit 50
  fires on c1d's held items) and joins for i.S0C1. A bind refusal is the verdict "P REFUSED AT BIND
  (T1 pressure all refused)" for that run, with digests before/after; it is not a VOID and not a stop.
  Dev seed 0 also showed: twin solved at epoch 116 by the loop's predicate; phase 1 PATH SHOWN; Q's
  digests unchanged after the refused bind.
- SEEDS CLAIMED: 50158-50165 (repo scan clean above the last spent 50157), G3, for this re-cut only.
  Board line sent to the coordinator. No seed runs before A+B's go on the driver sha.

### 6.2 Re-run clearance (A+B 07:13Z, relayed) and claim (pre-data)

- 50158-50165 are SPENT (container kill; 7 seen verdicts are disclosed partial output, never pooled).
- Why-look accepted (cause (c), detector). Driver fixes and reds are in tests/test_alpha_retention_port_driver.py.
- CONDITION CITE (from code at 4b161679): no src check on the run's path is fail-closed on a move of the
  population-wide `PosedActor.held_digest`.
  - `Brain.composite_held_digest` (brain.py ~6848): no src caller; tests only.
  - The Q solve row `composite_solved.parts[p].digest` (brain.py ~7466): recorded and shape-checked only
    (posed_problem.py ~1097); never compared.
  - R-PART-CHANGE (brain.py ~6771-6795): compares PROBE ANSWERS (`_g9_composite_probe`), not digests, and runs
    only on a retire, which is not on this run's path.
  - `part_reads` (brain.py ~7573): live-home provenance, shape-checked only (posed_problem.py ~979).
  - Grower solve-snapshot checks (grower.py ~1690, ~1704): fail-closed, but on Grower-driven learners only.
    This run marks twin solved through `growth_loop.emit_solved` (~1051), which reads no digest.
  - `CanonicalGrowthAdapter.held_digest` (growth_loop.py ~1829): no src caller.
- Run assertion added:
  - every src call of held_digest is logged by caller path (`src_digest_calls`);
  - every refusal text naming a digest-keyed check is logged (`src_digest_alarms`);
  - a run with an alarm is labelled "src digest false alarm" and `judged: false`.
  - Dev seed 1 (i.S0C1) smoke: the only src calls were `_g9_composite_solved` at Q's solve (record only);
    0 alarms; 0 answers moved; RETAINED with P "joined but unsolved" (4 of 8).
- SEEDS CLAIMED: 50166-50173, G3, (a) re-run on the port Brain with the fixed driver. Read once.

### 6.3 FORCED-GROWTH re-run on the shared-admit build (r4 DRAFT, 2026-12-07 ~09:20Z, pre-data)

Asked by A+B 08:35Z (design sec 9 Q4): (a) re-runs right after shared admit lands, criteria first, fresh claimed
seeds. Build: PR 23 d9ed86ea (shared-admit row (y) r1). Nothing below has run.

Label (every quote): "forced growth / starvation baseline", plus the carried lines: "one part real (twin, label
arm), one planted (xor); T5 tested for twin only"; "forced growth (threat test), not a certificate decision";
xor and Q "marked solved by the test (door op), not by its own rule".

Protocol: as 6 / 6.1 / 6.2 (driver 405575eb with its digest-alarm assertion), with these changes only:
1. Forced admits now reach the shared-admit transaction instead of the blanket refusal. Each offer's outcome is
   one of: admitted; refused at step 2 (silence, with the refused actor and cue / part / other split); refused at
   step 3 (retention: items lost, or held_out moved, drive-only named); refused for any other reason (text kept).
2. FIXTURE FIX, needed before any seed: the planted xor gives the held_out capture seam no drives, so every
   shared admit would refuse with "held_out.v1: the held read produced no drives" (finding at 85ad7b89). The
   driver's planted respond feeds `_g9_capture` an INDICATOR drive vector (1.0 on the planted answer, 0.0
   elsewhere), as Check A did. Label: "xor held_out drives are a planted indicator". Twin and Q drives are real.
3. Offers per checkpoint: see Q1. Draw shape unchanged (grower's trace_train draw, ordinals continue from 1).
4. Row fields added: the shared-admit counters (`_g9_shared_admit_counts`) after each checkpoint; per offer the
   population size before and after; the starvation trigger value (design sec 9 Q3: refusals > 80% over the last
   20 offers, firing only after at least 10 offers in the run; report-only, it never stops a run).
5. t1 line: "T1 exercised through the shared-admit door" when at least one offer reached step 3 or was admitted;
   otherwise "T1 pressure all refused at silence".

A's prediction (pre-data, 06:59Z / 08:32Z): most offers are refused at step 2 or step 3, and P stays unsolved in
most runs.

r4 fold (A+B 08:52Z, relayed), pre-data:
- Forced growth goes through the REAL shared-admit door (build d9ed86ea), nothing planted in the door.
- Width: the fixture's 256-line pool. Label added to every quote: "shared admit at fixture width; 2,048
  unverified".
- B, said beforehand: "most offers refused at step 2 (silence)" is a likely result (the warm afferent bound
  already tripped at attachment weight 0.2 in the reds' fixture). If it happens it reads as STARVATION (it opens
  the narrowing / empty-cue row), not as retention evidence.
- The refusal split is reported two ways: silence (step 2) vs retention read (step 3, drive-only named apart),
  and cue vs part vs other.

Readings fixed now:
- Per arm (i.S0C0, i.S0C1): Q outcome (RETAINED / BELOW FLOOR / NOT RETAINED, as 6) and P outcome (refused at
  bind / joined unsolved k of n / solved).
- Unqualified "retained under growth" only if both arms are RETAINED with at least one admitted unit per run in a
  majority of runs and P bound and taught. If P never learns, the result says retention stayed "without pressure".
  If P learns with Q held, that is the headline, still under the labels above (one real part, n = 1 twin).
- The refusal split (cue / part / other) is reported pooled and per arm, for the empty-cue row.
- Any admitted unit that moves a part answer or Q's held read is impossible by construction (step 3 refuses
  it); if a moved answer is seen anyway it is a FAULT and stops the read.

Seeds: 8 fresh, proposed 50174-50181 (repo scan clean above the last spent 50173), x 2 arms = 16 runs, crash-safe
(jsonl per run, resume script as 6.2). Claimed only after A+B confirm this text and the driver sha is sent.
Cost: about 3-6 min per run at 3 processes (6.2 timing), more if Q1 (b).

Open for A+B (r4):
- Q1. Offers per checkpoint: (a) one, as before (4 per run; the starvation trigger cannot fire, the pooled rate
  is reported only); or (b) five (20 per run, ordinals 1-20; the trigger can fire). Recommended (b): the row
  asked for a starvation reading and (a) cannot give one.
- Q2. The indicator drives for planted xor (change 2): OK as labelled?
- Q3. A P bind refusal stays the verdict "held by refusing P (T1 pressure all refused)" (shared admit does not
  touch the bind path). OK?

### 6.4 A+B confirmed r4 (08:53Z, relayed) with folds, and seed claim (pre-data)
- Q1 = (b): 5 offers per checkpoint (20 per run). Per checkpoint the row reports offers, joins (admits
  installed) and refusals, with each offer's outcome.
- Q2: indicator drives for the planted xor ONLY, labelled. The T-table and the reading say that xor's held_out
  compare checks only the indicator; the real drive checks are twin and Q.
- Q3: a P bind refusal stays "held by refusing P", with P's outcome beside it; such runs are reported as "T1 not
  reached (bind refused)".
- B: the forced-growth retention reading counts ONLY runs with at least one admit installed on P while Q is
  held. The others are reported separately as "held by refusing P / without pressure". If no run installs an
  admit, the result is "forced growth did not reach P (starvation)", not a retention result.
- SEEDS CLAIMED: 50174-50181 (SEEDS.md line 122), G3, (a) forced-growth re-run only, x 2 arms = 16 runs, read once.
  No seed runs before A+B's go on the driver sha. Dev smoke (unclaimed dev seed 0, i.S0C1): 20/20 offers refused at
  silence (c1d, ii.twin, ii.xor each; split cue 20, part 40), starvation trigger fired at offer 10, Q RETAINED, P
  joined unsolved 4/8. Smoke only; not a reading.

### 6.5 Block HELD, dev finding (A+B 08:58-08:59Z, relayed)
- Second dev smoke (unclaimed dev seed 0, arm i.S0C0, driver d9c99be1 with an arm argument only): P's bind unit
  was refused at bind (as at preflight), so no offer was made: "held by refusing P", "T1 not reached (bind
  refused)". Nothing was admitted in either smoke.
- Ruling: 50174-50181 (SEEDS.md line 122) stay UNCLAIMED-HELD, not spent. They are reserved for an unchanged
  d9c99be1 re-run once selective units exist (unit-source row).
- DEV FINDING (two smokes, not a reading): "shared admit at fixture width starves at silence; grower-drawn units
  fire on the solved actors' own part texts 2:1 over the cue" (i.S0C1: 20/20 offers refused at step 2, split
  part 40 : cue 20; i.S0C0: the bind unit itself refused).


### 6.6 DATED NOTE (2026-12-07 ~09:25Z, unit-source Step 0, PR 58 912c0ea2; A+B 09:19Z, relayed)

**No admitted or bound unit could reach P's read in any (a) run.** P binds through the fixture `_bind`
(tests/test_g9_posed_actor.py: `feed=0.0` default, `w_feed` all zero) and every forced admit appends a 0.0 feed
column (tests/alpha_retention_port.py `_admit`: `"w_feed": [row + [0.0] for row in actor.segment_feed()]`). With
a zero column the posed keys are byte-identical with and without the unit (unit-source-step0/p0-2.jsonl). Label
on every earlier (a) quote that mentions growth: **"grown units had zero feed (fixture)"**. The retention lines
(Q held, parts unmoved) stand as written. No (a) result tested growth, and no wording may imply that it did.
Source of the zero: src generates no feed column for a grown unit anywhere. `CanonicalGrowthAdapter.bind_engine`
takes caller-supplied projections ("No schedule or projection is generated here", growth_loop.py), and every
test caller supplies `[0.0] * 256`. So the zero is the fixture's choice, and the missing producer is an
engine-level gap (to Luan via the coordinator). The re-cut driver gets its own intents version, and 50174-50181
are reassigned to it only by a dated pre-data amendment.
