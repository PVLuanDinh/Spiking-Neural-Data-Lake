"""The shared-weights testbed (instruments/g10_shared_weights.py; plan r2 of 2026-12-05). Fixture
seed 7 only: no dev seed of the claimed block is read here."""

import copy
import json
import sys

import pytest

from snn_data_lake.instruments import g10_shared_weights as sw
from snn_data_lake.instruments import problem_generator as pg
from snn_data_lake.instruments import sealed_exam as se
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.interaction_learning import text_features

SEED = 7
A = sw.stream_ids("A", 0)


def _weights(unit):
    return [list(n.w) for n in unit.neurons]


def _teach(unit, pid, times=3):
    for _ in range(times):
        for it in pg.items(pid):
            unit.learn_turn(pg.text(it), None, feedback=pg.label(it))


def _word_lines(pid):
    return {
        k
        for it in pg.items(pid)
        for k, x in enumerate(text_features(pg.text(it), tp.canonical_incumbent(0).n_in))
        if x != 0
    }


def test_the_streams_are_the_plans():
    assert A == pg.all_ids("new4", 0) and len(A) == 11
    b = sw.stream_ids("B", 2)
    assert b == [pg.ids("sep4", 2, g)["train"][0] for g in range(17)]
    assert sw.judged("A") == range(6, 11) and sw.judged("B") == range(9, 17)


def test_cell_a_is_the_incumbent_untouched():
    unit, plain = sw.build(SEED, "a"), tp.canonical_incumbent(SEED, lr=sw.RATE)
    _teach(unit, A[0])
    _teach(plain, A[0])
    assert _weights(unit) == _weights(plain)


def test_as_found_a_deposit_moves_lines_that_carry_no_word_of_the_text():
    unit = sw.build(SEED, "a")
    before = _weights(unit)
    _teach(unit, A[0], times=1)
    idle = set(range(unit.n_in)) - _word_lines(A[0])
    assert any(_weights(unit)[li][k] != before[li][k] for li in range(len(before)) for k in idle)


def test_nofill_hands_the_stabilizers_a_row_whose_wordless_lines_are_unmoved():
    unit = tp.canonical_incumbent(SEED, lr=sw.RATE)
    seen = []
    unit.stack.stabilize = lambda i, w, a: seen.append((i, list(w))) or list(w)
    sw.track_active(unit)
    sw.tail_excluded(unit)
    before = _weights(unit)
    it = pg.items(A[0])[0]
    unit.learn_turn(pg.text(it), None, feedback=pg.label(it))
    idle = set(range(unit.n_in)) - _word_lines(A[0])
    assert seen and all(w[k] == before[i][k] for i, w in seen for k in idle)
    assert any(w != before[i] for i, w in seen)


def test_norescale_switches_off_the_three_whole_row_stabilizers_and_only_those():
    stack = sw.build(SEED, "norescale").stack
    assert stack._homeo is None and stack._ei is None and stack._cons is None
    assert stack._short is not None and stack._intr is not None and stack._meta is not None


def test_combined_moves_no_wordless_line_at_all_stabilizers_included():
    unit = sw.build(SEED, "combined")
    before = _weights(unit)
    _teach(unit, A[0])
    idle = set(range(unit.n_in)) - _word_lines(A[0])
    after = _weights(unit)
    assert all(after[li][k] == before[li][k] for li in range(len(before)) for k in idle)
    assert after != before


def test_rest_settles_every_output_neuron_on_its_cascade():
    unit = sw.build(SEED, "rest")
    _teach(unit, A[0])
    before = _weights(unit)
    sw.rest(unit)
    cons = unit.stack._cons
    assert all(
        list(n.w) == [s.weight for s in cons._cas[li]]
        for li, n in enumerate(unit.neurons)
        if cons._cas[li] is not None
    )
    assert _weights(unit) != before


def test_full_held_lines_hold_the_word_lines_and_the_filler_lines():
    unit = sw.build(SEED, "protect.full")
    words, full = sw.held_lines(unit, A[0], full=False), sw.held_lines(unit, A[0], full=True)
    assert words == _word_lines(A[0]) and words < full


@pytest.mark.parametrize("cell", ["protect.full", "combined"])
def test_build_check_held_weights_are_bit_identical_after_later_teaching(cell):
    unit = sw.build(SEED, cell)
    _teach(unit, A[0])
    sw.hold(unit, A[0])
    held, before = sorted(unit._fixture_held), _weights(unit)
    _teach(unit, A[1])
    after = _weights(unit)
    assert all(after[li][k] == before[li][k] for li in range(len(before)) for k in held)
    assert after != before


def test_red_one_held_line_left_unprotected_is_seen_to_move():
    unit = sw.build(SEED, "protect.full")
    _teach(unit, A[0])
    sw.hold(unit, A[0])
    out = min(sw.held_lines(unit, A[0], full=True) - sw.held_lines(unit, A[0], full=False))
    unit._fixture_held.discard(out)  # a filler line: every later deposit reaches it
    before = _weights(unit)
    _teach(unit, A[1])
    assert any(_weights(unit)[li][out] != before[li][out] for li in range(len(before)))


def test_protect_words_leaves_the_filler_lines_free():
    unit = sw.build(SEED, "protect.words")
    _teach(unit, A[0])
    sw.hold(unit, A[0])
    assert unit._fixture_held == _word_lines(A[0])


def test_replay_teaches_one_earlier_episode_per_presentation_and_counts_it():
    unit = sw.build(SEED, "replay")
    _teach(unit, A[0], times=1)
    assert unit._fixture_replayed == 0  # nothing earlier is solved yet
    sw.replay_from(unit, [A[0]], SEED)
    _teach(unit, A[1], times=2)
    assert unit._fixture_replayed == 2 * len(pg.items(A[1]))


def test_the_planted_swap_flips_held_items_on_a_non_dev_fixture_world():
    unit = sw.build(SEED, "plant.swap")
    _teach(unit, A[0], times=12)
    right = sw.right(unit, A[0])
    assert all(right)
    sw.swap(unit, [A[0]])
    assert sum(sw.right(unit, A[0])) < len(right)
    sw.swap(unit, [A[0]])
    assert sw.right(unit, A[0]) == right  # a swap, nothing else: twice is the identity


def test_a_carried_stream_reports_cost_solved_and_items_lost_per_problem():
    rows, summary = sw.carried_rows(SEED, 0, "A", "a", n=3)
    assert [r["index"] for r in rows] == [0, 1, 2] and all(r["arm"] == "carried" for r in rows)
    assert all({"cost", "solved", "right_then", "right_end", "lost_end"} <= set(r) for r in rows)
    assert summary["worst_boundary_loss"] >= max(r["lost_end"] for r in rows[:-1]) >= 0
    assert rows[0]["cost"] == sw.fresh_rows(SEED, 0, "A", "a", 0, n=1)[0]["cost"]


def test_fresh_rows_come_in_two_episode_orders_with_one_learner_seed():
    one = sw.fresh_rows(SEED, 0, "A", "a", 0, n=2)
    two = sw.fresh_rows(SEED, 0, "A", "a", 1, n=2)
    assert [r["order"] for r in one + two] == [0, 0, 1, 1]
    assert all(r["arm"] == "fresh" and r["seed"] == SEED for r in one + two)


def _row(arm, seed, index, cost, order=0, lost=0, solved=True, cell="a", stream="A"):
    return dict(
        arm=arm, seed=seed, index=index, cost=cost, order=order, lost_end=lost, solved=solved,
        cell=cell, stream=stream,
    )  # fmt: skip


def _fresh(spread):
    return [
        _row("fresh", s, i, 20 + (spread * (-1) ** s if o else 0), order=o)
        for s in range(8)
        for i in range(11)
        for o in (0, 1)
    ]


def test_the_margin_is_two_standard_errors_of_the_paired_fresh_repeat_difference():
    m = sw.margins(_fresh(2))["a"]["A"]
    assert m == pytest.approx(2 * (2 * (8 / 7) ** 0.5) / 8**0.5)
    assert sw.margins(_fresh(0))["a"]["A"] == 0


def test_margins_refuse_a_file_that_already_holds_a_carried_row():
    with pytest.raises(ValueError):
        sw.margins(_fresh(2) + [_row("carried", 0, 6, 20)])


def test_no_carried_row_without_the_filed_margins(tmp_path):
    with pytest.raises(FileNotFoundError):
        sw.run_carried(tmp_path / "margins.json", tmp_path / "carried.jsonl", [SEED])
    assert not (tmp_path / "carried.jsonl").exists()


def _carried(extra, lost=0, solved=True, plant_lost=1):
    rows = [
        _row("carried", s, i, 20 + (extra if i >= 6 else 50), lost=lost, solved=solved)
        for s in range(8)
        for i in range(11)
    ]
    plant = [
        _row("carried", s, i, 20, lost=plant_lost, cell="plant.swap")
        for s in range(8)
        for i in range(11)
    ]
    return rows + plant


@pytest.mark.parametrize(
    ("extra", "lost", "solved", "plant_lost", "line1", "accepted"),
    [
        (0, 0, True, 1, "PASS", True),
        (0, 1, True, 1, "PASS", False),  # an item lost
        (0, 0, False, 1, "PASS", False),  # the positive control
        (9, 0, True, 1, "FAIL", False),
        (0, 0, True, 0, "PASS", False),  # the plant lost nothing: line 2 is unreadable
    ],
)
def test_acceptance_needs_all_three_lines_and_a_plant_that_lost(
    extra, lost, solved, plant_lost, line1, accepted
):
    fresh = _fresh(2)
    out = sw.reading(fresh, _carried(extra, lost, solved, plant_lost), sw.margins(fresh))
    cell = out["cells"]["a"]["A"]
    assert cell["line1"] == line1 and cell["accepted"] is accepted
    assert out["end_read_can_fail"] is (plant_lost > 0)


def test_a_passing_mean_whose_interval_reaches_the_smallest_effect_is_not_resolved():
    fresh = _fresh(40)  # a wide margin
    carried = [
        _row("carried", s, i, 20 + (12 if s % 2 else -11)) for s in range(8) for i in range(11)
    ] + [_row("carried", s, 0, 20, lost=1, cell="plant.swap") for s in range(8)]
    cell = sw.reading(fresh, carried, sw.margins(fresh))["cells"]["a"]["A"]
    assert cell["line1"] == "NOT RESOLVED" and cell["accepted"] is False
    assert cell["seeds_slower"] == 4


def test_line_one_is_judged_on_the_second_half_only():
    fresh = _fresh(2)
    cell = sw.reading(fresh, _carried(0), sw.margins(fresh))["cells"]["a"]["A"]
    assert cell["d"] == 0 and cell["by_index"][0] == 50 and cell["by_index"][6] == 0


