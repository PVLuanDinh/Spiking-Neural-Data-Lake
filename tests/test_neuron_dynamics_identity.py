"""D4-DYNAMICS Phase A R1 (LIF plug-in byte identity) and R6 (flag OFF refuses).

PREREG lanes/tickets/D4-DYNAMICS/PREREG.md (sha e28354d7bfcb) section 4 R1/R6, A1.S, A2.N-5, A3.1.
The golden rows (tests/fixtures/d4_golden.json, sha256 ba2654d86f8a...) were recorded through D11's
TickTrace on the UNTOUCHED D11 head 28428086 by lanes/tickets/D4-DYNAMICS/golden_capture.py, and are
loaded only with TickTrace.from_rows. Every live arm records through a TickTrace installed on the
KernelState flag (for the pool arm: `pool._kt.state.observer`, never the pool-level `observer`), and
every arm restores the flag to None on exit. A3.1's pairing evidence is these two families firing.

R1 has no red on HEAD by design (it is identity against HEAD); its sensitivity is R2(i) in
test_neuron_dynamics_reset_red.py (three wrong-reset plug-ins, each must FAIL this same compare).
"""

from __future__ import annotations

import d4_dynamics_fixtures as fx
import pytest

from snn_data_lake.reservoir.kernel_state import TickTrace, TraceRefused
from snn_data_lake.reservoir.kernel_tick import LIF, KernelTick, NeuronModel

G = fx.golden()["arms"]
KEYS = fx.arm_keys(include_f3=fx.h01_artifact_path() is not None)


def test_golden_covers_every_arm_and_known_positive():
    assert sorted(G) == sorted(KEYS)
    for key, arm in G.items():
        kp = arm["known_positive"]
        assert kp["total"] > 0 and kp["max_unit_fires"] >= 2, f"{key} VOID: {kp}"
        if key.startswith("F1/") and not key.endswith("/R0"):
            assert kp["blocked"] >= 1, f"{key} VOID: no refraction-blocked crossing {kp}"


@pytest.mark.parametrize("models", [None, (LIF,)], ids=["default", "explicit_lif"])
@pytest.mark.parametrize("key", KEYS)
def test_r1_lif_identity(key, models):
    """R1: LIF plug-in byte-identical to HEAD's _propagate. A4.2 C2: the F1 arms run as
    regression but are NOT credited for R1 identity sensitivity (transient-only there); F2 and
    F3 carry that claim."""
    got = fx.record_arm(key, models)
    TickTrace.compare(fx.golden_trace(G[key]), got["trace"], expect_ticks=fx.n_ticks(key))
    assert got["kp"] == G[key]["known_positive"]
    assert got["end_sha"] == G[key]["end_sha"], "end-run state bytes differ"
    assert got["snap_sha"] == G[key]["snap_sha"], "LIF snapshot gained or changed a member"
    if "fp" in G[key]:
        assert got["fp"] == G[key]["fp"], "KernelLsmPool.fingerprint() crc differs"


@pytest.mark.parametrize("key", KEYS)
def test_flag_off_refuses(key):
    """R6, identity family: the same compare with NO recorder installed raises TraceRefused."""
    _kt, state, tick, inputs, _pool = fx.build_arm(key)
    live = fx.run_flag_off(state, tick, inputs)
    with pytest.raises(TraceRefused):
        TickTrace.compare(fx.golden_trace(G[key]), live, expect_ticks=fx.n_ticks(key))
    with pytest.raises(TraceRefused):
        TickTrace.compare(live, TickTrace(), expect_ticks=fx.n_ticks(key))


def test_registry_refuses_malformed_model_sets():
    """D4 Phase B (A22, replaces Phase A's one-LIF-only check, A1.S): a non-empty tuple of
    distinct-named plug-ins whose fields the state holds; several models need the `model` field.
    A same-name single plug-in is accepted here and told apart by its fingerprint (R2)."""
    kt = fx.f1_kernel(1, 1, 0)
    other = NeuronModel("alif", (), (), LIF.integrate, LIF.fire, LIF.reset)
    with_field = NeuronModel("lif", (("a", "<f4"),), (), LIF.integrate, LIF.fire, LIF.reset)
    for bad in ((LIF, LIF), (), (with_field,), LIF, (LIF, other)):
        with pytest.raises(ValueError):
            KernelTick(kt.state, kt.syn, 0.5, 0.0, 0, models=bad)
