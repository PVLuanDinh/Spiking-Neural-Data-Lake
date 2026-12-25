"""The growth confirmation's driver (plan r4, 2026-12-23): how each arm gets its units, which seeds
and arms it refuses, what it records and how its verdict is read.

Intents committed before each build (e69ca1828 the first). Exposed fixture seed 9900 and throwaway
homes only; nothing here is measured: one epoch of teaching, and no label-reading unit meets gc.m1
or gc.u."""

from pathlib import Path

import pytest

from snn_data_lake.growth.grown_code import latency
from snn_data_lake.instruments import growth_confirm as gc
from snn_data_lake.readout import inseparable_problem as ip
from snn_data_lake.readout import taught_problems as tp

SEED = 9900
BUDGETS = {
    p: {"budget": 52.0, "draws": 3, "baseline": None, "opened_first": True}
    for p in ("c1d", "gc.easy", "gc.m1")
}
CODE = {"commit": "abc", "clean": True, "source": "s", "harness": "h"}
PRIOR = {"c1d": {"solved": True, "return_signals": 0, "reads": [["GREET"] * 12] * 3}}


@pytest.fixture
def home():
    from snn_data_lake.substrate import home as h

    with h.throwaway_home() as path:
        yield path


@pytest.fixture
def claimed(monkeypatch):
    """Made-up claims, none a board seed: 84 main seeds counting down from 183, 8 for admission."""
    uses = {"main": tuple(range(183, 99, -1)), "admission": tuple(range(200, 208))}
    uses["report"] = tuple(range(300, 308))
    monkeypatch.setattr(gc, "CLAIMED", {"gc.m1": uses})
    monkeypatch.setattr(gc, "FROZEN", "a dated line")
    monkeypatch.setattr(gc, "code_identity", lambda: CODE)
    return uses


@pytest.fixture
def brain(home):
    b = gc.make(SEED)
    try:
        yield b
    finally:
        b.close()


# ---- what it refuses ---------------------------------------------------------------------------


def test_the_claim_is_the_frozen_one():
    """g3-growth-loop.md, "The growth confirmation is frozen": 108 seeds, each with one use."""
    assert gc.FROZEN and set(gc.CLAIMED) == set(gc.CONFIRM)
    main = gc.CLAIMED["gc.m1"]["main"]
    assert main == gc.CLAIMED["gc.u"]["main"] and len(main) == gc.SEEDS_MAIN
    rest = [gc.CLAIMED[p]["admission"] for p in ("gc.m1", "gc.u")]
    rest.append(gc.CLAIMED["gc.m1x6"]["report"])
    assert [len(x) for x in rest] == [gc.SEEDS_ADMIT] * 3
    seeds = [*main, *(s for x in rest for s in x)]
    assert sorted(seeds) == [*range(9140, 9186), *range(9240, 9286), *range(9317, 9333)]


def test_a_seed_nobody_claimed_is_refused():
    for seed in (9100, 9899, 9908):
        with pytest.raises(gc.ConfirmRefused, match="SEED"):
            gc.check_run(seed, "gc.m1", ("none",))
    gc.check_run(SEED, "gc.m1", ("none", "random", "planted"))


@pytest.mark.parametrize("pid", ["gc.m1", "gc.u", "gc.m1x6"])
@pytest.mark.parametrize("arm", ["learned", "shuffled", "today", "start"])
def test_units_that_read_labels_wait_for_the_freeze(pid, arm):
    with pytest.raises(gc.ConfirmRefused, match="FREEZE"):
        gc.check_run(SEED, pid, ("none", arm))


def test_after_the_freeze_exposed_seeds_stay_refused_for_units_that_read_labels(claimed):
    with pytest.raises(gc.ConfirmRefused, match="FREEZE"):
        gc.check_run(SEED, "gc.m1", ("learned",))
    with pytest.raises(gc.ConfirmRefused, match="SEED"):
        gc.check_run(200, "gc.u", gc.USES["admission"])


