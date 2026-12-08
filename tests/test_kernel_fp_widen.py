"""D4 PREREG A8 (K behaviour probe WIDENING): same-name forgers the OLD probe could not see.

Each forger registers as "lif" with LIF's params and differs ONLY as named. On the OLD probe
constants (PROBE_V_RESET 0.0, max 5 fired) lit0, gt and gt5 had LIF's exact fingerprint; the widened
probe (A8.1) must separate them. `half` is the known positive (differed on both). If a forger fires
no red, that red is DELETED, not weakened (D-352)."""

from __future__ import annotations

import io

import d4_dynamics_fixtures as fx
import numpy as np
import pytest

from snn_data_lake.gates.replay_gate import SnapshotRefused, capture, restore
from snn_data_lake.reservoir import kernel_tick as kt_mod
from snn_data_lake.reservoir.kernel_tick import (
    LIF,
    NeuronModel,
    behaviour_fingerprint,
    lif_fingerprint,
)

#: the probe's widest tick (A8.3(2)): gt5's threshold derives from it, so a probe edit
#: cannot blind it
PROBE_WIDTH = len(kt_mod.PROBE_V)


def _model(*, fire=LIF.fire, reset=LIF.reset):
    return NeuronModel("lif", LIF.fields, LIF.params, LIF.integrate, fire, reset)


def _reset_lit0(arrays, fired, v_reset, params):
    arrays["v"][fired] = 0.0


def _fire_gt(arrays, idx, params):
    return arrays["v"][idx] > arrays["thr"][idx]


def _reset_gt5(arrays, fired, v_reset, params):
    arrays["v"][fired] = v_reset
    if len(fired) > 5:
        arrays["v"][fired[-1]] = v_reset + 0.25


def _reset_half(arrays, fired, v_reset, params):
    arrays["v"][fired] = v_reset + 0.5 * arrays["thr"][fired]


FORGERS = {
    "lit0": _model(reset=_reset_lit0),
    "gt": _model(fire=_fire_gt),
    "gt5": _model(reset=_reset_gt5),
    "half": _model(reset=_reset_half),
}


def _trajectory():
    """Replay the probe with LIF: per tick (fired count, number of v == thr after integrate)."""
    from snn_data_lake.reservoir.kernel_state import KernelState

    st = KernelState([("probe", PROBE_WIDTH)])
    a = st.arrays
    a["thr"][:] = kt_mod.PROBE_THR
    a["v"][:] = np.asarray(kt_mod.PROBE_V, dtype=np.float64) * kt_mod.PROBE_THR
    idx = np.arange(PROBE_WIDTH, dtype=np.int64)
    cur = np.asarray(kt_mod.PROBE_CUR, dtype=np.float64)
    out = []
    for _ in range(kt_mod.PROBE_TICKS):
        LIF.integrate(a, idx, cur, kt_mod.PROBE_DECAY, LIF.params)
        eq = int(np.count_nonzero(a["v"][idx] == a["thr"][idx]))  # float32, v's own dtype
        fired = idx[LIF.fire(a, idx, LIF.params)]
        LIF.reset(a, fired, kt_mod.PROBE_V_RESET, LIF.params)
        out.append((len(fired), eq))
    return out


@pytest.mark.parametrize("name", sorted(FORGERS))
def test_fingerprint_separates_forger(name):
    assert behaviour_fingerprint(FORGERS[name]) != lif_fingerprint(), name


def test_probe_reaches_full_width_and_exact_threshold():
    traj = _trajectory()
    assert max(f for f, _ in traj) == PROBE_WIDTH, traj  # A8.3(2): gt5 stays pinned
    assert sum(e for _, e in traj) >= 1, traj  # A8.3(3): a v == thr landing exists
    assert nonzero_reset(), "PROBE_V_RESET must be nonzero (lit0 closes only then)"


def nonzero_reset():
    return kt_mod.PROBE_V_RESET != 0.0


@pytest.mark.parametrize("name", ["lit0", "gt", "gt5"])
@pytest.mark.parametrize("key", ["F1/P1/T1/R2", "F2/9101"])
def test_restore_refuses_new_forger(key, name):
    """A8.3(1): seated over a LIF snapshot, restore REFUSES (not only fp != LIF)."""
    kt, _state, tick, inputs, _pool = fx.build_arm(key)
    for x in inputs[:10]:
        tick(x)
    snap = capture(kt, {})
    with np.load(io.BytesIO(snap)) as z:
        assert "model_fp" not in z.files
    target, *_ = fx.build_arm(key, (FORGERS[name],))
    with pytest.raises(SnapshotRefused):
        restore(snap, target)
