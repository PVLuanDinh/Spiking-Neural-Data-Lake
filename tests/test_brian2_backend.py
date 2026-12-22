import json
import sys
from types import MappingProxyType

import numpy as np
import pytest
import torch

from snn_data_lake.growth.brian2_backend import (
    CONTRACT,
    BrianLIF,
    _parity_arm,
    brian_reference_trace,
    conjunct_c,
    conjunct_g,
    conjunct_i,
    conjunct_m,
    conjunct_p,
    conjunct_r,
    cost_report,
    fast_sigmoid,
    reds,
)

# D-183: brian_reference_trace (and every conjunct/red/cost_report that calls it) spawns one
# `python -m snn_data_lake.growth.brian2_backend --reference-trace` child of 1.5-1.75 GB per call;
# battery 6 VOIDed with 4-6 of them beside the xdist workers. Whole module serial (D-33 stage).
pytestmark = pytest.mark.pool


@pytest.mark.parametrize("reset", ["subtract", "zero", "none"])
def test_torch_bridge_matches_brian2_reference(reset):
    layer = BrianLIF(beta=0.8, threshold=1.0, reset_mechanism=reset)
    torch_membrane = torch.zeros(3)
    currents = ([0.8, 1.2, -0.1], [0.5, 0.4, 1.5], [0.2, 0.3, 0.1])
    brian_spikes, brian_membranes, version = brian_reference_trace(
        currents,
        np.zeros(3),
        beta=0.8,
        reset_mechanism=reset,
    )
    assert version == "2.10.1"
    assert not sys._is_gil_enabled()
    for index, current in enumerate(currents):
        torch_spikes, torch_membrane = layer(
            torch.tensor(current, dtype=torch.float32), torch_membrane
        )
        np.testing.assert_array_equal(torch_spikes.detach().numpy(), brian_spikes[index])
        np.testing.assert_allclose(
            torch_membrane.detach().numpy(), brian_membranes[index], atol=1e-6
        )


def test_fast_sigmoid_keeps_hard_spikes_and_supplies_gradient():
    current = torch.tensor([0.9, 1.1], requires_grad=True)
    spikes, _ = BrianLIF(beta=0.9, spike_grad=fast_sigmoid())(current)
    assert spikes.tolist() == [0.0, 1.0]
    spikes.sum().backward()
    assert current.grad is not None
    assert torch.isfinite(current.grad).all()
    assert torch.count_nonzero(current.grad) == 2


def test_unknown_reset_mechanism_is_rejected():
    with pytest.raises(ValueError, match="reset_mechanism"):
        BrianLIF(beta=0.9, reset_mechanism="mystery")


def test_contract_is_frozen_and_complete():
    assert isinstance(CONTRACT, MappingProxyType)
    assert set(CONTRACT) == {
        "equation",
        "threshold",
        "reset",
        "schedule",
        "dt",
        "units",
        "delays",
        "refractory",
        "adaptive_threshold",
        "precision",
        "learning",
        "rng",
    }
    with pytest.raises(TypeError):
        CONTRACT["delays"] = "supported"


def test_precision_contract_is_restricted_to_the_registered_traces():
    precision = CONTRACT["precision"]
    assert "2^-23" in precision
    assert "registered seeded parity traces only" in precision
    assert "not universal guarantees" in precision


def test_reference_runs_at_the_bridges_float32_parameters():
    arm = _parity_arm((0, "subtract", 0.95, 0.7))
    assert arm["beta_ref"] == float(np.float32(arm["beta"]))


