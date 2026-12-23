# Join contrast, piece (a): what a joined unit can change in a posed read (fixture probe, 2026-12-05)

> **Status: a fixture probe. No claim, no registered seed, no pilot.** Dev seed 9000 (exposed). Run on an export
> of the join-contrast branch (PR 31, f42bba3c, which contains this branch's 9f57c8d3) from a scratch directory;
> nothing was written to a lake and no Brain was built. Reviewers C and D read the finding and ruled on it
> (three rounds, signed 11:33Z, relayed by the coordinator); the ruling is recorded in section 3. The script is
> inline in section 5 because a one-off script file would count against the P4c ratchet.

## 1. Why it was run

The join contrast compares a grown unit that JOINS the pool (it drives pool units through recurrent synapses)
with a grown unit that FEEDS the pool (one more input to the born units in the same tick). Piece (a) is the
readout side of JOIN: the posed learner is built at the pool's born width (256), so a joined unit needs one
more readout input, and the frozen text said that input starts at "weight 0". Before building it I checked two
things on a fixture: whether a joined unit can change anything a posed read sees, and whether "weight 0" is a
neutral start for this learner (it reads a rank code, not magnitudes).

## 2. Findings

**Finding 1: on a one-turn problem a joined unit's recurrent synapses never deliver before the read.** The posed
pool runs one tick per turn (T_in = 1), recurrent delivery has a delay of one tick, and the pool is reset at each
episode boundary. The four problems pinned for the contrast (c1d, ac1d, aii, ii.twin / ii.xor) are one turn per
episode (part A below). Measured (part B): the count of born (item, unit) feature cells changed by a join, of
8,192, is **0 in 12 of 12 configurations** one turn after a reset (three encoder-row kinds, both signs, 1 and 8
joined units). On the second turn of two it is 1 to 62 (0 only for one configuration, a born-row copy with one
unit). A FEED unit reaches born units in the same tick. So on one-turn problems the frozen contrast compares
"a grown unit drives pool units" with "one more readout input", not two ways of driving the pool.

**Finding 2: no face-value "weight 0" rule is both neutral and learnable for the rank-coded learner.** Three
rules were tried through the learner's own code (part C, 8 cases each: inherited and born-row-copy rows, 1, 2, 4
and 8 joined units), against the unwidened 256 learner (accuracy 0.719 on its 32 items):

| rule | what it does | answer changes at widening | drive change at widening | new input readable | after 5 teach epochs |
|---|---|---|---|---|---|
| L | new weight 0, the post time moves to the new width | 0 of 32 in 8 of 8 | 0.0000 to 0.6321 | only when the joined unit is SILENT (kernel 0.37 to 0.88); below 1e-11 when it fires | new weights up to 1.75 in size; born weights differ by up to 0.95; accuracy 0.562 to 0.781 |
| K | new weight 0, the post time stays at 256 | 0 to 12 of 32 | up to 0.6254 | never (kernel 0 silent, about 1e-12 firing) | new weight 0.0000 in 8 of 8; born weights differ by up to 1.69; accuracy 0.56 to 0.72 |
| S | the born 256 keep their own rank code; the new input is ranked against them | 0 of 32 | 0.0000 | never | new weight 0.0000 in 8 of 8; born weights identical; accuracy 0.719 |

Rule L leaves every answer unchanged at the moment of widening but rescales every drive, and the learner can
only read the new unit through its silence. Rules K and S make the joined unit unreadable; K also perturbs the
read. None is the neutral, learnable start the frozen text assumed.

**Correction disclosed.** The first run of part C (the script as printed in section 5, without the one-line
fix) reported a zero learned weight for the new input under all three rules. Cause: the helper padded each
neuron's weight, eligibility and pre-spike lists but not the neuron's own synapse count
(`RSTDPNeuron.n`), which its `post_spike` and `reward` loops run over. Part C below is the corrected run. Build
fact for whoever widens this learner: grow `n.n` with the lists. A second disclosure: the corrected run skipped
part B, which changes how many random numbers are drawn before part C, so the stand-in units differ between the
two runs (for example the inherited one-unit case fires on 26 of 32 items instead of 32 of 32). Both are
fixtures; neither number is a result.

## 3. Ruling (reviewers C and D, signed 11:33Z, relayed by the coordinator)

