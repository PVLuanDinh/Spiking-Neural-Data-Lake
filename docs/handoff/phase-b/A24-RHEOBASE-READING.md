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
