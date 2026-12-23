"""G10 13a SHUFFLED-TWIN and 13b EQUAL-COUNT SILENCING (prereg N43.2, N43.3; N41), on planted
fixtures. No brain: a toy carried learner (13a) and a toy grown segment of real `GrownUnit`s (13b).
FIXTURE values, disclosed: d = 0 (N43.2 item 1) and D = 5 (N43.3 item 1); both stay OWED as claim
numbers. The crossing at the design's alpha and look is section 6's (OWED) and is not read here."""

import pytest

from snn_data_lake.growth.grown_code import GrownUnit
from snn_data_lake.instruments import g10_engine_binder as gb

D = 5  # N43.3 item 1: fixture value only
d = 0  # N43.2 item 1: fixture value only
CAP = 100


# ---- 13a ----------------------------------------------------------------------------------------
TRAIN = {  # generation 0's TRAIN problems: {problem: {item: label}}, both labels in each pair
    "p0": {f"a{i}": ("x" if i % 2 else "y") for i in range(8)},
    "p1": {f"b{i}": ("u" if i < 4 else "v") for i in range(8)},
}
EXAM = {**TRAIN["p0"], **TRAIN["p1"]}  # generation 1's EXAM reuses the taught items' true labels


def _teach(mem, labels, taught, grow):
    """Toy carried learner: one episode per item in sorted order, up to `taught`; one unit per item
    learned, at most `grow`. Returns the units grown."""
    grown = 0
    for item in sorted(labels)[:taught]:
        if grown < grow:
            mem[item] = labels[item]
            grown += 1
    return grown


def _exam(mem):
    wrong = sum(mem.get(i) != lab for i, lab in EXAM.items())
    pres = 10 + 10 * wrong
    return {"presentations": min(pres, CAP), "solved": pres <= CAP}


def _frozen(seed):
    mem, rows = {}, []
    for p, labels in TRAIN.items():
        units = _teach(mem, labels, len(labels), len(labels))
        rows.append({"generation": 0, "problem": p, "taught": len(labels), "units_admitted": units})
    return _exam(mem), rows


def _twin(seed, frozen_rows):
    yoke = gb.twin_yoke(frozen_rows, 0, list(TRAIN))
    assert yoke["status"] == "YOKED"
    mem = {}
    for y in yoke["yoke"]:
        labels = gb.shuffled_twin_labels(seed, 0, y["problem"], TRAIN[y["problem"]])
        _teach(mem, labels, y["taught"], y["units"])
    return _exam(mem)


def _frozen_beats_twin(f, t):
    """The rung contrast's per-seed reading (13a reading rule) at fixture d."""
    return f["presentations"] < t["presentations"] and f["solved"] >= t["solved"] - d


def test_13a_content_pays_frozen_beats_the_twin():
    """13a red, clean: carried content planted to pay; the shuffled twin, yoked to FROZEN's counts,
    is worse on every seed."""
    for seed in range(53000, 53008):
        f, rows = _frozen(seed)
        assert _frozen_beats_twin(f, _twin(seed, rows))


def test_13a_identity_shuffle_reads_no_difference(monkeypatch):
    """13a red, planted no-op shuffle: FROZEN and the twin are identical, so no difference on any
    seed at any d >= 0."""
    monkeypatch.setattr(gb, "shuffled_twin_labels", lambda seed, g, p, items: dict(items))
    for seed in range(53000, 53008):
        f, rows = _frozen(seed)
        t = _twin(seed, rows)
        assert t == f and not _frozen_beats_twin(f, t)


def test_13a_first_draw_is_pinned_and_label_counts_are_unchanged():
    """N43.2 item 3: the key string and one shuffle of the sorted-id label list (pinned draw)."""
    got = gb.shuffled_twin_labels(53000, 0, "p0", TRAIN["p0"])
    assert [got[f"a{i}"] for i in range(8)] == ["y", "y", "y", "y", "x", "x", "x", "x"]
    assert sorted(got.values()) == sorted(TRAIN["p0"].values()) and set(got) == set(TRAIN["p0"])
    assert got == gb.shuffled_twin_labels(53000, 0, "p0", dict(reversed(TRAIN["p0"].items())))
    assert got != gb.shuffled_twin_labels(53000, 1, "p0", TRAIN["p0"])