def test_a_claimed_seed_waits_for_the_freeze(claimed, monkeypatch):
    gc.check_run(200, "gc.m1", gc.USES["admission"])
    monkeypatch.setattr(gc, "FROZEN", None)
    with pytest.raises(gc.ConfirmRefused, match="FREEZE"):
        gc.check_run(200, "gc.m1", gc.USES["admission"])


def test_the_seeds_that_would_set_beta_stay_out(claimed, monkeypatch):
    monkeypatch.setattr(gc, "CLAIMED", {"gc.m1": {"admission": (9015, 9016)}})
    with pytest.raises(gc.ConfirmRefused, match="SEED"):
        gc.check_run(9015, "gc.m1", gc.USES["admission"])
    gc.check_run(9016, "gc.m1", gc.USES["admission"])


def test_a_claimed_seed_runs_exactly_the_arms_of_its_use(claimed):
    """No label-reading unit on an admission seed, and no seed read in parts."""
    assert not set(gc.USES["admission"]) & set(gc.READS_LABELS)
    for arms in (gc.ARMS, ("learned",), ("none", "random")):
        with pytest.raises(gc.ConfirmRefused, match="ARM"):
            gc.check_run(200, "gc.m1", arms)
    with pytest.raises(gc.ConfirmRefused, match="ARM"):
        gc.check_run(100, "gc.m1", ("learned",), _admission())


def test_a_main_seed_waits_for_a_passed_admission_under_the_same_code(claimed):
    gc.check_run(100, "gc.m1", gc.ARMS, _admission())
    with pytest.raises(gc.ConfirmRefused, match="ROWS"):
        gc.check_run(100, "gc.m1", gc.ARMS)
    with pytest.raises(gc.ConfirmRefused, match="ADMISSION"):
        gc.check_run(100, "gc.m1", gc.ARMS, _admission(planted=6))
    with pytest.raises(gc.ConfirmRefused, match="ADMISSION"):
        gc.check_run(100, "gc.m1", gc.ARMS, _admission(code={**CODE, "source": "other"}))


def test_a_claimed_seed_needs_committed_code(claimed, monkeypatch):
    monkeypatch.setattr(gc, "code_identity", lambda: {**CODE, "clean": False})
    with pytest.raises(gc.ConfirmRefused, match="CODE"):
        gc.check_run(200, "gc.m1", gc.USES["admission"])
    gc.check_run(SEED, "gc.m1", ("none",))  # a rehearsal may run on a working copy


def test_an_unknown_arm_or_problem_is_refused():
    with pytest.raises(gc.ConfirmRefused, match="ARM"):
        gc.check_run(SEED, "gc.m1", ("best",))
    with pytest.raises(gc.ConfirmRefused, match="PROBLEM"):
        gc.check_run(SEED, "ii.xor", ("none",))


# ---- how each arm gets its units ---------------------------------------------------------------


@pytest.mark.parametrize("pid,third", [("gc.m1", 2), ("gc.u", 3), ("gc.m1x6", 2)])
def test_a_planted_unit_fires_exactly_when_its_three_words_are_there(pid, third):
    problem = tp.PROBLEMS[pid]
    units = gc.planted_units(pid, 0, 135, n_out=10, first_id=7)
    assert [u.unit_id for u in units] == list(range(7, 142))
    assert [u.sign for u in units] == [-1 if i % 9 == 8 else 1 for i in range(135)]
    items = [i for s in ("teach", "validation", "future") for i in problem.items(SEED, s)]
    met = set()
    for unit in units:
        fired = {
            (i[0], i[1], i[third])
            for i in items
            if latency(unit, ip.ranks(tp.combo_text(problem.family, i)), 8.0) is not None
        }
        assert len(fired) == 1  # one word combination, and every text that holds it
        want = [i for i in items if (i[0], i[1], i[third]) in fired]
        assert all(
            latency(unit, ip.ranks(tp.combo_text(problem.family, i)), 8.0) is not None for i in want
        )
        met |= fired
    assert len(met) == 16


