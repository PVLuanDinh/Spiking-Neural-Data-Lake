"""Per-unit decay as a kernel input (G5 leak-mix row, PR 25 e6c4f10a section 22; design
docs/handoff/PER-UNIT-DECAY-DESIGN-1221.md). Default off everywhere; nothing is switched on for the
live brain. Reds:
  (K) the kernel: a uniform per-unit vector equals today's scalar path bit for bit, across
      partitions and (LIF, ALIF) groups; a mixed vector changes the train (teeth) and runs the same
      at every partition count; bad vectors and decay-ignoring models are refused;
  (S) the replay snapshot carries the vector's crc only when there is one; a mismatch is refused;
  (R) SLOW_RULE is keyed per unit (prefix-stable, equal to a scalar reference), and the reservoir
      record names it only when the pool has slow units (an unslowed record keeps its keys);
  (T) kill and restart, including after a join and between a join and the next flush, equal a
      live twin bit for bit.
Dev seed 3 (Phase B's make_reservoir fixture seed), join seeds 41/42 (the joined-restore tests')."""

import json

import numpy as np
import pytest

from snn_data_lake.gates.replay_gate import SnapshotRefused, capture, restore
from snn_data_lake.growth.alif_neuron import ALIF
from snn_data_lake.growth.izhikevich_neuron import izhikevich_model
from snn_data_lake.reservoir import recurrent_pool as rp
from snn_data_lake.reservoir.kernel_state import KernelState
from snn_data_lake.reservoir.kernel_tick import LIF, KernelTick, Synapses

SLOW = {"frac": 0.25, "decay": 0.99}
SEED, TAG = 3, "brain.reservoir"


def _net(n=64, seed=3, p=1):
    rng = np.random.default_rng(seed)
    m = n * 8
    pre, post = rng.integers(0, n, m), rng.integers(0, n, m)
    w = rng.normal(0.06, 0.05, m)
    d = rng.integers(1, 4, m)
    return Synapses(pre, post, w, d, n, p, 12)


def _state(models=(LIF,), kinds=None, n=64):
    extra = [("model", "|u1")] if len(models) > 1 else []
    for mdl in models:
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
    out = b"".join(kt.tick(x).tobytes() for x in drive)
    return out, kt.state.arrays["v"].tobytes()


MIX = (LIF, ALIF)
KINDS = (np.arange(64) % 3 == 0).astype(np.uint8)


def _kt(p, unit_decay=None, models=MIX):
    kinds = KINDS if len(models) > 1 else None
    return KernelTick(
        _state(models, kinds), _net(p=p), 0.9, 0.0, 1, models=models, unit_decay=unit_decay
    )


# ---- (K) the kernel ----------------------------------------------------------------------------
@pytest.mark.parametrize("p", [1, 3, 4])
@pytest.mark.parametrize("models", [(LIF,), MIX], ids=["lif", "lif+alif"])
def test_a_uniform_vector_equals_the_scalar_path_bit_for_bit(p, models):
    drive = _drive()
    assert _run(_kt(p, None, models), drive) == _run(_kt(p, np.full(64, 0.9), models), drive)


def test_a_mixed_vector_changes_the_train_and_is_the_same_at_every_partition_count():
    drive, d = _drive(), np.where(rp.slow_unit_mask(SEED, 64, 0.25), 0.99, 0.9)
    runs = [_run(_kt(p, d), drive) for p in (1, 3, 4)]
    assert runs[0] == runs[1] == runs[2]  # each (partition, model) group got its own slice
    assert runs[0] != _run(_kt(1), drive)  # teeth: the slow units changed the train


def test_the_flag_off_kernel_has_no_vector_and_reads_the_scalar_live():
    kt = _kt(4)
    assert kt.unit_decay is None and kt._decays is None and type(kt.decay) is float


@pytest.mark.parametrize(
    "bad",
    [np.full(63, 0.9), np.full(64, 1.5), np.r_[np.full(63, 0.9), 0.0], np.full(64, np.nan)],
    ids=["shape", "above_one", "zero", "nan"],
)
def test_a_bad_vector_is_refused(bad):
    with pytest.raises(ValueError, match="REFUSED"):
        _kt(1, bad)


def _ignoring_models():
    from snn_data_lake.growth.adex_neuron import adex_model
    from snn_data_lake.growth.resonate_and_fire import resonate_model
    from snn_data_lake.growth.srm_neuron import srm_model

    return [izhikevich_model(), adex_model(), resonate_model(), srm_model()]