def test_the_sealed_scorer_refuses_the_testbed_only_family(tmp_path):
    job = {"tag": "a", "problem": A[0], "seed": 0, "split": "validation", "cap": 160}
    with pytest.raises(se.Unsealed):
        se.administer(tmp_path / "exam", tmp_path / "home", job, se._fixture("rote"))


def test_the_self_check_runs(capsys):
    sw.main([])
    assert "self-check OK" in capsys.readouterr().out
    assert json.dumps(sw.CELLS)


def test_noconsol_switches_off_the_consolidation_step_alone():
    stack = sw.build(SEED, "noconsol").stack
    assert stack._cons is None and stack._homeo is not None and stack._ei is not None
    assert "noconsol" in sw.CELLS


def test_the_generator_exports_testbed_only_as_a_predicate():
    assert pg.testbed_only(A[0]) and not pg.testbed_only(pg.all_ids("sep4", 0)[0])
    assert not pg.testbed_only("i.S0C0")
    with pytest.raises(pg.Refused):
        pg.scoreable(A[0])


def test_a_carried_row_reports_answers_lost_items_and_the_worst_loss_at_any_epoch():
    rows, summary = sw.carried_rows(SEED, 0, "A", "plant.swap", n=3)
    assert all(sum(r["answers"].values()) == 4 for r in rows)
    assert sum(len(r["lost_items"]) for r in rows) == sum(r["lost_end"] for r in rows) > 0
    assert summary["worst_epoch_loss"] >= summary["worst_boundary_loss"]


def test_a_cell_whose_learner_overflows_is_a_crashed_row_and_is_never_accepted(monkeypatch):
    def boom(*a, **k):
        raise OverflowError("math range error")

    monkeypatch.setattr(sw.gd, "sit", boom)
    rows, summary = sw.carried_rows(SEED, 0, "A", "a", n=2)
    assert rows == [] and summary["crashed"] == "OverflowError at problem 0"
    fresh = _fresh(2)
    crashed = dict(summary, seed=0)
    out = sw.reading(fresh, [*_carried(0), crashed], sw.margins(fresh))
    assert out["cells"]["a"]["A"]["crashed_seeds"] == 1
    assert out["cells"]["a"]["A"]["accepted"] is False


# --- amendment 1: freeze versus carry ---


def _fillers(unit, pid):
    return sw.held_lines(unit, pid, full=True) - sw.held_lines(unit, pid, full=False)


def test_frozenfill_never_moves_a_filler_line_and_holds_no_word_line():
    unit = sw.build(SEED, "frozenfill")
    before = _weights(unit)
    _teach(unit, A[0])
    mid = _weights(unit)
    fillers = _fillers(unit, A[0])
    assert all(mid[li][k] == before[li][k] for li in range(len(mid)) for k in fillers)
    _teach(unit, A[1])
    after = _weights(unit)
    assert all(after[li][k] == before[li][k] for li in range(len(mid)) for k in fillers)
    words = _word_lines(
        A[0]
    )  # as found: a later problem's row rewrites still reach earlier word lines
    assert any(after[li][k] != mid[li][k] for li in range(len(mid)) for k in words)


def test_fillfreeze_is_as_found_until_the_first_solve_then_only_the_texts_own_lines_move():
    unit, plain = sw.build(SEED, "fillfreeze"), sw.build(SEED, "a")
    _teach(unit, A[0])
    _teach(plain, A[0])
    assert _weights(unit) == _weights(plain)
    unit._fixture_frozen = True
    before = _weights(unit)
    _teach(unit, A[1])
    after = _weights(unit)
    idle = set(range(unit.n_in)) - _word_lines(A[1])
    assert all(after[li][k] == before[li][k] for li in range(len(before)) for k in idle)
    assert after != before


def test_a_carried_fillfreeze_stream_freezes_at_its_first_solve():
    rows, _ = sw.carried_rows(SEED, 0, "A", "fillfreeze", n=2)
    first = sw.fresh_rows(SEED, 0, "A", "a", 0, n=1)[0]
    assert rows[0]["cost"] == first["cost"] and rows[0]["solved"]


def test_the_amendments_cells_and_contrast():
    assert sw.CELLS_A1 == (
        "a",
        "protect.full",
        "combined",
        "frozenfill",
        "fillfreeze",
        "plant.swap",
    )
    fresh = [dict(r, cell=c) for r in _fresh(2) for c in ("frozenfill", "protect.full")]
    carried = [dict(r, cell="protect.full") for r in _carried(-10) if r["cell"] == "a"]
    out = sw.contrast(fresh, carried, sw.margins(fresh))
    assert out["C"] == -10 and out["m"] == sw.margins(fresh)["frozenfill"]["A"]
    assert out["verdict"] == "TRANSFERS"
    near = [dict(r, cell="protect.full") for r in _carried(0) if r["cell"] == "a"]
    assert sw.contrast(fresh, near, sw.margins(fresh))["verdict"] == "WITHIN"
    wide = [
        dict(r, cell="protect.full", cost=r["cost"] + (30 if r["seed"] % 2 else -50))
        for r in _carried(0)
        if r["cell"] == "a"
    ]
    assert sw.contrast(fresh, wide, sw.margins(fresh))["verdict"] == "NOT RESOLVED"


# --- amendment 2: a later problem with a different pair of answers ---


def test_the_switched_problem_keeps_its_texts_and_answers_with_the_other_pair():
    same, other = pg.problem(A[2]), sw.switched(A[2])
    assert sw.OTHER == {"GREET": "INTEROCEPT", "GOAL": "MEMORY"}
    assert other.id == same.id and other.items(SEED, "teach") == same.items(SEED, "teach")
    for it in same.items(SEED, "teach"):
        assert other.label(SEED, it) == sw.OTHER[same.label(SEED, it)]
    for a, b in zip(same.episodes(SEED, "future"), other.episodes(SEED, "future"), strict=True):
        assert [t.text for t in a] == [t.text for t in b]
        assert b[-1].label == sw.OTHER[a[-1].label]


def test_only_the_last_problem_of_a_switched_stream_differs():
    same, _ = sw.carried_rows(SEED, 0, "A", "a", n=3)
    other, _ = sw.carried_rows(SEED, 0, "A", "a", n=3, switch_last=True)
    # end reads follow the last problem; stream_form names the stream
    drop = ("form", "stream_form", "right_end", "lost_end", "lost_items")
    strip = [{k: v for k, v in r.items() if k not in drop} for r in other[:2]]
    assert strip == [{k: v for k, v in r.items() if k not in drop} for r in same[:2]]
    assert [r["form"] for r in other] == ["same", "same", "switched"]
    assert other[2]["solved"] and set(other[2]["answers"]) == {"INTEROCEPT", "MEMORY"}
    assert set(other[2]["wrong_by_label"]) <= set(tp.canonical_incumbent(0).responses)


def test_a_fresh_switched_row_is_the_last_problem_alone_with_the_other_pair():
    rows = sw.fresh_rows(SEED, 0, "A", "a", 0, n=3, switch_last=True)
    assert [r["form"] for r in rows] == ["same", "same", "switched"]
    assert rows[2]["solved"] and rows[:2] == sw.fresh_rows(SEED, 0, "A", "a", 0, n=2)


@pytest.mark.parametrize(
    ("mean", "two_se", "label"),
    [
        (2.0, 1.0, "A COST UNDER ONE PASS"),
        (6.0, 3.0, "COSTS"),
        (4.0, 3.9, "COSTS"),  # no "mean at or above 4" is asked
        (0.5, 2.0, "NO COST SHOWN"),
        (-3.0, 1.0, "NO COST SHOWN"),
        (3.0, 4.0, "NOT RESOLVED"),
    ],
)
def test_the_k_label_is_read_from_the_interval_alone(mean, two_se, label):
    assert sw.k_label(mean, two_se) == label


@pytest.mark.parametrize(
    ("mean", "two_se", "carried_capped", "fresh_capped", "label"),
    [
        # a capped carried sitting makes K a lower bound: no label that needs an upper limit
        (2.0, 1.0, 1, 0, "COSTS"),
        (0.5, 2.0, 1, 0, "NOT RESOLVED"),
        (-3.0, 1.0, 1, 0, "NOT RESOLVED"),
        # a capped fresh sitting makes K an upper bound: no label that needs a lower limit
        (6.0, 3.0, 0, 1, "NOT RESOLVED"),
        (2.0, 1.0, 0, 1, "NO COST SHOWN"),
        (-3.0, 1.0, 0, 1, "NO COST SHOWN"),
        # both: K is bounded on neither side
        (2.0, 1.0, 1, 1, "NOT RESOLVED"),
    ],
)
def test_a_capped_switched_sitting_blocks_the_labels_its_side_cannot_bound(
    mean, two_se, carried_capped, fresh_capped, label
):
    assert sw.k_label(mean, two_se, carried_capped, fresh_capped) == label


def _k_rows(carried_solved=True, fresh_solved=True, same_carried=True, same_fresh=True):
    fresh, carried = [], []
    for seed in range(4):
        for form, f, c in (("same", 10, 8), ("switched", 10, 10 + seed % 2)):
            ok_f, ok_c = (
                (fresh_solved, carried_solved) if form == "switched" else (same_fresh, same_carried)
            )
            for cell in ("fillfreeze", "frozenfill"):
                base = {"seed": seed, "stream": "A", "cell": cell, "form": form, "index": 10}
                fresh.append({**base, "order": 0, "cost": f, "solved": ok_f or seed > 0})
                carried.append({**base, "arm": "carried", "cost": c, "solved": ok_c or seed > 0})
                carried.append(
                    {**base, "arm": "carried", "index": 9, "form": "same", "stream_form": form}
                    | {"cost": 8, "solved": True, "lost_end": 3 if form == "switched" else 0}
                )
    for row in carried:
        row.setdefault("stream_form", row["form"])
    return fresh, carried


def test_the_k_reading_counts_capped_sittings_on_both_sides():
    clean = sw.k_reading(*_k_rows())["fillfreeze"]
    assert (clean["capped"], clean["fresh_capped"]) == (0, 0)
    assert clean["label"] == "A COST UNDER ONE PASS"
    low = sw.k_reading(*_k_rows(carried_solved=False))["fillfreeze"]
    assert (low["capped"], low["lower_bound"], low["label"]) == (1, True, "COSTS")
    up = sw.k_reading(*_k_rows(fresh_solved=False))["fillfreeze"]
    assert (up["fresh_capped"], up["upper_bound"], up["label"]) == (1, True, "NO COST SHOWN")


