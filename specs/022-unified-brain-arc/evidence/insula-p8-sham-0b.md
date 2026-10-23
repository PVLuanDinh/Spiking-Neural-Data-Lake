# Insula P8 question, Stage 0b: is the insula's reach specific, or any small nudge's?

**Status: PRE-REGISTRATION, frozen by the commit that adds this file, before any arm runs.** Owner pick (chat, 2026-10-23):
"Sham-controlled 0b first", whose stated design is this file's: 20 seeds; a size-matched sham nudge on a non-insula path;
constant and shuffled arms that keep live's start-up ramp; `persist=True`; the threshold term and the bus drain separated. The
numeric bars below are the lead's, set here before data.

## 0. Why (from `insula-p8-engine-reach.md` sections 4-5)

The Stage 0 census read REACHES: the insula arms change the arm's position (E1) on some seeds, and the coalition journal (E2)
echoes it. The closing review found that the reach looks like a fork: the injected arms differ from live only early (the
start-up ramp), a residue survives in the drive vector, and on some seeds the trajectory forks hundreds of ticks later, in a
pattern not ordered by perturbation size. A fork that any equally small nudge would also cause is not a charge the insula
carries. Removal is different: it darkens the reentrant workspace (a sustained level effect, section 5 item 4).

**Question.** Do the insula's injected signals fork the arm's trajectory more often than a size-matched sham nudge on the same
consumer? And, reported alongside: which half of removal (the threshold term or the bus drain) carries removal's effect?

## 1. Protocol

**Harness.** As Stage 0 (`D:\AI-project\lanes\insula-reach-1023-row\arm.py` semantics), with three changes, each named:
`make_brain(seed, persist=True)` inside `throwaway_home()`; fresh seeds; the arms below. Production tier pinned by absolute
path; the tier gate refuses any arm that is not ("eprop-snn", True, device); one arm per subprocess; OMP_NUM_THREADS=4;
T = 1000 ticks. **Persist guard:** before tick 1, every arm asserts that the lake path it will write resolves under the
throwaway home; after tick 1000, it asserts that the live lake (`C:\Users\vinhl\.snn_data_lake`, 3.4 GB in 29 files) has
the same (path, size, mtime_ns) for every file as before the arm. The driver also takes the sha256 of every live-lake file once
before the first arm and once after the last, and the two must match. Any failure refuses the run.

**Orientation pilot (before freezing; not data).** Two `live` runs, seed 100, 200 ticks, `persist=True` under
`throwaway_home()`: positions and the (tag, sha256) lake lists were byte-identical; the lake held tags `04`, `07`, `08`, `0a`;
the live lake was unchanged; about 27 s per 200-tick run; positions reached 0.41 in magnitude. So `persist=True` is
deterministic here and control 1 keeps exact equality on every column.