Both confirm finding 1 in code and accept finding 2 as a fixture finding. Decided: JOIN against FEED is not run
on one-turn problems; seeds 772000-772063 stay unspent and no null record is written; attempt 4 reads as
FEED-only; the join stays unwired on the live path until a contrast exists (pool-level on D3's E1 harness
first, then posed on the three-turn i.* family, i.S0C1 first); a "readout widening law" for the rank-coded
learner is its own row, not started. Piece (a) therefore has no widening rule to wait for on this contrast.

## 4. The posed rung: what the three-turn read sees (read in code, this branch at 9f57c8d3)

`readout/posed_problem.py::PosedActor._effect`: one teach or read event carries the whole episode. The pool's
carriers are reset once at the start of the event; every turn, context or probe, is then one percept of that
turn's code with no reset between turns, so pool state is carried across the turns of one episode. The learner
answers and learns from the PROBE turn's 256 features alone (the per-turn features are overwritten, not
pooled); earlier turns reach the read only through the pool's carried state. The grown units' feed is
recomputed per turn. With a delay of one tick and three turns, a joined unit's outgoing synapses can reach born
units at turns 2 and 3, which is what part B's second-turn counts show.

## 5. The script and its output

Run from an export of f42bba3c (`git archive` of src, tests, tools and pyproject.toml, plus the untracked
native extension copied in), with `PYTHONPATH=src PYTHONUTF8=1`. Parts A and B are the first run's output. Part
C is the corrected run: the same script with `n.n = 256 + k` added inside the helper's loop over neurons, part
B's loop emptied, and one extra printed ratio.

