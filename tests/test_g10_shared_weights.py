"""The shared-weights testbed (instruments/g10_shared_weights.py; plan r2 of 2026-12-05). Fixture
seed 7 only: no dev seed of the claimed block is read here."""

import json

import pytest

from snn_data_lake.instruments import g10_shared_weights as sw
from snn_data_lake.instruments import problem_generator as pg
from snn_data_lake.instruments import sealed_exam as se
from snn_data_lake.instruments import taught_problems as tp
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
