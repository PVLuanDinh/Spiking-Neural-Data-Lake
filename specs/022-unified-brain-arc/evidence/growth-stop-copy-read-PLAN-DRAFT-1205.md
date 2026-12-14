# Growth-stop copy read (design section 10.2): PRE-DATA PLAN, DRAFT r1

Date 2026-12-05. For reviewers A and B. Nothing built or run. Design: growth-stop-eps-design-1205.md
(sections 10.2, 11, 13). Section 13 records the read as NOT EXERCISED today: Luan's lake holds no journaled percept
events. This plan is written now so the driver can be built after port step 2d and read before Luan is asked about
the first live restart. Running it needs a home that holds journaled percept events, and it runs on Luan's machine.

## 1. Question

On the real percept stream, how often would `stop_rule="a3"` block a stop that today's rule ("absolute") takes,
and how many units would each block add? Zero blocks listed = no live move under the twin. Any block listed = a
live behaviour change, and the count goes into Luan's adoption ask (10.2).

## 2. Input (read-only)

- A COPY of a home that holds journaled `percept` events, taken after the first live restart on a
  percept-journaling build. The copy's byte size and sha256 are written in the run's first output line before any
  fit. The live home is never opened.
- The events are read once, in lake order, by the engine's own shared reader (the path `restore_transitions` uses,
  `hydrate_transitions`), on the copy, opened read-only. Its refusals (stale prototype, broken chain, width) are
  the engine's own and are reported, not changed.

## 3. Procedure (a twin replay, not the live trajectory)

1. One fresh `NeurogenesisEngine` with the live construction values read from the copy's Brain configuration
   (`l_max`, `eps_tol`, `T`, `buffer_cap`, `refit_every`, `seed`), no Brain, no ledger, no lake, no sinks, CPU.
2. The admitted transition pairs are fed in lake order through the buffer (same cap, same eviction). A refit runs
   at the engine's own cadence and with its own holdout (`refit_holdout`, `marginal_holdout`) and minimums.
3. At each refit, two fits on IDENTICAL inputs: the same training tensors, the same seed
   (`crc32("ngsnn-refit:{seed}:{batch}")`), the same incumbent (`init_W`, `init_b`, signs). One with
   `stop_rule="absolute"`, one with `"a3"`. The twin then continues on the "absolute" result and the engine's own
   prune, so the next refit's incumbent is today's rule's.
4. Recorded per refit: index, ticks, m (highest prototype id + 1), n_tr, units before, units after under each rule,
   whether each fit ended on the eps stop or on `l_max`, and held-out accuracy of each fit on the engine's held-out
   slice (report only, never a criterion here).
5. BLOCK = the "absolute" fit ended on the eps stop with k units, and the "a3" fit ended with more than k units.
   Units added = the difference. Every block is listed. Nothing else is a block. Each BLOCK is a divergence AT
   THAT REFIT from today's trajectory (both fits start from today's incumbent), not a point on a3's own lived
   path (A, r1).
6. An "a3" fit ending with FEWER units than "absolute" at any refit is a bug (a3 can only block a stop) and
   fails the whole read (A, r1).

## 4. Output

One JSON line per refit plus a summary line (number of refits, number of blocked stops, refits by m), written to
an output directory OUTSIDE the home. Units added are reported PER REFIT only, never as a cumulative total that a3
"would have grown": the count excludes knock-on effects (a3's extra units would change every later refit's
incumbent, which the twin does not follow) (B, r1). Reported as "on the real stream, twin
trajectory". It may not be quoted as "the live trajectory".

## 5. Disclosed limits

- Live gates (T047 growth gate), the GAP4 admission slot, percept commits and pruning by the ledger are not
  reproduced. The twin grows on its own trajectory from the same stream. A block on the twin is a block the rule
  would cause on that stream, not a replay of a dated live refit.
- Prototype ids are open-ended (m = highest id + 1); m is reported as found, not chosen.
- The present 95/5 constant-unit fault (10.3) is reported where it occurs (an "absolute" stop after a constant
  unit), with its count.

## 6. Sample size (P1)

Not an inferential read: every refit of the stream is enumerated and every block listed. No looks, no spending,
no futility rule. Cap: one pass over the copy. A crash is a crashed row and the read is reported unread, never
re-run with different settings.

## 7. Owed before the run

- The driver, built after port step 2d, with reds: on a planted stream the twin's "absolute" path reproduces a
  fresh engine's own refits byte for byte (W, b, beta, unit counts); a planted stream where a3 must block (95/5
  after a constant unit) lists that block; a balanced 5-class stream lists none; a planted "a3 ends with fewer
  units" result fails the read.
- A+B confirm this text and the driver build sha.
- Luan's machine, his yes, a device thread, after the first live restart (itself Luan's own ask).

## 8. Driver BUILT (2026-12-05, after port step 2 closed; not run on any home)