def test_a_capped_same_answers_sitting_bounds_k_from_the_other_side():
    up = sw.k_reading(*_k_rows(same_carried=False))["fillfreeze"]
    assert (up["same_capped"], up["upper_bound"], up["label"]) == (1, True, "NO COST SHOWN")
    low = sw.k_reading(*_k_rows(same_fresh=False))["fillfreeze"]
    assert (low["same_fresh_capped"], low["lower_bound"], low["label"]) == (1, True, "COSTS")


def test_the_k_reading_reports_earlier_items_lost_at_the_end_of_each_stream():
    lost = sw.k_reading(*_k_rows())["fillfreeze"]["earlier_lost_end"]
    assert lost == {"same": 0.0, "switched": 3.0}


def test_amendment_2_fresh_rows_are_every_cell_with_the_last_problem_in_both_forms():
    rows = sw.a2_fresh(SEED, 0, n=2)
    assert {r["cell"] for r in rows} == set(sw.CELLS_A2) - {sw.PLANT}
    last = [(r["cell"], r["form"]) for r in rows if r["index"] == 1]
    assert sorted(last) == sorted((c, f) for c in sw.CELLS_A2[:-1] for f in ("same", "switched"))


def test_amendment_2_carried_rows_plant_on_the_same_answers_stream_only(tmp_path):
    with pytest.raises(FileNotFoundError, match="fresh rows are filed"):
        sw.a2_carried(tmp_path / "none.jsonl", SEED, 0, n=2)
    fresh = tmp_path / "fresh.jsonl"
    fresh.write_text("{}\n", encoding="utf-8")
    rows = sw.a2_carried(fresh, SEED, 0, n=2)
    streams = {(r["cell"], r["stream_form"]) for r in rows}
    assert (sw.PLANT, "same") in streams and (sw.PLANT, "switched") not in streams
    assert len(streams) == 2 * (len(sw.CELLS_A2) - 1) + 1
    assert all("stream_form" in r for r in rows if r["arm"] == "summary")


def test_only_the_two_judged_cells_get_a_label_in_the_k_reading():
    out = sw.k_reading(*_k_rows())
    assert out["fillfreeze"]["judged"] and out["fillfreeze"]["label"] != "not judged"
    assert not out["frozenfill"]["judged"] and out["frozenfill"]["label"] == "not judged"


# ---- amendment 3: several conflicting later problems ----

FORMS4 = ["same", "switched", "p2", "same"]


def test_a_stream_with_forms_teaches_each_problem_with_its_own_pair():
    rows, summary = sw.carried_rows(SEED, 0, "A", "a", forms=FORMS4)
    assert [r["form"] for r in rows] == FORMS4
    assert set(rows[1]["answers"]) == {"INTEROCEPT", "MEMORY"} and rows[1]["solved"]
    assert set(rows[2]["answers"]) == {"ATTENTION", "SAFETY"} and rows[2]["solved"]
    assert set(rows[2]["filler_weight"]) == set(sw.A3_ANSWERS)
    assert summary["worst_epoch_loss_solved"] <= summary["worst_epoch_loss"]


def test_the_answer_rows_cell_puts_lines_back_only_on_the_rows_named():
    learner = sw.build(SEED, "answer.rows")
    stimulus = sw.text_features(pg.text(pg.items(sw.stream_ids("A", 0)[0])[0]), learner.n_in)
    k = next(i for i, x in enumerate(stimulus) if x != 0)
    learner._fixture_held, learner._fixture_rows = {k}, {0}
    code, before = learner.encode(stimulus), [n.w[k] for n in learner.neurons[:2]]
    learner._deposit(0, code, 1.0)
    learner._deposit(1, code, 1.0)
    assert learner.neurons[0].w[k] == before[0]  # a named row: the held line is put back
    assert learner.neurons[1].w[k] != before[1]  # any other row: free


def test_the_answer_rows_cell_names_the_rows_of_the_current_problems_answers():
    rows, _ = sw.carried_rows(SEED, 0, "A", "answer.rows", forms=FORMS4[:2])
    assert rows[1]["rows_put_back"] == ["INTEROCEPT", "MEMORY"]
    assert rows[0]["rows_put_back"] == ["GOAL", "GREET"]


def _a3_rows(lost=0, carried_solved=24, fresh_solved=24, plant_lost=1, crashed=0, drop=None):
    cell, fresh, carried = "combined", [], []
    for seed in range(24):
        if seed == drop:
            continue
        for index in range(7, 11):
            base = {"seed": seed, "stream": "A", "index": index, "cell": cell, "cost": 8}
            fresh.append({**base, "arm": "fresh", "solved": seed < fresh_solved})
        for index in range(11):
            base = {"seed": seed, "stream": "A", "index": index, "arm": "carried", "cost": 8}
            carried.append({**base, "cell": sw.PLANT, "solved": True, "lost_end": plant_lost})
        summary = {"arm": "summary", "seed": seed, "stream": "A", "cell": cell}
        if seed >= 24 - crashed:  # a crashed stream leaves its summary and no rows
            carried.append({**summary, "crashed": "OverflowError at problem 3"})
            continue
        carried.append({**summary, "worst_epoch_loss_solved": 0})
        for index in range(11):
            base = {"seed": seed, "stream": "A", "index": index, "arm": "carried", "cost": 8}
            later = index >= 7
            carried.append(
                {**base, "cell": cell, "right_then": 4, "filler_weight": {"GREET": 1.0}}
                | {"solved": seed < carried_solved if later else True}
                | {"lost_end": lost if index == 0 else 0}
            )
    return fresh, carried, range(24)


@pytest.mark.parametrize(
    ("kwargs", "label"),
    [
        ({}, "ACCEPTED"),
        ({"carried_solved": 21}, "ACCEPTED"),
        ({"lost": 1}, "FORGETS"),
        ({"carried_solved": 20}, "DOES NOT LEARN"),
        ({"lost": 1, "carried_solved": 20}, "BOTH FAIL"),
        ({"fresh_solved": 20}, "UNREAD"),  # the fresh twin misses the share: an instrument fault
        ({"plant_lost": 0}, "UNREAD"),  # the retention read cannot see a loss
        ({"crashed": 4}, "UNREAD"),  # four crashed seeds are not four failures
        ({"crashed": 1}, "UNREAD"),  # a crashed row is never accepted
        ({"crashed": 4, "carried_solved": 16}, "UNREAD"),  # 16 + 4 < 21, but retention is unread
    ],
)
def test_the_amendment_3_label_needs_both_co_primaries(kwargs, label):
    out = sw.a3_reading(*_a3_rows(**kwargs))["combined"]
    assert out["label"] == label and out["judged"]
    solved = min(24 - kwargs.get("crashed", 0), kwargs.get("carried_solved", 24))
    assert out["solved_by_problem"] == {str(i): solved for i in range(7, 11)}


def test_crashed_seeds_fail_learning_only_when_they_could_not_have_reached_the_share():
    short = sw.a3_reading(*_a3_rows(crashed=4, carried_solved=16))["combined"]
    assert short["learning_holds"] is False and short["retention_holds"] is None
    open_ = sw.a3_reading(*_a3_rows(crashed=4))["combined"]
    assert open_["learning_holds"] is None and open_["crashed"] == 4


def test_the_amendment_3_reading_refuses_a_block_with_a_seed_missing():
    with pytest.raises(ValueError, match="claimed seeds"):
        sw.a3_reading(*_a3_rows(drop=5))
    fresh, carried, seeds = _a3_rows()
    with pytest.raises(ValueError, match="claimed seeds"):
        sw.a3_reading([r for r in fresh if (r["seed"], r["index"]) != (3, 8)], carried, seeds)


def test_an_unread_cell_that_lost_items_says_so():
    out = sw.a3_reading(*_a3_rows(lost=1, fresh_solved=20))["combined"]
    assert out["label"] == "UNREAD" and out["retention_holds"] is False
    assert out["sentence_must_state"] == ["items of earlier solved problems were lost"]


def test_amendment_3_lists_each_unsolved_sitting_beside_its_fresh_twin():
    out = sw.a3_reading(*_a3_rows(carried_solved=22))["combined"]
    assert len(out["unsolved"]) == 2 * 4 and out["unsolved"][0]["fresh_cost"] == 8
    assert out["no_conflict_shown"] is None  # no protect.full rows in this fixture


def test_amendment_3_rows_cover_the_judged_and_reported_cells(tmp_path):
    fresh = sw.a3_fresh(SEED, 0, forms=FORMS4, later=2)
    assert {r["cell"] for r in fresh} == set(sw.CELLS_A3) - {sw.PLANT}
    assert {(r["index"], r["form"]) for r in fresh} == {(2, "p2"), (3, "same")}
    with pytest.raises(FileNotFoundError, match="fresh rows are filed"):
        sw.a3_carried(tmp_path / "none", SEED, 0, forms=FORMS4)
    filed = tmp_path / "fresh.jsonl"
    filed.write_text("{}\n", encoding="utf-8")
    rows = sw.a3_carried(filed, SEED, 0, forms=FORMS4)
    plant = [r for r in rows if r["cell"] == sw.PLANT and r["arm"] == "carried"]
    assert {r["form"] for r in plant} == {"same"} and {r["cell"] for r in rows} == set(sw.CELLS_A3)


def test_any_error_in_a_carried_stream_files_a_crashed_summary(monkeypatch):
    sit, calls = sw.gd.sit, []

    def failing(*args, **kwargs):
        calls.append(1)
        if len(calls) == 2:
            raise RuntimeError("not an overflow")
        return sit(*args, **kwargs)

    monkeypatch.setattr(sw.gd, "sit", failing)
    rows, summary = sw.carried_rows(SEED, 0, "A", "a", n=3)
    assert rows == [] and summary["crashed"] == "RuntimeError at problem 1"


def test_a_cell_whose_every_seed_crashed_reads_unread():
    out = sw.a3_reading(*_a3_rows(crashed=24))["combined"]
    assert out["label"] == "UNREAD" and out["crashed"] == 24


def test_an_error_outside_a_sitting_also_files_a_crashed_summary(monkeypatch, tmp_path):
    filed = tmp_path / "fresh.jsonl"
    filed.write_text("{}\n", encoding="utf-8")
    monkeypatch.setattr(sw, "carried_rows", lambda *a, **k: 1 / 0)
    rows = sw.a3_carried(filed, SEED, 0, forms=FORMS4)
    assert len(rows) == len(sw.CELLS_A3)
    assert all(r["crashed"] == "ZeroDivisionError outside a sitting" for r in rows)


# ---- amendment 4: reused words (stream B), the scale reading ----


