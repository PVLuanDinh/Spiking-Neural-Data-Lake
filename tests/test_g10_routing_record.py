"""G10 E5.10 routing record (g10-routing-record-E5-10-DESIGN-1221.md r1; prereg N41 DRAFT): per
scored read of a served EXAM sitting, the grown units the read went through. Reds, on throwaway
homes.
PLANTED, disclosed: `planted` (taught_problems.solved -> True, BETA = 4); the half-1 columns are
ii.xor's join_law_ordinal.v1 columns at a x10 gain (no x10 law exists: the gain is a fixture value,
as test_f5_null_carry's); half 2 is the law's own amplitude (F5-NULL-CARRY: units cross, columns are
non-zero, the features do not move)."""

import contextlib
import copy
import dataclasses

import pytest
from test_g3_f5_feed_law import _law
from test_g3_o4_scoped_train import _births, _port
from test_one_grower_t6b import BRAIN_SEED
from test_posed_trial_grower import _args, planted  # noqa: F401

from snn_data_lake.instruments import g10_engine_binder as gb

FLAGS = ("baseline_mismatch", "joint_only", "joint_residual", "joint_cancel")


@contextlib.contextmanager
def _twin():
    """ii.xor grown on law columns and run; ii.twin bound (unsolved) on the same population."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    with _port() as (brain, _):
        g = brain.grower
        problem, kw = _args(brain, "ii.xor")
        g.pose_taught(brain, problem, **_law(brain, "ii.xor", kw))
        g.run("ii.xor")
        problem, kw = _args(brain, "ii.twin")
        g.pose_taught(brain, problem, **kw)
        twin = brain._g9_actors["ii.twin"]
        xor_ids = {r["unit_id"] for r in _births(brain, "ii.xor")}
        (epoch,) = PROBLEMS["ii.twin"].teach_epochs(BRAIN_SEED, 1)
        yield brain, twin, xor_ids, epoch


@contextlib.contextmanager
def _gain(twin, ids, gain, zero=()):
    """The xor columns at `gain` (fixture), the columns of `zero` at 0; restored after."""
    order = [u.unit_id for u in twin.units]
    kept = twin.feed
    twin.feed = [
        [0.0 if order[j] in zero else gain * w if order[j] in ids else w for j, w in enumerate(r)]
        for r in kept
    ]
    try:
        yield
    finally:
        twin.feed = kept


def _read(twin, episode, k):
    """One label-free read with the E5.10 seam on (as the served turn handler installs it)."""
    cap = []
    twin._g10_routing_capture = cap
    try:
        answer = twin.read_held([(t.text, t.role, None) for t in episode])
    finally:
        del twin._g10_routing_capture
    assert len(cap) == 1
    return answer, cap[-1]


def _answer(twin, capture, silenced=()):
    """The answer the read's features give with `silenced` units silenced on a copy."""
    from snn_data_lake.growth.candidate_lifecycle import silence_units

    learner = twin.reader.learner
    pool = copy.deepcopy(capture["pool"])
    pool.reset_carriers()
    pool.count = 0
    units = silence_units(tuple(twin.units), silenced) if silenced else tuple(twin.units)
    feats = twin._turn_features(
        pool, capture["turns"], capture["tau"], capture["afferents"], units=units
    )[0]
    code = learner.encode(feats)
    drives = [learner._drive(n, code) for n in learner.neurons]
    return max(range(len(drives)), key=drives.__getitem__)


def test_half_1_a_planted_solve_through_named_units_names_them(planted):  # noqa: F811
    """At a x10 column gain the read moves with the xor units: touch is non-empty, inside path, a
    crossing unit with a zero column is crossed but never on the path, silencing the union of touch
    changes the answer (the read goes through them), and the scorer names them CARRIED."""
    with _twin() as (brain, twin, xor_ids, epoch):
        rows, captures = [], []
        with _gain(twin, xor_ids, 1.0):
            probe = twin.routing_record(_read(twin, epoch[0], 0)[1], 0)
        zero = probe["path"][0]  # a crossing law-column unit, now given a zero column
        with _gain(twin, xor_ids, 10.0, zero={zero}):
            for k, ep in enumerate(epoch):
                _, cap = _read(twin, ep, k)
                captures.append(cap)
                rows.append(twin.routing_record(cap, k))
            used = sorted({i for r in rows for i in r["touch"]})
            assert used
            for r, cap in zip(rows, captures, strict=True):
                assert not any(r[f] for f in FLAGS) and r["linked"] == []
                assert set(r["touch"]) <= set(r["path"]) and zero not in r["path"]
                assert r["crossed"] > len(r["path"]) - 1 and r["dlead_zero"] == 0
                assert _answer(twin, cap, tuple(used)) != _answer(twin, cap)
        got = gb.routing_used(
            {"schema": "g10.routing.v1", "reads": rows}, range(len(rows)), carried=xor_ids
        )
        assert got["status"] == "NAMED" and got["carried"] == used and got["in_sitting"] == []