**Seeds.** 100-119 (20 fresh seeds; seeds 0-4 were Stage 0's discovery seeds).

**Arms per seed.**

| arm | definition |
|---|---|
| live, live2 | the brain as built (repeat pair) |
| neutered | `_insula = None`: removes the threshold term AND the bus drain |
| x0 | the insula observes (its bus drain runs) but the salience the brain consumes is 0.0 on every tick: removes the threshold term only |
| const-r | the salience consumed is live's mean over consulted ticks, EXCEPT on live's first two consulted ticks, where it is 0.0 as in live (the insula's own start-up rule) |
| shuf-r | live's consulted trace with its first two values kept in place and the rest permuted by `random.Random(seed)` |
| sham | live, plus a sign-scrambled replay on the ignition threshold: on every tick t, `live_thr(t) + s(t) * |thr_const-r(t) - thr_live(t)|` with `s(t)` drawn from {-1, +1} by `random.Random(seed + 7919)`. Same consumer, same per-tick size and the same duration as const-r's own perturbation, no insula direction. The insula itself runs untouched. Each tick records both the law value and the value the workspace's ignition test consumed |
| plant (seeds 100-104 only) | live plus Stage 0's ctl-e1 plant: +100 on the least-preferred action score at the first arm decision at or after tick 500. The fork detector's positive control |

Order per seed: live, live2, const-r (the sham needs const-r's and live's thresholds), then the rest.

**Fork (E1).** An arm forks on a seed when `|map_position(arm, t) - map_position(live, t)|` (Euclidean) exceeds 1e-3 on at
least 100 of the last 200 ticks. This replaces Stage 0's exact inequality, which could not tell a transient from a steady
state (Stage 0 section 5, item 5). Fork counts are k of 20 per arm.

**Statistic.** For const-r and shuf-r against sham: the one-sided Fisher exact test on (k_arm of 20, k_sham of 20), computed
from `math.comb`, at p < 0.025 for each of the two tests (a familywise 0.05 over the pair). Power: with 20 seeds per arm a
one-sided p < 0.025 needs roughly 7 forks against 1, or 8 against 2.

**Also recorded, compared with live, per seed:** workspace dark ticks (`_reentrant._last` not ignited, winner None); E2 as
(tag, sha256) lists at ticks 100-1000, now with `persist=True`; E3 births; E4 learner digest and tick-1000 `route_text`
answers (as Stage 0). Diagnostics: winner, live_thr, `_reroute_bias`, the action drive vector, report_use.

**Controls.**
1. Repeat pair: live2 equals live on every column, every seed; otherwise INVALID.
2. The sham registers AND is consumed: its consumed threshold differs from live on at least 90% of ticks on every seed, and it
   changes the workspace winner on at least one tick on at least 15 of 20 seeds; otherwise INVALID.
3. Ramp check: const-r and shuf-r consume exactly 0.0 on live's first two consulted ticks, and const-r's later values equal the
   mean (to 1e-12); otherwise INVALID.
4. Persist guard and tier gate as above; the tier red shown once (`results/tier-gate-red.log`).
5. The fork detector works: the plant reads FORK on all 5 of its seeds and live2 reads NO FORK on all 20; otherwise INVALID.

## 2. Readings (applied literally; no retuning after data)

- **INVALID:** any control fails. Nothing is read.
- **NO FORKS:** k(const-r) + k(shuf-r) + k(sham) <= 1. Stage 0's reach does not survive the tolerance on fresh seeds; nothing
  is read about specificity.
- **NOT SPECIFIC:** neither const-r nor shuf-r forks more often than sham (one-sided Fisher p >= 0.025 for both), and NO FORKS does not hold. The injected
  insula signal's reach into the arm's position is not distinguishable from an equal-size nudge on its consumer.
- **SPECIFIC:** const-r or shuf-r forks more often than sham at p < 0.025. Stage 1 (functional) is owed for that arm.
- **Removal, reported whatever the reading** (not deciding, since removal is a sustained level change, not a nudge): fork
  counts for neutered and x0; dark ticks per seed; attribution = neutered vs x0 on fork, dark ticks and E2. If x0 equals
  neutered on every seed, the threshold term carries removal's effect and the bus drain carries none on these columns.
- **Eligibility under `persist=True`:** whether any arm writes a record tag other than `0a`, any birth, or any learner change.
  A column that live itself never moves is reported NOT ELIGIBLE, not null.

**Disposition (a claim the owner adjudicates):** NOT SPECIFIC plus a removal effect confined to darkening means the insula's
measured engine reach is generic sensitivity of the trajectory plus a level effect on the workspace; whether that level effect
is load-bearing is a functional question (G9 attribution), and P8 deletion on a null is the owner's call. SPECIFIC opens Stage 1
for the specific arm.

**Prior, written before data:** NOT SPECIFIC (Stage 0's fork pattern was not ordered by perturbation size), and x0 equals
neutered (the 200-tick level arms had Z = 0 on every seed).

**Load.** One arm per subprocess, OMP_NUM_THREADS=4, at most 2 arms at once, and no arm starts before the int3 docs-only
battery that was running at freeze time has ended. Concurrency cannot change an arm's numbers (each is its own deterministic
process); the repeat pair, run as a concurrent pair, checks it.

**Cost.** 7 arms x 20 seeds + 5 plants = 145 arms at 1000 ticks, about 95 s each (scaled from the pilot): about 2 hours with
two at a time. Docs-only plus a row
folder; no `src/`, `tests/` or `tools/` change. If an arm cannot be built from the harness, the lane stops and reports.

## 3. Disclosures and unmeasured

- The sham sits on the same consumer as the insula (the ignition threshold). It tests whether the insula's direction and
  timing matter beyond equal-size jitter there, not whether a nudge elsewhere would fork.
- The fork tolerance (1e-3 on 100 of the last 200 ticks) is set before data from Stage 0's divergences (0.3-0.9 after a fork,
  below 1e-6 when positions came back).
- Unmeasured: cpu; chat-driven runs; ticks beyond 1000; seeds beyond 100-119.

## 3a. Clarification before any arm (lead, 2026-10-23, committed before the first arm ran)

The sham's formula `live_thr(t) + s(t) * |thr_const-r(t) - thr_live(t)|` is ambiguous in its first term. It means the SHAM
ARM'S OWN threshold law value at tick t (the value the workspace's threshold writer is handed in the sham run; `live_thr` is the
per-arm column name), plus the scrambled nudge. The magnitude `|thr_const-r(t) - thr_live(t)|` uses the live and const-r arms'
recorded law traces. Reason: the sham is "live, plus a nudge"; substituting the live arm's recorded trace for the sham's own law
would pin its threshold to another run's trajectory after any divergence, a larger perturbation than the nudge. Found by the
lead reading the lane's harness before any arm ran (board #4404).

## 4. Results (2026-10-23)

