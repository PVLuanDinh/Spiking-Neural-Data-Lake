"""D4 Phase B (A22 draft, docs/handoff/phase-b/D4-A22-DRAFT.md): per-unit neuron models.

Pre-data build checks only: lazy extra fields and the field-list frame (A22.7, R5), grouped
dispatch over a per-unit `model` field (s1.3), the snapshot fingerprint over the models in use,
and ALIF port parity against its equation owner (R4). No campaign number is read here.
"""

from __future__ import annotations

import numpy as np
import pytest

from snn_data_lake.gates.replay_gate import SnapshotRefused, capture, restore
from snn_data_lake.growth.alif_neuron import ALIF, ALIFNeuron, alif_model
from snn_data_lake.reservoir.kernel_state import KernelState
from snn_data_lake.reservoir.kernel_tick import LIF, KernelTick, NeuronModel, Synapses


def _net(n=64, seed=3, p=1):
    rng = np.random.default_rng(seed)
    m = n * 8
    pre, post = rng.integers(0, n, m), rng.integers(0, n, m)
    w = rng.normal(0.06, 0.05, m)
    d = rng.integers(1, 4, m)
    return Synapses(pre, post, w, d, n, p, 12)


def _state(models=None, kinds=None, n=64):
    extra = []
    if models is not None and len(models) > 1:
        extra.append(("model", "|u1"))
    for mdl in models or ():
        extra.extend(f for f in mdl.fields if f not in extra)
    st = KernelState([("pool", n)], extra_fields=extra)
    st.arrays["thr"][:] = 1.0
    if kinds is not None:
        st.arrays["model"][:] = kinds
    return st


def _drive(n=64, ticks=120, seed=5):
    rng = np.random.default_rng(seed)
    return [(rng.random(n) < 0.15).astype(np.int64) * int(1.3 * 4096) for _ in range(ticks)]


def _run(kt, drive):
    return b"".join(kt.tick(x).tobytes() for x in drive)


# ---- KernelState: lazy fields and the field-list frame (A22.7) ----------------------------------
def test_pure_lif_state_keeps_the_v1_frame_bytes():
    a, b = KernelState([("pool", 9)]), KernelState([("pool", 9)], extra_fields=())
    assert a.to_blob() == b.to_blob()
    assert "model" not in a.arrays


def test_extra_fields_are_aligned_and_round_trip_under_v2():
    st = KernelState([("pool", 9)], extra_fields=[("model", "|u1"), ("a", "<f4")])
    assert all(arr.ctypes.data % 128 == 0 for arr in st.arrays.values())
    st.arrays["a"][:] = np.arange(9, dtype=np.float32)
    st.arrays["model"][3] = 1
    back = KernelState.from_blob(st.to_blob())
    assert back is not None and back.extra_fields == st.extra_fields
    for f, arr in st.arrays.items():
        assert np.array_equal(back.arrays[f], arr), f


def test_v2_blob_missing_a_listed_field_refuses():
    import io
    import json

    st = KernelState([("pool", 4)], extra_fields=[("a", "<f4")])
    buf = io.BytesIO()
    arrays = {k: v for k, v in st.arrays.items() if k != "a"}
    np.savez(
        buf,
        layout=np.array("kernel_state.v2"),
        faculties=np.array(json.dumps([["pool", 0, 4]])),
        fields=np.array(json.dumps([["a", "<f4"]])),
        **arrays,
    )
    assert KernelState.from_blob(buf.getvalue()) is None


def test_extra_field_may_not_shadow_an_s0_field():
    with pytest.raises(ValueError):
        KernelState([("pool", 4)], extra_fields=[("v", "<f4")])


# ---- the registry and grouped dispatch (s1.3) ---------------------------------------------------
def test_registry_refusals():
    syn = _net()
    st = _state()
    with_field = NeuronModel("lif2", (("a", "<f4"),), (), LIF.integrate, LIF.fire, LIF.reset)
    for bad in ((LIF, LIF), (), LIF, (with_field,), (LIF, ALIF)):
        with pytest.raises(ValueError):
            KernelTick(st, syn, 0.9, 0.0, 0, models=bad)


def test_unregistered_model_id_refuses():
    syn = _net()
    st = _state(models=(LIF, ALIF), kinds=0)
    st.arrays["model"][5] = 2
    with pytest.raises(ValueError):
        KernelTick(st, syn, 0.9, 0.0, 0, models=(LIF, ALIF))


def test_one_model_group_is_the_member_array_itself():
    kt = KernelTick(_state(), _net(p=2), 0.9, 0.0, 0)
    for p in range(kt.p_parts):
        ((model, idx),) = kt._groups[p]
        assert model is LIF and idx is kt._members[p]