def test_half_2_a_planted_solve_through_none_names_none(planted):  # noqa: F811
    """At the law's own amplitude the xor units cross with non-zero columns (path non-empty) but
    move no feature: touch is empty on every read and the scorer names no reused unit (NOT
    MEASURABLE, never a pass)."""
    with _twin() as (brain, twin, xor_ids, epoch):
        rows = [twin.routing_record(_read(twin, ep, k)[1], k) for k, ep in enumerate(epoch)]
        for r in rows:
            assert r["path"] and r["touch"] == [] and not any(r[f] for f in FLAGS)
        got = gb.routing_used(
            {"schema": "g10.routing.v1", "reads": rows}, range(len(rows)), carried=xor_ids
        )
        assert got["status"] == gb.ROUTING_NOT_MEASURABLE and got["used"] == []
        assert got["why"] == "no reused unit named"


def test_the_record_leaves_the_actor_as_it_was_and_reads_its_own_read(planted):  # noqa: F811
    """Copy red (B fold 8): held_digest is byte-identical before and after the record. Baseline red
    (A fold 6): a capture whose features are not the re-read's reads baseline_mismatch and names
    nothing."""
    with _twin() as (brain, twin, xor_ids, epoch), _gain(twin, xor_ids, 10.0):
        _, cap = _read(twin, epoch[0], 0)
        before = twin.held_digest()
        assert twin.routing_record(cap, 0)["touch"]
        assert twin.held_digest() == before
        bad = dict(cap, features=[list(cap["features"])[0] + 1.0, *list(cap["features"])[1:]])
        row = twin.routing_record(bad, 0)
        assert row["baseline_mismatch"] and row["touch"] == [] and row["path"] == []
        got = gb.routing_used({"schema": "g10.routing.v1", "reads": [row]}, [0], carried=xor_ids)
        assert got["status"] == gb.ROUTING_NOT_MEASURABLE


def test_a_linked_unit_on_the_path_is_refused_by_name_and_never_silenced(planted):  # noqa: F811
    """B fold 4: one crossing unit reads another through a (zero-weight) link. Both are named in
    `linked`, no unit is silenced (touch empty), and the scorer reads the seed NOT MEASURABLE."""
    from snn_data_lake.growth import candidate_lifecycle as cl
    from snn_data_lake.growth.grown_cascade import Link

    with _twin() as (brain, twin, xor_ids, epoch), _gain(twin, xor_ids, 10.0):
        _, cap = _read(twin, epoch[0], 0)
        src, dst = twin.routing_record(cap, 0)["path"][:2]
        by = {u.unit_id: u for u in twin.units}
        link = Link(
            source=src, sign=by[src].sign, weight=0.0, delay=1, distance_um=0.0, um_per_step=1.0
        )
        kept = twin.units
        twin.units = tuple(
            dataclasses.replace(u, pre=(link,), depth=1) if u.unit_id == dst else u for u in kept
        )
        silenced = []
        real = cl.silence_units
        try:
            with pytest.MonkeyPatch.context() as mp:
                mp.setattr(cl, "silence_units", lambda c, ids: silenced.append(ids) or real(c, ids))
                row = twin.routing_record(cap, 0)
        finally:
            twin.units = kept
        assert {src, dst} <= set(row["linked"]) and row["touch"] == [] and silenced == []
        got = gb.routing_used({"schema": "g10.routing.v1", "reads": [row]}, [0], carried=xor_ids)
        assert got["status"] == gb.ROUTING_NOT_MEASURABLE and "linked" in got["why"]


