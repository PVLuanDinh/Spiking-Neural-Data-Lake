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


# ---- R4: AdEx and resonate ports against their zoo cells (the owners behind the adapter) ---
def _cell_parity(model, cell, drive):
    """(recall, precision) of the kernel unit's spike ticks vs the zoo cell's, on one drive.
    Both see the same quantized current q / 4096 the kernel integrates."""
    q = [np.array([int(round(c * 4096))], dtype=np.int64) for c in drive]
    ref = {t for t, x in enumerate(q) if cell.step(x[0] / 4096)}
    st = KernelState([("u", 1)], extra_fields=list(model.fields))
    kt = KernelTick(st, Synapses.empty(1, 1, 12, 1), 0.9, 0.0, 0, models=(model,))
    got = {t for t, x in enumerate(q) if len(kt.tick(x))}
    assert ref, "VOID: the reference never fired"
    return len(ref & got) / len(ref), len(ref & got) / max(1, len(got))


#: AdEx rheobase at the class defaults, in kernel (LIF) units: (g_L + a)(V_T - E_L - DeltaT) / scale
_ADEX_RHEO = (12.0 + 2.0) * (20.0 - 2.0) / 1500.0


def _adex_drives():
    return [[k * _ADEX_RHEO] * 1000 for k in (1.2, 1.5, 2.0, 3.0)]


def test_r4_adex_port_matches_its_zoo_cell():
    from snn_data_lake.growth.adex_neuron import adex_model
    from snn_data_lake.growth.neuron_zoo import _AdExCell

    for d in _adex_drives():
        assert min(_cell_parity(adex_model(), _AdExCell(), d)) >= 0.99


def test_r4_adex_long_run_drifts_at_most_one_tick():
    """Disclosed: the kernel holds v, w in f32, the owner in f64. Over 10 000 ticks (1 s) the counts
    agree exactly and the worst spike-time shift is 1 tick (at 2x rheobase; measured Dec 5)."""
    from snn_data_lake.growth.adex_neuron import adex_model
    from snn_data_lake.growth.neuron_zoo import _AdExCell

    ADEX = adex_model()  # the zoo's scale, so the zoo cell is the reference
    for k in (1.2, 1.5, 2.0, 3.0):
        q = np.array([int(round(k * _ADEX_RHEO * 4096))], dtype=np.int64)
        cell = _AdExCell()
        ref = [t for t in range(10_000) if cell.step(q[0] / 4096)]
        st = KernelState([("u", 1)], extra_fields=list(ADEX.fields))
        kt = KernelTick(st, Synapses.empty(1, 1, 12, 1), 0.9, 0.0, 0, models=(ADEX,))
        got = [t for t in range(10_000) if len(kt.tick(q))]
        assert len(got) == len(ref) and max(abs(a - b) for a, b in zip(ref, got, strict=True)) <= 1


def test_r4_red_adex_without_spike_adaptation_fails_parity():
    from snn_data_lake.growth.adex_neuron import adex_model
    from snn_data_lake.growth.neuron_zoo import _AdExCell

    assert min(min(_cell_parity(adex_model(b=0.0), _AdExCell(), d)) for d in _adex_drives()) < 0.99


def _res_drives():
    import math

    sines = [
        [amp * math.sin(2.0 * math.pi * f * t * 0.001) for t in range(2000)]
        for f in (5, 10, 15)
        for amp in (0.3, 1.2)
    ]
    return sines + [[c] * 2000 for c in (0.1, 0.6)]


def test_r4_resonate_port_matches_its_zoo_cell():
    from snn_data_lake.growth.neuron_zoo import _ResonateCell
    from snn_data_lake.growth.resonate_and_fire import resonate_model

    for d in _res_drives():
        assert min(_cell_parity(resonate_model(), _ResonateCell(), d)) >= 0.99


def test_r4_red_resonate_without_rotation_fails_parity():
    from snn_data_lake.growth.neuron_zoo import _ResonateCell
    from snn_data_lake.growth.resonate_and_fire import resonate_model

    m = resonate_model(freq_hz=0.0)  # omega 0: x never couples into y
    assert min(min(_cell_parity(m, _ResonateCell(), d)) for d in _res_drives()) < 0.99


def _one_unit(model, drive):
    q = [np.array([int(round(c * 4096))], dtype=np.int64) for c in drive]
    st = KernelState([("u", 1)], extra_fields=list(model.fields))
    kt = KernelTick(st, Synapses.empty(1, 1, 12, 1), 0.9, 0.0, 0, models=(model,))
    return [t for t, x in enumerate(q) if len(kt.tick(x))]


def test_r4_srm_port_matches_its_zoo_cell():
    from snn_data_lake.growth.neuron_zoo import _SRMCell
    from snn_data_lake.growth.srm_neuron import srm_model

    rng = np.random.default_rng(1)
    for d in [[c] * 600 for c in (0.2, 0.3, 0.6)] + [list(rng.random(600) * 0.6)]:
        assert min(_cell_parity(srm_model(), _SRMCell(), d)) >= 0.99


def test_r4_red_srm_without_eta_fails_parity():
    from snn_data_lake.growth.neuron_zoo import _SRMCell
    from snn_data_lake.growth.srm_neuron import srm_model

    d = [0.3] * 600
    assert min(_cell_parity(srm_model(eta0=0.0), _SRMCell(), d)) < 0.99


def test_r4_izhikevich_port_matches_its_zoo_cell():
    """The adapter reports a spike at the top of the NEXT step (same state trajectory), so its
    ticks shift by -1. Disclosed: at dt 0.5 the post-crossing overshoot feeds u, so a state
    difference grows ~20x per spike (measured Dec 5: f64 shifting alone drifts 11 ticks over
    10 000 ticks at drive 0.1). So exact timing holds at strong drive; at weak drive the counts
    agree over 10 000 ticks, and one step from equal states agrees to f32 rounding."""
    from snn_data_lake.growth.izhikevich_neuron import izhikevich_model
    from snn_data_lake.growth.neuron_zoo import _IzhikevichCell

    m = izhikevich_model()
    for c in (0.1, 0.2, 0.4, 1.0):
        cell = _IzhikevichCell()
        q = int(round(c * 4096)) / 4096
        ref = [t - 1 for t in range(10_001) if cell.step(q)]  # its report of tick 9999 is at 10 000
        got = _one_unit(m, [c] * 10_000)
        assert ref and len(got) == len(ref), c
        if c >= 0.4:
            assert got == ref, c
    cell = _IzhikevichCell()
    for _ in range(7):
        cell.step(0.3)
    a = {"v": np.array([cell.v + 65.0], np.float32), "u": np.array([cell.u + 13.0], np.float32)}
    cell.step(0.3)
    m.integrate(a, np.arange(1), np.array([0.3]), 0.9, m.params)
    assert abs(a["v"][0] - 65.0 - cell.v) < 1e-4 and abs(a["u"][0] - 13.0 - cell.u) < 1e-4