def test_13a_yoke_reads_frozens_rows_and_a_missing_source_is_void():
    """N43.2 item 4: per TRAIN problem, in order, FROZEN's `taught` and lake units; a missing,
    repeated or malformed source row makes the twin generation VOID."""
    _, rows = _frozen(53000)
    got = gb.twin_yoke(rows, 0, ["p1", "p0"])
    assert [y["problem"] for y in got["yoke"]] == ["p1", "p0"]
    assert got["yoke"][0] == {"problem": "p1", "taught": 8, "units": 8}
    for bad in (rows[:1], rows + rows[:1], [dict(rows[0], taught=None), rows[1]]):
        out = gb.twin_yoke(bad, 0, list(TRAIN))
        assert out["status"] == "VOID" and "yoke source missing" in out["why"]
    assert gb.twin_yoke(rows, 1, list(TRAIN))["status"] == "VOID"


# ---- 13b ----------------------------------------------------------------------------------------
SEED, GEN, PROBLEM = 53000, 1, "ii.exam"


def _start(route):
    units = tuple(GrownUnit(i, (0.0,), 1.0, 12, 1, (0.0,)) for i in range(10))
    return {"units": units, "route": set(route), "touched": 0}


def _segment(state):
    return state["units"]


def _log(tmp_path, touch, generation=GEN):
    log = tmp_path / "used.jsonl"
    rec = {"schema": "g10.routing.v1", "reads": [_routing_row(touch)]}
    used = gb.routing_used(rec, [0], carried=set(range(10)))
    gb.log_used(log, SEED, generation, PROBLEM, used)
    return log


def _routing_row(touch):
    return {
        "read": 0,
        "units_present": 10,
        "baseline_mismatch": False,
        "crossed": list(touch),
        "path": list(touch),
        "linked": [],
        "touch": list(touch),
    }


class _Sit:
    """A planted re-sit: 3 reads; each silenced unit's output (0 when its `active` flag is clear)
    is recorded at every read; each silenced unit on the planted route costs 20 presentations."""

    def __init__(self):
        self.calls, self.outputs = [], []

    def __call__(self, state, units):
        assert state["touched"] == 0  # a fresh deepcopy of the start state, never chained
        state["touched"] += 1
        self.calls.append(id(state))
        off = {u.unit_id for u in units if not u.active}
        for _ in range(3):
            self.outputs.append([1.0 if u.active else 0.0 for u in units if u.unit_id in off])
        return min(10 + 20 * len(off & state["route"]), CAP)


def test_13b_routes_through_named_units_costs_more_than_equal_count_draws(tmp_path):
    """13b red, planted: the solve routes through named grown units {2, 5}; silencing them costs
    more than every equal-count draw of units it did not use."""
    sit, start = _Sit(), _start({2, 5})
    out = gb.silencing_resits(_log(tmp_path, (2, 5)), SEED, GEN, PROBLEM, start, _segment, sit, D)
    assert out["status"] == "MEASURED" and out["reused"] == [2, 5] and len(out["draws"]) == D
    assert out["presentations"]["reused"] == 50 and out["presentations"]["draws"] == [10] * D
    assert out["cost"] == 40 > 0
    assert all(o == [0.0, 0.0] for o in sit.outputs) and len(sit.outputs) == 3 * (D + 1)
    assert (
        len(set(sit.calls)) == D + 1
        and start["touched"] == 0
        and all(u.active for u in start["units"])
    )


def test_13b_routes_through_none_reads_no_difference(tmp_path):
    """13b red, planted: the solve routes through no grown unit; silencing the named set costs no
    more than the draws."""
    out = gb.silencing_resits(
        _log(tmp_path, (2, 5)), SEED, GEN, PROBLEM, _start(()), _segment, _Sit(), D
    )
    assert out["status"] == "MEASURED" and out["cost"] == 0