Driver: specs/022-unified-brain-arc/evidence/growth_stop_copy_read_1205.py (promoted 2026-12-10 to
src/snn_data_lake/instruments/growth_stop_copy_read.py; run it as `python -m snn_data_lake.instruments.growth_stop_copy_read`; the frozen copy is pinned at f517a617fbc7)
(`PYTHONPATH=src python growth_stop_copy_read_1205.py COPY OUT_DIR --seed S [--refit-every 20 --buffer-cap 1000
--eps-tol 0.28 --T 15]`). Reds: tests/test_growth_stop_copy_read.py.
How the plan is met, and the choices the text did not fix (for A+B):
1. Input: the copy is walked once with the GAP4 step 11 tool's bounded "rb" walk (no BinLog, no repair) and read by
   the shared reader; pairs = `hydrate_transitions` as the booting process folds them (it proves the last
   session's prototypes); the strict fold's refusals are reported beside it. First line: copy bytes + sha256 + the
   construction values, before any fit. Copy or output inside the live home is refused.
2. Construction values: the live Brain's defaults (refit_every 20, buffer_cap 1000, eps_tol 0.28, T 15, l_max None);
   the seed is the Brain's and must be given (the copy does not record it). CHOICE: values come from the command
   line, not from the copy.
3. Cadence: each admitted pair is buffered exactly as `observe` buffers it (including its wake mark, so T5 sleeps
   count) and followed by ONE sleep tick, so a refit runs every refit_every pairs. CHOICE (disclosed limit): the
   live sleep schedule is not journaled, so the twin's refit times are not the live ones.
4. Twin fit: a class-level wrapper on NGSNN.fit during each tick fits a copy of the engine's model (cloned generator
   state, same inputs, same incumbent and signs) under stop_rule="a3" first, then the engine's own fit runs
   unchanged; the engine continues on its own fit and prune. Eps stop is recorded per fit from the model's own
   `_stop_reached`. CHOICE: the fit does not say whether a non-eps end was l_max, saturation or patience, so the row
   records eps_stop true/false only (plan 3.4 asked eps vs l_max).
5. Held-out accuracy per fit (report only) on the engine's slice (`marginal_holdout` at that refit), before prune.
Reds (all pass): the twinned run equals the same loop without the twin AND a fresh engine fed through its own
observe + tick, byte for byte (W, b, beta, trajectory, units), on two planted streams; a planted 95/5 stream after
a constant unit lists its blocks (m = 3); a balanced 5-class stream lists none (the eps stop does fire there);
a planted a3-fewer row fails the read; the live-home refusal.
FINDING for A+B (pinned by test_finding_below_five_classes_a3_can_stop_before_absolute): plan 3.6 says an a3 fit
with FEWER units is a bug. That holds only for m >= 5. Below five classes a3's first condition is LOOSER than
"absolute" (eps x sqrt(5/m) > eps), and its centred condition can pass too: on a balanced 2-class target an RMSE of
0.32 stops a3 (ratio 0.64 < 0.7) and not "absolute". On a real stream with m < 5 the read as written would FAIL
on a property of the rule, not a bug. Proposed: at m < 5 an a3-fewer refit is listed as EARLIER (a live behaviour
change counted beside the blocks, in the adoption ask), and the fail rule applies at m >= 5. The driver keeps the
written rule until A+B decide.

## 9. A+B on the driver (2026-12-05 23:02Z): choices accepted with disclosures; rule amended to a3'

- The FINDING amended the rule (design note section 14): a3' never stops where "absolute" does not, so plan 3.6
  ("fewer units = bug, fails the read") stands at every m, as written. All rows and summaries describe a3'.
- (1) Seed: `--seed` AND `--seed-source` are required (refused without either, before any file opens); both are
  written into the first line, every row and every summary; the block list is stated "conditional on seed S
  (source)". Source = read-only from the live home's configuration, or stated as assumed.
- (2) The judged run uses a NOMINAL cadence (one refit per 20 pairs); ONE sensitivity run at cadence 40 follows,
  role "report only", judging nothing. Timestamps: percept events carry none; the only time-like learner rows
  ("sleep") are written for learner-affecting sleep ticks only, not for every grower tick, so they cannot place
  the grower's refits.
- (3) Non-eps ends (l_max, saturation, patience) are not distinguished; rows carry eps_stop true/false only.
- (4) As built (booting-process fold; strict refusals reported beside it).
- SIGNED by A and B at 9b71230a (23:07Z). Folds after the sign: only an a3'-fewer row fails the read; a BLOCK is
  listed with units_added and counted (as the code at summary() always did). (A) Every row, including the first
  line, the fold line, refusal/crash lines and both summaries, carries code_sha (git HEAD of the driver's tree) and
  code_dirty, so a row is tied to its stop rule; red test_every_driver_row_carries_the_code_sha.