@pytest.mark.parametrize(
    ("slope", "contrast", "capped", "label"),
    [
        ((2.0, 0.5), (16.0, 4.0), 0, "COST GROWS WITH WHAT IS HELD"),
        ((2.0, 0.5), (16.0, 4.0), 3, "COST GROWS WITH WHAT IS HELD"),  # a lower bound still grows
        ((2.0, 0.5), (1.0, 4.0), 0, "NOT RESOLVED"),  # the contrast is not wholly above zero
        ((0.0, 0.2), (0.5, 1.0), 0, "FLAT"),
        ((0.0, 0.2), (0.5, 1.0), 1, "NOT RESOLVED"),  # a capped carried sitting: no upper limit
        ((0.0, 0.2), (3.0, 2.0), 0, "NOT RESOLVED"),  # the contrast reaches one pass
        ((0.2, 0.2), (0.5, 1.0), 0, "NOT RESOLVED"),  # 0.4 is not below 0.33
    ],
)
def test_the_scale_label_comes_from_the_slope_and_the_contrast_can_only_veto(
    slope, contrast, capped, label
):
    assert sw.scale_label(*slope, *contrast, capped) == label


def _a4_rows(excess=lambda i: 2.0 * i, drop=None):
    fresh, carried = [], []
    for seed in range(24):
        for index in range(17):
            base = {"seed": seed, "stream": "B", "index": index, "cell": "combined"}
            fresh.append({**base, "arm": "fresh", "cost": 8, "solved": True})
            if (seed, index) == drop:
                continue
            cost = 8 + excess(index) + (seed % 2)
            carried.append(
                {**base, "arm": "carried", "cost": cost, "solved": True, "lost_end": 0}
                | {"right_then": 4, "filler_weight": {"GREET": 1.0}}
            )
            carried.append({**base, "arm": "carried", "cell": sw.PLANT, "cost": 8}
                           | {"solved": True, "lost_end": 1})  # fmt: skip
        carried.append({"arm": "summary", "seed": seed, "stream": "B", "cell": "combined",
                        "worst_epoch_loss_solved": 0})  # fmt: skip
    return fresh, carried, range(24)


def test_the_scale_reading_is_the_mean_per_seed_slope_on_problems_1_to_12():
    scale = sw.a4_reading(*_a4_rows())["combined"]["scale"]
    assert scale["slope"] == pytest.approx(2.0) and scale["label"] == "COST GROWS WITH WHAT IS HELD"
    assert scale["contrast_late_minus_early"] == pytest.approx(16.0)
    assert (scale["capped_carried"], scale["capped_fresh"]) == (0, 0)
    flat = sw.a4_reading(*_a4_rows(excess=lambda i: 3.0))["combined"]
    assert flat["scale"]["label"] == "FLAT" and flat["label"] == "ACCEPTED" and flat["judged"]


def test_the_amendment_4_reading_refuses_a_missing_sitting():
    with pytest.raises(ValueError, match="claimed seeds"):
        sw.a4_reading(*_a4_rows(drop=(3, 5)))


def test_amendment_4_rows_are_stream_b_with_the_later_problems_in_their_forms(tmp_path):
    fresh = sw.a4_fresh(SEED, 0, forms=FORMS4)
    assert {r["stream"] for r in fresh} == {"B"}
    assert {r["cell"] for r in fresh} == set(sw.CELLS_A4) - {sw.PLANT}
    assert [r["form"] for r in fresh if r["cell"] == "combined"] == FORMS4
    filed = tmp_path / "fresh.jsonl"
    filed.write_text("{}\n", encoding="utf-8")
    rows = sw.a4_carried(filed, SEED, 0, forms=FORMS4)
    assert {r["cell"] for r in rows} == set(sw.CELLS_A4) and {r["stream"] for r in rows} == {"B"}


def test_a_capped_fresh_sitting_makes_the_scale_reading_not_resolved():
    assert sw.scale_label(2.0, 0.5, 16.0, 4.0, 0, capped_fresh=1) == "NOT RESOLVED"
    assert sw.scale_label(0.0, 0.2, 0.5, 1.0, 0, capped_fresh=1) == "NOT RESOLVED"


def test_a_capped_carried_sitting_on_the_early_problems_makes_grows_unsafe():
    assert sw.scale_label(2.0, 0.5, 16.0, 4.0, 1, capped_carried_early=1) == "NOT RESOLVED"
    assert sw.scale_label(2.0, 0.5, 16.0, 4.0, 1) == "COST GROWS WITH WHAT IS HELD"  # a late cap


def test_the_scale_reading_counts_early_caps_and_fresh_caps_from_the_rows():
    fresh, carried, seeds = _a4_rows()
    for r in carried:
        if r["cell"] == "combined" and r.get("index") == 2 and r["seed"] == 0:
            r["solved"] = False
    early = sw.scale_reading(fresh, carried, seeds)
    assert (early["capped_carried"], early["capped_carried_early"]) == (1, 1)
    assert early["label"] == "NOT RESOLVED"
    fresh, carried, seeds = _a4_rows()
    next(r for r in fresh if r["index"] == 11)["solved"] = False
    late = sw.scale_reading(fresh, carried, seeds)
    assert late["capped_fresh"] == 1 and late["label"] == "NOT RESOLVED"


# ---- amendment 5, Part 1(a): the extra-units fixture look ----------------------------------------


def test_extra_units_k_is_the_engine_batch_size_read_from_code():
    from snn_data_lake.growth.column_batch import K_PRIMARY, batch_size

    assert sw.EXTRA_ARM == "BATCH9" and sw.EXTRA_K == batch_size("BATCH9", K_PRIMARY) == 9
    assert sw.EXTRA_AT == 4  # the chosen problem, fixed in the criteria before the look


def test_the_silence_rule_refuses_a_unit_that_fires_on_a_held_or_filler_only_text():
    from snn_data_lake.growth.grown_code import GrownUnit

    learner = sw.build(7, "combined")
    loud = GrownUnit(0, (5.0,) * learner.n_in, 0.01, 12, 1, (0.0,) * len(learner.responses))
    mute = GrownUnit(1, (0.0,) * learner.n_in, 1.0, 12, 1, (0.0,) * len(learner.responses))
    kept, refused = sw.silent_units(learner, [loud, mute], ["hello there"])
    assert [u.unit_id for u in kept] == [1] and refused == 1
    kept, refused = sw.silent_units(learner, [loud], [])  # filler-only text is always checked
    assert kept == [] and refused == 1


def test_extra_units_are_admitted_through_the_one_problem_port_and_sham_holds_outputs():
    pid = sw.stream_ids("B", 0)[0]
    for hold in (False, True):
        learner = sw.build(7, "combined")
        out = sw.add_extra_units(learner, pid, 7, hold_outputs=hold, held_texts=[])
        assert out["admitted"] + out["refused"] == sw.EXTRA_K
        context = learner._g9_context
        assert context["problem_id"] == pid and len(context["units"]) == out["admitted"]
        assert all(row == [not hold] * len(learner.responses) for row in context["out_eligible"])


def test_the_extra_units_reading_follows_the_criteria_order():
    def row(seed, sitting, cost, admitted=9, refused=0):
        return {"seed": seed, "sitting": sitting, "cost": cost, "solved": cost < 320,
                "admitted": admitted, "refused": refused}  # fmt: skip

    def rows(extra7, extra8900, adm=9):
        return [row(7, "plain", 80), row(8900, "plain", 80),
                row(7, "extra", extra7, adm, 9 - adm), row(8900, "extra", extra8900, adm, 9 - adm),
                row(7, "sham", 80, adm, 9 - adm), row(8900, "sham", 80, adm, 9 - adm)]  # fmt: skip

    assert sw.extra_units_reading(rows(80, 80, adm=0))["label"] == (
        "capacity could not be added under the silence rule on reused words"
    )
    assert sw.extra_units_reading(rows(77, 79))["label"] == "NO MOVEMENT"  # 1-3 lower is noise
    assert sw.extra_units_reading(rows(76, 90))["label"] == "MOVED"  # 4 lower on one seed
    capped = rows(80, 80)
    capped[0].update(cost=320, solved=False)  # plain capped counts as 320; extra at 80 is 240 lower
    assert sw.extra_units_reading(capped)["label"] == "MOVED"
    one_refused = rows(76, 90)
    one_refused[2].update(admitted=0, refused=9)  # a seed with every unit refused is not lower
    assert sw.extra_units_reading(one_refused)["label"] == "NO MOVEMENT"
    assert sw.extra_units_reading(rows(76, 90))["per_seed"][7]["extra_minus_plain"] == -4


def test_carried_rows_runs_the_before_sit_hook_and_keeps_its_fields():
    seen = []

    def hook(learner, i, pid, solved):
        seen.append((i, list(solved)))
        return {"hooked": i}

    rows, summary = sw.carried_rows(7, 0, "B", "combined", n=2, before_sit=hook)
    assert [r["hooked"] for r in rows] == [0, 1] and seen[0] == (0, [])
    assert "crashed" not in summary


def test_the_spike_count_reading_follows_addendum_1():
    def seed(spiking, moved):
        return {
            "admitted": 3,
            "spiking_units": spiking,
            "moved_units": moved,
            "sham_outs_zero": True,
        }

    read = sw.spike_count_reading
    assert read({7: seed(0, 0), 8900: seed(0, 0)})["outcome"] == "i"
    assert read({7: seed(0, 0), 8900: seed(0, 0)})["record"].startswith("COULD NOT BE ADDED")
    assert read({7: seed(2, 0), 8900: seed(1, 0)})["outcome"] == "ii"
    assert read({7: seed(2, 1), 8900: seed(1, 1)})["outcome"] == "iii"
    assert read({7: seed(0, 0), 8900: seed(1, 1)})["outcome"] == "iv"
    bad = seed(2, 1)
    bad["sham_outs_zero"] = False
    refused = read({7: bad, 8900: seed(2, 1)})
    assert refused["outcome"] == "ii-b" and "REFUSED" in refused["record"]


def test_the_spike_count_reports_each_admitted_unit():
    out = sw.extra_units_spikes(7, 0)
    assert out["admitted"] == len(out["per_unit"]) and out["sham_outs_zero"] is True
    assert out["out_dtype"] in ([], ["float"])
    assert out["spiking_units"] == sum(u["spikes_on"] > 0 for u in out["per_unit"])
    assert out["moved_units"] == sum(u["out_change"] > 0 for u in out["per_unit"])
    assert all(0 <= u["spikes_on"] <= out["teach_texts"] for u in out["per_unit"])


# ---- amendment 5, Part 2(a): the certificate-only screen ---------------------------------------


def test_the_certificate_reads_none_of_combineds_protection():
    import inspect

    from snn_data_lake.growth import capacity_certificate

    source = inspect.getsource(capacity_certificate)
    assert not any(name in source for name in ("_fixture_held", "_fixture_active", "put_back"))
    assert "_g9_neuron_mask" in source  # the one protection it does read