```python
"""Fixture probe 2 (dev seed 9000, exposed; no claim, no registered seed). Runs on an export of the
join-contrast branch. (A) turns per episode; (B) does a join change any born unit's feature, one turn
after a reset and across two turns; (C) three readout widening rules through the learner's own code:
read at the moment of widening, then five teach epochs."""
import copy, math, statistics as st, sys
import numpy as np
from snn_data_lake.engine.brain import make_reservoir
from snn_data_lake.growth.feed_readout import inherited_encoder_row, permuted_row
from snn_data_lake.growth.grown_code import GrownUnit
from snn_data_lake.instruments import g5_part_d_cells as cells
from snn_data_lake.instruments.g5_readout_cells import pool_features
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.sensorimotor.rank_order_coding import rank_code

SEED = 9000
pool = make_reservoir(SEED)
print("pool: n", pool.n, "T_in", pool.t_in, "form", pool.form, "window", pool.window, "s_settle", pool.s_settle)
print("\n(A) turns per episode, one teach epoch")
for pid in sorted(tp.PROBLEMS):
    try:
        eps = [ep for epoch in tp.PROBLEMS[pid].teach_epochs(SEED, 1) for ep in epoch]
        lens = sorted({len(ep) for ep in eps})
        print(f"  {pid}: {len(eps)} episodes, turns per episode {lens}")
    except Exception as exc:  # report, never hide
        print(f"  {pid}: teach_epochs refused: {type(exc).__name__}: {str(exc)[:80]}")

problem = tp.PROBLEMS["c1d"]
eps = [ep for epoch in problem.teach_epochs(SEED, 1) for ep in epoch]
items = [(ep[-1].text, ep[-1].label) for ep in eps]
labels = sorted({l for _, l in items})
rng = np.random.default_rng(SEED)

def unit(uid, sign):
    return GrownUnit(uid, tuple(float(v) for v in rng.uniform(0.0, 0.3, 52)), 1.0, 12, sign, (0.0,))

def rows(p, uid, sign):
    u = unit(uid, sign)
    inh = inherited_encoder_row(u, p)
    return {"inherited": inh, "permuted": permuted_row(inh, 9000 + uid), "born row copy": p.w_in[5].copy()}

def one_turn(p):
    out = []
    for text, _ in items:
        p.reset_carriers()
        out.append([float(v) for v in pool_features(p, text)])
    p.reset_carriers()
    return out

def two_turn(p):
    out = []
    for i, (text, _) in enumerate(items):
        p.reset_carriers()
        pool_features(p, items[i - 1][0])
        out.append([float(v) for v in pool_features(p, text)])
    p.reset_carriers()
    return out

def joined(kind, k, sign=1):
    j = copy.deepcopy(pool)
    for n in range(k):
        j.join(sign, 100 + n, rows(j, 100 + n, sign)[kind])
    return j

base1, base2 = one_turn(copy.deepcopy(pool)), two_turn(copy.deepcopy(pool))
print("\n(B) born features changed by the join (count of (item, unit) cells of", len(items) * 256, ")")
for kind in ("inherited", "permuted", "born row copy"):
    for sign in (1, -1):
        for k in (1, 8):
            j = joined(kind, k, sign)
            f1, f2 = one_turn(j), two_turn(j)
            c1 = sum(a != b for f, g in zip(f1, base1) for a, b in zip(f[:256], g))
            c2 = sum(a != b for f, g in zip(f2, base2) for a, b in zip(f[:256], g))
            fire = [sum(v != 0.0 for v in f[256:]) for f in f1]
            print(f"  {kind}, sign {sign:+d}, k={k}: one turn after reset {c1}; second turn of two {c2}; "
                  f"joined units firing per item min/median/max {min(fire)}/{st.median(fire)}/{max(fire)}")

base = cells._learner(labels, 256, SEED)
for _ in range(30):
    for x, (_, lab) in zip(base1, items):
        base.interact(x, 1.0 if base.respond(x) == lab else -1.0)
print("\n(C) 256 learner accuracy on its items", round(sum(base.respond(x) == l for x, (_, l) in zip(base1, items)) / len(items), 3),
      "| tau", base.tau, "| t_post", base.t_post)

def widen(k, rule):
    w = copy.deepcopy(base)
    for n in w.neurons:
        n.w, n.e, n.t_pre = n.w + [0.0] * k, n.e + [0.0] * k, n.t_pre + [None] * k
    w.n_in = 256 + k
    w.t_post = float(256 + k) if rule == "L" else 256.0
    if rule == "S":
        def enc(stim, _w=w):
            born = list(stim[:256])
            return rank_code(born) + [sum(1 for v in born if v >= s) for s in stim[256:]]
        w.encode = enc
    return w

def drv(l, x):
    code = l.encode(x)
    return [l._drive(n, code) for n in l.neurons], code

for kind in ("inherited", "born row copy"):
    for k in (1, 2, 4, 8):
        f = one_turn(joined(kind, k))
        print(f"\n  join row '{kind}', k={k} (joined units firing on {sum(any(v != 0 for v in x[256:]) for x in f)}/{len(items)} items)")
        for rule in ("L", "K", "S"):
            w, ref = widen(k, rule), copy.deepcopy(base)
            flips, rel, psp_s, psp_f = 0, 0.0, [], []
            for x in f:
                d, code = drv(w, x)
                r, _ = drv(ref, x[:256])
                flips += max(range(len(d)), key=d.__getitem__) != max(range(len(r)), key=r.__getitem__)
                rel = max(rel, max(abs(a - b) / max(abs(b), 1e-12) for a, b in zip(d, r)))
                for i in range(256, 256 + k):
                    (psp_f if x[i] != 0 else psp_s).append(w._psp(w.t_post - code[i]))
            for _ in range(5):
                for x, (_, lab) in zip(f, items):
                    w.interact(x, 1.0 if w.respond(x) == lab else -1.0)
                    ref.interact(x[:256], 1.0 if ref.respond(x[:256]) == lab else -1.0)
            new_w = max(abs(n.w[i]) for n in w.neurons for i in range(256, 256 + k))
            born_w = st.mean(abs(v) for n in w.neurons for v in n.w[:256])
            dborn = max(abs(a - b) for n, m in zip(w.neurons, ref.neurons) for a, b in zip(n.w[:256], m.w))
            acc = sum(w.respond(x) == l for x, (_, l) in zip(f, items)) / len(items)
            racc = sum(ref.respond(x[:256]) == l for x, (_, l) in zip(f, items)) / len(items)
            fmt = lambda v: "none" if not v else f"{min(v):.3g}..{max(v):.3g}"
            print(f"    {rule}: at widening, argmax differs on {flips}/{len(items)}, largest relative drive change {rel:.4f}; "
                  f"new input's read kernel when silent {fmt(psp_s)}, when firing {fmt(psp_f)}; after 5 epochs: "
                  f"largest |new weight| {new_w:.4f} (mean |born weight| {born_w:.4f}), born weights differ from the 256 learner by up to {dborn:.4f}, "
                  f"accuracy {acc:.3f} vs 256 learner {racc:.3f}")
```

