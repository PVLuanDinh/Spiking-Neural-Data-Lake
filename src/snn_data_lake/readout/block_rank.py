"""Readout widening law r2, R2 (docs/handoff/READOUT-WIDENING-LAW-DESIGN-1205.md): a learner still learning widens
by appending zero lines (W1) and ranks with a prefix-stable BLOCK rule: born lines among born lines, joined lines in
their own block, each block ranked from zero. The incumbent learner and rank_code are untouched; with no joined line
this learner is the incumbent byte for byte (the k = 0 check)."""

from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner
from snn_data_lake.sensorimotor.rank_order_coding import rank_code


def block_rank_code(x, born):
    """rank_code over x[:born], then rank_code over x[born:], each block from zero."""
    x = list(x)
    return rank_code(x[:born]) + (rank_code(x[born:]) if len(x) > born else [])


class BlockRankLearner(SpikingInteractionLearner):
    def __init__(self, responses, n_in, **kw):
        if (
            kw.get("stack") is not None
            or kw.get("readout_zoo") is not None
            or kw.get("naca") is not None
        ):
            raise ValueError("BLOCK_RANK: stack, naca and readout_zoo have no widening rule yet")
        super().__init__(responses, n_in, **kw)
        self.born = self.n_in

    def encode(self, stimulus):
        if self.n_in == self.born:
            return super().encode(stimulus)
        if len(stimulus) != self.n_in:
            raise ValueError(f"stimulus has {len(stimulus)} dims, expected {self.n_in}")
        return block_rank_code(stimulus, self.born)

    def widen(self, k):
        """W1: append k zero lines to every label neuron; t_post stays pinned at the born width's value."""
        if self.t_post != float(self.born) or k < 1:
            raise ValueError(
                "BLOCK_RANK: widen needs k >= 1 and the default t_post (pinned at the born width)"
            )
        for nr in self.neurons:
            nr.w += [0.0] * k
            nr.e += [0.0] * k
            nr.t_pre += [None] * k
            nr.n += k
        self.n_in += k