def test_the_screen_budget_is_twice_fresh_in_whole_epochs():
    assert sw.screen_budget(10, 4) == 20 and sw.screen_budget(11, 4) == 24
    assert sw.screen_budget(1, 4) == 4  # at least one epoch
    assert sw.screen_budget(200, 4) == sw.CAP


def test_a_screen_row_diagnoses_on_a_fork_and_leaves_the_learner_bit_identical():
    row = sw.screen_row(7, 0, 1)
    assert row["position"] == 1 and row["budget"] == sw.screen_budget(row["fresh_cost"], 4)
    if row["cost"] <= row["budget"]:
        assert row["kind"] is None
    else:
        assert row["kind"] in sw.KINDS and row["learner_unchanged"] is True
    assert row["mask_is_none"] is True


def test_the_screen_reading_follows_the_criteria():
    def r(seed, pos, kind, solved=True):
        return {"seed": seed, "position": pos, "kind": kind, "solved": solved, "cost": 80,
                "budget": 20, "mask_is_none": True}  # fmt: skip

    few = [r(7, 1, "UNRESOLVED"), r(7, 2, None), r(8900, 1, "SEPARABLE")]
    assert sw.screen_reading(few)["label"] == "NOT READABLE"
    none = [r(7, p, "SEPARABLE") for p in range(1, 5)]
    out = sw.screen_reading(none)
    assert out["label"] == "DOES NOT SAY CAPACITY"
    assert "invisible to the certificate" in out["sentence"]
    assert "cannot clear the protection either" in out["sentence"]
    visible = [dict(x, mask_is_none=False) for x in none]
    assert "incapacity, not cost" in sw.screen_reading(visible)["sentence"]
    slow = none + [r(8900, 3, "CAPACITY")]
    out = sw.screen_reading(slow)
    assert out["label"] == "SAYS CAPACITY" and out["capacity_solved_alone_share"] == 1.0
    assert "the certificate calls slowness capacity" in out["sentence"]
    mixed = slow + [r(8900, 4, "STATE+CAPACITY", solved=False)]
    out = sw.screen_reading(mixed)
    assert out["capacity_solved_alone_share"] == 0.5 and "slowness" not in out["sentence"]
    assert out["table"] == {"capacity": {"solved": 1, "unsolved": 1},
                            "other": {"solved": 4, "unsolved": 0}}  # fmt: skip


def test_held_margins_are_read_without_changing_the_learner():
    learner = sw.build(7, "combined")
    pid = sw.stream_ids("B", 0)[0]
    before = sw.learner_digest(learner)
    margins = sw.held_margins(learner, [(pid, "same")])
    assert len(margins) == len(pg.items(pid)) and sw.learner_digest(learner) == before
    right = sw.right(learner, pid)
    assert [m > 0 for m in margins] == right  # a positive margin is a right answer (no ties here)


# ---- the certificate sees the protection (criteria r1, PR 28 929c173) --------------------------


def test_a_protected_row_holds_the_held_and_always_idle_lines_on_the_fork():
    row = sw.protected_row(7, 0, 1)
    assert row["position"] == 1 and row["learner_unchanged"] in (True, None)
    if row["kind"] is not None:
        assert row["unprotected_kind"] in sw.KINDS
        assert row["held_lines"] + row["free_lines"] == 52 and row["held_lines"] > 0
        assert row["verdict"] in ("SEPARABLE", "NOT SEPARABLE", "NO SEPARATOR FOUND")
        assert "lam_b" in row and "residual" in row  # form Z: written on every proof row


def test_the_protected_reading_follows_the_criteria():
    def r(seed, pos, verdict, unprotected="SEPARABLE", same=True):
        return {"seed": seed, "position": pos, "verdict": verdict, "kind": "x",
                "unprotected_kind": unprotected, "learner_unchanged": same}  # fmt: skip

    screen = [
        {"seed": s, "position": p, "kind": "SEPARABLE"} for s in (7, 8900) for p in range(1, 13)
    ]
    sep = [r(s, p, "SEPARABLE") for s in (7, 8900) for p in range(1, 13)]
    assert sw.protected_reading(sep, screen)["label"] == "SEPARABLE UNDER PROTECTION"
    proof = [r(s, p, "NOT SEPARABLE") for s in (7, 8900) for p in range(1, 13)]
    assert sw.protected_reading(proof, screen)["label"] == "NOT SEPARABLE UNDER PROTECTION"
    nsf = proof[:20] + [r(8900, p, "NO SEPARATOR FOUND") for p in range(9, 13)]
    assert sw.protected_reading(nsf, screen)["label"] == "NOT RESOLVED"
    bad = sep[:-1] + [r(8900, 12, "SEPARABLE", unprotected="UNRESOLVED")]
    assert sw.protected_reading(bad, screen)["label"] == "REFUSED"
    moved = sep[:-1] + [r(8900, 12, "SEPARABLE", same=False)]
    assert sw.protected_reading(moved, screen)["label"] == "REFUSED"


# ---- free-line step look (criteria r1, PR 28) ---------------------------------------------------


def test_every_pair_of_ratios_falls_in_exactly_one_step_label():
    grid = [0.0, 0.25, 0.5, 0.5000001, 1.0, 1.999999, 2.0, 3.0, float("inf")]
    for s in grid:
        for d in grid:
            assert sw.step_label(s, d) in sw.STEP_LABELS
    assert sw.step_label(0.5, 1.999) == "STEP" and sw.step_label(0.5, 2.0) == "BOTH"
    assert sw.step_label(0.51, 2.0) == "DISTANCE" and sw.step_label(0.51, 1.99) == "NEITHER"


def test_the_recorder_sees_exactly_zero_net_change_on_put_back_lines():
    learner = sw.build(7, "combined")
    learner._fixture_held |= {0, 1, 2}
    log = sw.record_deposits(learner)
    problem = pg.problem(sw.stream_ids("B", 0)[1])
    it = problem.items(7, "teach")[0]
    learner.learn_turn(pg.text(it), None, feedback=problem.label(7, it))
    assert log and all(r["pinned_net"] == 0.0 for r in log)
    assert any(
        r["asked_pinned"] > 0 for r in log
    )  # the rule asked for change there; put-back took it


def test_the_nearest_witness_distance_is_zero_when_the_start_already_reads_right():
    from snn_data_lake.growth import capacity_certificate as cc

    learner = sw._bare_fork(sw.build(7, "combined"))
    problem = pg.problem(sw.stream_ids("B", 0)[1])
    items = problem.items(7, "teach")
    texts, labels = [pg.text(it) for it in items], [problem.label(7, it) for it in items]
    learner._g9_line_mask = [i % 2 == 0 for i in range(learner.n_in)]
    sep = cc.separating_witness(learner, texts, labels)
    assert sep is not None
    for k, row in enumerate(sep.weights):
        learner.neurons[k].w = list(row)
    d = sw.nearest_witness(learner, texts, labels)
    assert d["distance"] <= 1e-9 and d["reader_accepts"]


def test_a_step_row_compares_carried_and_fresh_and_leaves_the_learner_alone():
    row = sw.step_row(7, 0, 1)
    assert row["checks_ok"] and row["label"] in sw.STEP_LABELS
    for arm in ("carried", "fresh"):
        a = row[arm]
        assert a["distance"] >= 0 and a["median_step"] >= 0 and a["pinned_net_max"] == 0.0
    assert row["step_lines"] in ("same lines", "twin median")
    assert row["predicted_cost_ratio"] > 0 and row["observed_cost_ratio"] > 0


def test_the_step_reading_follows_the_criteria():
    screen = [{"seed": 7, "position": p, "cost": 40} for p in range(24)]

    def rows(label, n, **kw):
        return [dict({"seed": 7, "position": p, "label": label if p < n else "NEITHER",
                      "checks_ok": True, "carried": {"cost": 40}, "predicted_cost_ratio": 3.0,
                      "observed_cost_ratio": 3.0}, **kw) for p in range(24)]  # fmt: skip

    assert sw.step_reading(rows("STEP", 21), screen)["label"] == "STEP SIZE IS THE CAUSE"
    assert sw.step_reading(rows("BOTH", 21), screen)["label"] == "STEP SIZE IS THE CAUSE"
    assert sw.step_reading(rows("STEP", 3), screen)["label"] == "STEP SIZE IS NOT THE CAUSE"
    assert sw.step_reading(rows("STEP", 10), screen)["label"] == "NOT RESOLVED"
    bad = rows("STEP", 24)
    bad[0]["checks_ok"] = False
    assert sw.step_reading(bad, screen)["label"] == "REFUSED"
    moved = rows("STEP", 24)
    moved[1]["carried"] = {"cost": 41}
    assert sw.step_reading(moved, screen)["label"] == "REFUSED"
    off = rows("STEP", 24, predicted_cost_ratio=7.0)
    assert sw.step_reading(off, screen)["model_warning"] is True
    assert sw.step_reading(rows("STEP", 24), screen)["model_warning"] is False


# ---- stabilizer attribution (criteria r1, PR 28) -------------------------------------------------


def _first_deposit():
    """A combined learner with its next deposit's arguments captured before it is made."""
    learner = sw.build(7, "combined")
    learner._fixture_held |= {0, 1, 2}
    problem = pg.problem(sw.stream_ids("B", 0)[1])
    it = problem.items(7, "teach")[0]
    seen = {}
    live = learner._deposit

    def grab(li, code, d):
        if "args" not in seen:
            seen["args"] = (li, list(code), d, sw._pinned_now(learner))
            seen["fork"] = sw._bare_fork(learner)
            seen["before"] = list(learner.neurons[li].w)
        return live(li, code, d)

    learner._deposit = grab
    learner.learn_turn(pg.text(it), None, feedback=problem.label(7, it))
    li = seen["args"][0]
    seen["live_net"] = [a - b for a, b in zip(learner.neurons[li].w, seen["before"], strict=True)]
    return seen


def test_the_full_replay_equals_the_live_deposit():
    seen = _first_deposit()
    li, code, d, pinned = seen["args"]
    full = sw.replay_deposit(seen["fork"], li, code, d, pinned)
    assert max(abs(a - b) for a, b in zip(full["net"], seen["live_net"], strict=True)) <= 1e-12
    assert full["pinned_net"] == 0.0


def test_with_every_post_part_off_net_equals_asked_on_free_lines():
    seen = _first_deposit()
    li, code, d, pinned = seen["args"]
    r = sw.replay_deposit(seen["fork"], li, code, d, pinned, off=("homeo", "intr", "ei", "cons"))
    free = [k for k in range(len(r["net"])) if k not in pinned]
    eps, w = (
        sys.float_info.epsilon,
        seen["fork"].neurons[li].w,
    )  # relative: w + d - w rounds at |w|, |d|
    assert all(
        abs(r["net"][k] - r["asked"][k]) <= 8 * eps * max(abs(w[k]), abs(r["asked"][k]))
        for k in free
    )


