# D4 A25 (2026-12-05): ALIF's bars and the matched scales. BAR WRITTEN AFTER TWO DEV SEEDS

Status: amendment text, written after the A24 dev check and fallback had read dev seeds 46390 and 46391
(A24.7, 802eb410). Lines 1-4 were decided by reviewers C and D over three rounds and signed by both (coordinator
relay 2026-12-05 10:18Z). Line 5 (A25.5) was decided at 10:20Z. This text is frozen once both reviewers confirm it; the
46392 read waits for that. Branch claude/project-thread-mk8trc, UNCERTIFIED.

## A25.1 The rate band covers only kinds with a derived input scale
A24.3's bar (i) and the fallback apply only to kinds with a derived input scale: adex, resonate and izhikevich
(izhikevich is opt-in and stays diagnostic, per A23). ALIF keeps beta = 1.5 and has no input scale. Fitting beta
is rejected. SRM has no scale. A25 changes nothing for SRM: it is still held to bars (i)-(iii) as A24.3 froze them
(on 46390 it passed all three). With no scale there is no fallback, so if SRM misses any of (i)-(iii) on 46392 it
leaves mixed specs under A24.3's stop rule. Exempting SRM as ALIF is exempted would be a second bar changed after
a result and would need a new dated amendment and both reviewers (D's fold, 10:21Z).

## A25.2 ALIF's bars (replace bars (i)-(iii) for ALIF)
- Run: a pure ALIF pool on TUNED = {"k": 8, "w": 0.25, "lambda": 0.9, "g": 4, "T_in": 1}
  (src/snn_data_lake/instruments/carried_state_campaign.py line 110, pinned by tests/test_carried_state_campaign.py
  line 109; T_in = 1, and KernelLsmPool.percept_drive runs `self.t_in` ticks per percept, recurrent_pool.py lines
  409 and 477-479, so ONE kernel tick per percept), make_pool("lsm",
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
- (A3') **Not vacuous (C's fold):** the pool fires at least once in ticks 1,200-1,399, else fail. Zero is at least
  half of zero, so without this a pool that fires in its transient and then falls silent would pass A1-A3.
- No floor on how far ALIF adapts.
- **Report only:** ALIF's mean rate beside LIF's (the pure LIF pool, 1,400 ticks) and, in the A24.4 mixed pool,
  the ALIF units' rate beside the LIF units' rate. ALIF is exempt from A24.4's band.
- **Unit red:** ALIF at beta = 0 equals LIF spike for spike on the dev pool (46390, pure pool, 1,400 ticks).
  It runs BEFORE the 46392 read (D's fold): a fail sends ALIF to option 2 without spending the seed.
- **Fail on any of A1-A3', or on the unit red:** option 2. ALIF stays out of mixed specs until its own prereg.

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

## A25.3b Report-only lines on 46392, written before the read (folds of C and D, 10:21Z)
None of these is a bar.
- The A24.4 mixed pool's mean rate per kind by 40-tick block over its 160 ticks (4 blocks) (D).
- A 1,400-tick mixed run (same mixed spec, literals, seed and drive, fixture cycled), with each kind's mean rate
  over its last 200 ticks (1,200-1,399) (C). Reason: the 160-tick mixed red sits inside ALIF's first 3 tau_a.
- ALIF's silent share over the steady part alone (ticks 600-1,399) beside its 1,400-tick share (C).
- Disclosure (both): the fixture cycle is 16 percepts = 16 ticks. The hold windows start at tick 600 (600 mod 16
  = 8, so fixture 8) and tick 1,200 (1,200 mod 16 = 0, so fixture 0); 200 is not a multiple of 16 (200 = 12 x 16
  + 8), so the two windows do not hold the same fixture mix: each holds fixtures 8-15 once more than 0-7 in the
  first window, and 0-7 once more than 8-15 in the second.

## A25.4 A matched scale is a fitted constant
- A dated line goes into D4 section 3 (the `_ADEX_SCALE ... DERIVE` row). The PREREG text lives on branch
  claude/design-rows-docs-1205; this branch does not write it, so the line is owed to that branch, quoted here:
  "2026-12-05 A25: the scaled ports' input scales are fitted constants (rate-matched to LIF on TUNED, N 256,
  lambda 0.9, the cycled fixture at T_in 1, dev seeds 46390/46391, geometric mean), valid only for a pool
  configuration with a recorded band check."
  This line must land on the design-rows branch before any scale becomes a registry default (C's fold).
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

## A25.7 Beta-0 unit red, run before the 46392 read (2026-12-05)
tests/test_phase_b_models.py::test_alif_at_beta_zero_is_lif_spike_for_spike_on_the_dev_pool: pure pools on 46390,
1,400 cycled fixture percepts (1,400 ticks), ALIF with beta = 0 against LIF: spike trains identical (and LIF
fires). PASS. ALIF goes on to the 46392 read. 46392 is NOT read yet.

## A25.8 The 46392 read (2026-12-05 ~16:10Z, the single read; Luan chose "Run the 46392 read" on the card)
Runner a24-dev/a25_read.py (de6e121a), data a24-dev/a25_read_46392.json. Literals as fixed in A25.3, no re-match.

**Pure pools, 160 percepts, A24.3 bars.** LIF: rate 0.1757, never 0.383, over half 0.098.
| kind | rate | never | over half | (i) | (ii) | (iii) |
|---|---|---|---|---|---|---|
| resonate (22422.3) | 0.1590 | 0.145 | 0 | ok | ok | ok |
| adex (87522.7) | 0.1697 | 0.367 | 0.086 | ok | ok | ok |
| srm (no scale) | 0.1178 | **0.488** | 0.059 | ok | ok | **FAIL** (0.488 > 0.383 + 0.10 = 0.483) |
| izhikevich (125.8; opt-in, diagnostic) | 0.1534 | 0.000 | 0 | ok | ok | ok |

**ALIF, 1,400 percepts.** A1 fires: yes. A2 silent share 0.367 vs LIF 0.383 + 0.10: pass. A3 hold: 0.01014
(ticks 1,200-1,399) vs 0.01004 (600-799): pass. A3' fires late: yes. **ALIF PASSES.** Report only: ALIF rate 0.0114
vs LIF 0.1757 (pure, 1,400 ticks); silent share over the steady part 0.434 vs 0.367 over all 1,400 ticks.

**A24.4 mixed red (160 ticks).** LIF units 0.1356. adex 0.1464 in band; resonate 0.1496 in band; srm 0.1918 in band.
ALIF (exempt, reported) 0.0205. Report only, 40-tick blocks: lif .139/.135/.133/.135; alif .045/.017/.010/.010;
adex .148/.146/.147/.145; resonate .152/.147/.155/.146; srm .176/.197/.196/.199. 1,400-tick mixed run, last 200
ticks: lif 0.133, alif 0.0097, adex 0.103, resonate 0.147, srm 0.196.

**A25.5 relay gate (pure pools, 160 ticks).** Two-sided agreement (real reproduced / replay in real; per-unit
median): adex 0.237 (0.243 / 0.901; 0.0) not relay; resonate 0.000 (0.000 / no replay spike; 0.0) not relay;
izhikevich (diagnostic) 0.125 not relay. Beside: LIF 0.644 (not memoryless per tick at this drive). ALIF
(reported) 0.109. No kind reads >= 0.9, so the gate does not hold any scaled kind back.

**Reading under the frozen rules.**
- adex and resonate pass their out-of-sample bars and the relay gate. Their literals may become registry defaults
  only after the owed D4 section 3 line lands on the design-rows branch (A25.4); until then they stay behind
  opt-in, with provenance. Nothing has been written into the registry yet.
- ALIF passes A25.2 and may stay in mixed specs.
- **SRM misses bar (iii) on 46392 by 0.005.** Under A25.1 and A24.3's stop rule, SRM leaves mixed specs: no
  fallback, no exemption without a new dated amendment and both reviewers. Per A24.3 the build stops here for SRM
  and returns to the reviewers; no code has been changed for it.
- 46392 is now exposed.

## A25.9 Ruling on A25.8 (C and D agree, 2026-12-05 16:45Z) and what was built
- SRM: NeuronSpec refuses any mixed rule (mixed_r, shuf) that names SRM, the reason in the message citing A25.8
  (neuron_zoo.MIXED_REFUSED; red test_r_a_mixed_spec_refuses_srm_and_a_pure_srm_pool_stays). A pure SRM pool
  stays allowed. The bar does not move: 0.005 is a miss. A way back needs its own dated pre-data text on fresh
  seeds, read on more than one seed (LIF's own silent share moved 0.453 -> 0.383 between seeds: size the next
  read, never relabel this one). Not started unless asked.
- Confirmed as reported: adex and resonate pass and stay opt-in until the D4 section 3 line lands; their literals
  may enter the registry for this pool configuration only (TUNED, N 256, lambda 0.9, cycled fixture), fail closed
  elsewhere; ALIF passes; the relay gate holds no kind back.
- Note: the A24/A25 runners' mixed spec names SRM, so re-running them now refuses; their committed outputs stand.

## A25.10 As built (26f29059, 7d74fd0e; C's lows folded 2026-12-05)
- `scales="matched"` (opt-in) is checked ONCE, at construction (KernelLsmPool.__init__): config must equal TUNED
  and the BORN unit count must be 256. A matched pool that later joins a unit keeps running: the join law adds
  one unit at a time, and the band check covers the born configuration only. A claim on a matched pool with
  joined units is therefore worded "band-checked at 256 born units; N joined units not band-checked", and
  a pool BUILT at another size (2,048 included) refuses. A refusal at every compile would stop growth on any
  matched pool; that alternative is recorded, for the reviewers to pick if they prefer it.
- Mixed specs naming adex or resonate need `scales="matched"`; the one token `"derived-unchecked"` serves
  mechanics tests and gate fixtures. `neuron_zoo.refuse_unchecked(models, where)` refuses it; the brain's
  reservoir factory and `restore_reservoir` (the only present reader of a pool's `models` record) call it, and
  any later result reader of pool records must call it too. brain.py never names the token; the static red's
  allow list is neuron_zoo.py alone.