def test_a_planted_batch_continues_where_the_last_one_stopped():
    whole = gc.planted_units("gc.m1", 0, 18, n_out=10, first_id=0)
    assert whole[9:] == gc.planted_units("gc.m1", 9, 9, n_out=10, first_id=9)


def test_no_units_means_units_whose_feed_is_zero(brain):
    _, none = gc.pose(brain, "gc.m1", SEED, "none", 1)
    assert "feed_law" not in none
    assert all(not any(p["feed"]) for p in none["projections"].values())
    _, planted = gc.pose(brain, "gc.m1", SEED, "planted", 1)
    assert planted["feed_law"]["name"] == "join_law_ordinal.v3"
    assert all(any(p["feed"]) for p in planted["projections"].values())


def test_the_arms_differ_only_in_their_units(brain):
    poses = {a: gc.pose(brain, "gc.m1", SEED, a, 1)[1] for a in gc.ARMS}
    for arm, kw in poses.items():
        assert kw["teach_schedule"] == poses["none"]["teach_schedule"]
        assert kw["factory"] == poses["none"]["factory"] and kw["factory"]["t_post_g"] == 15.0
        assert kw["scope"] == {"train": ["gc.m1"], "served": []}
        assert kw["attempt_first"] is True and kw["epochs"] == 1
        assert kw["growth_fix"]["check"] == "four_refits.v1"
        assert ("restart" in kw["growth_fix"]) == (arm != "start")
        assert kw.get("presize") == (135 if arm == "start" else None)
        for p in kw["projections"].values():
            (row,) = p["return"]
            assert row["source"] == gc.RETURN_LABEL not in tp.LABELS
    source = {a: kw["growth_fix"].get("source") for a, kw in poses.items()}
    assert source["learned"] == source["start"] == "column.v1"
    assert source["random"] == "column.random.v1" and source["shuffled"] == "column.shuffled.v1"
    assert source["today"] is None


def test_the_first_problem_grows_before_its_first_attempt_and_the_easy_one_never(brain):
    first = gc.pose(brain, "c1d", SEED, "learned", 1)[1]
    assert "attempt_first" not in first and first["scope"] == {"train": ["c1d"], "served": []}
    assert gc.pose(brain, "gc.easy", SEED, "bare", 1)[1]["attempt_first"] is True


# ---- the budget rule (amendment (o)) -----------------------------------------------------------


def test_every_problem_opens_at_the_first_budget_before_any_work(brain):
    pids = ("c1d", "gc.easy", "gc.m1")
    gc.open_first(brain, SEED, pids)
    got = gc.budgets(brain.grower.ledger, pids)
    assert got == {
        p: {"budget": tp.FIRST_BUDGET, "draws": 1, "baseline": None, "opened_first": True}
        for p in pids
    }
    assert tp.BETA is None


def test_a_problem_opened_after_work_began_is_told_apart(brain):
    ledger = brain.grower.ledger
    gc.open_first(brain, SEED, ("c1d",))
    ledger.record_run("c1d")
    ledger.open_problem("gc.m1", 32)
    got = gc.budgets(ledger, ("c1d", "gc.m1"))
    assert got["c1d"]["opened_first"] is True and got["gc.m1"]["opened_first"] is False


def test_the_runners_that_would_set_beta_refuse_this_ledger(brain):
    from snn_data_lake.instruments import growth_campaign as campaign

    assert campaign.h_ledger_refusal(brain.grower.ledger) is None
    gc.open_first(brain, SEED, ("c1d",))
    with pytest.raises(campaign.HRunnerRefused, match="H_CONFIRM_LEDGER"):
        campaign.h_ledger_refusal(brain.grower.ledger)


# ---- the second, report-only check -------------------------------------------------------------


