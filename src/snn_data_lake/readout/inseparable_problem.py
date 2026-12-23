"""The inseparable mapping's problem vocabulary and its encoder: the four texts, their labellings, the 52-bucket rank code.

GAP7 commit 5 (D-632, 2026-11-23): moved here BYTE-IDENTICAL from instruments/inseparable_mapping.py (G1(c)'s
campaign-recorded instrument, results record 2d714954) so engine-side code (readout/posed_problem, growth/growth_loop,
and commit 6's readout/taught_problems) reads the problem without importing an instrument. The campaign half
(the A1-A5 construction check, the stream, the seeds) stays in instruments/inseparable_mapping.py, which imports
these names back; each name lives in this file only (P2). Nothing here teaches anything: `_probe` is a read-only
bare incumbent used for its `encode` and `_psp`.
"""

import functools

from snn_data_lake.readout import _IXN_INTENTS
from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner, text_features

# ---- the generator (the plan's G2(ii); g1c-carried-state.md 2.8) ----------------------------------
WORDS = ("cat", "dog", "sun", "sky")
UV = ((0, 0), (0, 1), (1, 0), (1, 1))  # (u, v): u = "dog precedes cat", v = "sky precedes sun"
TEXTS = {
    (0, 0): "cat dog sun sky",
    (0, 1): "cat dog sky sun",
    (1, 0): "dog cat sun sky",
    (1, 1): "dog cat sky sun",
}
# the plan's numbers: ASSERTED by A1 against the learner's own featurizer, never used to build anything
BUCKETS_52 = {"cat": 28, "dog": 41, "sun": 31, "sky": 51}
N_IN = 52  # engine/live_brain.py's SpikingInteractionLearner(..., n_in=52, ..., t_post=6), pinned by the test
T_POST = 6
GREET = "GREET"
GOAL = "GOAL"
assert GREET != GOAL and GREET in _IXN_INTENTS and GOAL in _IXN_INTENTS, "two real intents"


def label_xor(u, v):
    """The plan's A/B: GREET iff u == v (cat dog sun sky and dog cat sky sun), else GOAL."""
    return GREET if u == v else GOAL


def label_twin(u, v):
    """The separable twin: GREET iff "cat" precedes "dog" (u == 0), else GOAL."""
    return GREET if u == 0 else GOAL


# ---- the check's frozen numbers -------------------------------------------------------------------
STABLE = 10  # A4: 4 of 4 at each of the last STABLE epoch ends


# ---- the learner's own code --------------------------------------------------------------------------
@functools.cache
def _probe(n_in=N_IN):
    """A bare incumbent used only for its `encode` and `_psp` (a read-only instrument: nothing here
    ever teaches it), so the code is the learner's own and not a re-implementation of it."""
    return SpikingInteractionLearner(list(_IXN_INTENTS), n_in=n_in, seed=0, t_post=T_POST)


def ranks(text, n_in=N_IN):
    """The integer spike ranks of a text: text_features -> the learner's own rank-order `encode`."""
    return _probe(n_in).encode(text_features(text, n_in))


def code(text, n_in=N_IN):
    """The learner's PSP-of-rank code of a text: `_psp(t_post - rank)` per synapse, exactly the factor
    its `_drive` multiplies each weight by."""
    unit = _probe(n_in)
    return [unit._psp(unit.t_post - rank) for rank in ranks(text, n_in)]


def _bucket(word, n_in=N_IN):
    """The one synapse a lone word drives, read off the learner's own featurizer."""
    hit = [i for i, value in enumerate(text_features(word, n_in)) if value]
    assert len(hit) == 1, (word, hit)
    return hit[0]