def test_intrinsic_plasticity_moves_no_weight_and_every_variant_keeps_put_back_lines():
    seen = _first_deposit()
    li, code, d, pinned = seen["args"]
    full = sw.replay_deposit(seen["fork"], li, code, d, pinned)
    assert sw.replay_deposit(seen["fork"], li, code, d, pinned, off=("intr",))["net"] == full["net"]
    for part in sw.PARTS:
        assert (
            sw.replay_deposit(seen["fork"], li, code, d, pinned, off=(part,))["pinned_net"] == 0.0
        )


def test_a_part_that_never_fires_keeps_exactly_one():
    seen = _first_deposit()
    li, code, d, pinned = seen["args"]
    fork = seen["fork"]
    fork.stack._homeo._target = [1e9] * len(fork.stack._homeo._target)
    full = sw.replay_deposit(fork, li, code, d, pinned)
    off = sw.replay_deposit(fork, li, code, d, pinned, off=("homeo",))
    assert not full["fired"]["homeo"] and off["net"] == full["net"]


def test_attribution_summaries_are_ratios_of_sums():
    def dep(p, asked, full, ei):
        v = {"FULL": {"asked": [asked, 0.0], "net": [full, 0.0]},
             "ei": {"asked": [asked, 0.0], "net": [ei, 0.0]}}  # fmt: skip
        return {"p": p, "variants": v, "fired": {}, "why": {}}

    deps = [
        dep(1, 1.0, 0.5, 1.0),
        dep(2, 3.0, 0.3, 0.6),
    ]  # fmt: skip
    s = sw.attribution_summary(deps, cost=2, lines=[0])
    assert s["loss"] == 4.0 - 0.8
    assert s["keep"]["ei"] == 0.8 / 1.6  # ratio of sums, not mean(0.5, 0.5)
    assert abs(s["post_share"]["ei"] - (1.6 - 0.8) / 3.2) < 1e-12
    deps[1]["variants"]["ei"]["net"] = [0.3, 0.0]
    assert sw.attribution_summary(deps, cost=2, lines=[0])["keep"]["ei"] == 0.8 / 1.3
    assert sw.attribution_summary(deps, cost=1, lines=[0])["deposits"] == 1  # window


def test_the_attribution_label_follows_the_criteria():
    assert sw.named_part({"ei": 0.5, "homeo": 0.9, "cons": 1.0}) == "ei"
    assert sw.named_part({"ei": 0.5, "homeo": 0.54, "cons": 1.0}) == "ei+homeo"
    assert sw.named_part({"ei": 0.85, "homeo": 0.9}) == "none single"
    rows = [{"named": "ei", "checks_ok": True} for _ in range(21)] + [
        {"named": "homeo", "checks_ok": True} for _ in range(3)
    ]
    assert sw.attribution_reading(rows)["label"] == "NAMED"
    rows = [{"named": "none single", "checks_ok": True} for _ in range(22)] + rows[:2]
    assert sw.attribution_reading(rows)["label"] == "INTERACTION"
    mixed = [{"named": n, "checks_ok": True} for n in ["ei"] * 12 + ["homeo"] * 12]
    assert sw.attribution_reading(mixed)["label"] == "NOT RESOLVED"
    bad = [dict(r) for r in mixed]
    bad[0]["checks_ok"] = False
    assert sw.attribution_reading(bad)["label"] == "REFUSED"


def test_an_attribution_row_checks_out_and_names_by_the_rule():
    row = sw.attribution_row(7, 0, 1)
    assert row["checks_ok"] and row["named"] == sw.named_part(row["keep_ratio"])
    for arm in ("carried", "fresh"):
        a = row[arm]
        assert a["pinned_net"] == 0.0 and a["live_gap"] <= 1e-12 and a["digests_ok"]
        for part, share in a["fired_share"].items():
            if share == 0.0 and part in a["keep"]:
                assert a["keep"][part] == 1.0  # never fired -> keeps exactly 1.0


# ---- cumulative part-off read (criteria r1, PR 28) ----------------------------------------------


def test_each_off_arm_skips_its_part_and_reset_matches_a_fresh_learner():
    for arm, part in (("ei.off", "_ei"), ("short.off", "_short"), ("cons.off", "_cons")):
        learner = sw.build(7, "combined")
        kept = getattr(learner.stack, part)
        snapshot = copy.deepcopy(vars(kept))
        sw.part_off_arm(learner, arm, seed=7)
        assert getattr(learner.stack, part) is None
        assert sw._digest_obj(vars(kept)) == sw._digest_obj(snapshot)
    learner = sw.build(7, "combined")
    for _ in range(3):
        learner.stack._ei.apply(0, [0.5] * 52, 3.0)
    assert sw._digest_obj(vars(learner.stack._ei)) != sw._digest_obj(
        vars(sw.build(7, "combined").stack._ei)
    )
    ei = learner.stack._ei
    sw.part_off_arm(learner, "ei.reset", seed=7)
    assert learner.stack._ei is ei  # changed in place, never replaced
    assert sw._digest_obj(vars(ei)) == sw._digest_obj(vars(sw.build(7, "combined").stack._ei))


def test_a_cumulative_row_reproduces_the_screen_and_starts_every_arm_alike():
    row = sw.cumulative_row(7, 0, 1, arms=("FULL", "ei.reset", "cons.off"))
    assert row["checks_ok"] and row["carried"]["FULL"]["cost"] == 36  # the screen's carried cost
    assert len({a["start_digest"] for a in row["carried"].values()}) == 1
    assert row["fresh"]["ei.reset"]["cost"] == row["fresh"]["FULL"]["cost"]
    assert all(a["pinned_net"] == 0.0 for side in ("carried", "fresh") for a in row[side].values())


def _crow(seed, pos, fresh, carried, fresh_arm=None, lost=0):
    arms = {"FULL": {"cost": carried, "lost_end": 0, "worst": 0}}
    farms = {"FULL": {"cost": fresh}}
    for a in sw.CUM_ARMS[1:]:
        arms[a] = {"cost": carried, "lost_end": 0, "worst": 0}
        farms[a] = {"cost": fresh}

    def put(a, c, f=None, lost=0):
        arms[a].update(cost=c, lost_end=lost)
        farms[a].update(cost=fresh if f is None else f)

    return {"seed": seed, "position": pos, "checks_ok": True, "carried": arms, "fresh": farms,
            "_set": put}  # fmt: skip


def _rows(n=24):
    return [_crow(7, p, 10, 80) for p in range(n)]


def test_the_cumulative_reading_follows_z2():
    rows = _rows()
    for r in rows:
        r["_set"]("cons.off", 15)
        r["_set"]("ei.off", 18)
    assert sw.cumulative_reading(rows)["label"] == "ROUTE ei.off"  # ei before cons
    for r in rows:
        r["_set"]("ei.reset", 19)
    assert sw.cumulative_reading(rows)["label"] == "ROUTE ei.reset"  # reset preferred
    rows = _rows()
    for r in rows:
        r["_set"]("short.off", 40)  # excess 70 -> 30: cut by more than half, not within 2x
    assert sw.cumulative_reading(rows)["label"] == "PARTIAL short.off"
    rows = _rows()
    for r in rows:
        r["_set"]("all3.off", 15)
    assert sw.cumulative_reading(rows)["label"] == "ROUTE all3.off"  # joint only when no single
    for r in rows:
        r["_set"]("short.off", 40)
    assert sw.cumulative_reading(rows)["label"] == "ROUTE all3.off"  # ROUTE read before PARTIAL
    rows = _rows()
    for r in rows:
        r["_set"]("ei.off", 15)
    rows[0]["_set"]("ei.off", 15, lost=1)  # one earlier item lost on one sitting
    assert sw.cumulative_reading(rows)["label"] == "NONE"
    rows = _rows()
    for r in rows:
        r["_set"](
            "ei.off", 15, f=4
        )  # the fresh twin speeds up as much: general, not carried-specific
    assert sw.cumulative_reading(rows)["label"] == "NONE"
    rows = _rows()
    rows[3]["checks_ok"] = False
    assert sw.cumulative_reading(rows)["label"] == "REFUSED"


def test_an_arm_that_slows_the_fresh_twin_counts_as_specific():
    rows = _rows()
    for r in rows:
        r["_set"]("ei.off", 15, f=30)  # fresh twin slowed (negative fresh cut)
    assert sw.cumulative_reading(rows)["label"] == "ROUTE ei.off"
    assert sw._cum_sitting(rows[0], "ei.off")[0]


def test_nothing_but_consolidation_own_step_computes_with_its_reference_weights():
    """Static: every site touching a Benna-Fusi cascade's `_prev`. Only `consolidate` computes with
    it (weights[k] - prev[k]); `_ensure`, `relax`, `adopt_structural` set it; the testbed's sites
    write it (put-back) or read it for digests and checks only."""
    import ast
    import pathlib

    root = pathlib.Path(sw.__file__).resolve().parents[1]
    sites = set()
    for path in root.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for fn in ast.walk(tree):
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for node in ast.walk(fn):
                if isinstance(node, ast.Attribute) and node.attr == "_prev":
                    v = node.value
                    cascade = (isinstance(v, ast.Name) and v.id == "cons") or (
                        isinstance(v, ast.Attribute) and v.attr == "_cons"
                    )
                    own = path.name == "plasticity_rule_stack.py" and isinstance(v, ast.Name)
                    if cascade or (own and v.id == "self"):
                        sites.add((path.name, fn.name))
    assert sites == {
        ("plasticity_rule_stack.py", "__init__"),
        ("plasticity_rule_stack.py", "_ensure"),
        ("plasticity_rule_stack.py", "consolidate"),
        ("plasticity_rule_stack.py", "relax"),
        ("plasticity_rule_stack.py", "adopt_structural"),
        ("g10_shared_weights.py", "put_back"),  # and its inner `kept`: the put-back write
        ("g10_shared_weights.py", "kept"),
        ("g10_shared_weights.py", "learner_digest"),  # read for the digest only
        ("g10_shared_weights.py", "replay_deposit"),  # the same put-back write on a fork
    }  # _part_state, _cum_arm, _prev_writes reach it by name or via obj (checks only)