@pytest.mark.parametrize("seed", range(9900, 9908))
def test_each_end_fold_is_one_word_pair_whose_words_are_still_taught(seed):
    problem = tp.PROBLEMS["gc.m1"]
    taught = problem.items(seed, "teach")
    folds = gc.end_folds(problem, seed)
    text = {tp.combo_text(problem.family, i): i for i in taught}
    held = [{text[t][2:] for t in fold} for fold in folds]
    assert all(len(c) == 1 and len(f) == 4 for c, f in zip(held, folds, strict=True))
    for cell in {i[2:] for i in taught}:
        rest = {i[2:] for i in taught} - {cell}
        usable = cell[0] in {a for a, _ in rest} and cell[1] in {b for _, b in rest}
        assert ({cell} in held) == usable


def test_on_six_words_a_held_out_pair_keeps_all_its_words_taught():
    problem = tp.PROBLEMS["gc.m1x6"]
    for seed in range(9900, 9908):
        taught = {tp.combo_text(problem.family, i) for i in problem.items(seed, "teach")}
        for fold in gc.end_folds(problem, seed):
            rest = {w for t in taught - fold for w in t.split()}
            assert {w for t in fold for w in t.split()} <= rest


def test_a_return_signal_that_reaches_a_unit_is_counted(brain):
    from snn_data_lake.growth.grown_code import GrownReturnPort

    real = GrownReturnPort.context
    problem, kw = gc.pose(brain, "gc.m1", SEED, "planted", 1)
    loop = brain.grower.pose_taught(brain, problem, **kw)
    loop.source = gc._planted_source("gc.m1", brain.grower.ledger, 9)
    loop._ran = True
    loop.ledger.open_problem("gc.m1", loop.n_codes)
    assert loop._grow()
    port = brain._g9_actors["gc.m1"].port
    with gc.return_signals() as count:
        port.context(brain._g9_actors["gc.m1"].units, port.clock)
        assert count == [0]
        port.pending.append((0, port.clock + 1.0))
        port.context(brain._g9_actors["gc.m1"].units, port.clock)
        assert count == [1]
    assert GrownReturnPort.context is real


def test_the_end_check_needs_a_usable_pair_and_every_answer():
    assert gc.end_check(True, []) is False
    assert gc.end_check(True, [4, 4]) is True
    assert gc.end_check(True, [4, 3]) is False
    assert gc.end_check(False, [4, 4]) is False


# ---- a whole seed, one epoch -------------------------------------------------------------------


def test_a_seed_runs_every_arm_from_one_saved_brain(home, monkeypatch):
    monkeypatch.setattr(gc, "K_MAX", 1)  # one budget: 1 + 5 attempts
    rows = gc.run_seed(SEED, "gc.m1", ("none", "random", "planted"), epochs=1)
    assert [r["arm"] for r in rows] == ["none", "random", "planted"]
    for r in rows:
        assert r["seed"] == SEED and r["problem"] == "gc.m1" and r["rehearsal"] is True
        assert r["units"] == 45 and r["attempts"] == 6 and r["stopped"] is False
        assert r["held_out"] == sum(r["held_out_right"]) and len(r["held_out_right"]) == 12
        assert r["right"] == (r["held_out"] == 12)
        assert set(r["earlier"]) == {"c1d", "gc.easy"}
        assert all(len(e["reads"]) == 3 for e in r["earlier"].values())
        assert r["read_moved_nothing"] is True
        assert r["cost"]["cpu_s"] > 0 and r["return_signals"] >= 0
        assert r["end_check"]["attempt"] == 6
        assert r["budget_rule"] == "flat first budget (o), not beta"
        assert set(r["budgets"]) == {"c1d", "gc.easy", "gc.m1"}
        assert all(b["budget"] == 52 and b["opened_first"] for b in r["budgets"].values())
    assert rows[0]["lines_changed"] == 0 < rows[2]["lines_changed"]
    firsts = [{p: e["reads"][0] for p, e in r["earlier"].items()} for r in rows]
    assert firsts[0] == firsts[1] == firsts[2]  # one saved brain