def test_r4_red_izhikevich_without_recovery_jump_fails():
    from snn_data_lake.growth.izhikevich_neuron import izhikevich_model
    from snn_data_lake.growth.neuron_zoo import _IzhikevichCell

    m = izhikevich_model()
    m = NeuronModel(
        m.name,
        m.fields,
        tuple((k, 0.0 if k == "d" else x) for k, x in m.params),
        m.integrate,
        m.fire,
        m.reset,
        m.probe_gain,
    )
    cell = _IzhikevichCell()
    ref = [t for t in range(2000) if cell.step(0.2)]
    assert len(_one_unit(m, [0.2] * 2000)) != len(ref)


def test_izhikevich_guard_returns_a_diverged_unit_to_rest():
    from snn_data_lake.growth.izhikevich_neuron import izhikevich_model

    m = izhikevich_model()
    a = {"v": np.array([np.inf, 1.0e7, 0.0], np.float32), "u": np.zeros(3, np.float32)}
    m.integrate(a, np.arange(3), np.zeros(3), 0.9, m.params)
    assert np.isfinite(a["v"]).all() and a["v"][0] == 0.0 and a["v"][1] == 0.0


def test_opt_in_kind_runs_pure_only():
    NeuronSpec(names=("izhikevich",))
    with pytest.raises(ValueError, match="SAFE"):
        NeuronSpec(names=("lif", "izhikevich"), rule="mixed_r")


def test_every_ported_model_has_a_distinct_seeing_fingerprint():
    from snn_data_lake.growth.neuron_zoo import kernel_models
    from snn_data_lake.reservoir.kernel_tick import behaviour_fingerprint

    fps = {k: behaviour_fingerprint(m) for k, m in kernel_models(0.9).items()}  # BLIND would raise
    assert len(set(fps.values())) == len(fps)


