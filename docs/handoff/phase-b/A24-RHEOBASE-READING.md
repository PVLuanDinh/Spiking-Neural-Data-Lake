# D4 A24 (2026-12-05): the rheobase reading of section 3, amended (pre-data for every registered contrast)

Status: pre-data, written before the alternative build runs on any drive. Confirmed by C and D (2026-12-05
09:53Z) with the bars of A24.3-A24.4 folded as they wrote them. The reading was decided by reviewers C and D
over two rounds, both signed (coordinator relay 2026-12-05 09:50Z; debate item 3 of DEBATE-ITEMS-2-1205.md). The D4
PREREG text is `docs/handoff/tickets/D4-DYNAMICS/PREREG.md` on branch `claude/design-rows-docs-1205` (commit
fceb799e). The section 3 row amended here is the `_ADEX_SCALE ... DERIVE` row. Branch claude/project-thread-mk8trc,
UNCERTIFIED.

## A24.1 What section 3 said, and what was built first
Section 3: "each = model rheobase / LIF rheobase (thr), computed deterministically from the model's own parameters at
registry build (bisection on constant current)".

**The literal reading was built first, at 6b36e3e7.** It took the LIF term as thr = 1.0. A model's rheobase was the
least constant native current firing within 1000 ticks from rest. The scales were adex 234.83, resonate 9.4397 and
izhikevich 3.4519 (zoo constants 1500, 130 and 55).

**What that showed.** At those scales, AdEx and resonate never fired in the determinism gate's LIF bench:
- the bench drives 8 of 96 units at 1.5 every 7th tick, a mean drive of about 0.2;
- per-model spikes over 800 ticks were lif 115, alif 10, adex 0, resonate 0, srm 247;
- every kind fired only under a tonic 1.5 drive on every unit every tick.

This literal result is kept in the record as a finding. It is reported beside the amended scales in any later
result.

## A24.2 The amended reading
Both rheobases are measured the same way. The LIF term is LIF's own rheobase, computed at registry build by the same
bisection and the same horizon (1000 ticks from rest, 6 rounds of 64-way sectioning) as each model's. It is run on
the kernel's LIF step at the pool's own decay as the kernel sees it: the configured value in 32-bit,
`np.float32(lambda)`. Never a typed-in 0.1.

**Confirmed from the code (D's caveat).** The kernel's LIF step is the leaky form `v[idx] = (v[idx] * decay +
cur).astype(np.float32)` (reservoir/kernel_tick.py `_lif_integrate`), each tick, with `decay` the KernelTick's
`self.decay = float(decay)` passed per call. So LIF's rheobase is about thr (1 - decay), plus a horizon term.

**Scale.** Each scaled port's scale = model rheobase / LIF rheobase(decay). The registry, the spec's registry and
record, and the pool all take the decay: a pool builds its registry at its own lambda, and the determinism bench at
its own 0.8.

## A24.3 Dev check, its bars written BEFORE it runs (folded: C and D confirm 2026-12-05 09:53Z)
- **What runs.** Each kind is run as a pure pool: KernelLsmPool on TUNED (lambda 0.9), D4's own dev recording seed
  46390 (realization and encoder through recurrent_pool.make_pool("lsm", TUNED, 46390)), and the 16 fixture
  percepts cycled for 160 percepts (recurrent_pool.cycled_fixture). This is the pool's ordinary drive, with no
  added tonic.
- **Seeds.** D4 dev block 46390-46399, board claim SEEDS.md line 61 (10:01Z; board sha256 22f48ae9...;
  coordinator 09:53Z, which supersedes the seed-100 reading). 46390 is the
  dev check's seed, and 46391 is the second seed for the fallback's 10% agreement check. Nothing runs until
  the block's board line arrives. The decision rests on ONE seed and ONE pool, unless the fallback triggers.
- **Measures, per kind.** The mean firing rate in spikes per unit per tick; the share of units with no spike;
  and the share of units firing on more than half the ticks. All are reported beside LIF's.
- **Bars, per kind:**
  - (i) The mean rate lies within [0.5, 2] x LIF's mean rate on the same pool and drive.
  - (ii) The mean rate is never above 0.5 in absolute terms.
  - (iii) The share of never-firing units is no more than LIF's share plus 0.10 (no split population).
- **Order.** Resonate is checked first: a constant-current rheobase is an odd measure for a resonator.
- **Diagnostic only, not a bar.** The impulse-matched scale is reported beside each derived scale. It is the
  least single-tick native current that makes the model fire within the horizon, divided by LIF's (thr = 1.0
  for one tick from rest).