def test_an_arm_under_changed_code_is_void(home):
    """Rule D: the saved brain comes back under the code that taught it, or the run stops."""
    gc.base(SEED, 1, (), "gc.m1")
    now = gc.code_identity()
    for field in ("harness", "source", "commit"):
        with pytest.raises(PermissionError, match="VOID"):
            gc.run_arm(SEED, "gc.m1", "none", 1, {}, {**now, field: "another"})


@pytest.mark.parametrize(
    "name", ["instruments/growth_confirm.py", "growth/feed_law.py", "readout/taught_problems.py"]
)
def test_the_code_identity_moves_with_any_source_file(tmp_path, name):
    """Reviewer D: the driver, the feed law and the problems are watched as well as the engine."""
    import shutil

    import snn_data_lake

    root = Path(snn_data_lake.__file__).parent
    skip = shutil.ignore_patterns("__pycache__", "*.so", "*.pyd", "*.bin", "*.npz", "*.pt")
    copy = shutil.copytree(root, tmp_path / "snn_data_lake", ignore=skip)
    before = gc.source_digest(copy)
    assert before == gc.source_digest(copy)
    with open(copy / name, "a", encoding="utf-8") as f:
        f.write("# one more line\n")
    assert gc.source_digest(copy) != before


def test_the_all_at_start_arm_records_its_first_attempt(home, monkeypatch):
    """On gc.easy: the only test problem a label-reading source may meet before the freeze."""
    monkeypatch.setattr(gc, "K_MAX", 1)
    (row,) = gc.run_seed(SEED, "gc.easy", ("start",), epochs=1)
    assert row["units"] == 135 and 0 <= row["first_attempt_held_out"] <= 12
    assert set(row["earlier"]) == {"c1d"}


def test_a_unit_shared_with_a_solved_problem_is_refused(home):
    from snn_data_lake.substrate.home import home as current

    said = gc.shared_unit_refusal(SEED, epochs=1, force_solved=True)
    assert "GATE10_HELD_SILENCE" in said and "c1d" in said
    assert not (Path(current()) / "brain_lake.bin").exists()  # it runs in a home of its own


# ---- the verdict -------------------------------------------------------------------------------


def _rows(n, right, earlier=PRIOR, use="main", **change):
    """The first `n` claimed seeds; right[arm] = how many seeds that arm gets right."""
    return [
        {
            "seed": s,
            "problem": "gc.m1",
            "epochs": gc.EPOCHS,
            "rehearsal": False,
            "code": CODE,
            "arm": a,
            "right": i < right.get(a, 0),
            "stopped": False,
            "units": 135,
            "held_out": 12 if i < right.get(a, 0) else 6,
            "lines_changed": 1.0,
            "end_check": {"passed": False},
            "earlier": earlier,
            "read_moved_nothing": True,
            "return_signals": 0,
            "budget_rule": gc.BUDGET_RULE,
            "budgets": BUDGETS,
            "best_margin_held_out": 6,
            **change,
        }
        for i, s in enumerate(gc.CLAIMED["gc.m1"][use][:n])
        for a in gc.USES[use]
    ]


def _admission(planted=7, **change):
    return _rows(8, {"planted": planted, "none": 2, "random": 2}, use="admission", **change)


def test_mcnemar_is_exact_and_one_sided():
    assert gc.mcnemar(0, 0) == 1.0
    assert gc.mcnemar(5, 0) == 1 / 32 and gc.mcnemar(6, 0) == 1 / 64
    assert gc.mcnemar(3, 1) == 5 / 16 and gc.mcnemar(0, 3) == 1.0


def test_pass_needs_all_three_contrasts(claimed):
    good = {"learned": 30, "planted": 80, "none": 2, "random": 10, "shuffled": 4}
    assert gc.verdict(_rows(84, good))["verdict"] == "PASS"
    assert gc.verdict(_rows(84, {**good, "random": 28}))["verdict"] == "NOT SHOWN"