@pytest.mark.parametrize("which", range(4), ids=["izhikevich", "adex", "resonate", "srm"])
def test_a_mark_on_a_unit_whose_model_ignores_decay_is_refused(which):
    """Reviewer A: each model that takes decay and never reads it refuses a marked unit by name;
    the same registry accepts a vector that marks only its LIF units (the slow count covers
    decay-reading units only)."""
    other = _ignoring_models()[which]
    models, kinds = (LIF, other), (np.arange(64) % 2).astype(np.uint8)  # odd units are `other`

    def build(vec):
        return KernelTick(
            _state(models, kinds), _net(p=3), 0.9, 0.0, 1, models=models, unit_decay=vec
        )

    marked = np.full(64, 0.9)
    marked[1] = 0.99  # unit 1 is `other`
    with pytest.raises(ValueError, match=f"ignores decay: \\['{other.name}'\\]"):
        build(marked)
    lif_only = np.full(64, 0.9)
    lif_only[0::4] = 0.99  # LIF units only
    assert build(lif_only).unit_decay is not None


# ---- (S) the snapshot --------------------------------------------------------------------------
def test_the_snapshot_carries_the_vector_crc_and_refuses_a_mismatch():
    drive, d = _drive(), np.where(rp.slow_unit_mask(SEED, 64, 0.25), 0.99, 0.9)
    live = _kt(4, d)
    _run(live, drive[:60])
    blob = capture(live, {})
    twin = _kt(4, d)
    restore(blob, twin)
    assert _run(twin, drive[60:]) == _run(live, drive[60:])
    with pytest.raises(SnapshotRefused, match="per-unit decay mismatch"):
        restore(blob, _kt(4))
    with pytest.raises(SnapshotRefused, match="per-unit decay mismatch"):
        restore(capture(_kt(4), {}), _kt(4, d))
    with pytest.raises(SnapshotRefused, match="per-unit decay mismatch"):
        restore(blob, _kt(4, np.where(d == 0.99, 0.98, 0.9)))


def test_a_scalar_snapshot_gains_no_member():
    import io

    with np.load(io.BytesIO(capture(_kt(4), {}))) as z:
        assert "unit_decay_crc" not in z.files


# ---- (R) the rule and the record ---------------------------------------------------------------
def _splitmix_reference(seed, u):
    m = (1 << 64) - 1
    z = (((seed << 32) | u) + 0x9E3779B97F4A7C15) & m
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & m
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & m
    z ^= z >> 31
    return (z >> 11) * 2.0**-53


def test_the_slow_rule_is_keyed_per_unit_and_prefix_stable():
    mask = rp.slow_unit_mask(SEED, 4096, 0.25)
    for u in (0, 1, 255, 256, 4095):
        assert mask[u] == (_splitmix_reference(SEED, u) < 0.25)
    assert np.array_equal(rp.slow_unit_mask(SEED, 300, 0.25), mask[:300])
    assert abs(mask.mean() - 0.25) < 0.02
    assert not np.array_equal(rp.slow_unit_mask(SEED + 1, 4096, 0.25), mask)
    with pytest.raises(ValueError, match="REFUSED"):
        rp.slow_unit_mask(1 << 32, 4, 0.25)


def test_the_slow_rule_refuses_a_pool_past_its_key_width_and_chunks_and_starts_equal(monkeypatch):
    """Reviewer C (PR 150): L1 a unit index past 2**32 would share a key; L3 the chunked pass and
    L2 a pass from `start` give the whole pass's bits."""
    with pytest.raises(ValueError, match="REFUSED: the slow rule keys units"):
        rp.slow_unit_mask(SEED, (1 << 32) + 1, 0.25)
    whole = rp.slow_unit_mask(SEED, 5000, 0.25)
    assert np.array_equal(rp.slow_unit_mask(SEED, 5000, 0.25, start=4093), whole[4093:])
    monkeypatch.setattr(rp, "SLOW_CHUNK", 7)
    assert np.array_equal(rp.slow_unit_mask(SEED, 5000, 0.25), whole)
    assert np.array_equal(rp.slow_unit_mask(SEED, 5000, 0.25, start=4093), whole[4093:])