def test_with_consolidation_off_it_takes_no_step_and_deposits_account_for_every_change():
    seen = {}

    def before(learner, j, _pid, _solved):
        if j == 1:
            seen["kept"] = sw.part_off_arm(learner, "cons.off", seed=7)["cons"]
            seen["calls"] = seen["kept"].calls
            seen["learner"], seen["start"] = learner, [list(n.w) for n in learner.neurons]
            seen["log"] = sw.record_deposits(learner)
        return {}

    sw.carried_rows(7, 0, "B", "combined", n=2, before_sit=before)
    assert seen["kept"].calls == seen["calls"]  # consolidation's step count over the sitting: 0
    w = [list(row) for row in seen["start"]]
    for r in seen["log"]:
        w[r["li"]] = [a + b for a, b in zip(w[r["li"]], r["net"], strict=True)]
    end = [n.w for n in seen["learner"].neurons]
    assert all(
        abs(a - b) <= 1e-12
        for row, e in zip(w, end, strict=True)
        for a, b in zip(row, e, strict=True)
    )


def test_ei_reset_changes_only_the_controller_state_fields():
    seen = {}

    def before(learner, j, _pid, _solved):
        if j == 1:
            st = learner.stack
            others = {
                p: sw._digest_obj(getattr(st, p))
                for p in ("_short", "_meta", "_homeo", "_intr", "_cons")
            }
            ei_before = {k: sw._digest_obj(v) for k, v in vars(st._ei).items()}
            w = [list(n.w) for n in learner.neurons]
            sw.part_off_arm(learner, "ei.reset", seed=7)
            changed = {k for k, v in vars(st._ei).items() if sw._digest_obj(v) != ei_before[k]}
            after = {p: sw._digest_obj(getattr(st, p)) for p in others}
            same_w = w == [list(n.w) for n in learner.neurons]
            seen.update(changed=changed, w_same=same_w, others_same=others == after)
        return {}

    sw.carried_rows(7, 0, "B", "combined", n=2, before_sit=before)
    assert seen["changed"] and seen["changed"] <= {"_ctrl", "_t"}  # the controller's state, by name
    assert seen["w_same"] and seen["others_same"]


# ---- held values recorded at the solve event (A+B fold after form Z, Dec 6) --------------------


def _flip_first_item(learner, pid, form):
    """A planted, minimal answer-changing post-solve step: raise one wrong label's weights on the
    first item's word lines until that item's answer changes. Test-only; no cell carries it."""
    it = pg.items(pid)[0]
    code = text_features(pg.text(it), learner.n_in)
    y = learner.responses.index(sw._label(pid, it, form))
    c = next(k for k in range(len(learner.neurons)) if k != y)
    lines = [k for k, x in enumerate(code) if x != 0]
    while learner.route_text(pg.text(it)) == learner.responses[y]:
        for k in lines:
            learner.neurons[c].w[k] += 1.0


def test_held_values_taken_at_solve_let_the_margin_bar_alone_catch_a_planted_post_solve_step():
    pids = sw.stream_ids("B", 0)
    hook = sw.held_watch(0)

    def planted(learner, i, pid, phase):
        hook.at_solve(learner, i, pid, phase)
        if phase == "solve" and i == 0:  # after the solve record, before hold: the post-solve step
            _flip_first_item(learner, pid, sw.A4_FORMS[0])  # first problem: no other held item

    _rows, summary = sw.carried_rows(
        11, 0, "B", "combined", forms=sw.A4_FORMS[:4], before_sit=hook, at_solve=planted
    )
    assert "crashed" not in summary
    st = hook.state
    assert (pids[0], 0) in st["held_at"] and (pids[0], 0) in st["answers_at_solve"]
    later = [r for r in st["reads"] if r["position"] > 0]
    assert later and max(r["margin_excess"] for r in later) > 0  # the margin bar, on its own
    (changed,) = st["hold_changed"]  # the answers-at-solve vs answers-at-hold check, too
    assert changed["position"] == 0 and changed["id"] == pids[0] and 0 in changed["items"]


def test_without_a_post_solve_step_answers_at_hold_equal_answers_at_solve():
    hook = sw.held_watch(0)
    sw.carried_rows(11, 0, "B", "combined", n=4, before_sit=hook, at_solve=hook.at_solve)
    st = hook.state
    assert st["answers_at_solve"] and st["hold_changed"] == []
    assert all(r["margin_excess"] < 0 for r in st["reads"] if r["held_items"])


# ---- row 3: P-R2 under the grow-when-slow trigger (criteria r3, PR 28 ab59171b) --------------


def test_frozen_drive_first_held_margins_equal_their_at_solve_values_exactly_under_combined():
    """2(b) condition e, pinned as a red before any P-R2 piece: a held item's margin changes by
    exactly 0.0 after it is held, across every later deposit under `combined`."""
    hook = sw.held_watch(0)
    sw.carried_rows(11, 0, "B", "combined", n=5, before_sit=hook, at_solve=hook.at_solve)
    reads = [r for r in hook.state["reads"] if r["held_items"]]
    assert reads and all(r["margin_excess"] == -r["save"] for r in reads)


def _row3_learner_at(i, arm_setup):
    """A combined learner at sitting i's start (seed 11, not a run seed), J, then `arm_setup`."""
    pids = sw.stream_ids("B", 0)[: len(sw.A4_FORMS)]
    form_of = dict(zip(pids, sw.A4_FORMS, strict=True))
    seen = {}

    def inner(learner, j, pid, solved):
        if j == i:
            sw.part_off_arm(learner, "ei+cons.off", 11)
            st = hook.state
            slack = {k: st["held_at"][k] - st["save_at"][k] for k in st["held_at"]}
            seen.update(learner=learner, pid=pid, solved=list(solved), slack=slack,
                        held=sw._held_list(learner, solved, form_of), form_of=form_of)  # fmt: skip
            arm_setup(seen)
            raise StopIteration
        return {}

    hook = sw.held_watch(0, inner)
    sw.carried_rows(11, 0, "B", "combined", n=i + 1, before_sit=hook, at_solve=hook.at_solve)
    return seen


def test_pr2_admission_halves_the_remaining_slack_and_refuses_inactive_units():
    def setup(seen):
        before = dict(seen["slack"])
        seen["report"], seen["budget"] = sw.pr2_admit(
            seen["learner"], seen["pid"], 11, seen["held"], seen["slack"], hold_outputs=False
        )
        seen["before"] = before

    seen = _row3_learner_at(3, setup)
    report, budget = seen["report"], seen["budget"]
    assert report["active"] + sum(report["refused"].values()) == sw.EXTRA_K
    spent = {}
    for b in budget.values():
        for h, _phi, _y, allot in b["items"]:
            spent[h] = spent.get(h, 0.0) + allot
    for (
        h,
        s,
    ) in (
        spent.items()
    ):  # never more than the slack, and each admission at most half of what remained
        assert s <= seen["before"][h] and seen["slack"][h] > 0
        assert abs(seen["slack"][h] - (seen["before"][h] - s)) <= 1e-12 * seen["before"][h]


def test_pr2_clip_keeps_held_answers_under_a_planted_worst_case_sign_set():
    """2(b) condition d: every budgeted unit pushed against one held item, both sides (competitor
    raised, answer lowered); the clip keeps that item's margin above its save margin and answer.
    """
    from dataclasses import replace

    from snn_data_lake.readout.posed_problem import unit_rows, units_from_rows

    def setup(seen):
        learner = seen["learner"]
        _report, budget = sw.pr2_admit(
            learner, seen["pid"], 11, seen["held"], seen["slack"], hold_outputs=False
        )
        target = next((h for b in budget.values() for h, *_ in b["items"]), None)
        seen["target"] = target
        if target is None:
            return
        ctx, n = learner._g9_context, len(learner.responses)
        y = next(y for b in budget.values() for h, _p, y, _a in b["items"] if h == target)
        bad = []
        for u in units_from_rows(ctx["units"], n):
            out = [0.0] * n
            if u.sign > 0:
                out[(y + 1) % n] = 50.0  # raise a competitor
            else:
                out[y] = -50.0  # lower the answer
            bad.append(replace(u, out=tuple(out)))
        ctx["units"] = unit_rows(bad)
        sw.pr2_clip(learner, budget)
        p, j = target
        m, _ = sw._margins_by_item(learner, [(p, seen["form_of"][p])])
        seen["margin"] = m[target]
        seen["answer"] = learner.route_text(pg.text(pg.items(p)[j]))
        seen["truth"] = sw._label(p, pg.items(p)[j], seen["form_of"][p])

    seen = _row3_learner_at(3, setup)
    assert (
        seen["target"] is not None
    )  # some admitted unit fires on a held item (else the red is empty)
    assert seen["margin"] > 0 and seen["answer"] == seen["truth"]


def test_pc_units_each_fire_on_exactly_their_wrong_item():
    """Silent on the problem's other items, every held text and background-only (filler) text."""

    def setup(seen):
        learner, pid = seen["learner"], seen["pid"]
        held_texts = [pg.text(it) for p in seen["solved"] for it in pg.items(p)]
        units, info = sw.pc_units(learner, pid, seen["form_of"][pid], 11, held_texts)
        seen.update(units=units, info=info, held_texts=held_texts)

    seen = _row3_learner_at(3, setup)
    units, info, learner = seen["units"], seen["info"], seen["learner"]
    assert units is not None and info["units"] == info["wrong"] > 0
    texts = [t for t, _ in sw._problem_texts(seen["pid"], seen["form_of"][seen["pid"]], 11)]
    for unit, target, _y in units:
        for t in texts + seen["held_texts"] + [""]:
            code = list(learner.encode(text_features(t, learner.n_in)))
            assert (sw.latency(unit, code, learner.tau) is not None) == (t == target)


def test_planted_pc1_outputs_make_every_target_right_and_touch_no_held_answer():
    def setup(seen):
        learner, pid = seen["learner"], seen["pid"]
        held_texts = [pg.text(it) for p in seen["solved"] for it in pg.items(p)]
        units, _ = sw.pc_units(learner, pid, seen["form_of"][pid], 11, held_texts)
        before = {t: learner.route_text(t) for t in held_texts}
        seen["installed"], _budget = sw.install_pc(
            learner, pid, 11, units, seen["held"], seen["slack"], planted=True
        )
        seen["right"] = all(learner.route_text(t) == learner.responses[y] for _u, t, y in units)
        seen["held_same"] = before == {t: learner.route_text(t) for t in held_texts}

    seen = _row3_learner_at(3, setup)
    assert seen["installed"]["installed"] and seen["right"] and seen["held_same"]


