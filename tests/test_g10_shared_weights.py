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
        ("g10_shared_weights.py", "_defer_consolidation"),  # row 2: saves and restores F's
        ("g10_shared_weights.py", "deferred"),  # reference weights around the step, no arithmetic
        (
            "g10_shared_weights.py",
            "state",
        ),  # form Z: a digest of the state around the solve occasion
        ("g10_shared_weights.py", "step"),  # form Z (iii): saves and restores the non-F lines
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


# ---- row 2 (LIMITED) forward retention read (criteria r1, PR 28) --------------------------------


def _row2_mid_sitting():
    """A row2 learner partway into sitting 1, deferral armed. Seed 11: not a run seed."""
    seen = {}

    def before(learner, j, _pid, _solved):
        if j == 1:
            seen["learner"] = learner
            raise StopIteration  # stop the stream here; the learner is mid-stream, deferral armed
        return {}

    sw.carried_rows(11, 0, "B", "row2", n=2, before_sit=sw.row2_before(11, 0, before))
    return seen["learner"]


def test_deferral_leaves_free_line_cascades_alone_and_consolidates_the_rest_as_built():
    learner = _row2_mid_sitting()
    cons, free = learner.stack._cons, sorted(learner._fixture_defer)
    assert free
    li = next(i for i, c in enumerate(cons._cas) if c is not None)
    weights = [w + 0.01 for w in learner.neurons[li].w]
    plain = copy.deepcopy(cons)
    vars(plain).pop("consolidate")
    ref = plain.consolidate(li, list(weights))
    cas_f = {k: sw._digest_obj(cons._cas[li][k]) for k in free}
    prev_f = {k: cons._prev[li][k] for k in free}
    out = cons.consolidate(li, list(weights))
    rest = [k for k in range(len(out)) if k not in free]
    assert all(out[k] == weights[k] for k in free)
    # the rest, byte for byte against a FULL step from the same state: weights, cascades, reference
    assert [out[k] for k in rest] == [ref[k] for k in rest]
    assert [sw._digest_obj(cons._cas[li][k]) for k in rest] == [
        sw._digest_obj(plain._cas[li][k]) for k in rest
    ]
    assert [cons._prev[li][k] for k in rest] == [plain._prev[li][k] for k in rest]
    assert {k: sw._digest_obj(cons._cas[li][k]) for k in free} == cas_f
    assert {k: cons._prev[li][k] for k in free} == prev_f


def test_the_commit_moves_no_weight_or_answer_and_only_free_line_cascades():
    learner = _row2_mid_sitting()
    cons, free = learner.stack._cons, sorted(learner._fixture_defer)
    w = [list(n.w) for n in learner.neurons]
    answers = [
        learner.route_text(pg.text(it)) for pid in sw.stream_ids("B", 0)[:2] for it in pg.items(pid)
    ]
    other = [
        [sw._digest_obj(c[k]) for k in range(len(c)) if k not in free] if c else None
        for c in cons._cas
    ]
    report = learner._fixture_commit(sw.stream_ids("B", 0)[1])
    assert report["weights_same"] and report["answers_same"]
    assert w == [list(n.w) for n in learner.neurons]
    assert answers == [
        learner.route_text(pg.text(it)) for pid in sw.stream_ids("B", 0)[:2] for it in pg.items(pid)
    ]
    assert other == [
        [sw._digest_obj(c[k]) for k in range(len(c)) if k not in free] if c else None
        for c in cons._cas
    ]
    assert not learner._fixture_defer