def test_every_model_mix_runs_each_group_as_if_alone():
    """Unconnected units: a mix of every ported model gives every unit the train it has in a
    one-model kernel (group dispatch leaks nothing across models)."""
    from snn_data_lake.growth.neuron_zoo import kernel_models

    models = tuple(kernel_models(0.9).values())  # the kernels below run at decay 0.9
    n = 4 * len(models)
    kinds = np.arange(n) % len(models)
    # every model gets four drive levels, 1.5..3.0x its derived rheobase (scaled ports) or thr
    drive = [((1.5 + 0.5 * (np.arange(n) // len(models))) * 4096).astype(np.int64)] * 400
    mix = KernelTick(
        _state(models, kinds, n), Synapses.empty(n, n, 12, 1), 0.9, 0.0, 0, models=models
    )
    trains = np.zeros((400, n), dtype=bool)
    for t, x in enumerate(drive):
        trains[t, mix.tick(x)] = True
    for j, m in enumerate(models):
        sel = np.flatnonzero(kinds == j)
        alone = KernelTick(
            _state((m,), None, len(sel)),
            Synapses.empty(len(sel), len(sel), 12, 1),
            0.9,
            0.0,
            0,
            models=(m,),
        )
        ref = np.zeros((400, len(sel)), dtype=bool)
        for t, x in enumerate(drive):
            ref[t, alone.tick(x[sel])] = True
        assert ref.any(), f"VOID: {m.name} never fired"
        assert np.array_equal(trains[:, sel], ref), m.name


# ---- the pool: spec, assignment rule, write-once model list, joins (A22.4-A22.6) ---------------
from snn_data_lake.growth.neuron_zoo import PURE_LIF, NeuronSpec, assign_models  # noqa: E402
from snn_data_lake.reservoir import recurrent_pool as rp  # noqa: E402

TUNED = {"k": 8, "w": 0.25, "lambda": 0.9, "g": 4, "T_in": 1}
MIXED = NeuronSpec(("lif", "alif"), "mixed_r")
SHUF = NeuronSpec(("lif", "alif"), "shuf", rule_seed=rp.DEV_SEED + 7_000_000)


def _pool(spec=None, form="carried"):
    _, pre, w = rp._lsm_draw(rp.realization_seed("lsm", rp.DEV_SEED), rp.N, TUNED["k"], TUNED["w"])
    host = {} if spec is None else {"neuron_models": spec}
    return rp.KernelLsmPool(pre, w, TUNED, form, rp.w_in(rp.DEV_SEED), window=0, **host)


def _percepts(pool, k=40):
    return np.stack([pool.percept(x) for x in rp.cycled_fixture(k)])


def test_spec_refusals():
    for bad in (
        dict(names=()),
        dict(names=("lif", "lif"), rule="mixed_r"),
        dict(names=("nope",)),
        dict(names=("lif", "alif"), rule="pure"),
        dict(names=("lif", "alif"), rule="shuf"),
        dict(names=("lif",), rule="mixed_r", rule_seed=3),
        dict(names=("lif",), rule="other"),
    ):
        with pytest.raises(ValueError):
            NeuronSpec(**bad)


def test_mixed_r_bands_by_input_norm_and_shuf_keeps_counts():
    w = rp.w_in(rp.DEV_SEED)
    ids = assign_models(MIXED, w)[0]
    norms = np.sqrt((w * w).sum(axis=1))
    assert norms[ids == 0].max() <= norms[ids == 1].min()
    assert abs(int((ids == 0).sum()) - int((ids == 1).sum())) <= 1
    sh = assign_models(SHUF, w)[0]
    assert np.bincount(sh).tolist() == np.bincount(ids).tolist() and not np.array_equal(sh, ids)
    assert np.array_equal(assign_models(SHUF, w)[0], sh)  # seeded, reproducible
    assert not assign_models(PURE_LIF, w)[0].any()


def test_default_pool_is_k_byte_identical():
    a, b = _pool(), _pool(PURE_LIF)
    assert np.array_equal(_percepts(a), _percepts(b)) and a.fingerprint() == b.fingerprint()
    assert "model" not in b._kt.state.arrays


def test_mixed_pool_writes_its_model_field_and_differs_from_pure():
    pure, mixed = _pool(), _pool(MIXED)
    assert np.array_equal(mixed._kt.state.arrays["model"], assign_models(MIXED, mixed.w_in)[0])
    assert not np.array_equal(_percepts(pure), _percepts(mixed))


def test_model_list_survives_reset_copy_and_fork():
    import copy

    pool = _pool(MIXED, form="reset")
    want = pool._kt.state.arrays["model"].copy()
    _percepts(pool, 5)
    pool.reset_carriers()
    assert np.array_equal(pool._kt.state.arrays["model"], want)
    assert pool._kt.state.arrays["a"].max() == 0.0  # a reset restarts the slow field at rest
    dup = copy.deepcopy(pool)
    assert np.array_equal(dup._kt.state.arrays["model"], want)
    assert dup.fingerprint() == pool.fingerprint()


def _with_model(rec, model):
    """A join row carrying `model`, its unit digest recomputed (unit_crc covers the model)."""
    out = dict(rec, model=model)
    if "unit_crc" in out:
        out["unit_crc"] = rp.unit_crc(out["sign"], out.get("encoder_row"), model)
    return out


def test_join_row_model_key():
    pool = _pool(MIXED)
    _percepts(pool, 5)
    row = rp.w_in(rp.DEV_SEED, rp.N + 1)[rp.N]
    rec = pool.draw_join(1, 7, row, coin=True)
    assert "model" not in rec  # the grower writes none (A22.5)
    with pytest.raises(ValueError):
        pool.apply_join(_with_model(rec, "nope"), dry=True)
    a_before = pool._kt.state.arrays["a"][: rp.N].copy()
    pool.apply_join(_with_model(rec, "alif"))
    st = pool._kt.state.arrays
    assert st["model"][rp.N] == 1 and st["a"][rp.N] == 0.0
    assert np.array_equal(st["a"][: rp.N], a_before)
    pool.reset_carriers()
    assert pool._kt.state.arrays["model"][rp.N] == 1  # write-once, survives the rebuild
    plain = _pool()
    with pytest.raises(ValueError):  # a pure-LIF pool's registry holds no alif
        plain.apply_join(_with_model(plain.draw_join(1, 7, row, coin=True), "alif"), dry=True)
    plain.apply_join(_with_model(plain.draw_join(1, 7, row, coin=True), "lif"))
    assert "model" not in plain._kt.state.arrays


# ---- THE reservoir: spec through make_reservoir, the v3 record's `models`, slow-field carrier ---
def _live(spec=None, k=30):
    from snn_data_lake.engine.brain import make_reservoir

    pool = make_reservoir(3, neuron_models=spec)
    for x in rp.cycled_fixture(k):
        pool.percept(x)
    return pool


def test_reservoir_record_names_its_models_and_round_trips_slow_fields():
    from snn_data_lake.engine.brain import RESERVOIR_SCHEMA, reservoir_carrier, restore_reservoir

    pool = _live(MIXED)
    assert pool._kt.state.arrays["a"].max() > 0  # the slow field moved: there is state to carry
    rec = reservoir_carrier(pool, 3, 30)
    assert rec["schema"] == RESERVOIR_SCHEMA == "d14.reservoir.v3"
    assert rec["models"] == MIXED.record(pool.lam)
    back, ticks = restore_reservoir(rec, 3, neuron_models=MIXED)
    assert ticks == 30 and back.fingerprint() == pool.fingerprint()
    assert np.array_equal(back._kt.state.arrays["a"], pool._kt.state.arrays["a"])
    back._kt.state.arrays["a"][0] += 1.0  # red: the slow field is inside the fingerprint
    assert back.fingerprint() != rec["fingerprint"]
    with pytest.raises(ValueError):  # a mixed record met by a pure-LIF brain: refused (and kept)
        restore_reservoir(rec, 3)


def test_pure_reservoir_record_and_v2_read_as_pure_lif():
    from snn_data_lake.engine.brain import reservoir_carrier, restore_reservoir

    pool = _live()
    rec = reservoir_carrier(pool, 3, 30)
    assert rec["models"] == PURE_LIF.record(pool.lam)
    v2 = {k: v for k, v in rec.items() if k != "models"} | {"schema": "d14.reservoir.v2"}
    back, _ = restore_reservoir(v2, 3)
    assert back.fingerprint() == pool.fingerprint()
    with pytest.raises(ValueError):  # a v2 record is pure LIF: a mixed brain refuses it
        restore_reservoir(v2, 3, neuron_models=MIXED)


def test_host_policy_names_a_non_default_spec_only():
    pure = _pool()
    assert "models" not in pure.host_policy()
    mixed = _pool(NeuronSpec(names=("lif", "alif"), rule="mixed_r"))
    pol = mixed.host_policy()
    assert pol["models"] == mixed._spec.record(mixed.lam)
    assert {k: v for k, v in pol.items() if k != "models"} == pure.host_policy()


def test_determinism_gate_mixed_arm_is_byte_equal_and_its_vacuity_red_fires(monkeypatch):
    from snn_data_lake.gates import determinism_gate as g

    ok, v_c, v_ermv, detail = g.thread_sweep(16, threads=(1, 4), mixed=True)
    assert ok and v_c == 0.0 and v_ermv == 0.0, detail
    monkeypatch.setattr(
        g, "MIXED_TICKS", 40
    )  # AdEx and resonate need hundreds of ticks: VOID-as-red
    assert not g.thread_sweep(16, threads=(1, 4), mixed=True)[0]


def test_every_pd_pool_arm_runs_the_requested_spec():
    """A1.N1: both pd_pool constructions take the spec; a neuter arm included."""
    from snn_data_lake.instruments.g5_readout_cells import PD_POOL_MODES, pd_pool

    spec = NeuronSpec(names=("lif", "alif"), rule="mixed_r")
    for mode in PD_POOL_MODES:
        pool = pd_pool(261003, mode, spec)
        pool.reset_carriers()
        want = assign_models(spec, pool.w_in)[0]
        assert np.array_equal(pool._kt.state.arrays["model"], want), mode
        assert pd_pool(261003, mode)._spec == PURE_LIF, mode


def test_registry_scales_are_derived_rheobases_and_the_bracket_is_tight():
    """D4 s3 as amended by A24: each scaled port's scale puts its rheobase at LIF's rheobase, both
    measured the same way at the pool's decay; the zoo constants and the literal reading are
    reported beside, never used. Red: just below LIF's rheobase the port does not fire."""
    from snn_data_lake.growth import neuron_zoo as z

    for lam in (0.9, 0.8):
        lif = z.lif_rheobase(lam)
        reg, scales = z.kernel_models(lam), z.derived_scales(lam)
        at = np.array([lif])
        for name in z.ZOO_SCALES:
            m = reg[name]
            assert dict(m.params)["scale"] == scales[name] != z.LITERAL_SCALES[name]
            assert z._fires_within(m, at, z.RHEOBASE_HORIZON)[0], (lam, name)
            assert not z._fires_within(m, at * (1 - 1e-6), z.RHEOBASE_HORIZON)[0], (lam, name)
    # LIF's term is the kernel's leaky step at the 32-bit decay: about thr (1 - decay)
    assert abs(z.lif_rheobase(0.9) - 0.1) < 1e-6 and z.kernel_decay(0.9) != 0.9


# ---- autapse: LIF + a delay-1 self-edge from the per-unit self-weight vector (debate item 2) ---
AUT = NeuronSpec(("lif", "autapse"), "mixed_r")


def _aut_pool(spec=AUT, form="carried", seed=rp.DEV_SEED, config=None, w=None, **host):
    _, pre, w0 = rp._lsm_draw(rp.realization_seed("lsm", seed), rp.N, TUNED["k"], TUNED["w"])
    return rp.KernelLsmPool(
        pre,
        w0 if w is None else w,
        config or TUNED,
        form,
        rp.w_in(seed),
        window=0,
        neuron_models=spec,
        recording_seed=seed,
        **host,
    )


def test_autapse_units_are_lif_with_keyed_self_weights_and_the_default_has_no_vector():
    from snn_data_lake.growth.neuron_zoo import autapse_weight

    pool = _aut_pool()
    kinds = np.argsort(np.sqrt((pool.w_in**2).sum(axis=1)), kind="stable")
    band = np.zeros(pool.n, dtype=bool)
    band[np.array_split(kinds, 2)[1]] = True  # band 1 -> "autapse"
    want = np.array([autapse_weight(rp.DEV_SEED, u) if band[u] else 0.0 for u in range(pool.n)])
    assert np.array_equal(pool._self_w, want) and np.count_nonzero(want) == band.sum()
    assert "model" not in pool._kt.state.arrays  # one registry model (lif): no second name
    assert AUT.registry_names == ("lif",) and pool.params()["self_w"] is pool._self_w
    assert "self_w" not in _pool().params() and _pool()._self_w is None
    with pytest.raises(ValueError, match="recording seed"):
        rp.KernelLsmPool(pool.pre, pool.w, TUNED, "carried", pool.w_in, window=0, neuron_models=AUT)


def test_r_autapse_parity_exact_on_shared_quantized_weights_and_its_neuter_red():
    """Exact spike equality, kernel unit vs AutapseNeuron(delays=(1,)), on shared explicit quantized
    weights (k table zero, decay 0.5 and 12-bit values: exact in float32), at least one unit
    self-sustaining (self-weight 1.0 = thr). Neuter: self-weights 0 must fail."""
    from snn_data_lake.growth.autapse_neuron import AutapseNeuron

    cfg = dict(TUNED, **{"lambda": 0.5, "g": 1})
    base = _aut_pool(spec=NeuronSpec(("autapse",)), config=cfg, w=np.zeros((rp.N, TUNED["k"])))
    n, rng = base.n, np.random.default_rng(7)
    explicit = np.round(rng.uniform(-0.9, 0.9, n) * 4096) / 4096
    explicit[:4] = (1.0, 0.75, -0.5, 0.25)  # unit 0 self-sustains once it fires
    drive = [np.round(rng.uniform(0.0, 0.6, n) * 4096) / 4096 for _ in range(200)]
    drive[5][0] = 1.0  # unit 0's first spike; from then on its own self-edge carries it

    def kernel(self_w):
        pool = _aut_pool(spec=NeuronSpec(("autapse",)), config=cfg, w=np.zeros((rp.N, TUNED["k"])))
        pool._self_w = self_w
        pool._syn = pool._compile()
        pool.reset_carriers()
        return np.array([pool.step(u) for u in drive], dtype=bool)

    ref = np.zeros((len(drive), n), dtype=bool)
    for u in range(n):
        cell = AutapseNeuron(delays=(1,), weights=[explicit[u]], v_threshold=1.0)
        cell.lif.decay = 0.5
        ref[:, u] = [bool(cell.step(x[u])) for x in drive]
    assert ref[-50:, 0].all(), "VOID: unit 0 does not self-sustain"
    assert np.array_equal(kernel(explicit), ref)
    assert not np.array_equal(kernel(np.zeros(n)), ref)


def test_lesion_keeps_the_self_weights_and_records_the_count():
    pool = _aut_pool(form="front_end")
    kept = int(np.count_nonzero(pool._self_w))
    assert not pool.w.any() and kept > 0
    assert pool.lesion_record["self_edges_kept"] == kept
    assert "self_w" not in pool.lesion_record["changed"]
    live = pool._live_edges()
    own = {(int(q), int(p)) for q, p in zip(live["edge_post"], live["edge_pre"], strict=True)}
    assert all((u, u) in own for u in np.flatnonzero(pool._self_w))


def test_self_weight_vector_is_in_both_fingerprints():
    a, b = _aut_pool(), _aut_pool()
    assert a.fingerprint() == b.fingerprint() and a.params_fingerprint() == b.params_fingerprint()
    u = int(np.flatnonzero(b._self_w)[0])
    b._self_w = b._self_w.copy()
    b._self_w[u] += 2.0**-10
    b._syn = b._compile()
    b.reset_carriers()
    assert a.params_fingerprint() != b.params_fingerprint() and a.fingerprint() != b.fingerprint()
    for x in rp.cycled_fixture(
        5
    ):  # delay 1: no bundle outlives its tick, so the fingerprint stands
        a.percept(x)
    a.fingerprint()


def test_r_join_coin_never_reads_the_vector_and_join_never_repoints_it():
    from snn_data_lake.growth.neuron_zoo import autapse_weight

    aut, pure = _aut_pool(), _pool()
    enc = rp.w_in(rp.DEV_SEED)[0]
    # the coin reads w and the signs, never self_w
    assert aut.draw_join(1, 99, enc, coin=True) == pure.draw_join(1, 99, enc, coin=True)
    before = aut._self_w.copy()
    row = aut.draw_join(-1, 99, enc, coin=True)
    aut.apply_join(_with_model(row, "autapse"))
    assert np.array_equal(aut._self_w[:-1], before)
    assert aut._self_w[-1] == autapse_weight(rp.DEV_SEED, rp.N, -1) < 0  # signed unit: its sign
    aut.apply_join(aut.draw_join(1, 100, enc, coin=True))  # no model key: lif, entry 0
    assert aut._self_w[-1] == 0.0 and np.array_equal(aut._self_w[: rp.N], before)


def test_r_feed_law_never_reads_or_repoints_the_vector(monkeypatch):
    aut, pure = _aut_pool(), _pool()
    before = aut._self_w.copy()
    seen = []
    for pool in (aut, pure):
        monkeypatch.setattr(pool, "percept_drive", lambda d, _p=pool: seen.append(np.copy(d)))
    feed = np.linspace(0.0, 0.1, rp.N)
    x = rp.cycled_fixture(1)[0]
    aut.percept_fed(x, feed)
    pure.percept_fed(x, feed)
    assert np.array_equal(seen[0], seen[1]) and np.array_equal(aut._self_w, before)


# ---- A25.2 unit red: ALIF at beta 0 is LIF spike for spike on the dev pool ---------------------
def test_alif_at_beta_zero_is_lif_spike_for_spike_on_the_dev_pool(monkeypatch):
    from snn_data_lake.growth import neuron_zoo as nz
    from snn_data_lake.growth.alif_neuron import alif_model

    real = nz.kernel_models
    monkeypatch.setattr(
        nz,
        "kernel_models",
        lambda lam, sc="derived": dict(real(lam, sc), alif=alif_model(beta=0.0)),
    )

    def train(name):
        pool = rp.make_pool("lsm", TUNED, 46390, neuron_models=NeuronSpec((name,), "pure"))
        return np.stack([pool.percept(x) for x in rp.cycled_fixture(1400)])

    lif, alif = train("lif"), train("alif")
    assert lif.sum() > 0 and np.array_equal(alif, lif)


# ---- autapse delays 2-3 (AUTAPSE-DELAYS-23-DESIGN-DRAFT.md, C+D decided 2026-12-05) ------------
AUT3 = NeuronSpec(("lif", "autapse"), "mixed_r", autapse_delays=(1, 2, 3))
ZERO_K = np.zeros((rp.N, TUNED["k"]))
CFG_EXACT = dict(TUNED, **{"lambda": 0.5, "g": 1})  # decay 0.5, 12-bit values: exact in float32


def _aut3_exact(self_w, p_parts=None):
    pool = _aut_pool(
        spec=NeuronSpec(("autapse",), autapse_delays=(1, 2, 3)),
        config=CFG_EXACT,
        w=ZERO_K,
        **({} if p_parts is None else {"p_parts": p_parts}),
    )
    pool._self_w = self_w
    pool._syn = pool._compile()
    pool.reset_carriers()
    return pool


def _exact_case():
    n, rng = rp.N, np.random.default_rng(11)
    explicit = np.round(rng.uniform(-0.9, 0.9, (n, 3)) * 4096) / 4096
    explicit[0] = (0.0, 1.0, 0.0)  # unit 0 self-sustains at delay 2: a bundle in flight every tick
    explicit[1] = (0.0, 0.0, 1.0)  # unit 1 at delay 3
    drive = [np.round(rng.uniform(0.0, 0.6, n) * 4096) / 4096 for _ in range(200)]
    drive[5][0] = drive[5][1] = 1.0
    return explicit, drive


def test_autapse_delays_spec_keys_and_shape():
    from snn_data_lake.growth.neuron_zoo import autapse_weight

    for bad in (dict(autapse_delays=(1, 2)), dict(autapse_delays=(2,))):
        with pytest.raises(ValueError):
            NeuronSpec(("lif", "autapse"), "mixed_r", **bad)
    with pytest.raises(ValueError, match="has none"):
        NeuronSpec(("lif", "alif"), "mixed_r", autapse_delays=(1, 2, 3))
    one, three = _aut_pool(), _aut_pool(spec=AUT3)
    assert three._self_w.shape == (rp.N, 3)
    assert np.array_equal(three._self_w[:, 0], one._self_w)  # delay 1's key is unchanged
    u = int(np.flatnonzero(one._self_w)[0])
    assert list(three._self_w[u]) == [autapse_weight(rp.DEV_SEED, u, 0, d) for d in (1, 2, 3)]
    assert len(set(three._self_w[u])) == 3  # one key per delay
    assert "autapse_delays" not in AUT.record(0.9) and AUT3.record(0.9)["autapse_delays"] == [
        1,
        2,
        3,
    ]


def test_r_autapse_delays_parity_exact_and_its_neuter_red():
    """Exact spike equality, kernel unit vs AutapseNeuron(delays=(1, 2, 3)), shared explicit
    quantized weights, a unit self-sustaining at delay 2 and one at delay 3. Neuter: delay 2-3
    columns 0 must fail."""
    from snn_data_lake.growth.autapse_neuron import AutapseNeuron

    explicit, drive = _exact_case()
    n = rp.N

    def kernel(self_w):
        pool = _aut3_exact(self_w)
        return np.array([pool.step(u) for u in drive], dtype=bool)

    ref = np.zeros((len(drive), n), dtype=bool)
    for u in range(n):
        cell = AutapseNeuron(delays=(1, 2, 3), weights=list(explicit[u]), v_threshold=1.0)
        cell.lif.decay = 0.5
        ref[:, u] = [bool(cell.step(x[u])) for x in drive]
    assert ref[151::2, 0].all() and ref[152::3, 1].all(), "VOID: units 0/1 do not self-sustain"
    assert np.array_equal(kernel(explicit), ref)
    neuter = explicit.copy()
    neuter[:, 1:] = 0.0
    assert not np.array_equal(kernel(neuter), ref)


def test_ring_size_is_the_specs_and_enters_params_only_with_autapse():
    explicit, _ = _exact_case()
    explicit[:, 2] = 0.0  # every delay-3 weight off: the rings keep 4 slots all the same
    pool = _aut3_exact(explicit)
    assert pool._syn.max_delay == 3 and len(pool._kt._rings[0]) == 4
    assert (
        int(pool.params()["max_delay"][0]) == 3 and int(_aut_pool().params()["max_delay"][0]) == 1
    )
    plain = _pool()
    assert "max_delay" not in plain.params() and "edge_delay" not in plain._live_edges()
    # a pool with no autapse keeps today's fingerprint formula exactly
    import zlib

    for x in rp.cycled_fixture(3):
        plain.percept(x)
    crc = zlib.crc32(f"count|{plain.count}|tick|{plain._kt.tick_index}".encode("ascii"))
    crc = rp._crc_arrays(plain.carriers(), crc)
    crc = rp._crc_arrays(plain._kt.state.arrays, crc)
    assert plain.fingerprint() == rp._crc_arrays(
        plain._live_edges(), rp._crc_arrays(plain.params(), crc)
    )


def test_staged_table_comparison_covers_the_delay():
    explicit, _ = _exact_case()
    a = _aut3_exact(explicit)
    moved = explicit.copy()
    moved[:, [1, 2]] = moved[:, [2, 1]]  # the same weights at swapped delays
    b = _aut3_exact(moved)
    ea, eb = a._live_edges(), b._live_edges()
    assert "edge_delay" in ea and not np.array_equal(ea["edge_delay"], eb["edge_delay"])
    assert a.params_fingerprint() != b.params_fingerprint()


def test_in_flight_fingerprint_is_independent_of_p_and_sees_the_flight():
    explicit, drive = _exact_case()
    runs = {}
    for p in (1, 4):
        pool = _aut3_exact(explicit, p_parts=p)
        chain = []
        for u in drive[:40]:
            pool.step(u)
            chain.append(
                (
                    pool.fingerprint(),
                    None if pool.in_flight() is None else pool.in_flight().tobytes(),
                )
            )
        runs[p] = chain
    assert runs[1] == runs[4] and any(f is not None for _, f in runs[1])
    pool = _aut3_exact(explicit)
    for u in drive[:10]:
        pool.step(u)
    before, flight = pool.fingerprint(), pool.in_flight()
    assert flight is not None and (flight[:, 2] >= 2).all()
    # drop one in-flight self bundle: every carrier equal, the fingerprint differs
    for ring in pool._kt._rings:
        for slot in ring:
            if slot:
                slot.pop()
                break
    assert pool.fingerprint() != before


def test_a_tick_is_running_guard_and_the_carrier_refuses_a_flight(monkeypatch):
    from snn_data_lake.engine.brain import reservoir_carrier

    explicit, drive = _exact_case()
    pool = _aut3_exact(explicit)
    real = pool._kt._deliver_and_rotate
    monkeypatch.setattr(pool._kt, "_deliver_and_rotate", lambda p: (pool.fingerprint(), real(p)))
    with pytest.raises(ValueError, match="a tick is running"):
        pool.step(drive[0])
    assert pool._kt.running is False
    pool = _aut3_exact(explicit)
    for u in drive[:10]:
        pool.step(u)
    assert pool.in_flight() is not None
    with pytest.raises(ValueError, match="v3 cannot carry it"):
        reservoir_carrier(pool, 3, 10)


def test_a_reset_copy_has_empty_rings_and_accumulators():
    explicit, drive = _exact_case()
    pool = _aut3_exact(explicit)
    for u in drive[:10]:
        pool.step(u)
    assert pool.in_flight() is not None
    pool.reset_carriers()
    assert pool.in_flight() is None and not any(acc.any() for acc in pool._kt._acc)


def test_r_join_coin_and_feed_law_over_all_three_vectors(monkeypatch):
    from snn_data_lake.growth.neuron_zoo import autapse_weight

    aut, pure = _aut_pool(spec=AUT3), _pool()
    enc = rp.w_in(rp.DEV_SEED)[0]
    assert aut.draw_join(1, 99, enc, coin=True) == pure.draw_join(1, 99, enc, coin=True)
    before = aut._self_w.copy()
    aut.apply_join(_with_model(aut.draw_join(-1, 99, enc, coin=True), "autapse"))
    assert np.array_equal(aut._self_w[:-1], before)
    assert list(aut._self_w[-1]) == [autapse_weight(rp.DEV_SEED, rp.N, -1, d) for d in (1, 2, 3)]
    assert (aut._self_w[-1] < 0).all()
    aut.apply_join(aut.draw_join(1, 100, enc, coin=True))  # lif: a zero row
    assert not aut._self_w[-1].any() and np.array_equal(aut._self_w[: rp.N], before)
    aut, pure = _aut_pool(spec=AUT3), _pool()
    before, seen = aut._self_w.copy(), []
    for pool in (aut, pure):
        monkeypatch.setattr(pool, "percept_drive", lambda d, _p=pool: seen.append(np.copy(d)))
    feed, x = np.linspace(0.0, 0.1, rp.N), rp.cycled_fixture(1)[0]
    aut.percept_fed(x, feed)
    pure.percept_fed(x, feed)
    assert np.array_equal(seen[0], seen[1]) and np.array_equal(aut._self_w, before)


def test_r_a_join_with_charge_in_flight_carries_it_and_the_units_keep_firing():
    """P5 narrowed (lands with the v4 carry): a join never touches a survivor's self bundle, so
    it passes with charge in flight and the rings come across the rebuild unchanged."""
    explicit, drive = _exact_case()
    pool = _aut3_exact(explicit)
    twin = _aut3_exact(explicit)
    for u in drive[:10]:
        pool.step(u)
        twin.step(u)
    before = pool.in_flight()
    assert before is not None
    pool.apply_join(
        _with_model(pool.draw_join(1, 7, rp.w_in(rp.DEV_SEED)[0], coin=True), "autapse")
    )
    assert np.array_equal(pool.in_flight(), before)
    # units 0 and 1 have zero k-table rows (ZERO_K): they see only their own self-charge
    for u in drive[10:60]:
        a, b = pool.step(np.append(u, 0.0)), twin.step(u)
        assert a[0] == b[0] and a[1] == b[1]


def test_r_a_staged_table_that_repoints_an_in_flight_self_bundle_refuses():
    explicit, drive = _exact_case()
    pool = _aut3_exact(explicit)
    for u in drive[:10]:
        pool.step(u)
    key = next(k for ring in pool._kt._rings for slot in ring for k in slot)
    staged = pool._compile()
    posts, q = staged.bundles[key]
    staged.bundles[key] = (posts + 1, q)  # re-pointed onto another unit
    with pytest.raises(ValueError, match="in-flight bundle .* resolves differently"):
        pool._check_in_flight_staged(staged)
    staged = pool._compile()
    staged.max_delay += 1  # ring size differs
    with pytest.raises(ValueError, match="ring size"):
        pool._check_in_flight_staged(staged)


def test_r_the_brain_refuses_delays_23_while_its_writer_is_v3():
    """After PR 38 met this branch the library builds and restores delay-2/3 pools (v4 carries
    their rings), but the Brain still writes v3 (the v4 writer switch is Luan's), so a Brain with
    delays 2-3 would silently never save: the Brain refuses it at construction."""
    from snn_data_lake.engine.brain import make_brain, make_reservoir

    make_reservoir(3, neuron_models=AUT3)  # the library builds it now
    with pytest.raises(ValueError, match="only with the v4 writer"):
        make_brain(seed=3, neuron_models=AUT3, persist=False)


def _v4_live(k):
    from snn_data_lake.engine.brain import make_reservoir

    pool = make_reservoir(3, neuron_models=AUT3)
    for x in rp.cycled_fixture(k):
        pool.percept(x)
    return pool


@pytest.mark.parametrize("k", [1, 2, 3, 7])
def test_r_v4_carry_restore_continue_byte_identical(k):
    """Save mid-flight under v4, restore, continue: the restored pool and the uninterrupted twin
    stay byte-identical (fingerprint and fired mask) over 30 more percepts, at several offsets."""
    from snn_data_lake.engine.brain import (
        RESERVOIR_SCHEMA_V4,
        reservoir_carrier_v4,
        restore_reservoir,
    )

    live = _v4_live(k)
    assert live.in_flight() is not None
    rec = reservoir_carrier_v4(live, 3, k, structure_watermark=0)
    assert rec["schema"] == RESERVOIR_SCHEMA_V4 and rec["in_flight"] and rec["models"]
    back, ticks = restore_reservoir(rec, 3, neuron_models=AUT3)
    assert ticks == k and back.fingerprint() == live.fingerprint()
    for x in rp.cycled_fixture(k + 30)[k:]:
        assert np.array_equal(back.percept(x), live.percept(x))
        assert back.fingerprint() == live.fingerprint()


def test_r_v4_record_with_in_flight_removed_or_altered_refuses():
    from snn_data_lake.engine.brain import reservoir_carrier_v4, restore_reservoir

    rec = reservoir_carrier_v4(_v4_live(3), 3, 0, structure_watermark=0)
    gone = {k: v for k, v in rec.items() if k != "in_flight"}
    with pytest.raises(ValueError, match="without 'in_flight'"):
        restore_reservoir(gone, 3, neuron_models=AUT3)
    with pytest.raises(ValueError, match="in_flight .* differs"):
        restore_reservoir(dict(rec, in_flight=rec["in_flight"][1:]), 3, neuron_models=AUT3)
    with pytest.raises(ValueError, match="in_flight .* differs"):
        restore_reservoir(dict(rec, in_flight=[]), 3, neuron_models=AUT3)


def test_r_v3_carrier_still_refuses_in_flight_and_both_refuse_a_faulted_pool(monkeypatch):
    from snn_data_lake.engine.brain import reservoir_carrier, reservoir_carrier_v4

    live = _v4_live(2)
    with pytest.raises(ValueError, match="v3 cannot carry"):
        reservoir_carrier(live, 3, 0)
    plain = _live()

    def torn(p):
        raise RuntimeError("torn")

    for pool in (live, plain):
        monkeypatch.setattr(pool._kt, "_deliver_and_rotate", torn)
        with pytest.raises(RuntimeError):
            pool.percept(rp.cycled_fixture(1)[0])
    with pytest.raises(ValueError, match="faulted"):
        reservoir_carrier_v4(live, 3, 0, structure_watermark=0)
    with pytest.raises(ValueError, match="faulted"):
        reservoir_carrier(plain, 3, 0)


def test_a_tick_that_raises_latches_a_fault_the_fingerprint_refuses(monkeypatch):
    explicit, drive = _exact_case()
    pool = _aut3_exact(explicit)
    pool.step(drive[0])

    def torn(p):
        raise RuntimeError("torn")

    monkeypatch.setattr(pool._kt, "_deliver_and_rotate", torn)
    with pytest.raises(RuntimeError):
        pool.step(drive[1])
    assert pool._kt.faulted and not pool._kt.running
    with pytest.raises(ValueError, match="torn"):
        pool.fingerprint()
    monkeypatch.undo()
    pool.reset_carriers()  # a rebuilt kernel starts clean
    assert not pool._kt.faulted
    pool.fingerprint()


def test_r_a_mixed_spec_refuses_srm_and_a_pure_srm_pool_stays():
    """D4 A25.8 (2026-12-05): SRM missed A24.3 bar (iii) on 46392; mixed specs refuse it."""
    for rule, extra in (("mixed_r", {}), ("shuf", {"rule_seed": 1})):
        with pytest.raises(ValueError, match="A25.8"):
            NeuronSpec(("lif", "srm"), rule, **extra)
    _pool(NeuronSpec(("srm",)))  # the bar was about mixed specs


def test_matched_scales_are_opt_in_and_fail_closed_off_their_configuration():
    from snn_data_lake.growth import neuron_zoo as nz

    spec = NeuronSpec(("adex",), scales="matched")
    assert spec.record(0.9)["scales"] == "matched" and "scales" not in NeuronSpec(("adex",)).record(
        0.9
    )
    pool = rp.make_pool("lsm", TUNED, 46390, neuron_models=spec)
    (model,) = pool._kt._models
    assert model.probe_gain == nz.kernel_models(0.9, "matched")["adex"].probe_gain
    assert model.probe_gain != nz.kernel_models(0.9)["adex"].probe_gain  # default stays derived
    assert nz.kernel_models(0.9, "matched")["izhikevich"] is not None
    with pytest.raises(ValueError, match="A25.4"):  # another configuration has no band check
        rp.make_pool("lsm", dict(TUNED, w=0.5), 46390, neuron_models=spec)
    with pytest.raises(ValueError, match="lambda 0.9"):
        nz.kernel_models(0.8, "matched")
    with pytest.raises(ValueError):
        NeuronSpec(("adex",), scales="fitted")


def test_r_a_mixed_spec_with_a_scaled_kind_needs_matched_scales():
    """D4 A25.4 (C+D 16:51Z): derived scales failed the band, so they are no passing default."""
    from snn_data_lake.growth.neuron_zoo import UNCHECKED

    for names in (("lif", "adex"), ("lif", "resonate"), ("lif", "alif", "adex", "resonate")):
        with pytest.raises(ValueError, match="A25.4"):
            NeuronSpec(names, "mixed_r")
        NeuronSpec(names, "mixed_r", scales="matched")
        NeuronSpec(names, "mixed_r", scales=UNCHECKED)  # mechanics tests and gate fixtures only
    NeuronSpec(("adex",))  # a pure pool is not a mixed spec
    pool = rp.make_pool(
        "lsm", TUNED, 46390, neuron_models=NeuronSpec(("lif", "adex"), "mixed_r", scales="matched")
    )
    assert pool._kt.state.arrays["model"].any()


def test_r_the_unchecked_token_reaches_no_instrument_and_the_brain_refuses_it():
    import pathlib

    from snn_data_lake.engine.brain import make_reservoir
    from snn_data_lake.growth.neuron_zoo import UNCHECKED

    with pytest.raises(ValueError, match="unchecked"):
        make_reservoir(3, neuron_models=NeuronSpec(("lif", "adex"), "mixed_r", scales=UNCHECKED))
    from snn_data_lake.growth.neuron_zoo import refuse_unchecked

    with pytest.raises(ValueError, match="unchecked"):  # a result reader refuses such a record row
        refuse_unchecked({"names": ["lif", "adex"], "scales": UNCHECKED}, "a result reader")
    refuse_unchecked({"names": ["lif"]}, "a result reader")
    import re

    src = pathlib.Path(rp.__file__).resolve().parents[1]
    allowed = {src / "growth" / "neuron_zoo.py"}  # brain.py calls refuse_unchecked, never the token
    reach = re.compile(
        re.escape(UNCHECKED)
        + r"|neuron_zoo import[^\n]*\bUNCHECKED\b|\b(nz|neuron_zoo)\.UNCHECKED\b"
    )
    users = [
        p for p in src.rglob("*.py") if p not in allowed and reach.search(p.read_text("utf-8"))
    ]
    assert users == [], (
        f"the unchecked token is passed outside the zoo and the brain's guard: {users}"
    )


def test_r_a_matched_scales_pool_refuses_a_join():
    pool = rp.make_pool("lsm", TUNED, 46390, neuron_models=NeuronSpec(("adex",), scales="matched"))
    with pytest.raises(ValueError, match="band-checked"):
        pool.apply_join(pool.draw_join(1, 7, rp.w_in(46390)[0], coin=True), dry=True)


# ---- leave with autapse charge in flight (AUTAPSE-DELAYS Decided (b); where PR 33 meets PR 31) ---
def _aut3_joined(row_w):
    """The exact delay-1/2/3 case with one v2-joined autapse unit N whose self-weights are `row_w`
    (it self-sustains once driven), driven until it fires."""
    explicit, drive = _exact_case()
    pool = _aut3_exact(explicit)
    pool.apply_join(
        _with_model(pool.draw_join(1, 7, rp.w_in(rp.DEV_SEED)[0], coin=True), "autapse")
    )
    pool._self_w[-1] = row_w
    pool.w[-1] = 0.0  # its drawn row could inhibit it; the self-edge alone sustains it
    pool._syn = pool._compile()
    pool.reset_carriers()
    for i in range(12):
        u = np.append(drive[i], 1.0 if i == 5 else 0.0)
        pool.step(u)
    return pool, drive


@pytest.mark.parametrize("row_w", [(1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)])
def test_r_a_self_sustaining_unit_leaves_and_never_fires_again(row_w):
    pool, drive = _aut3_joined(row_w)
    n = rp.N
    assert pool._s[n] or (pool.in_flight() is not None and n in pool.in_flight()[:, 1])
    before = pool.in_flight()
    survivors = [] if before is None else [r for r in before.tolist() if r[1] != n]
    plan = pool.plan_leave(n)
    assert plan["self_w_zeroed"] == list(row_w)
    assert plan["dropped"]["form"] == "int64 little-endian [offset, pre, delay] rows, sorted"
    row = pool.apply_leave(dict(plan, params=pool.apply_leave(plan, dry=True)))
    assert row["dropped"] == plan["dropped"] and not pool._self_w[n].any()
    left = pool.in_flight()
    assert (
        left is None and not survivors
    ) or left.tolist() == survivors  # no survivor loses charge
    for i in range(200):
        pool.step(np.append(drive[(12 + i) % 200], 1.0))
        assert not pool._s[n]
    pool.fingerprint()


def test_r_the_dropped_charge_digest_names_the_bundles_and_two_replays_agree():
    import copy
    import hashlib

    pool, _ = _aut3_joined((0.0, 1.0, 0.0))
    twin = copy.deepcopy(pool)
    plan, again = pool.plan_leave(rp.N), twin.plan_leave(rp.N)
    assert plan["dropped"] == again["dropped"]
    mine = sorted(r for r in pool.in_flight().tolist() if r[1] == rp.N)
    raw = np.asarray(mine, dtype="<i8").reshape(-1, 3).tobytes()
    assert plan["dropped"]["count"] == len(mine) >= 1
    assert plan["dropped"]["digest"] == hashlib.sha256(raw).hexdigest()[:16]


def test_r_leave_refuses_other_zeroed_weights_and_logs_a_digest_mismatch():
    pool, _ = _aut3_joined((0.0, 1.0, 0.0))
    plan = pool.plan_leave(rp.N)
    params = pool.apply_leave(plan, dry=True)
    with pytest.raises(ValueError, match="self-weights"):
        pool.apply_leave(dict(plan, params=params, self_w_zeroed=[0.0, 0.5, 0.0]), dry=True)
    other = dict(plan["dropped"], digest="0" * 16)
    pool.apply_leave(dict(plan, params=params, dropped=other))  # an older record: never refuses
    assert pool.leave_digest_log == [{"unit": rp.N, "recorded": other, "replayed": plan["dropped"]}]


def test_a_leave_on_a_pool_without_autapse_keeps_its_plan_shape():
    pool = _pool()
    pool.apply_join(pool.draw_join(1, 7, rp.w_in(rp.DEV_SEED)[0], coin=True))
    assert set(pool.plan_leave(rp.N)) == {"schema", "n", "unit", "restored"}


def test_r_a_checkpoint_saved_before_the_zoo_retirement_loads_on_the_new_learner():
    """G8 arm (ii) retirement (2026-12-05): readout_zoo/readout_kinds stay as inert None fields so
    a G0(c) checkpoint saved before the retirement (both attributes present, fixture written at
    e543205c) restores and answers as it did."""
    import json
    from pathlib import Path

    from snn_data_lake.engine.live_brain import _IXN_INTENTS
    from snn_data_lake.plasticity.plasticity_rule_stack import PlasticityRuleStack
    from snn_data_lake.readout import interaction_learning as ixn

    saved = json.loads(
        (Path(__file__).parent / "fixtures" / "g0c_checkpoint_pre_zoo_retirement.json").read_text()
    )
    assert {"readout_zoo", "readout_kinds"} <= set(saved["state"]["tree"]["attrs"])
    lrn = ixn.SpikingInteractionLearner(
        list(_IXN_INTENTS), 52, seed=100, t_post=6, stack=PlasticityRuleStack(9, seed=100)
    )
    lrn.load_state_dict(saved["state"])
    assert lrn.readout_zoo is None and lrn.readout_kinds is None
    assert [lrn.route_text(f"probe utterance {i}") for i in range(6)] == saved["answers"]
    with pytest.raises(TypeError):
        ixn.SpikingInteractionLearner(list(_IXN_INTENTS), 52, readout_zoo=True)


@pytest.mark.parametrize("name", ["readout_zoo", "readout_kinds"])
def test_r_a_checkpoint_carrying_zoo_state_refuses_by_name(name):
    """C+D on 086bbb20: a learner saved with a zoo must not load and answer through the linear
    read with weights learned through the zoo; refused by name, nothing adopted."""
    import json
    from pathlib import Path

    from snn_data_lake.engine.live_brain import _IXN_INTENTS
    from snn_data_lake.plasticity.plasticity_rule_stack import PlasticityRuleStack
    from snn_data_lake.readout import interaction_learning as ixn

    saved = json.loads(
        (Path(__file__).parent / "fixtures" / "g0c_checkpoint_pre_zoo_retirement.json").read_text()
    )
    saved["state"]["tree"]["attrs"][name] = "planted"
    lrn = ixn.SpikingInteractionLearner(
        list(_IXN_INTENTS), 52, seed=100, t_post=6, stack=PlasticityRuleStack(9, seed=100)
    )
    before = [list(n.w) for n in lrn.neurons]
    with pytest.raises(ValueError, match="retired readout_zoo"):
        lrn.load_state_dict(saved["state"])
    assert [list(n.w) for n in lrn.neurons] == before and lrn.readout_zoo is None


def test_r_an_autapse_leave_row_without_self_w_zeroed_refuses():
    pool, _ = _aut3_joined((0.0, 1.0, 0.0))
    plan = pool.plan_leave(rp.N)
    bare = {k: v for k, v in plan.items() if k != "self_w_zeroed"}
    with pytest.raises(ValueError, match="without self_w_zeroed"):
        pool.apply_leave(bare, dry=True)


def test_r_a_second_units_self_charge_survives_the_leave():
    """D's low: the plan's in-flight filter (row field 1, pre) and the ring filter (key field 0,
    pre) both mean the SENDING unit: a survivor's planted delay-3 charge is kept, byte for byte."""
    pool, _ = _aut3_joined((0.0, 1.0, 0.0))
    n, slots = rp.N, pool._kt.syn.max_delay + 1
    key = (1, 1 % pool.p_parts, 3)  # unit 1's own delay-3 self bundle (explicit[1] = (0, 0, 1))
    assert key in pool._kt.syn.bundles
    for p in range(pool.p_parts):
        for slot in pool._kt._rings[p]:
            slot[:] = [k for k in slot if k[0] != 1]
    pool._kt._rings[key[1]][(pool._kt.tick_index + 2) % slots].append(key)
    before = [r for r in pool.in_flight().tolist() if r[1] != n]
    assert [2, 1, 3] in before
    plan = pool.plan_leave(n)
    pool.apply_leave(dict(plan, params=pool.apply_leave(plan, dry=True)))
    after = pool.in_flight()
    assert after is not None and after.tolist() == before


def test_r_the_brain_reports_leave_digests_in_state():
    from snn_data_lake.engine.brain import make_brain

    assert make_brain(seed=3, persist=False).state()["reservoir_leave_digests"] == []