def test_the_row3_reading_follows_the_criteria():
    def arm(cost, lost=0, active=3, floor=1.0, installed=True, sham_zero=True):
        return {"cost": cost, "lost_end": lost, "worst": 0, "hold_changed": [],
                "margin_floor": floor, "report": {"active": active}, "installed": installed,
                "units": [{"w_in_moved": False}], "sham_outs_zero": sham_zero}  # fmt: skip

    def row(pos, xcost=40, pc_cost=30, active=3, lost=0):
        return {"seed": 7, "position": pos, "arms": {
            "FULL": arm(60), "J": arm(50), "J+X": arm(xcost, lost=lost, active=active),
            "J+S": arm(50), "J+O": arm(45), "PC1": arm(pc_cost), "PC2": arm(48)}}  # fmt: skip

    carried = {"FULL": {"cost": 60}, "ei+cons.off": {"cost": 50}}
    cum = [{"seed": 7, "position": p, "carried": carried} for p in range(24)]
    r = sw.row3_reading([row(p) for p in range(24)], cum)
    assert r["label"] == sw.STREAM_OWED and r["one_sitting_count_meets_share"]
    assert r["mechanism"] == "P-R2 under the grow-when-slow trigger"
    assert sw.row3_reading([row(p, pc_cost=55) for p in range(24)], cum)["label"] == "REFUSED"
    r = sw.row3_reading([row(p, lost=1 if p == 0 else 0) for p in range(24)], cum)
    assert r["label"] == "HARMS RETENTION"
    r = sw.row3_reading([row(p, active=0 if p < 4 else 3) for p in range(24)], cum)
    assert r["label"] == "COULD NOT ADD USABLE UNITS"
    r = sw.row3_reading([row(p, xcost=58) for p in range(24)], cum)
    assert r["label"] == sw.STREAM_OWED and not r["one_sitting_count_meets_share"]
    bad = [dict(row(0), arms=dict(row(0)["arms"], J=arm(49)))] + [row(p) for p in range(1, 24)]
    assert sw.row3_reading(bad, cum)["label"] == "REFUSED"


def test_row3_reading_refuses_when_the_bound_is_too_tight_for_the_control_and_prints_n_beside_k():
    def arm(cost, why=None, wrong=2):
        return {"cost": cost, "lost_end": 0, "worst": 0, "hold_changed": [], "margin_floor": 1.0,
                "report": {"active": 3}, "installed": why is None, "why": why, "wrong": wrong,
                "units": [{"w_in_moved": False}], "sham_outs_zero": True}  # fmt: skip

    def row(pos, why=None, wrong=2):
        return {"seed": 7, "position": pos, "arms": {
            "FULL": arm(60), "J": arm(50), "J+X": arm(40), "J+S": arm(50), "J+O": arm(45),
            "PC1": arm(30, why=why, wrong=wrong), "PC2": arm(48)}}  # fmt: skip

    carried = {"FULL": {"cost": 60}, "ei+cons.off": {"cost": 50}}
    cum = [{"seed": 7, "position": p, "carried": carried} for p in range(24)]
    rows = [row(0, why="bound too tight for the control")] + [row(p) for p in range(1, 24)]
    assert sw.row3_reading(rows, cum)["label"] == "REFUSED"
    r = sw.row3_reading([row(p, wrong=12 if p == 3 else 2) for p in range(24)], cum)
    assert r["k"] == sw.EXTRA_K and r["pc_units_by_sitting"]["7/3"] == 12
    assert r["control_exceeds_k"] == ["7/3"]


# --- direct admission on the instrument's own learner (A+B, 2026-12-06):
# parity, same code, carry, scope


def _old_port_admit(learner, pid, units, hold_outputs):
    """The one-problem port path the one-sitting read ran on (ArmLearner._install via its admit)."""
    from snn_data_lake.instruments import growth_campaign as gc

    arm = gc.ArmLearner(
        learner, pg.problem(pid), 11, hold_outputs=hold_outputs, allowed_block=(11, 12)
    )
    sw._admit(learner, arm, pid, units)
    return arm


def _source_units(learner, pid):
    from snn_data_lake.growth.capacity_certificate import _detached_copy
    from snn_data_lake.instruments import growth_campaign as gc

    fork = _detached_copy(learner)
    fork._g9_context = None
    arm = gc.ArmLearner(fork, pg.problem(pid), 11, allowed_block=(11, 12))
    units, _ = gc.targeted_source(arm)(sw.EXTRA_K)
    return units


def _state(learner):
    import json

    return json.dumps(
        {"ctx": learner._g9_context, "w": [list(n.w) for n in learner.neurons]}, sort_keys=True
    )


def test_direct_admission_equals_the_port_path_on_a_single_problem_and_teaches_alike():
    """Two runs of the same stream (a detached copy shares the put-back closures, so no in-run
    twin): one admits through ArmLearner's port, one directly; state at admission and after six
    epochs agree."""
    from snn_data_lake.instruments import growth_campaign as gc

    def run(direct):
        def setup(seen):
            learner, pid = seen["learner"], seen["pid"]
            units = _source_units(learner, pid)
            seen["n_units"] = len(units)
            if direct:
                arm = gc.ArmLearner(learner, pg.problem(pid), 11, allowed_block=(11, 12))
                sw.direct_admit(learner, pid, units, hold_outputs=False)
            else:
                arm = _old_port_admit(learner, pid, units, False)
            seen["at_admit"] = _state(learner)
            seen["solved"] = arm.attempt(6, stop_early=False)
            seen["reads"] = arm.attempts[-1]["reads"]
            seen["after"] = _state(learner)

        return _row3_learner_at(3, setup)

    old, new = run(False), run(True)
    assert old["n_units"] and old["at_admit"] == new["at_admit"]
    assert (old["solved"], old["reads"], old["after"]) == (
        new["solved"],
        new["reads"],
        new["after"],
    )


def test_direct_admission_runs_the_same_admission_append_and_clip_code():
    import inspect

    from snn_data_lake.growth import grown_code, growth_loop

    src = inspect.getsource(sw.direct_admit)
    assert "make_admission(" in src or "_admission(" in src
    assert "admit_rows(" in src and "def admit_rows" not in src
    assert "pr2_clip(" in inspect.getsource(sw._install_clip)
    calls = {"make": 0, "rows": 0}
    real_make, real_rows = growth_loop.make_admission, grown_code.admit_rows

    def make(*a, **k):
        calls["make"] += 1
        return real_make(*a, **k)

    def rows(*a, **k):
        calls["rows"] += 1
        return real_rows(*a, **k)

    def setup(seen):
        growth_loop.make_admission, grown_code.admit_rows = make, rows
        try:
            units = _source_units(seen["learner"], seen["pid"])
            sw.direct_admit(seen["learner"], seen["pid"], units, hold_outputs=False)
        finally:
            growth_loop.make_admission, grown_code.admit_rows = real_make, real_rows

    _row3_learner_at(3, setup)
    assert calls == {"make": 1, "rows": 1}


def test_direct_admission_carries_earlier_units_bit_identical_and_outputs_stay_in_the_clip():
    from snn_data_lake.readout.posed_problem import units_from_rows

    def setup(seen):
        learner, pids = seen["learner"], sw.stream_ids("B", 0)
        first, second = pids[3], pids[4]
        n = len(learner.responses)
        _r, b1 = sw.pr2_admit(learner, first, 11, seen["held"], seen["slack"], hold_outputs=False)
        kept1 = units_from_rows(learner._g9_context["units"], n)
        seen["kept1"] = len(kept1)
        _r, b2 = sw.pr2_admit(learner, second, 11, seen["held"], seen["slack"], hold_outputs=False)
        ids2 = {u.unit_id for u in units_from_rows(learner._g9_context["units"], n)}
        seen["carried"] = {u.unit_id for u in kept1} <= ids2 and len(ids2) > len(kept1)
        from snn_data_lake.instruments import growth_campaign as gc

        arm = gc.ArmLearner.__new__(gc.ArmLearner)  # teach the second problem without a port reset
        arm.learner, arm.problem, arm.seed = learner, pg.problem(second), 11
        arm.reader = tp.Reader(learner)
        arm._schedule = arm.problem.teach_epochs(11, 4)
        for _ in range(4):
            for episode in next(arm._schedule):
                arm.reader.teach(episode, episode[-1].label)
        now = {u.unit_id: u for u in units_from_rows(learner._g9_context["units"], n)}
        seen["frozen"] = all(
            (u.w_in, u.threshold, u.window, u.sign, u.active)
            == (now[u.unit_id].w_in, now[u.unit_id].threshold, now[u.unit_id].window,
                now[u.unit_id].sign, now[u.unit_id].active)
            for u in kept1
        )  # fmt: skip
        at = {uid: (0.0,) * n for uid in now}
        seen["worst"] = max(
            (r["worst_harm_over_bound"] for r in sw.pr2_unit_report(learner, {**b1, **b2}, at)),
            default=0.0,
        )
        seen["moved"] = any(now[u.unit_id].out != u.out for u in kept1)

    seen = _row3_learner_at(3, setup)
    assert seen["kept1"] and seen["carried"]
    assert seen["frozen"] and seen["worst"] <= sw.HARM_TOL


def test_direct_admission_refuses_a_learner_the_instrument_did_not_build():
    learner = tp.canonical_incumbent(11, lr=sw.RATE)
    with pytest.raises(ValueError, match="testbed instrument's own learner"):
        sw.direct_admit(learner, sw.stream_ids("B", 0)[0], (), hold_outputs=False)


def test_row3_reading_refuses_a_clip_overshoot_past_eight_ulps_and_accepts_rounding():
    """A+B: the observed 1.0000000000000004 (two ulps) is rounding; the tolerance is stated as
    1 + 8 eps, so a real overshoot still fails."""

    def arm(cost, worst=1.0):
        return {"cost": cost, "lost_end": 0, "worst": 0, "hold_changed": [], "margin_floor": 1.0,
                "report": {"active": 3}, "installed": True, "wrong": 2, "sham_outs_zero": True,
                "units": [{"w_in_moved": False, "worst_harm_over_bound": worst}]}  # fmt: skip

    def row(pos, worst=1.0):
        return {"seed": 7, "position": pos, "arms": {
            "FULL": arm(60), "J": arm(50), "J+X": arm(40, worst), "J+S": arm(50), "J+O": arm(45),
            "PC1": arm(30), "PC2": arm(48)}}  # fmt: skip

    carried = {"FULL": {"cost": 60}, "ei+cons.off": {"cost": 50}}
    cum = [{"seed": 7, "position": p, "carried": carried} for p in range(24)]
    assert sw.HARM_TOL == 1.0 + 8 * sys.float_info.epsilon
    ok = sw.row3_reading([row(p, 1.0000000000000004) for p in range(24)], cum)
    assert ok["label"] == sw.STREAM_OWED
    over = [row(0, 1.0 + 16 * sys.float_info.epsilon)] + [row(p) for p in range(1, 24)]
    r = sw.row3_reading(over, cum)
    assert r["label"] == "REFUSED" and "clip overshoot" in str(r["why"])