Lane `insula-sham`, worktree `lanes/insula-sham-1023` (HEAD c15cd3b3 when the arms ran), row folder
`D:\AI-project\lanes\insula-sham-1023-row` (`arm.py`, `driver.py`, `analyze.py`, `results/<seed>-<arm>.json`, `analysis.json`,
`REPORT.md`). 145 arms (7 x 20 seeds + 5 plants), every arm rc 0, T = 1000, `make_brain(seed, persist=True)` under
`throwaway_home()`, tier ("eprop-snn", True, "cuda") on all 145. The lead ran `driver.py controls` and `census` unchanged (12:10 to
14:19 UTC). Sham consumed value = its OWN law + `sham_sign[t-1] * |const-r law - live law|` (section 3a).

**Reading: INVALID.** Control 1 failed on one seed; per section 2 nothing is read. The tables below are reported unread.

### Controls
1. **Repeat pair: FAIL.** live2 equals live on every column on 19 of 20 seeds. Seed 104: positions, winner, thresholds, drive,
   reroute, use, E3, E4 and every other per-tick column are identical, but E2 differs at checkpoints 700-1000: the `08`
   (`_T_GROWTH_DELTA`) record payloads differ (by sha256) at 2 records at 700, 5-10 at 800-1000, among 38 `08` records; the `0a`,
   `04`, `07` records and all record counts are equal. A source of non-determinism in growth-delta payloads exists under
   `persist=True` (live and live2 ran as a concurrent pair). Cause not investigated.
2. **Sham registers and is consumed: PASS.** Consumed threshold differs from live on >= 0.98 of the 1000 ticks on all 20 seeds
   (>= 0.99 on the ticks the writer fired); the sham changes the workspace winner on >= 1 tick on 15 of 20 seeds (0 ticks on
   seeds 108, 110, 111, 112, 114: exactly the 15 minimum).
3. **Ramp: PASS** on all 40 const-r and shuf-r arms: 0.0 consumed on live's first two consulted ticks (live's own are 0.0); const-r
   later values equal the mean (1e-12). const-r mean is over all of live's consulted values including the two zeros.
4. **Persist guard and tier gate: PASS.** Every arm's lake paths resolved under its throwaway home; per-arm live-lake (path, size,
   mtime_ns) unchanged; driver sha256 of the 29 live-lake files equal before and after. Tier red: rc 3, tier ('stdlib', True,
   'cuda'), `results/tier-gate-red.log`.
5. **Fork detector: PASS.** The plant forks on 5 of 5 (141-199 of the last 200 ticks over 1e-3; fired at 500, 507, 500, 500, 500);
   live2 reads NO FORK on 20 of 20.

### Fork counts k of 20 (E1: > 1e-3 on >= 100 of the last 200 ticks)
| arm | k | seeds |
|---|---|---|
| const-r | 1 | 102 |
| shuf-r | 1 | 102 |
| sham | 2 | 102, 116 |
| neutered | 7 | 101, 106, 108, 111, 116, 118, 119 |
| x0 | 7 | 101, 106, 108, 111, 116, 118, 119 |

One-sided Fisher (`math.comb`): const-r vs sham p = 0.8846; shuf-r vs sham p = 0.8846. (NO FORKS bar: k sum = 4 > 1.)

### Removal (reported whatever the reading)
x0 equals neutered on every seed on fork, dark ticks, winner/ignition differences and E2 checkpoints: the threshold term carries
removal's effect on these columns, the bus drain none. Dark ticks (not ignited and winner None) per seed, neutered = x0: 224, 491,
161, 2, 31, 388, 424, 24, 444, 12, 1, 361, 219, 2, 143, 102, 551, 121, 561, 619 (seeds 100-119); live: 0, 10, 0, 0, 0, 2, 6, 0, 0, 0,
1, 3, 13, 0, 0, 2, 3, 0, 6, 1. Neutered/x0 differ from live in winner/ignition on 20 of 20 seeds; const-r on 11, shuf-r on 13, sham on 15.

### Eligibility under persist=True
Lake tags written by every arm: `04` (episodes), `07` (state), `08` (growth delta), `0a` (coalition journal). Births (E3): 0 in
every arm and seed. E4 learner digest: 10 distinct values over the ten checkpoints in every arm (it moves over time under
persist=True), identical to live at every checkpoint in every arm and seed; tick-1000 `route_text` answers identical to live in
every arm. So E3 is NOT ELIGIBLE (live never births); E4 moves in time but no arm moves it relative to live.

### Surprised me
- The only repeat-pair failure is not in the arm's trajectory but in `08` growth-delta payloads on seed 104.
- Sham (2) is no smaller than the insula-derived arms (1, 1) and its two forks include the one both const-r and shuf-r share
  (seed 102).
- Removal forks 7 of 20 and darkens the workspace on 19 of 20 seeds (seed 110: 1 dark tick, as live), while the injected arms rarely fork.

### Unverified
Cause of the seed-104 `08` mismatch; whether it recurs; E2 counts in other arms vs live may include such payload noise.