def test_the_row2_reading_follows_the_criteria():
    def seed_row(seed, lost=0, worst=0, margin_drop=0.0, rebase=0.0, commit_ok=True, full_ok=True):
        return {"seed": seed, "checks_ok": full_ok, "row2": {"lost_end": lost, "worst_epoch": worst,
                "worst_boundary": 0, "margin_breach": margin_drop, "rebase_move": rebase,
                "commits_ok": commit_ok},
                "full": {"lost_end": 0, "worst_epoch": 0, "worst_boundary": 0}}  # fmt: skip

    ok = [seed_row(7), seed_row(8900)]
    assert sw.row2_reading(ok)["label"] == "RETENTION HELD ON FIXTURES"
    assert (
        sw.row2_reading([seed_row(7, lost=1), seed_row(8900)])["label"] == "ROW 2 HARMS RETENTION"
    )
    assert (
        sw.row2_reading([seed_row(7, worst=1), seed_row(8900)])["label"] == "ROW 2 HARMS RETENTION"
    )
    assert (
        sw.row2_reading([seed_row(7, margin_drop=1.0), seed_row(8900)])["label"]
        == "ROW 2 HARMS RETENTION"
    )
    r = sw.row2_reading([seed_row(7, rebase=1.0), seed_row(8900)])
    assert r["label"] == "ROW 2 HARMS RETENTION" and r["half"] == "E/I"
    assert (
        sw.row2_reading([seed_row(7, commit_ok=False), seed_row(8900)])["label"]
        == "ROW 2 HARMS RETENTION"
    )
    assert sw.row2_reading([seed_row(7, full_ok=False), seed_row(8900)])["label"] == "REFUSED"


def test_held_margins_do_not_move_across_the_e_i_rebase_and_held_lines_stay_put():
    """E/I acts only inside the deposit's stabilizer (stack.stabilize); reads never call it."""
    hook = sw.row2_before(11, 0)
    sw.carried_rows(11, 0, "B", "row2", n=5, before_sit=hook)
    reads = hook.state["reads"]
    assert reads and all(
        r["rebase_excess"] < 0 and r["margin_excess"] < 0 for r in reads if r["held_items"]
    )
    assert max(r["pinned_net"] for r in hook.state["log"]) == 0.0
    assert all(
        c["weights_same"] and c["answers_same"] for c in hook.state["learner"]._fixture_commits
    )


# ---- row 2 follow-up, form Z (criteria r0, PR 28 dfbf4261) ------------------------------------


def _mid_sitting(cell):
    """A learner of `cell` partway into sitting 1, deferral armed. Seed 11: not a run seed."""
    seen = {}

    def before(learner, j, _pid, _solved):
        if j == 1:
            seen["learner"] = learner
            raise StopIteration
        return {}

    sw.carried_rows(11, 0, "B", cell, n=2, before_sit=sw.row2_before(11, 0, before))
    return seen["learner"]


def test_r2_ei_resets_e_i_and_arms_no_deferral():
    hook = sw.row2_before(11, 0)
    _rows, summary = sw.carried_rows(11, 0, "B", "r2.ei", n=3, before_sit=hook)
    assert "crashed" not in summary and len(hook.state["reads"]) == 3
    learner = hook.state["learner"]
    assert not hasattr(learner, "_fixture_defer") and not hasattr(learner, "_fixture_commit")
    reads = hook.state["reads"]
    assert all(r["rebased"] for r in reads)  # the E/I reset ran before each sitting
    assert all(r["rebase_excess"] < 0 for r in reads if r["held_items"])


def test_r2_none_writes_nothing_at_solve_and_ends_the_deferral():
    learner = _mid_sitting("r2.none")
    cons = learner.stack._cons
    before = (
        [list(n.w) for n in learner.neurons],
        [sw._digest_obj(c) for c in cons._cas],
        [list(p) if p else p for p in cons._prev],
    )
    report = learner._fixture_commit(sw.stream_ids("B", 0)[1])
    after = (
        [list(n.w) for n in learner.neurons],
        [sw._digest_obj(c) for c in cons._cas],
        [list(p) if p else p for p in cons._prev],
    )
    assert before == after and report["wrote_nothing"] and not learner._fixture_defer