def test_a_join_hashes_only_its_own_new_index(monkeypatch):
    """Reviewer C (PR 150) L2: the mask is cached as a prefix, so a join's staging and commit pass
    SLOW_RULE over the one new unit only."""
    from snn_data_lake.engine import brain as B

    pool = B.make_reservoir(SEED, slow_units=SLOW)
    _feed(pool, 2, 1)
    spans, real = [], rp.slow_unit_mask

    def spy(s, n, f, start=0):
        spans.append((start, n))
        return real(s, n, f, start)

    monkeypatch.setattr(rp, "slow_unit_mask", spy)
    _join(pool, 1, 41)
    assert spans and all(n - start == 1 for start, n in spans), spans
    assert np.array_equal(pool.slow_mask, real(B.reservoir_recording_seed(SEED), pool.n, 0.25))


def test_the_record_names_slow_units_only_when_the_pool_has_them():
    from snn_data_lake.engine.brain import _reservoir_binding, make_reservoir

    plain = make_reservoir(SEED)
    assert plain.unit_decay is None and plain.slow_mask is None
    assert "slow" not in _reservoir_binding(plain, SEED)
    slow = make_reservoir(SEED, slow_units=SLOW)
    binding = _reservoir_binding(slow, SEED)
    assert set(binding) == set(_reservoir_binding(plain, SEED)) | {"slow"}
    assert binding["slow"]["rule"] == rp.SLOW_RULE and binding["slow"]["frac"] == 0.25
    d = slow.unit_decay
    assert d.dtype == np.float32 and not d.flags.writeable
    assert int((d == np.float32(0.99)).sum()) == int(slow.slow_mask.sum()) > 0  # N5: readable
    assert np.array_equal(slow._kt.unit_decay, d)


@pytest.mark.parametrize(
    "bad", [{"frac": 0.0, "decay": 0.99}, {"frac": 0.25}, {"frac": 0.2, "decay": 1.2}]
)
def test_a_bad_slow_spec_is_refused(bad):
    from snn_data_lake.engine.brain import make_reservoir

    with pytest.raises(ValueError, match="REFUSED"):
        make_reservoir(SEED, slow_units=bad)


# ---- (T) kill and restart equal a live twin ----------------------------------------------------
def _feed(pool, count, rng_seed):
    for x in np.random.default_rng(rng_seed).uniform(0, 1, (count, rp.N_IN)):
        pool.percept(x)


def _join(pool, sign, join_seed, seed=SEED):
    from snn_data_lake.engine import brain as B

    encoder_row = rp.w_in(B.reservoir_recording_seed(seed), pool.n + 1)[pool.n]
    row = pool.draw_join(sign, join_seed, encoder_row)
    row = dict(row, unit_id=join_seed, pool=TAG, params=pool.apply_join(row, dry=True))
    pool.apply_join(row)
    return json.loads(json.dumps({"kind": "join", **row}))


def _same(a, b):
    assert a.n == b.n and a.fingerprint() == b.fingerprint()
    for key, arr in a._kt.state.arrays.items():
        assert arr.tobytes() == b._kt.state.arrays[key].tobytes(), key
    assert np.array_equal(a.unit_decay, b.unit_decay)


def test_a_restart_after_a_join_equals_the_live_twin_bit_for_bit():
    from snn_data_lake.engine import brain as B

    live = B.make_reservoir(SEED, slow_units=SLOW)
    _feed(live, 4, 1)
    _join(live, 1, 41)
    _feed(live, 3, 2)
    rec_seed = B.reservoir_recording_seed(SEED)  # the joined unit takes the rule's own answer
    assert np.array_equal(live.slow_mask, rp.slow_unit_mask(rec_seed, rp.N + 1, 0.25))
    rec = json.loads(json.dumps(B.reservoir_carrier(live, SEED, 7)))
    back, ticks = B.restore_reservoir(rec, SEED, slow_units=SLOW)
    assert ticks == 7
    # main 28dfb929 (G11): the record joins rebuild in one pass; its params checks carry the vector
    assert back.batch_log[0] == {"route": "one pass", "reason": ""}, back.batch_log
    _same(back, live)
    _feed(live, 6, 3)
    _feed(back, 6, 3)
    _same(back, live)


def test_a_kill_between_a_join_and_the_next_flush_equals_the_live_twin():
    from snn_data_lake.engine import brain as B

    live = B.make_reservoir(SEED, slow_units=SLOW)
    _feed(live, 4, 1)
    rows = [_join(live, 1, 41)]
    _feed(live, 3, 2)
    rec = json.loads(json.dumps(B.reservoir_carrier(live, SEED, 7)))
    rows.append(_join(live, -1, 42))  # journaled and applied, then the process dies
    back, _ = B.restore_reservoir(rec, SEED, joins=rows, pool_tag=TAG, slow_units=SLOW)
    _same(back, live)
    _feed(live, 5, 4)
    _feed(back, 5, 4)
    _same(back, live)