def test_groups_partition_the_members():
    kinds = np.arange(64) % 2
    kt = KernelTick(
        _state(models=(LIF, ALIF), kinds=kinds), _net(p=4), 0.9, 0.0, 0, models=(LIF, ALIF)
    )
    for p in range(kt.p_parts):
        got = np.sort(np.concatenate([idx for _m, idx in kt._groups[p]]))
        assert np.array_equal(got, kt._members[p])
        for model, idx in kt._groups[p]:
            assert set(kinds[idx]) == {(LIF, ALIF).index(model)}


def test_neutered_alif_mix_equals_pure_lif_and_live_alif_differs():
    """Identity with beta = 0 (ALIF degenerates to LIF), and the red: beta > 0 changes the train."""
    drive, kinds = _drive(), np.arange(64) % 2
    pure = _run(KernelTick(_state(), _net(), 0.9, 0.0, 0), drive)
    neut = alif_model(beta=0.0)
    mixed0 = KernelTick(_state((LIF, neut), kinds), _net(), 0.9, 0.0, 0, models=(LIF, neut))
    assert _run(mixed0, drive) == pure
    mixed = KernelTick(_state((LIF, ALIF), kinds), _net(), 0.9, 0.0, 0, models=(LIF, ALIF))
    assert _run(mixed, drive) != pure


def test_mixed_trains_identical_across_thread_counts():
    drive, kinds = _drive(), np.arange(64) % 3 == 0

    def go(threads):
        st = _state((LIF, ALIF), kinds.astype(np.uint8))
        kt = KernelTick(st, _net(p=4), 0.9, 0.0, 2, threads=threads, models=(LIF, ALIF))
        return _run(kt, drive), st.arrays["a"].tobytes(), st.arrays["v"].tobytes()

    assert go(1) == go(4)


# ---- the snapshot: fingerprint over the models in use, the model field travels ------------------
def test_mixed_snapshot_restores_and_refuses_a_different_registry():
    drive, kinds = _drive(), (np.arange(64) % 2).astype(np.uint8)

    def build(models=(LIF, ALIF), k=kinds):
        st = _state(models, k if len(models) > 1 else None)
        return KernelTick(st, _net(), 0.9, 0.0, 0, models=models)

    live = build()
    _run(live, drive[:60])
    snap = capture(live, {})
    twin = build()
    restore(snap, twin)
    assert _run(twin, drive[60:]) == _run(live, drive[60:])
    with pytest.raises(SnapshotRefused):
        restore(snap, build(models=(LIF,)))
    other = build(k=(1 - kinds).astype(np.uint8))
    with pytest.raises(SnapshotRefused):
        restore(snap, other)


def test_lif_snapshot_gains_no_member():
    kt = KernelTick(_state(), _net(), 0.9, 0.0, 0)
    import io

    with np.load(io.BytesIO(capture(kt, {}))) as z:
        assert "model_fp" not in z.files


# ---- R4: ALIF port parity against its equation owner --------------------------------------------
def _parity(model, owner_kwargs, drives=(0.15, 0.25, 0.4, 0.7, 1.2), ticks=1000):
    """Fraction of reference spike ticks reproduced, per drive, one kernel unit vs ALIFNeuron."""
    import math

    decay = math.exp(-1.0 / owner_kwargs["tau_m"])
    out = []
    for c in drives:
        ref = ALIFNeuron(**owner_kwargs)
        ref_ticks = {t for t in range(ticks) if ref.step(c)}
        st = KernelState([("u", 1)], extra_fields=list(model.fields))
        st.arrays["thr"][:] = owner_kwargs["v_threshold"]
        kt = KernelTick(st, Synapses.empty(1, 1, 12, 1), decay, 0.0, 0, models=(model,))
        q = np.array([int(round(c * 4096))], dtype=np.int64)
        got = {t for t in range(ticks) if len(kt.tick(q))}
        assert ref_ticks, f"VOID: the reference never fired at drive {c}"
        out.append(len(ref_ticks & got) / len(ref_ticks))
    return out


OWNER = dict(
    tau_m=10.0, tau_a=200.0, v_threshold=1.0, beta=1.5, v_reset=0.0, v_rest=0.0, refractory=0
)


def test_r4_alif_port_matches_its_equation_owner():
    m = alif_model(beta=OWNER["beta"], tau_a=OWNER["tau_a"])
    assert all(f >= 0.99 for f in _parity(m, OWNER))


def test_r4_red_neutered_adaptation_fails_parity():
    m = alif_model(beta=0.0, tau_a=OWNER["tau_a"])
    assert min(_parity(m, OWNER)) < 0.99