def test_13b_draw_rule_is_pinned(tmp_path):
    """N43.3 item 2: the key carries the logged sha256; C(|pool|, r) > D draws D distinct sorted
    sets; C <= D gives every subset, lexicographic."""
    log = _log(tmp_path, (2, 5))
    sha = gb.require_logged_used(log, SEED, GEN, PROBLEM)["sha256"]
    out = gb.silencing_resits(log, SEED, GEN, PROBLEM, _start(()), _segment, _Sit(), D)
    pool = [0, 1, 3, 4, 6, 7, 8, 9]
    key = f"g10.silence-draw:{SEED}:{GEN}:{PROBLEM}:{sha}"
    assert out["draws"] == gb.silence_draws(pool, 2, D, key)
    assert len({tuple(x) for x in out["draws"]}) == D and all(x == sorted(x) for x in out["draws"])
    assert out["draws"] != gb.silence_draws(pool, 2, D, key + "x")
    assert gb.silence_draws([9, 3, 4], 1, D, "any") == [[3], [4], [9]]
    assert gb.silence_draws([1, 2, 3, 4], 2, 6, "any") == [
        [1, 2],
        [1, 3],
        [1, 4],
        [2, 3],
        [2, 4],
        [3, 4],
    ]


def test_13b_order_require_logged_used_then_equal_count_then_draws_then_resits(
    tmp_path, monkeypatch
):
    """N43.4: require_logged_used first (no log: refused before the state is read or re-sat); the
    equal-count check before any draw; every draw before the first re-sit."""
    seen, sit = [], _Sit()
    with pytest.raises(gb.BinderRefused, match="no logged used set"):
        gb.silencing_resits(
            tmp_path / "none.jsonl", SEED, GEN, PROBLEM, _start(()), seen.append, sit, D
        )
    assert seen == [] and sit.calls == []
    real = gb.silence_draws
    monkeypatch.setattr(gb, "silence_draws", lambda *a: seen.append("draws") or real(*a))
    log = _log(tmp_path, range(6))  # 6 reused of 10: 4 unused, no equal-count set
    out = gb.silencing_resits(log, SEED, GEN, PROBLEM, _start(()), _segment, sit, D)
    assert out["status"] == gb.ROUTING_NOT_MEASURABLE and seen == [] and sit.calls == []

    def spy(state, units):
        seen.append("resit")
        return sit(state, units)

    gb.silencing_resits(_log(tmp_path, (2,), 2), SEED, 2, PROBLEM, _start(()), _segment, spy, D)
    assert seen == ["draws"] + ["resit"] * (D + 1)


def test_13b_second_generation_reads_its_own_logged_entry(tmp_path):
    """N43.3 item 4 (B3): generation 2's re-sit for the same seed reads its own entry."""
    _log(tmp_path, (2, 5))
    log = _log(tmp_path, (7,), generation=2)
    out = gb.silencing_resits(log, SEED, 2, PROBLEM, _start({7}), _segment, _Sit(), D)
    assert out["reused"] == [7] and out["cost"] == 20


def test_13b_beta_zeroing_is_refused(tmp_path):
    """N43.3 item 4: silencing is the grown-segment active flag; a W/beta model is refused."""

    class _Model:
        W, beta = [[0.0]] * 10, [1.0] * 10

    sit = _Sit()
    with pytest.raises(gb.BinderRefused, match="beta-zeroing is refused"):
        gb.silencing_resits(
            _log(tmp_path, (2, 5)), SEED, GEN, PROBLEM, {}, lambda s: _Model(), sit, D
        )
    assert sit.calls == []


def test_13b_a_reused_unit_missing_from_the_start_segment_is_not_measurable(tmp_path):
    """Reviewer D: a carried id that left the segment would silence fewer than r units."""
    start = _start({2})
    start["units"] = tuple(u for u in start["units"] if u.unit_id != 2)
    out = gb.silencing_resits(_log(tmp_path, (2,)), SEED, GEN, PROBLEM, start, _segment, _Sit(), D)
    assert out["status"] == gb.ROUTING_NOT_MEASURABLE and "not in the start segment" in out["why"]


def test_13b_d_below_the_preregistered_claim_value_is_refused(tmp_path, monkeypatch):
    """Reviewer D: once 14b fixes the claim's D, a smaller D is refused."""
    monkeypatch.setattr(gb, "D_CLAIM", D + 1)
    with pytest.raises(gb.BinderRefused, match="below the pre-registered"):
        gb.silencing_resits(
            _log(tmp_path, (2,)), SEED, GEN, PROBLEM, _start(()), _segment, _Sit(), D
        )