def _leave(pool, unit):
    row = pool.plan_leave(unit)
    row = dict(row, unit_id=unit, pool=TAG, params=pool.apply_leave(row, dry=True))
    pool.apply_leave(row)
    return json.loads(json.dumps({"kind": "leave", **row}))


def test_a_leave_journals_the_masked_pools_own_params_and_replays_to_them():
    """Reviewer D (PR 150): the leave keeps N, so its staged params carry the current vector."""
    from snn_data_lake.engine import brain as B

    live = B.make_reservoir(SEED, slow_units=SLOW)
    _feed(live, 4, 1)
    rows = [_join(live, 1, 41)]
    _feed(live, 3, 2)
    rows.append(_leave(live, rp.N))
    assert rows[-1]["params"] == live.params_fingerprint()
    back = B.make_reservoir(SEED, slow_units=SLOW)
    back.replay_structure(rows, pool_tag=TAG)  # each row's journaled params are checked
    assert back.n == live.n and back.params_fingerprint() == live.params_fingerprint()
    assert np.array_equal(back.unit_decay, live.unit_decay)


def test_a_record_with_a_leave_row_restores_the_masked_pool_without_the_journal():
    """Main 8480739d5: the record itself carries leave rows, replayed row by row at restore. On a
    masked pool each row's params are checked with the vector, and the restart equals the twin."""
    from snn_data_lake.engine import brain as B

    live = B.make_reservoir(SEED, slow_units=SLOW)
    _feed(live, 4, 1)
    _join(live, 1, 41)
    _leave(live, rp.N)
    _join(live, -1, 42)
    _feed(live, 3, 2)
    rec = json.loads(json.dumps(B.reservoir_carrier(live, SEED, 7)))
    back, _ = B.restore_reservoir(rec, SEED, slow_units=SLOW)
    want = {"route": "row by row", "reason": "the record carries leave rows"}
    assert back.batch_log[0] == want, back.batch_log
    _same(back, live)
    _feed(live, 5, 4)
    _feed(back, 5, 4)
    _same(back, live)


def test_a_slow_record_is_refused_without_its_spec_and_with_another():
    from snn_data_lake.engine import brain as B

    live = B.make_reservoir(SEED, slow_units=SLOW)
    _feed(live, 3, 1)
    rec = json.loads(json.dumps(B.reservoir_carrier(live, SEED, 3)))
    with pytest.raises(ValueError, match="disagree on slow units"):
        B.restore_reservoir(rec, SEED)
    with pytest.raises(ValueError, match="bound to another"):
        B.restore_reservoir(rec, SEED, slow_units={"frac": 0.25, "decay": 0.98})
    plain = json.loads(json.dumps(B.reservoir_carrier(B.make_reservoir(SEED), SEED, 0)))
    with pytest.raises(ValueError, match="disagree on slow units"):
        B.restore_reservoir(plain, SEED, slow_units=SLOW)


# ---- reviewers A+B (2026-12-21) ----------------------------------------------------------------
#: (b) the platform pin: SLOW_RULE's bits for the brain-seed-3 reservoir's recording seed, born
#: units 0-63 and joined units 256-319, packed MSB first (np.packbits). Any host, any numpy.
PINNED = {
    "rec_seed": 1000006,
    "born_0_63": "0012485261142002",
    "joined_256_319": "00100000000da4c8",
}


def test_the_slow_rule_bits_are_pinned_for_born_and_joined_units():
    from snn_data_lake.engine.brain import reservoir_recording_seed

    assert reservoir_recording_seed(SEED) == PINNED["rec_seed"]
    m = rp.slow_unit_mask(PINNED["rec_seed"], 320, 0.25)
    assert np.packbits(m[:64]).tobytes().hex() == PINNED["born_0_63"]
    assert np.packbits(m[256:320]).tobytes().hex() == PINNED["joined_256_319"]