Parts A and B (first run):

```text
pool: n 256 T_in 1 form carried window 0 s_settle 64

(A) turns per episode, one teach epoch
  U: 8 episodes, turns per episode [3]
  U_S: 8 episodes, turns per episode [3]
  ac1d: 32 episodes, turns per episode [1]
  aii: 4 episodes, turns per episode [1]
  c1d: 32 episodes, turns per episode [1]
  i.S0C0: 8 episodes, turns per episode [3]
  i.S0C1: 8 episodes, turns per episode [3]
  i.S1C0: 8 episodes, turns per episode [3]
  i.S1C1: 8 episodes, turns per episode [3]
  ii.twin: 4 episodes, turns per episode [1]
  ii.xor: 4 episodes, turns per episode [1]

(B) born features changed by the join (count of (item, unit) cells of 8192 )
  inherited, sign +1, k=1: one turn after reset 0; second turn of two 1; joined units firing per item min/median/max 0/1.0/1
  inherited, sign +1, k=8: one turn after reset 0; second turn of two 50; joined units firing per item min/median/max 6/8.0/8
  inherited, sign -1, k=1: one turn after reset 0; second turn of two 1; joined units firing per item min/median/max 1/1.0/1
  inherited, sign -1, k=8: one turn after reset 0; second turn of two 60; joined units firing per item min/median/max 7/8.0/8
  permuted, sign +1, k=1: one turn after reset 0; second turn of two 3; joined units firing per item min/median/max 1/1.0/1
  permuted, sign +1, k=8: one turn after reset 0; second turn of two 53; joined units firing per item min/median/max 8/8.0/8
  permuted, sign -1, k=1: one turn after reset 0; second turn of two 1; joined units firing per item min/median/max 1/1.0/1
  permuted, sign -1, k=8: one turn after reset 0; second turn of two 62; joined units firing per item min/median/max 8/8.0/8
  born row copy, sign +1, k=1: one turn after reset 0; second turn of two 0; joined units firing per item min/median/max 0/0.0/1
  born row copy, sign +1, k=8: one turn after reset 0; second turn of two 1; joined units firing per item min/median/max 0/0.0/8
  born row copy, sign -1, k=1: one turn after reset 0; second turn of two 0; joined units firing per item min/median/max 0/0.0/1
  born row copy, sign -1, k=8: one turn after reset 0; second turn of two 6; joined units firing per item min/median/max 0/0.0/8
```

Part C (corrected run):