def test_the_order_is_void_fail_not_shown_pass(claimed):
    good = {"learned": 30, "planted": 80, "none": 2, "random": 10, "shuffled": 4}
    a, b = ["GREET"] * 12, ["GREET"] * 11 + ["GOAL"]
    harmed = {"c1d": {**PRIOR["c1d"], "reads": [a, a, b]}}
    unsteady = {"c1d": {**PRIOR["c1d"], "reads": [a, b, b]}}
    assert gc.verdict(_rows(84, good, harmed))["verdict"] == "FAIL"
    assert gc.verdict(_rows(84, {**good, "learned": 2}, harmed))["verdict"] == "FAIL"
    assert gc.verdict(_rows(84, good, unsteady))["verdict"] == "VOID"
    assert gc.verdict(_rows(84, {**good, "planted": 41}))["verdict"] == "VOID"
    assert gc.verdict(_rows(84, good, read_moved_nothing=False))["verdict"] == "VOID"
    assert gc.verdict(_rows(84, good, return_signals=1))["verdict"] == "VOID"
    early = {"c1d": {**PRIOR["c1d"], "return_signals": 1}}
    assert gc.verdict(_rows(84, good, early))["verdict"] == "VOID"
    easy = {"c1d": {**PRIOR["c1d"], "solved": False}, "gc.easy": PRIOR["c1d"]}
    assert gc.verdict(_rows(84, good, easy))["verdict"] == "NOT SHOWN"  # c1d is the one counted
    unsolved = {"c1d": {**PRIOR["c1d"], "solved": False, "reads": [a, a, b]}}
    assert gc.verdict(_rows(84, good, unsolved))["verdict"] == "NOT SHOWN"  # fewer than 60 solved


@pytest.mark.parametrize(
    "change",
    [{"budget": 72.0}, {"opened_first": False}, {"baseline": 9.0}, {"draws": 4}],
)
def test_any_other_budget_voids_the_run(claimed, change):
    """Amendment (o) 2: one row with another budget, or a problem opened after work began."""
    rows = _rows(84, {"learned": 30, "planted": 80, "none": 2, "random": 10, "shuffled": 4})
    assert gc.verdict(rows)["verdict"] == "PASS"
    rows[5]["budgets"] = {**BUDGETS, "gc.m1": {**BUDGETS["gc.m1"], **change}}
    assert gc.verdict(rows)["verdict"] == "VOID"


@pytest.mark.parametrize(
    "change",
    [
        {"rehearsal": True},
        {"epochs": 1},
        {"problem": "gc.u"},
        {"code": {**CODE, "source": "other"}},
        {"code": {**CODE, "clean": False}},
        {"seed": 9900},
    ],
)
def test_one_row_of_another_run_is_refused_by_every_decision(claimed, change):
    """Reviewer D: one problem, one clean code version, 25 epochs, claimed seeds, no rehearsal."""
    good = {"learned": 30, "planted": 80, "none": 2, "random": 10, "shuffled": 4}
    for decide, rows in (
        (gc.verdict, _rows(84, good)),
        (gc.futility, _rows(42, good)),
        (gc.admitted, _admission()),
    ):
        decide(rows)
        rows[0] = {**rows[0], **change}
        with pytest.raises(gc.ConfirmRefused, match="ROWS"):
            decide(rows)


def test_rows_that_agree_with_each_other_but_not_with_the_claim_are_refused(claimed, monkeypatch):
    good = {"learned": 30, "planted": 80, "none": 2, "random": 10, "shuffled": 4}
    for change in ({"rehearsal": True}, {"epochs": 1}, {"code": {**CODE, "clean": False}}):
        with pytest.raises(gc.ConfirmRefused, match="ROWS"):
            gc.verdict(_rows(84, good, **change))
    rows = _rows(84, good)
    with pytest.raises(gc.ConfirmRefused, match="ROWS"):
        gc.futility(rows[-42 * len(gc.ARMS) :])  # claimed, but not the first 42
    monkeypatch.setattr(gc, "CLAIMED", {})
    with pytest.raises(gc.ConfirmRefused, match="ROWS"):
        gc.verdict(rows)