def test_the_vector_is_in_params_only_when_masked_both_directions():
    """(a)/N7: a lost vector changes the params fingerprint; an unmasked pool keeps its dict."""
    from snn_data_lake.engine.brain import make_reservoir

    plain, slow = make_reservoir(SEED), make_reservoir(SEED, slow_units=SLOW)
    assert set(plain.params()) == {"pre", "w"}
    assert set(slow.params()) == {"pre", "w", "unit_decay"}
    assert slow.params_fingerprint() != plain.params_fingerprint()
    other = make_reservoir(SEED, slow_units={"frac": 0.25, "decay": 0.98})
    assert other.params_fingerprint() != slow.params_fingerprint()


def test_a_posed_fork_and_a_reset_keep_the_vector():
    """N6: every posed episode is a deepcopy plus reset_carriers; the kernel is rebuilt from the
    pool's own vector, never from the scalar lambda alone."""
    from snn_data_lake.engine.brain import make_reservoir
    from snn_data_lake.readout.posed_problem import reservoir_fork

    live = make_reservoir(SEED, slow_units=SLOW)
    _feed(live, 3, 1)
    fork = reservoir_fork(live)
    assert np.array_equal(fork._kt.unit_decay, live.unit_decay)
    fork.reset_carriers()
    assert np.array_equal(fork._kt.unit_decay, live.unit_decay)
    live.reset_carriers()
    assert np.array_equal(live._kt.unit_decay, live.unit_decay)
    # red: a copy that lost the vector fails the fork's own check (params == live params)
    import copy

    lost = copy.deepcopy(live)
    lost._slow = None
    lost.reset_carriers()
    assert lost._kt.unit_decay is None
    assert lost.params_fingerprint() != live.params_fingerprint()


def test_a_fork_plus_a_reset_runs_the_parents_v():
    """N6 behavioural (reviewer B): a posed fork of a slow pool, reset, then driven, gives the
    reset parent's v under the same drive (a fork that lost the vector would read TUNED)."""
    from snn_data_lake.engine.brain import make_reservoir
    from snn_data_lake.readout.posed_problem import reservoir_fork

    live = make_reservoir(SEED, slow_units=SLOW)
    _feed(live, 3, 1)
    fork = reservoir_fork(live)
    live.reset_carriers()
    _feed(live, 6, 9)
    _feed(fork, 6, 9)
    assert fork._kt.state.arrays["v"].tobytes() == live._kt.state.arrays["v"].tobytes()
    tuned = make_reservoir(SEED)
    _feed(tuned, 6, 9)
    assert tuned._kt.state.arrays["v"].tobytes() != live._kt.state.arrays["v"].tobytes()


def test_a_mask_on_a_neuron_models_pool_is_refused():
    from snn_data_lake.engine.brain import make_reservoir
    from snn_data_lake.growth.neuron_zoo import NeuronSpec

    with pytest.raises(ValueError, match="no per-kind slow rule"):
        make_reservoir(SEED, neuron_models=NeuronSpec(("lif", "alif"), "mixed_r"), slow_units=SLOW)


def test_the_built_vector_equals_g5s_per_step_override():
    """LOW (B): the kernel input equals G5's lh.py fixture override (kt.decay set to the float32
    vector before every step, one partition, one LIF group) on the same pool, mask and drive."""
    from snn_data_lake.engine.brain import make_reservoir

    built = make_reservoir(SEED, slow_units=SLOW)
    over = make_reservoir(SEED)
    vec = np.where(built.slow_mask, np.float32(0.99), np.float32(over.lam)).astype(np.float32)
    step0 = over.step

    def step(u):
        kt = over._kt
        assert len(kt._members) == 1 and np.array_equal(kt._members[0], np.arange(over.n))
        kt.decay = vec
        return step0(u)

    over.step = step
    _feed(built, 8, 7)
    _feed(over, 8, 7)
    for key, arr in built._kt.state.arrays.items():
        assert arr.tobytes() == over._kt.state.arrays[key].tobytes(), key


