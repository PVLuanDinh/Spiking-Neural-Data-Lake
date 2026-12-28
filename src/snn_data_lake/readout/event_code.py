"""T131 readout encoding row: the event-code reader E.S1 ("event.v1/raw") for posed actors, a SUBCLASS of the incumbent.

Ported from PR 46 (claude/project-thread-6ycc2d, src/snn_data_lake/readout/event_code.py at e1c901d45), scale
"raw" and no bias line only: the arm the T131 confirmatory (PR 46 3cfb406f), ladder (b7431cb5) and the posed-reader
informativeness probe (2026-12-15, /mnt/project-files/t131/POSED-READER-INFORMATIVE-DESIGN-R0-1215.md r1) read.
Selected per posed actor by the bind factory's `reader_code` marker (posed_problem.READER_CODE_EVENT); every
other learner stays the incumbent. Dormant on the live home until its pre-data line passes (design r1).

The rule. The input is a fired mask: every value exactly 0.0 or 1.0. An active line emits one input spike at
tick 0 and the label neuron's post spike lands at t_post = 1, so every spike has the one kernel c = exp(-1/tau)
through the incumbent's own PSP. A silent line emits nothing: no drive term, no eligibility, no weight change.
Drives are correctly rounded sums (`math.fsum`), so a drive does not depend on the order of its lines.
Said plainly: at one tick per percept no spike timing is left; this is a linear readout of the fired mask with
a reward-gated update on the active lines.

Port differences from PR 46 (each so the incumbent's hooks keep working, none moves a drive or a deposit):
- the label drives enter the incumbent's `_argmax_label` through its `_label_drives` seam, so the chat grown
  drives, the out_v1 grown drives and the held-read capture apply as they do for the incumbent;
- the deposit IS the incumbent's `_deposit` (mask, band, stack, record, chat deposit), which skips silent lines;
  with scale "raw" and no bias it is PR 46's deposit;
- the carrier is the incumbent's (`r2.v1`), restored onto a learner of this class only.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.readout.event_code
"""

import math

from snn_data_lake.readout.block_rank import append_zero_lines
from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

#: the code rule a posed line stamp records for this reader (the incumbent's is posed_problem.RANK_RULE)
CODE_RULE = "event.v1/raw"


class ZeroSpikePercept(ValueError):
    """A percept with no active line reached an event-code reader (it has no bias line)."""


# distinct-from: readout/interaction_learning.py::SpikingInteractionLearner -- the incumbent rank-coded
#   learner this subclasses; its encode and drives are overridden here and its own are untouched.
class EventCodeLearner(SpikingInteractionLearner):
    """The incumbent's label neurons reading the pool's own spikes (E.S1, scale raw, no bias)."""

    CODE_RULE = CODE_RULE

    def __init__(self, responses, n_in, *, seed=0, lr=0.06, tau=8.0, w0=0.3):
        super().__init__(responses, n_in, seed=seed, lr=lr, tau=tau, w0=w0, t_post=1.0)
        self.kernel = self._psp(self.t_post - 0.0)  # c: the one kernel of a tick-0 spike

    def encode(self, stimulus):
        """-> per line, 0 (one spike at tick 0) or None (silent). Refuses a value that is not 0.0 or 1.0,
        and a percept with no spike."""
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
        if all(t is None for t in code):
            raise ZeroSpikePercept("EVENT_CODE: no line fired and this reader has no bias line")
        return code

    def widen(self, k):
        """R2 for the event code (docs/handoff/R2-CODED-READER-WIDENING-1228.md): k zero lines at the end. A line
        that is not ranked moves no other line's time, so no drive on any percept changes until a line is taught."""
        self.born = getattr(self, "born", self.n_in)
        append_zero_lines(self, k)

    def respond(self, stimulus):
        """A read. Refused, as for a percept with no active line, while every active line is a joined line
        that no teach has moved: all its weights are 0, so the answer would be a fixed tie-break. A
        teach on such a percept is allowed: it is how the new line learns."""
        code = self.encode(stimulus)
        born = getattr(self, "born", self.n_in)
        if not any(
            t is not None and (i < born or any(n.w[i] for n in self.neurons))
            for i, t in enumerate(code)
        ):
            raise ZeroSpikePercept("EVENT_CODE: only joined lines fired and none of them is taught")
        return self.teach_answer(stimulus)

    def teach_answer(self, stimulus):
        """The answer a teach starts from and leaves, on any percept a teach may take."""
        return super().respond(stimulus)

    def _label_drives(self, code):
        """Every label neuron's drive for one encoded percept: the correctly rounded sum over its spikes."""
        active = [i for i, t in enumerate(code) if t is not None]
        c = self.kernel
        return [math.fsum(n.w[i] * c for i in active) for n in self.neurons]

    def _drive(self, neuron, code):
        c = self.kernel
        return math.fsum(neuron.w[i] * c for i, t in enumerate(code) if t is not None)

    def interact(self, stimulus, feedback, _record=True, _key=None, _event_id=None):
        self.encode(
            stimulus
        )  # a refused percept is refused before anything is remembered or learned
        return super().interact(stimulus, feedback, _record, _key, _event_id)


#: the order-carrying code (design POSED-ORDER-CODE-DESIGN-R0-1215.md r1, lenses C+D): K per-tick fired masks
CODE_RULE_TICKS = "event.v2/ticks2"
TICKS = 2


class TickCodeLearner(EventCodeLearner):
    """E.T2: the same rule over TICKS per-tick fired masks of one read, concatenated (line (t, i) = pool unit i
    spiked at tick t of the read). Built at TICKS x the born width; nothing else differs from E.S1."""

    CODE_RULE = CODE_RULE_TICKS


#: K=4 (design ORDER-CODE-K4-DESIGN-R0-1215.md): the 1215 counted check failed one cell at K=2 (orders 1 bit apart)
CODE_RULE_TICKS4 = "event.v2/ticks4"


class Tick4CodeLearner(TickCodeLearner):
    """E.T4: TickCodeLearner over four per-tick masks; only the width and the code name differ."""

    CODE_RULE = CODE_RULE_TICKS4


def main():
    """Self-check: a two-label reader learns a fired-mask rule; silent lines never move."""
    lr = EventCodeLearner(["A", "B"], 4, seed=3)
    xa, xb = [1.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 1.0]
    for _ in range(30):
        lr.interact(xa, "A", _record=False)
        lr.interact(xb, "B", _record=False)
    assert lr.respond(xa) == "A" and lr.respond(xb) == "B"
    w2 = [n.w[2] for n in lr.neurons]
    lr.interact(xa, "A", _record=False)
    assert [n.w[2] for n in lr.neurons] == w2, "a silent line moved"
    try:
        lr.respond([0.0] * 4)
    except ZeroSpikePercept:
        pass
    else:
        raise AssertionError("a zero-spike percept was read")
    print("event_code self-check OK")


if __name__ == "__main__":
    main()