def test_the_verdict_refuses_a_missing_row_or_another_count(claimed):
    good = {"learned": 30, "planted": 80}
    with pytest.raises(gc.ConfirmRefused, match="ROWS"):
        gc.verdict(_rows(84, good)[:-1])
    with pytest.raises(gc.ConfirmRefused, match="ROWS"):
        gc.verdict(_rows(83, good))


def test_the_look_at_42_can_only_stop_for_futility(claimed):
    lead = {"learned": 6, "none": 0, "random": 4, "shuffled": 1, "planted": 40}
    assert gc.futility(_rows(42, lead)) is False
    assert gc.futility(_rows(42, {**lead, "random": 5})) is True
    with pytest.raises(gc.ConfirmRefused, match="ROWS"):
        gc.futility(_rows(41, lead))


def test_a_look_that_says_stop_binds_the_verdict(claimed):
    """Reviewer D: 84 seeds that would pass, whose first 42 say stop, are NOT SHOWN."""
    good = {"learned": 80, "planted": 80, "none": 2, "random": 10, "shuffled": 4}
    rows = _rows(84, good)
    assert gc.verdict(rows)["verdict"] == "PASS"
    early = set(claimed["main"][:42])
    for r in rows:
        if r["arm"] == "learned" and r["seed"] in early:
            r["right"] = False
    late = gc.verdict(rows)
    assert max(late["p"].values()) <= gc.ALPHA and late["futile"]
    assert late["verdict"] == "NOT SHOWN"


@pytest.mark.parametrize(
    "change",
    [
        {"return_signals": 1},
        {"read_moved_nothing": False},
        {"budget_rule": "another"},
        {"earlier": {"c1d": {**PRIOR["c1d"], "return_signals": 1}}},
        {"earlier": {"c1d": {**PRIOR["c1d"], "reads": [["GREET"], ["GOAL"], ["GOAL"]]}}},
        {"earlier": {"c1d": {**PRIOR["c1d"], "reads": [["GREET"], ["GREET"], ["GOAL"]]}}},
    ],
)
def test_admission_the_look_and_the_report_refuse_void_rows_and_changed_answers(claimed, change):
    """Reviewers B and D: amendment (o) 2 and plan sections 2 and 8 bind every decision."""
    for decide, rows in (
        (gc.admitted, _admission()),
        (gc.futility, _rows(42, {"learned": 6})),
        (gc.report, _rows(8, {"learned": 6}, use="report")),
    ):
        decide(rows)
        rows[3] = {**rows[3], **change}
        with pytest.raises(gc.ConfirmRefused, match="VOID|FAIL"):
            decide(rows)


def test_a_void_row_among_the_first_42_gives_a_verdict_and_not_a_refusal(claimed):
    rows = _rows(84, {"learned": 30, "planted": 80})
    rows[3] = {**rows[3], "return_signals": 1}
    assert gc.verdict(rows)["verdict"] == "VOID"


def test_the_code_identity_names_the_platform_and_the_machine(monkeypatch):
    """Rows from two platforms are never decided together (plan r4, section 7)."""
    import platform
    import sys

    import numpy
    import torch

    here = gc.code_identity()
    for version in (sys.version.split()[0], numpy.__version__, torch.__version__):
        assert version in here["platform"]
    monkeypatch.setattr(platform, "node", lambda: "another machine")
    assert gc.code_identity()["machine"] != here["machine"]


def test_admission_needs_the_ceiling_and_two_quiet_controls(claimed):
    ok = {"planted": 7, "none": 2, "random": 2}
    assert gc.admitted(_rows(8, ok, use="admission")) is True
    for worse in ({"planted": 6}, {"none": 3}, {"random": 3}):
        assert gc.admitted(_rows(8, {**ok, **worse}, use="admission")) is False