def test_a_slow_joined_unit_restarts_equal_and_its_firing_is_reported():
    """N3/N4 joined half (stays a kernel-build red: the G5 row runs no joins). Brain seed 4's pool:
    its second joined unit (257) is the first joined index SLOW_RULE marks; after a kill and
    restart it runs at the slow decay and equals the live twin. B's report: a joined unit that
    never fires makes a join red vacuous (an encoder row can leave one silent: seed 3's first slow
    joined unit, 267, never fires under this drive), so each joined unit's firing count over the
    same drive is compared between the twins and must be > 0 for the slow one."""
    from snn_data_lake.engine import brain as B

    seed = 4
    live = B.make_reservoir(seed, slow_units=SLOW)
    _feed(live, 2, 1)
    for i in range(2):
        _join(live, 1 if i % 2 == 0 else -1, 41 + i, seed)
    assert live.n == 258 and list(np.flatnonzero(live.slow_mask[256:]) + 256) == [257]
    assert live._kt.unit_decay[257] == np.float32(0.99)
    rec = json.loads(json.dumps(B.reservoir_carrier(live, seed, 2)))
    back, _ = B.restore_reservoir(rec, seed, slow_units=SLOW)
    _same(back, live)
    counts = []
    for pool in (live, back):
        c = np.zeros(pool.n, dtype=np.int64)
        for x in np.random.default_rng(3).uniform(0, 1, (40, rp.N_IN)):
            pool.percept(x)
            c += pool._s
        counts.append(c[256:])
    _same(back, live)
    assert np.array_equal(counts[0], counts[1])
    assert counts[0][-1] > 0, f"the slow joined unit never fired: {counts[0].tolist()}"


def _slow_units_passes(tree):
    """Every place a module passes a slow_units value on: a `slow_units=` keyword, a "slow_units"
    dict-literal key, a `x["slow_units"] = v` store, or a call taking "slow_units" as an argument
    (setdefault and the like; `get`/`pop` reads are not passes). Yields (node, value, scope params):
    the params of the nearest enclosing def or lambda, empty at module level."""
    import ast

    parent = {c: n for n in ast.walk(tree) for c in ast.iter_child_nodes(n)}

    def params(node):
        while node in parent:
            node = parent[node]
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                a = node.args
                return {x.arg for x in a.posonlyargs + a.args + a.kwonlyargs}
        return set()

    key = "slow_units"
    for node in ast.walk(tree):
        if isinstance(node, ast.keyword) and node.arg == key:
            yield node, node.value, params(node)
        elif isinstance(node, ast.Dict):
            for k, v in zip(node.keys, node.values, strict=True):
                if isinstance(k, ast.Constant) and k.value == key:
                    yield node, v, params(node)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                sl = getattr(t, "slice", None)
                if (
                    isinstance(t, ast.Subscript)
                    and isinstance(sl, ast.Constant)
                    and sl.value == key
                ):
                    yield node, node.value, params(node)
        elif isinstance(node, ast.Call) and len(node.args) > 1:
            name = getattr(node.func, "attr", getattr(node.func, "id", ""))
            first = node.args[0]
            if (
                isinstance(first, ast.Constant)
                and first.value == key
                and name not in ("get", "pop")
            ):
                yield node, node.args[1], params(node)


def test_no_src_caller_passes_slow_units_while_the_path_is_dormant():
    """Reviewer C (PR 150) F1, P3 dormancy: until the G5 live-pool leak-mix row's instrument is the
    first src caller (PR 25 sec 9.7; expires 2026-12-31), nothing under src/ passes a slow_units
    value except a function forwarding its own slow_units parameter (or None). When that caller
    lands, this red and the dated line in make_reservoir's docstring fall together. Tightened per
    C's low (2026-12-22): every pass form of _slow_units_passes, module level and lambdas too."""
    import ast
    import pathlib

    root = pathlib.Path(rp.__file__).resolve().parents[1]
    callers = []
    for path in sorted(root.rglob("*.py")):
        for node, value, scope in _slow_units_passes(ast.parse(path.read_text(encoding="utf-8"))):
            forwards = isinstance(value, ast.Name) and value.id == "slow_units" in scope
            if not forwards and not (isinstance(value, ast.Constant) and value.value is None):
                callers.append(f"{path.relative_to(root)}:{node.lineno}")
    assert callers == [], callers


@pytest.mark.parametrize(
    "src",
    [
        "make_reservoir(0, slow_units={'frac': 0.2, 'decay': 0.9})",
        "def f(x):\n    return make_reservoir(0, slow_units=x)",
        "host = {'slow_units': SPEC}",
        "def f():\n    host = {}\n    host['slow_units'] = SPEC",
        "def f(host):\n    host.setdefault('slow_units', SPEC)",
        "g = lambda: make_pool(**{'slow_units': SPEC})",
    ],
)
def test_the_dormancy_red_sees_each_pass_form(src):
    import ast

    found = [
        v
        for _n, v, scope in _slow_units_passes(ast.parse(src))
        if not (isinstance(v, ast.Name) and v.id == "slow_units" in scope)
    ]
    assert found, src