@pytest.mark.parametrize(
    "routing, window, why",
    [
        (None, [0], "routing missing or malformed"),
        ({"schema": "g10.routing.v0", "reads": []}, [0], "routing missing or malformed"),
        ({"schema": "g10.routing.v1", "reads": [{"touch": [1]}]}, [0], "routing missing"),
        ({"schema": "g10.routing.v1", "reads": [{"read": 0, "touch": [1]}]}, [], "unsolved"),
        ({"schema": "g10.routing.v1", "reads": [{"read": 0, "touch": [1]}]}, [1], "no routing row"),
        (
            {"schema": "g10.routing.v1", "reads": [{"read": 0, "joint_only": True}]},
            [0],
            "joint_only",
        ),
        (
            {"schema": "g10.routing.v1", "reads": [{"read": 0, "no_capture": True}]},
            [0],
            "no_capture",
        ),
        ({"schema": "g10.routing.v1", "reads": [{"read": 0, "composite": True}]}, [0], "composite"),
        ({"schema": "g10.routing.v1", "reads": [{"read": 0, "touch": [9]}]}, [0], "no reused unit"),
    ],
)
def test_a_missing_malformed_or_flagged_record_reads_not_measurable(routing, window, why):
    """A Q6 / N41 item 2: never FAIL, HALT or a pass."""
    got = gb.routing_used(routing, window, carried={1})
    assert got["status"] == gb.ROUTING_NOT_MEASURABLE and why in got["why"]


def test_used_is_logged_before_a_13b_resit_and_a_resit_without_it_is_refused():
    """A fold 1: `used` and its sha256 are logged first; a re-sit with no logged NAMED set is
    refused."""
    log = []
    with pytest.raises(gb.BinderRefused, match="no logged used set"):
        gb.require_logged_used(log, 7)
    named = gb.routing_used(
        {"schema": "g10.routing.v1", "reads": [{"read": 0, "touch": [1, 5]}]}, [0], carried={1}
    )
    assert named["carried"] == [1] and named["in_sitting"] == [5] and len(named["sha256"]) == 64
    gb.log_used(log, 7, named)
    assert gb.require_logged_used(log, 7)["sha256"] == named["sha256"]
    with pytest.raises(gb.BinderRefused, match="already has a logged"):
        gb.log_used(log, 7, named)
    gb.log_used(log, 8, gb.routing_used(None, [0], carried={1}))
    with pytest.raises(gb.BinderRefused, match="NOT MEASURABLE"):
        gb.require_logged_used(log, 8)


def test_a_served_sitting_carries_the_record_and_the_record_changes_no_answer(monkeypatch):
    """Observer-effect red (A fold 5): the served sitting's answers are byte-identical with the
    record on and off; with it on, the receipt carries `routing` (g10.routing.v1) with one row per
    scored read, keyed by the served turn's index, holding no label string."""
    from test_engine_generation import SEED
    from test_g3_served_sitting import _gen_id, _items_script, _opened, _sit

    from snn_data_lake.growth.growth_loop import ServedGrowthAdapter
    from snn_data_lake.readout import taught_problems as tp
    from snn_data_lake.substrate import home as H

    _opened(monkeypatch)
    script = _items_script(_gen_id(), SEED, epochs=2)
    got = {}
    for on in (False, True):
        monkeypatch.setattr(ServedGrowthAdapter, "routing_on", on)
        with H.throwaway_home() as root:
            got[on] = _sit(root, monkeypatch, script)
    assert got[True][1] == got[False][1]
    routing = got[True][0]["routing"]
    assert routing["schema"] == "g10.routing.v1"
    assert routing["units_admitted"] == got[True][0]["units_admitted"]
    reads = [k for k, (kind, _) in enumerate(script) if kind == "read"]
    assert [r["read"] for r in routing["reads"]] == reads
    for r in routing["reads"]:  # every scored read handed out its start state and re-read as itself
        assert not r.get("no_capture") and not r["baseline_mismatch"]
    assert got[False][0]["routing"]["reads"] == []
    labels = set(tp.LABELS) | {t.label for _, turns in script for t in turns if t.label}
    assert not labels & set(repr(routing).replace("'", " ").split())