- **Fallback, the single named one.** If a kind fails (i)-(iii), its scale is rate-matched: set so that its
  mean rate equals LIF's on this pool and drive, found by the same sectioning on the scale.
  - Rate matching on 46390 alone fits one pool, so it is repeated on the second dev seed 46391, and the two
    scales must agree within 10%.
  - If the two disagree, or a kind still fails (i)-(iii) after rate matching, the build stops and returns to
    the reviewers.
  - No fourth rule, and no second switch, without a new dated amendment and both reviewers.

## A24.4 Red
At the derived scales (or the fallback's), run a MIXED pool: mixed_r over every SAFE port, on the same dev pool,
seed, encoder and drive, with no added tonic drive. Each kind's mean rate over its OWN units must lie within
[0.5, 2] x the LIF units' mean rate in that same pool, and below 0.5 absolute. "Every kind fires" alone does not
meet this, because one spike would.

The order is fixed: first A24.3's fallback; then, if a kind is still outside, the build stops and returns to the
reviewers.

**The determinism gate's mixed arm is a GATE FIXTURE, never cited as a measured result or as this red**
(reviewers C and D, 10:06Z / 10:08Z). This red is the mixed dev pool at ordinary drive on 46390, run separately.

The determinism gate's tonic 1.5 mixed arm is removed. The mixed arm returns to the bench's own drive, with its
registry at the bench decay 0.8. If a kind is silent there, the tonic drive comes back only with a written
justification, reviewed.

## A24.5 Reported beside the result
- Each kind's firing rate, share of never-firing units and share firing on more than half the ticks, beside
  LIF's at that drive.
- The derived scales beside the zoo constants and beside A24.1's literal scales.
- The impulse-matched scales.

## A24.6 Losing position (recorded)
Keep the literal "(thr)" reading and mark the mixed pool NOT READY under a fresh prereg.

## A24.7 Result (2026-12-05, run after A24.3-A24.4 were frozen; data: docs/handoff/phase-b/a24-dev/)
Runner `a24-dev/a24_dev_check.py` (seed 46390) and `a24-dev/a24_fallback.py` (46390 + 46391). Pure pools, TUNED,
160 cycled fixture percepts (T_in 1), no added drive. Rate = spikes per unit per tick.

**Derived scales (A24.2) on 46390, pure pools.** LIF: rate 0.1428, never 0.453, over-half 0.066.
| kind | rate | never | over half | (i) band | (ii) abs | (iii) never |
|---|---|---|---|---|---|---|
| resonate (94.40) | 0.0238 | 0.578 | 0 | FAIL | ok | FAIL |
| alif (no scale) | 0.0180 | 0.434 | 0 | FAIL | ok | ok |
| adex (2348.3) | 0.0081 | 0.648 | 0 | FAIL | ok | FAIL |
| srm (no scale) | 0.0946 | 0.531 | 0.016 | ok | ok | ok |
| izhikevich (34.52; opt-in, not parity-certified at f32) | 0.0194 | 0.418 | 0 | FAIL | ok | ok |

Scales beside each other (A24.5): adex derived 2348.3 / zoo 1500 / literal 234.8 / impulse-matched 50115;
resonate 94.40 / 130 / 9.44 / 300.2; izhikevich 34.52 / 55 / 3.45 / 26.26. LIF rheobase at 0.9 = 0.1000.

**Fallback (rate-matched, 6 x 64-way sectioning on the scale).**
| kind | scale 46390 | scale 46391 | rel. diff | bars after (both seeds) |
|---|---|---|---|---|
| resonate | 23008 | 21851 | 5.3% (within 10%) | all pass; never 0.15 |
| adex | 88689 | 86371 | 2.7% (within 10%) | all pass; never 0.44 / 0.41 |
| izhikevich (diagnostic, opt-in) | 125.2 | 126.5 | 1.0% | all pass; never ~0 |
| alif | no input scale: the fallback cannot reach it | | | (i) still FAILS: 0.0180 vs LIF 0.1428 (46390), 0.0181 vs 0.1462 (46391) |

**A24.4 mixed red** (mixed_r over lif, alif, adex, resonate, srm on 46390, matched scales for adex and resonate):
LIF units 0.1381; srm 0.1468 in band; resonate 0.1218 in band; adex 0.0960 in band; **alif 0.0180 OUT of band**
(below 0.5 x 0.1381). At the derived scales the same mixed pool had adex 0.0050, resonate 0.0206, alif 0.0183
out of band and srm 0.1495 in band.

**Reading under A24's own order.** The derived reading fails at ordinary drive for every scaled port. The
single named fallback brings resonate and adex (and izhikevich, diagnostic) inside all three bars on both dev
seeds, agreeing within 10%. ALIF is outside bar (i) by about 8x and has no input scale, so the fallback does not
apply to it, and the mixed red fails on ALIF alone. **Per A24.3, the build stops here and returns to the
reviewers.** No matched scale is written into the registry until they rule. Dev seeds 46390 and 46391 are now
exposed (diagnostic, dev block only).
