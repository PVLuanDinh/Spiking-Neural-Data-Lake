"""The Part D reader parts that the engine and G5's instruments share (GAP7 commit 8, 2026-12-31).

Moved from instruments/g5_part_d_cells and instruments/g5_readout_cells, unchanged but for `_Drive`'s
constructor: what builds a drive's pool or front-end stays in g5_part_d_cells._drive. Both modules
re-export these objects. Nothing here imports instruments/.
"""

from snn_data_lake.readout.inseparable_problem import code

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "_learner": (
        "NOT_A_RULE",
        "Constructs the existing interaction learner; performs no learning.",
    ),
}

#: G1(b)'s tuned g1 LSM, frozen by g1c-carried-state.md 2.2 (carried_state_campaign imports it from here)
TUNED = {"k": 8, "w": 0.25, "lambda": 0.9, "g": 4, "T_in": 1}

PD_H = 256  # section 6: the expansion control's H is set to the reservoir's unit count

PD_OUTCOME = (
    1.0,
    -1.0,
)  # (right, wrong): the teacher's d as +-1, the incumbent's own sign convention

#: Part D's pool: G1(b)'s tuned g1 LSM (TUNED), one source; window 0 so the form
#: applies from percept 1 (G1(c) 2.6). Modes: carry / reset are the pool; neuter_* zero the recurrent
#: weights (a stateless LIF expansion under neuter_reset; under neuter_carry the membrane still carries
#: v = v*lam + injected, so it is NOT stateless -- G2 #162, the S1 bound clause applies to neuter_reset only).
PD_POOL_MODES = {
    "carry": ("carried", False),
    "reset": ("reset", False),
    "neuter_carry": ("carried", True),
    "neuter_reset": ("reset", True),
}

PD_POOL_CONFIG = dict(TUNED)

#: arm -> (feature source, family). 'expansion' is G2's frozen front-end; the rest are pd_pool modes.
PD_MODES = {
    "RSTDP_D": "carry",
    "RSTDP_NOTUNE": "carry",
    "RSTDP_BRAIN": "carry",
    "RSTDP_BRAIN_PRODNEUTER": "carry",
    "RSTDP_BYPASS": "carry",
    "RSTDP_BRAIN_SHUF": "carry",
    "RSTDP_D@reset": "reset",
    "RSTDP_D@neuter_carry": "neuter_carry",
    "RSTDP_D@neuter_reset": "neuter_reset",
    "EXPANSION_H": "expansion",
    "EXPANSION_H_TEXTS": "expansion_texts",
    "DELTA": "carry",
    "DELTA_CTRL": "carry",
    "PC": "carry",
    "PC_CTRL": "carry",
    "SOM": "carry",
    "SOM0": "carry",
    "SOM_CTRL": "carry",
}

#: the label-neuron arms (SpikingInteractionLearner); everything else in PD_MODES is an adaptor arm
LABEL_ARMS = (
    "RSTDP_D",
    "RSTDP_NOTUNE",
    "RSTDP_BRAIN",
    "RSTDP_BRAIN_PRODNEUTER",
    "RSTDP_BYPASS",
    "RSTDP_BRAIN_SHUF",
    "RSTDP_D@reset",
    "RSTDP_D@neuter_carry",
    "RSTDP_D@neuter_reset",
    "EXPANSION_H",
    "EXPANSION_H_TEXTS",
)


class CellHalt(RuntimeError):
    """The instrument, not the hypothesis, is broken: no record is produced for this cell."""


class Turn:
    """One driven turn: the stimulus vector, its text, and whether it is the episode's probe."""

    __slots__ = ("text", "x", "probe", "label")

    def __init__(self, text, x, probe, label):
        self.text, self.x, self.probe, self.label = text, x, probe, label