@pytest.mark.parametrize(
    "current, expected_spike",
    [
        (float(np.nextafter(np.float32(0.6), np.float32(0))), 1.0),
        (0.5, 0.0),
    ],
)
def test_threshold_rounding_limit(current, expected_spike):
    # T101 panel PH3/I1: the float32 bridge's sum rounds to the threshold and spikes while the
    # float64 reference stays below it -- the falsifier of any universal exact-spike claim, pinned.
    beta = float(np.float32(0.8))
    reference_s, reference_v, _ = brian_reference_trace(
        [[current]], [0.5], beta=beta, threshold=1.0
    )
    spike, membrane = BrianLIF(0.8)(
        torch.tensor([current], dtype=torch.float32),
        torch.tensor([0.5], dtype=torch.float32),
    )
    np.testing.assert_array_equal(reference_s, [[0.0]])
    assert reference_v[0, 0] == beta * 0.5 + current
    assert spike.item() == expected_spike
    bound = 2**-23 * max(1.0, float(np.max(np.abs(reference_v))))
    error = abs(membrane.item() - reference_v[0, 0])
    if expected_spike:
        assert membrane.item() == 0.0
        assert error > bound
    else:
        assert error <= bound
    spike64, membrane64 = BrianLIF(0.8)(
        torch.tensor([current], dtype=torch.float64),
        torch.tensor([0.5], dtype=torch.float64),
    )
    np.testing.assert_array_equal(spike64.detach().numpy(), reference_s[0])
    np.testing.assert_array_equal(membrane64.detach().numpy(), reference_v[0])
    assert "brian2" not in sys.modules
    assert not sys._is_gil_enabled()


def test_checkpoint_json_preserves_float32_state_and_parameters():
    layer = BrianLIF(0.95, threshold=0.7, reset_mechanism="none")
    layer(torch.tensor([0.123456789, -1.23456789, 0.70000001]))
    payload = json.loads(json.dumps(layer.checkpoint()))
    restored = BrianLIF(0.5)
    assert restored.restore(payload) is restored
    assert restored.checkpoint() == layer.checkpoint()
    assert torch.equal(restored.mem, layer.mem)
    current = torch.tensor([0.6, -0.4, 1.2])
    for actual, expected in zip(restored(current), layer(current), strict=True):
        assert torch.equal(actual, expected)


@pytest.mark.slow
@pytest.mark.parametrize("seed", range(5))
def test_conjunct_p(seed):
    result = conjunct_p(seed=seed)
    assert len(result["arms"]) == 27
    for arm in result["arms"]:
        assert arm["spike_mismatches_f32"] == arm["spike_mismatches_f64"] == 0
        assert arm["max_membrane_diff_f64"] <= 1e-9
    assert result["ok"], result


def test_conjunct_m():
    result = conjunct_m()
    assert result["ok"], result


@pytest.mark.slow
def test_conjunct_c():
    result = conjunct_c()
    assert result["ok"], result


def test_conjunct_g():
    result = conjunct_g()
    assert result["ok"], result


def test_conjunct_r():
    result = conjunct_r()
    assert result["ok"], result


def test_conjunct_i():
    result = conjunct_i()
    assert result["ok"], result


@pytest.fixture(scope="module")
def red_results():
    # Each mutant runs once; seven independent assertions share the measured table.
    return reds()


@pytest.mark.parametrize("name", ["R1", "R2", "R3", "R4", "R5", "R6", "R7"])
def test_red(name, red_results):
    assert red_results[name]["fires"], red_results[name]


def test_cost_report():
    result = cost_report()
    assert set(result) == {"32x16", "1x1"}
    for arm in result.values():
        assert set(arm) == {"calls", "wall_s", "payload_bytes", "peak_working_set_bytes"}
        assert arm["calls"] == 5


def test_reference_selfcheck_keeps_brian2_out_of_the_calling_process():
    # run_selfchecks runs CORE in one process: importing brian2 there turns the GIL on and the
    # GIL-refusing checks (brain_telemetry, cockpit, amdahl_gate, afferent_boundary) go red.
    import subprocess

    code = (
        "import sys; from snn_data_lake.growth import brian2_reference as r; r.main(); "
        "assert 'brian2' not in sys.modules; "
        "assert not getattr(sys, '_is_gil_enabled', lambda: False)()"
    )
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stderr
