"""T131 readout encoding row: the event-code reader for pool-fed learners, a SUBCLASS of the incumbent.

Frozen contest text: docs/handoff/readout-encoding/CONTEST-TEXT-DRAFT-1205.md at 91bf5b8b (confirmed by
reviewers C and D). Draft branch only: no live caller, no carrier, nothing toward main. The incumbent
`SpikingInteractionLearner`, `rank_code` and the live chat learner's checkpoint are not edited.

The rule (text section 2). The input is a fired mask: every value exactly 0.0 or 1.0. An active line
emits one input spike at tick 0 and the label neuron's post spike lands at t_post = 1, so every spike has
the one kernel c = exp(-1/tau) through the incumbent's own PSP. A silent line emits nothing: no drive
term, no eligibility, no weight change. Drives are correctly rounded sums (`math.fsum`), so a drive does
not depend on the order of its lines and is unchanged by lines of weight 0.

Said plainly (text section 0): at one tick per percept no spike timing is left. This is a linear readout
of the fired mask with a reward-gated update on the active lines.

Scale options (text section 3), F = the percept's own count of active lines:
  "raw"               deposit lr * d * c on each active line.
  "step_over_active"  deposit lr * d * c / F on each active line (local to the neuron, not the synapse).
The bias line (`bias=True`) spikes on every percept; its deposit is lr * d * c under both options and is
never divided by F. Its weight starts at 0.0 (a build choice the frozen text leaves open, disclosed).

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.readout.event_code
"""

import math
import random

from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

SCALES = ("raw", "step_over_active")

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "EventCodeLearner._deposit": (
        "LOCAL",
        "one R-STDP deposit through RSTDPNeuron's own pre_spike / post_spike / reward on the lines that "
        "spiked; the step_over_active option divides the reward by the neuron's own input spike count",
    ),
    "EventCodeLearner.widen": (
        "NOT_A_RULE",
        "appends k input lines of weight 0; it reads no error or reward and "
        "moves no existing weight, so none of the learning dispositions describes it",
    ),
}


class ZeroSpikePercept(ValueError):
    """A percept with no active line reached an event-code reader that has no bias line."""


# distinct-from: readout/interaction_learning.py::SpikingInteractionLearner -- the incumbent rank-coded
#   learner this subclasses; its encode, drive and deposit are overridden here and its own are untouched.
class EventCodeLearner(SpikingInteractionLearner):
    """The incumbent's label neurons reading the pool's own spikes. Contest arm, not a live reader."""

    def __init__(self, responses, n_in, *, scale, bias=False, seed=0, lr=0.06, tau=8.0, w0=0.3):
        if scale not in SCALES:
            raise ValueError(f"EVENT_CODE: scale must be one of {SCALES}, got {scale!r}")
        super().__init__(responses, n_in, seed=seed, lr=lr, tau=tau, w0=w0, t_post=1.0)
        self.scale = scale
        self.bias = bool(bias)
        self.bias_w = [0.0] * len(self.responses)
        self.kernel = self._psp(self.t_post - 0.0)  # c: the one kernel of a tick-0 spike
        self.last_read_mults = 0  # T6: weight multiplications of one neuron's drive, last read

    def encode(self, stimulus):
        """-> per line, 0 (one spike at tick 0) or None (silent). Refuses a value that is not 0.0 or 1.0,
        and a percept with no spike unless the reader has a bias line."""
        if len(stimulus) != self.n_in:
            raise ValueError(f"stimulus has {len(stimulus)} dims, expected {self.n_in}")
        code = []
        for v in stimulus:
            if v == 1.0:
                code.append(0)
            elif v == 0.0:
                code.append(None)
            else:
                raise ValueError(f"EVENT_CODE: a feature must be exactly 0.0 or 1.0, got {v!r}")
        if not self.bias and all(t is None for t in code):
            raise ZeroSpikePercept("EVENT_CODE: no line fired and this reader has no bias line")
        return code

    def drives(self, code):
        """Every label neuron's drive for one encoded percept: the correctly rounded sum over its spikes."""
        active = [i for i, t in enumerate(code) if t is not None]
        c = self.kernel
        out = []
        for li, n in enumerate(self.neurons):
            terms = [n.w[i] * c for i in active]
            if self.bias:
                terms.append(self.bias_w[li] * c)
            out.append(math.fsum(terms))
        self.last_read_mults = len(active) + (1 if self.bias else 0)
        return out

    def _drive(self, neuron, code):
        return self.drives(code)[self.neurons.index(neuron)]

    def _argmax_label(self, code):
        d = self.drives(code)
        return max(
            range(len(d)), key=lambda k: d[k]
        )  # ties -> lowest label index, as the incumbent

    def _deposit(self, li, code, d):
        active = [i for i, t in enumerate(code) if t is not None]
        n = self.neurons[li]
        n.e = [0.0] * self.n_in
        n.t_pre = [None] * self.n_in
        n.t_post = None
        for i in active:
            n.pre_spike(i, 0.0)
        n.post_spike(self.t_post)
        d = float(d)
        gate = d / len(active) if self.scale == "step_over_active" and active else d
        deltas = n.reward(gate)
        if self.bias:
            self.bias_w[li] += self.lr * d * self.kernel
        self._last = (li, list(n.e), list(deltas), gate)
        return deltas

    def interact(self, stimulus, feedback, _record=True, _key=None, _event_id=None):
        self.encode(
            stimulus
        )  # a refused percept is refused before anything is remembered or learned
        return super().interact(stimulus, feedback, _record, _key, _event_id)

    def widen(self, k):
        """Append k lines of weight 0 to every label neuron. No existing drive changes."""
        if type(k) is not int or k < 1:
            raise ValueError("EVENT_CODE: widen needs an int k >= 1")
        for n in self.neurons:
            n.w += [0.0] * k
            n.e += [0.0] * k
            n.t_pre += [None] * k
            n.n += k
        self.n_in += k

    def state_dict(self):
        raise NotImplementedError(
            "EVENT_CODE: no carrier exists until a candidate is adopted (T131)"
        )

    def load_state_dict(self, d):
        raise NotImplementedError(
            "EVENT_CODE: no carrier exists until a candidate is adopted (T131)"
        )