class _Drive:
    """The stateful pool walk for one (recording seed, mode). `stateless` is G2's frozen front-end, whose
    features never depend on the history -- the S1 controls' other side."""

    def __init__(self, mode, front=None, pool=None):
        self.mode, self._front, self._pool = mode, front, pool

    def walk(self, episode):
        """Every turn of one episode in order; the pool resets at the boundary afterwards (D.1)."""
        last_i = len(episode) - 1
        if self._pool is None:
            turns = [
                Turn(t.text, [float(v) for v in self._front(t.text)], i == last_i, None)
                for i, t in enumerate(episode)
            ]
        else:
            turns = [
                Turn(
                    t.text,
                    [float(v) for v in pool_features(self._pool, t.text)],
                    i == last_i,
                    None,
                )
                for i, t in enumerate(episode)
            ]
            self._pool.reset_carriers()
        if not turns or not turns[-1].probe:
            raise CellHalt("an episode's last turn must be its probe")
        turns[-1].label = episode[
            -1
        ].label  # the label rides on the probe only (record: taught_problems)
        return turns


def _learner(labels, n_in, seed):
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    return SpikingInteractionLearner(list(labels), n_in, seed=seed)


class BrainProducer:
    """The item-9 producer: the harness's own DopamineNuclei behind competence_executive.DopamineModulator
    (the ONE RPE -> modulation step, P2). Input: the one-bit outcome r (+1 right, -1 wrong) and the stimulus key, never a label.
    The modulator computes rpe = r - V(stim_key) and the nucleus's da_level; `to_signed` is the single
    unit conversion (the modulator's output is an unsigned learning-rate multiplier; interact's scalar
    branch needs a signed reward): the deviation from tonic_lr scaled by the modulator's OWN bound on
    that side, so m is in [-1, +1], zero at zero RPE, and symmetric (note (g)). `neutered` delivers r to the nucleus and modulator but pins the
    output to the tonic and never updates V (the path-breaking ablation, D.3(d))."""

    #: saves name a class by its module, and a restore refuses any other name: keep the name of the
    #: module this class moved from (it re-exports the class), so older saves still load
    __module__ = "snn_data_lake.instruments.g5_readout_cells"

    def __init__(self, seed, neutered=False):
        from snn_data_lake.faculties.competence_executive import DopamineModulator
        from snn_data_lake.faculties.dopamine_nuclei import DopamineNuclei

        self.nucleus = DopamineNuclei(seed=seed)
        self.modulator = DopamineModulator(seed=seed, nucleus=self.nucleus)
        self.neutered = bool(neutered)

    @staticmethod
    def to_signed(modulator, lr_gain):
        t = modulator.tonic_lr
        if lr_gain >= t:
            return (lr_gain - t) / (modulator.LR_MAX - t)
        return (lr_gain - t) / (t - modulator.LR_MIN)

    @staticmethod
    def agree(expected, r, rpe_n):
        """The modulator's rpe (r - expected) and the nucleus's TD rpe are one number by construction."""
        assert abs((r - expected) - rpe_n) < 1e-9, f"two RPEs: {r - expected} vs {rpe_n}"

    def factor(self, stim_key, r):
        expected = self.nucleus.v.get(stim_key, 0.0)
        lr = self.modulator.modulate(float(r), expected_gain=expected)
        if self.neutered:
            return self.to_signed(self.modulator, self.modulator.tonic_lr)
        trial = [("ITI", 0.0), (stim_key, 0.0), ("OUT", float(r))]
        self.agree(expected, float(r), self.nucleus.present(trial, learn=True)["OUT"])
        return self.to_signed(self.modulator, lr)


def pool_features(pool, text, *, feed=None):
    """One turn's 256-vector: the pool's mean activity over T_in ticks for the text's 52-code zero-padded
    to the encoder's 64 inputs (the padding is fixed, not tuned). The caller owns episode-boundary resets."""
    import numpy as np

    from snn_data_lake.reservoir.recurrent_pool import N_IN

    x = np.zeros(N_IN)
    values = code(text)
    x[: len(values)] = values
    return pool.percept(x) if feed is None else pool.percept_fed(x, feed)