def test_r2_step_moves_only_free_lines_by_one_ordinary_consolidation_step():
    learner = _mid_sitting("r2.step")
    cons, free = learner.stack._cons, sorted(learner._fixture_defer)
    assert free
    plain = copy.deepcopy(cons)
    vars(plain).pop("consolidate")
    w0 = [list(n.w) for n in learner.neurons]
    expect = [
        plain.consolidate(li, list(w)) if plain._cas[li] is not None else list(w)
        for li, w in enumerate(w0)
    ]
    other = [
        [sw._digest_obj(c[k]) for k in range(len(c)) if k not in free] if c else None
        for c in cons._cas
    ]
    prev_other = [[p[k] for k in range(len(p)) if k not in free] if p else None for p in cons._prev]
    report = learner._fixture_commit(sw.stream_ids("B", 0)[1])
    for li, n in enumerate(learner.neurons):
        for k in range(len(n.w)):
            assert n.w[k] == (expect[li][k] if k in free else w0[li][k])
    assert other == [
        [sw._digest_obj(c[k]) for k in range(len(c)) if k not in free] if c else None
        for c in cons._cas
    ]
    assert prev_other == [
        [p[k] for k in range(len(p)) if k not in free] if p else None for p in cons._prev
    ]
    assert set(report["moved_lines"]) <= set(free) and not learner._fixture_defer


def test_the_followup_reading_follows_the_criteria():
    full = [8] * 17

    def arm(costs, lost=0, margin=-1.0, rebase=-1.0):
        return {"costs": costs, "lost_end": lost, "worst_epoch": 0, "worst_boundary": 0,
                "margin_breach": margin, "rebase_move": rebase, "solved": [True] * 17,
                "pinned_net": 0.0, "step_answers_changed": 0}  # fmt: skip

    def row(seed, ei=None, none=None, step=None, full_ok=True):
        return {"seed": seed, "full": arm(full), "full_reproduces": full_ok, "checks_ok": full_ok,
                "r2.ei": ei or arm([8] * 17), "r2.none": none or arm([8] * 17),
                "r2.step": step or arm([8] * 17), "r2.defer": arm([8] * 17)}  # fmt: skip

    cheap = arm([8] + [4] * 16)  # 4 less than FULL on every problem 1-16
    r = sw.followup_reading([row(7, ei=cheap), row(8900, ei=cheap)])
    assert r["labels"]["r2.ei"] == "LOWERS COST ON FIXTURES"
    assert r["labels"]["r2.none"] == "NO COST GAIN SHOWN" and not r["row2_line_closes"]
    r = sw.followup_reading([row(7, ei=cheap), row(8900)])  # one seed only
    assert r["labels"]["r2.ei"] == "NO COST GAIN SHOWN" and r["row2_line_closes"]
    r = sw.followup_reading([row(7, ei=arm([8] + [5] * 16)), row(8900, ei=arm([8] + [5] * 16))])
    assert r["labels"]["r2.ei"] == "NO COST GAIN SHOWN"  # 3 below: under one pass
    lossy = arm([8] + [4] * 16, lost=1)
    r = sw.followup_reading([row(7, step=lossy), row(8900, step=cheap)])
    assert r["labels"]["r2.step"] == "HARMS RETENTION"
    r = sw.followup_reading([row(7, none=arm([8] * 17, margin=1.0)), row(8900)])
    assert r["labels"]["r2.none"] == "HARMS RETENTION"
    r = sw.followup_reading(
        [row(7, step=dict(cheap, step_answers_changed=1)), row(8900, step=cheap)]
    )
    assert r["labels"]["r2.step"] == "HARMS RETENTION"
    assert sw.followup_reading([row(7, full_ok=False), row(8900)])["label"] == "REFUSED"


def test_r2_defer_arms_the_deferral_with_no_e_i_reset():
    hook = sw.row2_before(11, 0, rebase=False)
    _rows, summary = sw.carried_rows(11, 0, "B", "r2.defer", n=3, before_sit=hook)
    assert "crashed" not in summary and len(hook.state["reads"]) == 3
    learner = hook.state["learner"]
    assert not any(r["rebased"] for r in hook.state["reads"])
    assert len(learner._fixture_seen) == 3 and learner._fixture_commits  # armed every sitting
    assert all(c["weights_same"] and c["answers_same"] for c in learner._fixture_commits)
    assert sw._arm_rebases("r2.defer") is False and sw._arm_rebases("r2.ei") is True


def test_r2_step_reports_whether_the_step_lands_before_the_held_snapshot():
    hook = sw.row2_before(11, 0)
    sw.carried_rows(11, 0, "B", "r2.step", n=3, before_sit=hook)
    learner = hook.state["learner"]
    side = sw.step_vs_snapshot(learner)
    assert side in ("before", "after", "no step moved a weight")
