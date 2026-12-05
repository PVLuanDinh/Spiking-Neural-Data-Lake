# D4 A25 (2026-12-05): ALIF's bars and the matched scales. BAR WRITTEN AFTER TWO DEV SEEDS

Status: amendment text, written after the A24 dev check and fallback had read dev seeds 46390 and 46391
(A24.7, 802eb410). Lines 1-4 were decided by reviewers C and D over three rounds and signed by both (coordinator
relay 2026-12-05 10:18Z). Line 5 (A25.5) was decided at 10:20Z. This text is frozen once both reviewers confirm it; the
46392 read waits for that. Branch claude/project-thread-mk8trc, UNCERTIFIED.

## A25.1 The rate band covers only kinds with a derived input scale
A24.3's bar (i) and the fallback apply only to kinds with a derived input scale: adex, resonate and izhikevich
(izhikevich is opt-in and stays diagnostic, per A23). ALIF keeps beta = 1.5 and has no input scale. Fitting beta
is rejected. SRM has no scale; on 46390 it passed bars (i)-(iii) as written, and its result is reported in the
46392 read under A24.3's bars unchanged.

## A25.2 ALIF's bars (replace bars (i)-(iii) for ALIF)
- Run: a pure ALIF pool on TUNED (lambda 0.9, T_in = 1, so ONE kernel tick per percept), make_pool("lsm",
  TUNED, seed), fixture percepts cycled (recurrent_pool.cycled_fixture), no added drive. tau_a = 200 ticks
  (growth/alif_neuron.py alif_model default). 160 percepts give 160 ticks, fewer than the first 3 tau_a, so the
  run is lengthened, stated here before any read: **1,400 percepts = 1,400 ticks**. The steady part is ticks
  600-1,399 (800 ticks, after the first 3 tau_a = 600). Its first quarter is ticks 600-799 and its last
  quarter ticks 1,200-1,399, each 200 ticks = one tau_a.
- (A1) **Fires:** at least one spike from the pool in the 1,400 ticks.
- (A2) **Silent share:** the share of ALIF units with no spike in the 1,400 ticks is no more than the share
  of LIF units with no spike in the pure LIF pool on the same seed, encoder and drive, also run for 1,400
  ticks, plus 0.10.
- (A3) **Hold line, steady part only:** the pool's mean rate over ticks 1,200-1,399 is at least half its
  mean rate over ticks 600-799.
- No floor on how far ALIF adapts.
- **Report only:** ALIF's mean rate beside LIF's (the pure LIF pool, 1,400 ticks) and, in the A24.4 mixed pool,
  the ALIF units' rate beside the LIF units' rate. ALIF is exempt from A24.4's band.
- **Unit red:** ALIF at beta = 0 equals LIF spike for spike on the dev pool (46390, pure pool, 1,400 ticks).
- **Fail on any of A1-A3, or on the unit red:** option 2. ALIF stays out of mixed specs until its own prereg.

## A25.3 Seeds and the single literal per scaled kind
- The bar text above is frozen first. Then ONE read on the fresh dev seed **46392** (D4 dev block, SEEDS.md line
  61), covering ALIF's lines and the scaled kinds' out-of-sample bars. 46390 and 46391 are reported as dev only.
- The single literal per scaled kind is the geometric mean of the two seeds' matched values, fixed here before
  46392 is read:
  | kind | 46390 | 46391 | literal (geometric mean) |
  |---|---|---|---|
  | adex | 88689.25464423295 | 86371.4993948911 | 87522.70507609844 |
  | resonate | 23008.188189480552 | 21851.351911776546 | 22422.31069673062 |
  | izhikevich (opt-in, diagnostic) | 125.16586666271988 | 126.46718169700853 | 125.81484173776056 |
- On 46392, each scaled kind runs at its literal under A24.3's bars (i)-(iii) (pure pool, 160 percepts as
  frozen in A24.3), and the A24.4 mixed red runs over lif, alif, adex, resonate and srm at the literals, with
  ALIF exempt from the band and reported. A scaled kind failing its bars on 46392 stops under A24.3's existing
  rule. There is no re-match on 46392.

## A25.4 A matched scale is a fitted constant
- A dated line goes into D4 section 3 (the `_ADEX_SCALE ... DERIVE` row). The PREREG text lives on branch
  claude/design-rows-docs-1205; this branch does not write it, so the line is owed to that branch, quoted here:
  "2026-12-05 A25: the scaled ports' input scales are fitted constants (rate-matched to LIF on TUNED, N 256,
  lambda 0.9, the cycled fixture at T_in 1, dev seeds 46390/46391, geometric mean), valid only for a pool
  configuration with a recorded band check."
- The literals go into code with their provenance (pool size 256, decay 0.9, drive = the cycled fixture at
  T_in 1, seeds, the run that fixed them).
- Fail closed: a pool configuration with no recorded band check refuses a mixed spec that names a scaled kind
  and never reuses the literal. 2,048 units needs its own check.

## A25.5 Relay gate (decided by C and D, three rounds, both signed; coordinator relay 2026-12-05 10:20Z)
Written before any relay or follower diagnostic is computed.
- **What runs.** For every scaled kind (adex, resonate; izhikevich diagnostic) at its matched literal, in its pure
  pool's real run on the read seed, record the input each unit received on each tick (the kernel current the
  plug-in integrates: drive plus delivered recurrent charge). Replay those inputs into the same kind with its
  whole state reset to rest before every tick. Rest includes the slow variables: AdEx w, ALIF a, the resonator's
  second variable y, and the refractory counter.
- **Measure: two-sided agreement.** Spikes in both trains divided by spikes in either. A match is the same unit on
  the same tick. Pooled over the units of a kind, with the per-unit spread and the two one-sided shares (real
  spikes reproduced; replay spikes present in the real train) reported. 0/0 reads NOT READ, never relay.
- **Gate.** Agreement >= 0.9 = relay at this drive. Then the matched scale does not enter the registry as a
  default, the kind stays opt-in and named, and no mixed-against-pure contrast may credit it.
- **LIF** is reported beside, never a condition. If LIF itself reads >= 0.9, the report says by name that the pool
  is memoryless per tick at this drive, and a null on a mixed-against-pure contrast at that drive is INCONCLUSIVE
  by design under P8.
- **ALIF** is reported, not gated.
- Any remedy (AdEx's time step, a low-rate impulse-scaled resonator) is its own dated amendment.
- Until this gate is read and passed, no matched scale enters the registry as a default; the literals may be
  written with provenance behind opt-in only.
- Losing positions (this line): both arrival-count measures; an "above LIF's" condition.

## A25.6 Losing positions (recorded)
Fit beta; a hold line taken from the first quarter of the whole run; a check on the exposed seeds only; an onset
bar used as a bar.