def _mask(rng, n, p):
    return [1.0 if rng.random() < p else 0.0 for _ in range(n)]


def main():
    """Structural self-check on synthetic masks (exposed scratch seed 8900; no pool, no lake, no Brain)."""
    rng = random.Random(8900)
    n = 64
    xs = [_mask(rng, n, 0.2) for _ in range(40)]
    ys = [rng.choice("AB") for _ in xs]
    for scale in SCALES:
        for bias in (False, True):
            lr = EventCodeLearner(["A", "B"], n, scale=scale, bias=bias, seed=8900)
            w0 = [list(nr.w) for nr in lr.neurons]
            code = lr.encode(xs[0])
            active = [i for i, t in enumerate(code) if t is not None]
            lr.interact(xs[0], ys[0], _record=False)
            li = lr.responses.index(ys[0])
            gate = 1.0 / len(active) if scale == "step_over_active" else 1.0
            step = lr.lr * gate * lr.kernel
            for i in range(n):
                want = w0[li][i] + (step if i in active else 0.0)
                assert lr.neurons[li].w[i] == want, (
                    "deposit is lr * d * c (/ F) on active lines only"
                )
            for x, y in zip(xs, ys, strict=True):
                lr.interact(x, y, _record=False)
            base = [lr.drives(lr.encode(x)) for x in xs]
            perm = list(range(n))
            rng.shuffle(perm)
            twin = EventCodeLearner(["A", "B"], n, scale=scale, bias=bias, seed=8900)
            for a, b in zip(twin.neurons, lr.neurons, strict=True):
                a.w = [b.w[j] for j in perm]
            twin.bias_w = list(lr.bias_w)
            moved = [twin.drives(twin.encode([x[j] for j in perm])) for x in xs]
            assert moved == base, "relabelling the lines changes no drive (R3)"
            lr.widen(8)
            for fill in (0.0, 1.0):
                wide = [lr.drives(lr.encode(x + [fill] * 8)) for x in xs]
                assert wide == base, "lines of weight 0 change no drive (R4)"
            zero = [0.0] * lr.n_in
            if bias:
                assert lr.respond(zero) in lr.responses
            else:
                try:
                    lr.respond(zero)
                except ZeroSpikePercept:
                    pass
                else:
                    raise AssertionError("a zero-spike percept must be refused by name")
            try:
                lr.encode([0.5] + zero[1:])
            except ValueError as exc:
                assert "exactly 0.0 or 1.0" in str(exc)
            else:
                raise AssertionError("a graded feature must be refused")
    print(
        "event_code self-check OK: deposit rule, relabelling, widening, zero-spike and graded refusals"
    )


if __name__ == "__main__":
    main()