```text
(C) 256 learner accuracy on its items 0.719 | tau 8.0 | t_post 256.0

  join row 'inherited', k=1 (joined units firing on 26/32 items)
    L: at widening, argmax differs on 0/32, largest relative drive change 0.1175; new input's read kernel when silent 0.882..0.882, when firing 2.54e-13..7.84e-13; after 5 epochs: largest |new weight| 1.5885 (mean |born weight| 0.4903), born weights differ from the 256 learner by up to 0.5824, accuracy 0.688 vs 256 learner 0.719; new/born mean |weight| ratio 1.620
    K: at widening, argmax differs on 9/32, largest relative drive change 0.1434; new input's read kernel when silent 0..0, when firing 2.88e-13..8.88e-13; after 5 epochs: largest |new weight| 0.0000 (mean |born weight| 0.4587), born weights differ from the 256 learner by up to 0.8346, accuracy 0.594 vs 256 learner 0.719; new/born mean |weight| ratio 0.000
    S: at widening, argmax differs on 0/32, largest relative drive change 0.0000; new input's read kernel when silent 0..0, when firing 2.88e-13..8.88e-13; after 5 epochs: largest |new weight| 0.0000 (mean |born weight| 0.4750), born weights differ from the 256 learner by up to 0.0000, accuracy 0.719 vs 256 learner 0.719; new/born mean |weight| ratio 0.000

  join row 'inherited', k=2 (joined units firing on 32/32 items)
    L: at widening, argmax differs on 0/32, largest relative drive change 0.1175; new input's read kernel when silent 0.882..0.882, when firing 2.24e-13..7.84e-13; after 5 epochs: largest |new weight| 0.2647 (mean |born weight| 0.4739), born weights differ from the 256 learner by up to 0.0311, accuracy 0.719 vs 256 learner 0.719; new/born mean |weight| ratio 0.559
    K: at widening, argmax differs on 9/32, largest relative drive change 0.3032; new input's read kernel when silent 0..0, when firing 2.88e-13..1.01e-12; after 5 epochs: largest |new weight| 0.0000 (mean |born weight| 0.4569), born weights differ from the 256 learner by up to 0.9968, accuracy 0.562 vs 256 learner 0.719; new/born mean |weight| ratio 0.000
    S: at widening, argmax differs on 0/32, largest relative drive change 0.0000; new input's read kernel when silent 0..0, when firing 2.88e-13..8.88e-13; after 5 epochs: largest |new weight| 0.0000 (mean |born weight| 0.4750), born weights differ from the 256 learner by up to 0.0000, accuracy 0.719 vs 256 learner 0.719; new/born mean |weight| ratio 0.000

  join row 'inherited', k=4 (joined units firing on 32/32 items)
    L: at widening, argmax differs on 0/32, largest relative drive change 0.0000; new input's read kernel when silent none, when firing 1.75e-13..7.84e-13; after 5 epochs: largest |new weight| 0.0000 (mean |born weight| 0.4750), born weights differ from the 256 learner by up to 0.0000, accuracy 0.719 vs 256 learner 0.719; new/born mean |weight| ratio 0.000
    K: at widening, argmax differs on 12/32, largest relative drive change 0.4259; new input's read kernel when silent none, when firing 2.88e-13..1.29e-12; after 5 epochs: largest |new weight| 0.0000 (mean |born weight| 0.4656), born weights differ from the 256 learner by up to 0.9968, accuracy 0.562 vs 256 learner 0.719; new/born mean |weight| ratio 0.000
    S: at widening, argmax differs on 0/32, largest relative drive change 0.0000; new input's read kernel when silent none, when firing 2.88e-13..8.88e-13; after 5 epochs: largest |new weight| 0.0000 (mean |born weight| 0.4750), born weights differ from the 256 learner by up to 0.0000, accuracy 0.719 vs 256 learner 0.719; new/born mean |weight| ratio 0.000

  join row 'inherited', k=8 (joined units firing on 32/32 items)
    L: at widening, argmax differs on 0/32, largest relative drive change 0.2212; new input's read kernel when silent 0.779..0.882, when firing 1.06e-13..7.84e-13; after 5 epochs: largest |new weight| 1.7473 (mean |born weight| 0.4973), born weights differ from the 256 learner by up to 0.8285, accuracy 0.781 vs 256 learner 0.719; new/born mean |weight| ratio 2.130
    K: at widening, argmax differs on 11/32, largest relative drive change 0.6254; new input's read kernel when silent 0..0, when firing 2.88e-13..2.13e-12; after 5 epochs: largest |new weight| 0.0000 (mean |born weight| 0.4604), born weights differ from the 256 learner by up to 1.6852, accuracy 0.594 vs 256 learner 0.719; new/born mean |weight| ratio 0.000
    S: at widening, argmax differs on 0/32, largest relative drive change 0.0000; new input's read kernel when silent 0..0, when firing 2.88e-13..8.88e-13; after 5 epochs: largest |new weight| 0.0000 (mean |born weight| 0.4750), born weights differ from the 256 learner by up to 0.0000, accuracy 0.719 vs 256 learner 0.719; new/born mean |weight| ratio 0.000

  join row 'born row copy', k=1 (joined units firing on 1/32 items)
    L: at widening, argmax differs on 0/32, largest relative drive change 0.1175; new input's read kernel when silent 0.882..0.882, when firing 2.88e-13..2.88e-13; after 5 epochs: largest |new weight| 1.5355 (mean |born weight| 0.4761), born weights differ from the 256 learner by up to 0.1247, accuracy 0.625 vs 256 learner 0.719; new/born mean |weight| ratio 2.947
    K: at widening, argmax differs on 1/32, largest relative drive change 0.0949; new input's read kernel when silent 0..0, when firing 3.27e-13..3.27e-13; after 5 epochs: largest |new weight| 0.0000 (mean |born weight| 0.4901), born weights differ from the 256 learner by up to 0.4765, accuracy 0.656 vs 256 learner 0.719; new/born mean |weight| ratio 0.000
    S: at widening, argmax differs on 0/32, largest relative drive change 0.0000; new input's read kernel when silent 0..0, when firing 3.27e-13..3.27e-13; after 5 epochs: largest |new weight| 0.0000 (mean |born weight| 0.4750), born weights differ from the 256 learner by up to 0.0000, accuracy 0.719 vs 256 learner 0.719; new/born mean |weight| ratio 0.000

  join row 'born row copy', k=2 (joined units firing on 1/32 items)
    L: at widening, argmax differs on 0/32, largest relative drive change 0.2212; new input's read kernel when silent 0.779..0.882, when firing 2.54e-13..2.88e-13; after 5 epochs: largest |new weight| 1.6414 (mean |born weight| 0.4740), born weights differ from the 256 learner by up to 0.2755, accuracy 0.719 vs 256 learner 0.719; new/born mean |weight| ratio 3.184
    K: at widening, argmax differs on 1/32, largest relative drive change 0.2457; new input's read kernel when silent 0..0, when firing 3.27e-13..3.7e-13; after 5 epochs: largest |new weight| 0.0000 (mean |born weight| 0.4918), born weights differ from the 256 learner by up to 0.5295, accuracy 0.688 vs 256 learner 0.719; new/born mean |weight| ratio 0.000
    S: at widening, argmax differs on 0/32, largest relative drive change 0.0000; new input's read kernel when silent 0..0, when firing 3.27e-13..3.27e-13; after 5 epochs: largest |new weight| 0.0000 (mean |born weight| 0.4750), born weights differ from the 256 learner by up to 0.0000, accuracy 0.719 vs 256 learner 0.719; new/born mean |weight| ratio 0.000

  join row 'born row copy', k=4 (joined units firing on 1/32 items)
    L: at widening, argmax differs on 0/32, largest relative drive change 0.3935; new input's read kernel when silent 0.607..0.882, when firing 1.98e-13..2.88e-13; after 5 epochs: largest |new weight| 0.9001 (mean |born weight| 0.4511), born weights differ from the 256 learner by up to 0.6986, accuracy 0.688 vs 256 learner 0.719; new/born mean |weight| ratio 1.702
    K: at widening, argmax differs on 0/32, largest relative drive change 0.1175; new input's read kernel when silent 0..0, when firing 3.27e-13..4.75e-13; after 5 epochs: largest |new weight| 0.0000 (mean |born weight| 0.4869), born weights differ from the 256 learner by up to 0.6354, accuracy 0.656 vs 256 learner 0.719; new/born mean |weight| ratio 0.000
    S: at widening, argmax differs on 0/32, largest relative drive change 0.0000; new input's read kernel when silent 0..0, when firing 3.27e-13..3.27e-13; after 5 epochs: largest |new weight| 0.0000 (mean |born weight| 0.4750), born weights differ from the 256 learner by up to 0.0000, accuracy 0.719 vs 256 learner 0.719; new/born mean |weight| ratio 0.000

  join row 'born row copy', k=8 (joined units firing on 1/32 items)
    L: at widening, argmax differs on 0/32, largest relative drive change 0.6321; new input's read kernel when silent 0.368..0.882, when firing 1.2e-13..2.88e-13; after 5 epochs: largest |new weight| 0.4765 (mean |born weight| 0.4433), born weights differ from the 256 learner by up to 0.9511, accuracy 0.562 vs 256 learner 0.719; new/born mean |weight| ratio 0.776
    K: at widening, argmax differs on 1/32, largest relative drive change 0.4156; new input's read kernel when silent 0..0, when firing 3.27e-13..7.84e-13; after 5 epochs: largest |new weight| 0.0000 (mean |born weight| 0.4935), born weights differ from the 256 learner by up to 0.5824, accuracy 0.719 vs 256 learner 0.719; new/born mean |weight| ratio 0.000
    S: at widening, argmax differs on 0/32, largest relative drive change 0.0000; new input's read kernel when silent 0..0, when firing 3.27e-13..3.27e-13; after 5 epochs: largest |new weight| 0.0000 (mean |born weight| 0.4750), born weights differ from the 256 learner by up to 0.0000, accuracy 0.719 vs 256 learner 0.719; new/born mean |weight| ratio 0.000
```
