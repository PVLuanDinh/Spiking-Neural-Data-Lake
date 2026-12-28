"""Readout widening law r2, R2 (docs/handoff/READOUT-WIDENING-LAW-DESIGN-1205.md): a learner still learning widens
by appending zero lines (W1) and ranks with a prefix-stable BLOCK rule: born lines among born lines, joined lines in
their own block, each block ranked from zero. The incumbent learner and rank_code are untouched; with no joined line
this learner is the incumbent byte for byte (the k = 0 check)."""

from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner
from snn_data_lake.sensorimotor.rank_order_coding import rank_code

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it. Declared 2026-12-05 23:45Z by the
#: PR 23 owner to clear the base red on the merged tree; the widening R2 owner may reword it.
GRADIENT_CLAIM = {
    "BlockRankLearner.widen": (
        "NOT_A_RULE",
        "Structural widening (W1), not a learning rule: appends k ZERO lines (w, e, t_pre, n) to "
        "every label neuron and raises n_in; no error, gradient or activity is read and no existing "
        "weight changes. Learning stays in the inherited SpikingInteractionLearner rule, declared "
        "in interaction_learning.py",
    ),
    "widen_learner": (
        "NOT_A_RULE",
        "Picks the reader form's own `widen` and calls it; writes no weight itself",
    ),
    "append_zero_lines": (
        "NOT_A_RULE",
        "The write BlockRankLearner.widen and the coded readers' `widen` share: k ZERO lines at the end; "
        "no error, gradient or activity is read and no existing weight changes",
    ),
}


def block_rank_code(x, born):
    """rank_code over x[:born], then rank_code over x[born:], each block from zero."""
    x = list(x)
    return rank_code(x[:born]) + (rank_code(x[born:]) if len(x) > born else [])


class BlockRankLearner(SpikingInteractionLearner):
    def __init__(self, responses, n_in, **kw):
        if kw.get("stack") is not None or kw.get("naca") is not None:
            raise ValueError("BLOCK_RANK: stack and naca have no widening rule yet")
        super().__init__(responses, n_in, **kw)
        self.born = self.n_in

    def encode(self, stimulus):
        if self.n_in == self.born:
            return super().encode(stimulus)
        if len(stimulus) != self.n_in:
            raise ValueError(f"stimulus has {len(stimulus)} dims, expected {self.n_in}")
        return block_rank_code(stimulus, self.born)

    def widen(self, k):
        """W1: append k zero lines to every label neuron; t_post stays pinned at the born width's value.
        R2 live widening r1 (docs/handoff/R2-LIVE-WIDENING-DESIGN-DRAFT-1217.md): also pads the replay
        ring's stimuli and the last deposit's eligibility and deltas with 0.0 (the joined block is
        ranked apart, so a pad moves no born rank), and refuses the synapse-delta writer, whose
        baseline is per line."""
        if self.t_post != float(self.born) or type(k) is not int or k < 1:
            raise ValueError(
                "BLOCK_RANK: widen needs k >= 1 and the default t_post (pinned at the born width)"
            )
        append_zero_lines(self, k)


def append_zero_lines(learner, k):
    """W1's one write, for every reader form: k zero lines at the end of every label neuron, of the
    replay ring's stimuli and of the last deposit. No old weight changes."""
    if type(k) is not int or k < 1:
        raise ValueError("WIDEN: k >= 1 lines")
    if learner.stack is not None or learner.naca is not None:
        raise ValueError("BLOCK_RANK: stack and naca have no widening rule yet")
    if learner.delta_sink is not None or learner._syn_delta is not None:
        raise ValueError("BLOCK_RANK: the synapse-delta writer's baseline is per line")
    for nr in learner.neurons:
        nr.w += [0.0] * k
        nr.e += [0.0] * k
        nr.t_pre += [None] * k
        nr.n += k
    learner.n_in += k
    learner._replay[:] = [(list(x) + [0.0] * k, fb, key) for x, fb, key in learner._replay]
    if learner._last is not None:
        li, e, deltas, d = learner._last
        learner._last = (li, list(e) + [0.0] * k, list(deltas) + [0.0] * k, d)


def widen_learner(learner, k):
    """Widen a posed reader's learner by k lines: the rank reader in the block form, a coded reader
    (event_code, online_ridge) by its own `widen`."""
    if getattr(learner, "CODE_RULE", None) is None:
        adopt_block_rank(learner)
    learner.widen(k)


def adopt_block_rank(learner):
    """R2 live widening r1: turn an incumbent `SpikingInteractionLearner` into the block form in place,
    born = its width. With no joined line the block form is the incumbent byte for byte (R2.1 k = 0
    check), so this moves nothing; it is called only at a reader's first widen and at the restore of a
    carrier that holds joined lines. REFUSED: any other class (a subclass has its own encode)."""
    if type(learner) is BlockRankLearner:
        return learner
    if type(learner) is not SpikingInteractionLearner:
        raise ValueError(f"BLOCK_RANK: no block form for {type(learner).__name__}")
    if learner.stack is not None or learner.naca is not None:
        raise ValueError("BLOCK_RANK: stack and naca have no widening rule yet")
    learner.__class__ = BlockRankLearner
    learner.born = learner.n_in
    return learner


def placement_code(x, born):
    """Born lines keep rank_code(x[:born]); the joined block of k lines is ranked within itself and
    placed over the last k born time slots: joined line j spikes at (born - k) + rank_j. No born
    time moves. Ties keep index order (rank_code's stable sort)."""
    x = list(x)
    k = len(x) - born
    return rank_code(x[:born]) + [born - k + q for q in (rank_code(x[born:]) if k else [])]


class PlacementLearner(BlockRankLearner):
    """The frozen placement test's rule (docs/handoff/phase-b/widening/
    PLACEMENT-TEST-AND-DIAGNOSTICS-1205.md); draft branch only, no live caller."""

    def encode(self, stimulus):
        if self.n_in == self.born:
            return super().encode(stimulus)
        if len(stimulus) != self.n_in:
            raise ValueError(f"stimulus has {len(stimulus)} dims, expected {self.n_in}")
        return placement_code(stimulus, self.born)
