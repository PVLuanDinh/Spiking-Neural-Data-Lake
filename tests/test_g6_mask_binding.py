"""G6 / T114 part (b)'s deciding-integration binding (2026-10-15 amendment A4 (b)): real mask
domains, reversible application, measured work, A14 sets, durable once-only judgment and
`campaign_b`.
Planted population on C1-d's real splits; no Brain."""

import copy

import pytest

from snn_data_lake.growth.growth_loop import BudgetValues, Ledger
from snn_data_lake.instruments import g6_mask_binding as g
from snn_data_lake.instruments import joint_mask_search as jms

SEED = 12101
VALUES = BudgetValues(first=52, beta=1.5, k_max=3)


@pytest.fixture
def ledger(tmp_path, monkeypatch):
    monkeypatch.setenv("NORD_HOME", str(tmp_path / "home"))
    (tmp_path / "home").mkdir()
    return Ledger(tmp_path / "lake.bin", VALUES)


def test_self_check_runs():
    g.main()


def test_domain_binds_born_units_of_the_problem_and_their_synapses():
    factory, birth, spec = g.planted_population(SEED, dup=1, feeds=2)
    dom = g.solved_domain(factory, birth, "c1d")
    other = spec["problems"].index("ii.xor")
    assert ("unit", other) not in dom
    units = [e for e in dom if e[0] == "unit"]
    assert len(units) == len(spec["roles"]) - 1
    # per unit: 1 unit + 2 nonzero feeds + 2 eligible readouts + 1 return
    assert len(dom) == 6 * len(units)
    assert {e[0] for e in dom} == set(g.KINDS)


def test_domain_reads_the_real_journal(ledger):
    factory, birth, _ = g.planted_population(SEED, dup=1, ledger=ledger)
    assert birth == ledger.birth_records()
    assert g.solved_domain(factory, birth, "c1d")


def test_an_inadmissible_label_is_refused_not_masked():
    factory, birth, _ = g.planted_population(SEED, dup=1)
    birth = copy.deepcopy(birth)
    birth[0]["region"] = "brainstem"
    with pytest.raises(g.MaskRefused):
        g.solved_domain(factory, birth, "c1d")


def test_a_constructed_unit_is_outside_the_domain():
    factory, birth, _ = g.planted_population(SEED, dup=1)
    birth = copy.deepcopy(birth)
    birth[0]["origin"] = "constructed"
    assert ("unit", 0) not in g.solved_domain(factory, birth, "c1d")


def test_the_eligible_arm_refuses_while_legacy_adapters_are_owed():
    factory, birth, _ = g.planted_population(SEED, dup=1)
    with pytest.raises(g.MaskRefused, match="no reversible adapter"):
        g.eligible_domain(factory, birth, {})


def test_apply_is_reversible_and_cost_cascades_from_units():
    factory, birth, _ = g.planted_population(SEED, dup=1)
    dom = g.solved_domain(factory, birth, "c1d")
    before = g.state_digest(factory)
    off = tuple(0 if e == ("unit", 0) else 1 for e in dom)
    masked = g.apply_mask(factory, dom, off)
    assert g.state_digest(factory) == before
    assert masked["units"][0]["active"] is False
    per_unit = sum(1 for e in dom if e[1] == 0 and e[0] != "legacy")
    assert g.cost(dom, off) == g.cost(dom, (1,) * len(dom)) - per_unit
    feed = next(i for i, e in enumerate(dom) if e[0] == "feed" and e[1] == 1)
    readout = next(i for i, e in enumerate(dom) if e[0] == "readout" and e[1] == 1)
    m = list((1,) * len(dom))
    m[feed] = m[readout] = 0
    masked = g.apply_mask(factory, dom, tuple(m))
    assert masked["w_feed"][dom[feed][2]][1] == 0.0
    assert masked["out_eligible"][1][dom[readout][2]] is False
    assert masked["units"][1]["out"][dom[readout][2]] == 0.0


def test_the_work_meter_counts_real_kernel_calls_and_skipped_units_save():
    bound, spec = g.planted_bound(SEED)
    full = (1,) * bound.n
    memo = {
        i for i, e in enumerate(bound.domain) if e[0] == "unit" and spec["roles"][e[1]] == "memo"
    }
    lean = tuple(0 if i in memo else 1 for i in range(bound.n))
    assert bound.work_per_tick(full) > bound.work_per_tick(lean) > 0


def test_every_evaluation_refits_once_and_reads_validation_and_retention_select():
    bound, _ = g.planted_bound(SEED)
    bound.evaluate((1,) * bound.n)
    assert bound.reader.refits == 1
    assert bound.reads["validation"] == bound.reads["retention_select"] == 1
    assert bound.reads["future"] == bound.reads["retention_final"] == 0


def test_c26_a_judge_before_freeze_is_counted_and_refused():
    bound, _ = g.planted_bound(SEED)
    with pytest.raises(jms.SelectionLeak):
        bound.judge((1,) * bound.n)
    assert bound.reads["future"] == 1


def test_future_reds_a_validation_only_winner():
    """A4: on C1-d the future judgment is a COUNTED red: memorizers alone pass validation, not
    future."""
    bound, spec = g.planted_bound(SEED)
    core = {i for i, e in enumerate(bound.domain) if spec["roles"][e[1]] == "core"}
    memo_only = tuple(0 if i in core else 1 for i in range(bound.n))
    assert bound.evaluate(memo_only)[0]
    bound.meter = jms.Meter(bound)
    bound.meter.freeze(memo_only)
    future_ok, retention_ok = bound.judge(memo_only)
    assert not future_ok and retention_ok


def test_run_bound_instance_equal_budgets_durable_once_and_reversible(ledger):
    bound, spec = g.planted_bound(SEED)
    log = g.FinalJudgmentLog(ledger)
    res = g.run_bound_instance(bound, SEED, log)
    assert res["SA"].evaluations == res["random"].evaluations == res["_B"]
    assert not any(res["_pre_freeze_reads"].values())
    assert spec["minimum"] <= res["SA"].cost < res["no_prune"].cost
    rows = [r for r in ledger.events() if r["kind"] == g.FINAL_KIND]
    assert len(rows) == 2 * 5  # open + result for each of the five arms
    with pytest.raises(jms.SelectionLeak):
        log.consume(SEED, "greedy", res["_prepared"]["greedy"], res["greedy"].mask, bound.judge)


def test_a_crash_after_the_open_row_still_consumes_the_read(ledger):
    log = g.FinalJudgmentLog(ledger)

    def crash(mask):
        raise RuntimeError("crash inside the untouched read")

    row = {"sleep_id": "g6b:x", "tick": 0, "mask_digest": "0" * 64}
    with pytest.raises(RuntimeError):
        log.consume(SEED, "SA", row, (1, 0), crash)
    with pytest.raises(jms.SelectionLeak):
        log.consume(SEED, "SA", row, (1, 0), lambda m: (True, True))


def test_campaign_b_halts_on_a_failed_control(ledger):
    built = []
    disp, runs = g.campaign_b(
        lambda s: built.append(s),
        range(12111, 12119),
        g.FinalJudgmentLog(ledger),
        horizon=100,
        eval_cost=1.0,
        restart_cost=0.0,
        controls=lambda: {"C8": False},
    )
    assert disp.outcome == "REFUSED" and built == [] and runs == []


def test_campaign_b_reads_eight_planted_seeds(ledger):
    disp, runs = g.campaign_b(
        lambda s: g.planted_bound(s)[0],
        range(12131, 12139),
        g.FinalJudgmentLog(ledger),
        horizon=1000,
        eval_cost=0.01,
        restart_cost=0.0,
    )
    assert len(runs) == 8 and disp.outcome in ("SA", "GREEDY", "RANDOM-WIN", "INCUMBENT", "UNBUILT")


def test_controls_b_all_fire():
    assert all(g.controls_b().values())


def test_sa_temperature_uses_the_arithmetic_median(monkeypatch):
    """A13 resolved: T0 = statistics.median(|delta C| of the sweep) / ln 2 -- on an even sweep the
    mean of the two middle values, not the sorted upper-middle pick."""
    import random
    import statistics

    calls, real = [], statistics.median

    def spy(values):
        calls.append(list(values))
        return real(values)

    monkeypatch.setattr(jms.statistics, "median", spy)
    fx = jms.CoverFixture(k=2, dup=2)
    jms.arm_sa(jms.Meter(fx, budget=8), fx.n, random.Random(1))
    assert len(calls) == 1 and len(calls[0]) == min(fx.n, 8 // 2)
    assert statistics.median([1, 2, 6, 7]) == 4.0  # the even case the upper-middle pick read as 6


# ---- the seam to (d)'s save step (sleep_mask_apply, A12) ----------------------------------------
def test_prepared_row_round_trips_and_refuses_a_foreign_population():
    factory, birth, _ = g.planted_population(SEED, dup=1)
    dom = g.solved_domain(factory, birth, "c1d")
    mask = tuple(i % 3 != 0 for i in range(len(dom)))
    mask = tuple(int(b) for b in mask)
    row = g.prepared_row(dom, mask, "g6b:t", 3)
    back = g.mask_from_prepared(dom, row)
    assert g.apply_mask(factory, dom, back) == g.apply_mask(factory, dom, mask)
    assert row["mask_digest"] == jms.mask_digest(row)
    other, obirth, _ = g.planted_population(SEED, dup=2)
    with pytest.raises(g.MaskRefused):
        g.mask_from_prepared(g.solved_domain(other, obirth, "c1d"), row)


def test_judgment_rows_carry_the_prepared_identity(ledger):
    bound, _ = g.planted_bound(SEED)
    res = g.run_bound_instance(bound, SEED, g.FinalJudgmentLog(ledger))
    rows = [r for r in ledger.events() if r["kind"] == g.FINAL_KIND and r["stage"] == "result"]
    for r in rows:
        assert r["mask_digest"] == res["_prepared"][r["arm"]]["mask_digest"]
        assert r["sleep_id"] == f"g6b:{SEED}:{r['arm']}"


def _saved(ledger, crash_at=None):
    from snn_data_lake.instruments import sleep_mask_apply as sma

    bound, _ = g.planted_bound(SEED)
    res = g.run_bound_instance(bound, SEED, g.FinalJudgmentLog(ledger))
    row = res["_prepared"]["SA"]
    pre = g.MaskedNetwork(bound.factory, bound.domain)
    post = g.MaskedNetwork(bound.factory, bound.domain)
    post.apply_mask(row)
    store = {"checkpoint": pre.checkpoint()}
    try:
        g.save_winner(ledger, bound.factory, bound.domain, row, store=store, crash_at=crash_at)
    except sma.InjectedCrash:
        pass
    restored, write = sma.restore_mask(ledger.events(), store)
    return restored, write, pre.state(), post.state(), row


@pytest.mark.parametrize("crash_at", range(7))
def test_c18_every_boundary_restores_the_registered_reference(ledger, crash_at):
    """A12's C18 on the real masked population: pre-mask for boundaries 0-4, post-mask for 5-6."""
    from snn_data_lake.instruments import sleep_mask_apply as sma

    restored, write, pre, post, row = _saved(ledger, crash_at)
    assert restored["state"] == (pre if crash_at <= 4 else post)
    committed = sma.mask_committed(ledger.events() + write, row["sleep_id"], row["mask_digest"])
    assert committed == (crash_at >= 5)


def test_save_winner_refuses_a_mask_b_never_judged(ledger):
    factory, birth, _ = g.planted_population(SEED, dup=1)
    dom = g.solved_domain(factory, birth, "c1d")
    row = g.prepared_row(dom, (1,) * len(dom), "g6b:unjudged", 0)
    store = {"checkpoint": g.MaskedNetwork(factory, dom).checkpoint()}
    with pytest.raises(g.MaskRefused, match="never judged"):
        g.save_winner(ledger, factory, dom, row, store=store)
    assert not ledger.events()


def test_the_masked_network_state_has_restore_masks_shape():
    from snn_data_lake.instruments import sleep_mask_apply as sma

    factory, birth, _ = g.planted_population(SEED, dup=1)
    dom = g.solved_domain(factory, birth, "c1d")
    net = g.MaskedNetwork(factory, dom)
    assert sma._state_malformed(net.state()) is None
    assert net.checkpoint()["applied_mask_digest"] == sma.SENTINEL


def _r2_file(cursor):
    saved = None if cursor is None else {"__kind__": "tuple", "items": list(cursor)}
    return {"schema": "r2.v1", "tree": {"__cls__": "x", "attrs": {"_cursor": saved}}}


def test_the_restore_checkpoint_takes_its_cursor_from_the_saved_r2_learner_file():
    factory, birth, _ = g.planted_population(SEED, dup=1, feeds=1)
    net = g.MaskedNetwork(factory, g.solved_domain(factory, birth, "c1d"))
    assert net.checkpoint()["cursor"] is None
    assert net.checkpoint(_r2_file(None))["cursor"] is None
    assert net.checkpoint(_r2_file((3, 14)))["cursor"] == (3, 14)
    for bad in ({"schema": "g0c.v1", "tree": {}}, _r2_file((3,)), _r2_file(("3", 14))):
        with pytest.raises(g.MaskRefused):
            net.checkpoint(bad)
    bare = _r2_file(None)
    del bare["tree"]["attrs"]["_cursor"]
    with pytest.raises(g.MaskRefused, match="carrying _cursor"):
        g.r2_cursor(bare)


def test_a_real_learners_saved_state_yields_the_cursor_it_was_set_to():
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    ixn = SpikingInteractionLearner.__new__(SpikingInteractionLearner)
    ixn._cursor = (2, 7)
    from snn_data_lake.readout.interaction_learning import _encode_state

    assert g.r2_cursor({"schema": "r2.v1", "tree": _encode_state(ixn)}) == (2, 7)
    from snn_data_lake.readout.interaction_learning import check_cursor

    assert check_cursor(
        g.r2_cursor({"schema": "r2.v1", "tree": _encode_state(ixn)}), orders=[(2, 7)]
    ) == (
        2,
        7,
    )


@pytest.mark.pool
def test_o1_the_brains_own_saved_learner_file_and_lake_feed_restore_mask():
    """O1 end to end on a real scratch brain (PR 89's bounded-boot checkpoint): after a teach
    and a turn, the interaction_learner.json the BRAIN wrote yields the learner's cursor
    (`r2_cursor`), and `r2_events` reads the lake with the boot's verifying reader, bound by the
    saved prefix digest; the cursor is the last event's order and restore_mask accepts the pair.
    REDS: the same file with its prefix digest changed is refused by r2_events (content binding);
    with the cursor moved past every lake event, restore_mask refuses it (prefix membership)."""
    from test_r2_replay_hydration import _private_brain

    from snn_data_lake.instruments import sleep_mask_apply as sma
    from snn_data_lake.readout.interaction_learning import event_order
    from snn_data_lake.substrate import home

    with _private_brain() as (brain, _):
        brain.brain.teach("hello private g6 o1", "GREET")
        brain.brain._ixn.learn_turn("a private g6 turn", "GREET")
        assert brain._flush_interaction_learner()
        saved = home.load_state("interaction_learner.json")
        events = g.r2_events(saved)
        cursor = g.r2_cursor(saved)
        assert events and cursor is not None and cursor == brain.brain._ixn._cursor
        assert cursor == max(event_order(e["event_id"]) for e in events)
        factory, birth, _ = g.planted_population(SEED, dup=1)
        net = g.MaskedNetwork(factory, g.solved_domain(factory, birth, "c1d"))
        checkpoint = net.checkpoint(saved)
        restored, written = sma.restore_mask([], {"checkpoint": checkpoint}, events=events)
        assert written == [] and restored["state"] == checkpoint["state"]
        forged = {**saved, "prefix_digest": "0" * 64}
        with pytest.raises(g.MaskRefused, match="prefix digest mismatch"):
            g.r2_events(forged)
        moved = copy.deepcopy(saved)
        moved["tree"]["attrs"]["_cursor"]["items"] = [cursor[0], cursor[1] + 1]
        with pytest.raises(ValueError, match="not in the eligible prefix"):
            sma.restore_mask([], {"checkpoint": net.checkpoint(moved)}, events=events)


def test_ring_census_a_task_pushed_out_by_newer_interactions_reads_not_covered():
    from snn_data_lake.readout.interaction_learning import _REPLAY_CAP

    old = [("old one", "A"), ("old two", "A")]
    new = [(f"new {i}", "B") for i in range(_REPLAY_CAP)]
    history = old + new
    ring = [k for k, _ in history[-_REPLAY_CAP:]]
    got = g.ring_census(history, ring, {"A": {"old one", "old two"}, "never": {"unseen"}})
    assert got["A"] == {
        "inputs": 2,
        "inputs_in_ring": 0,
        "ring_entries": 0,
        "last_age": _REPLAY_CAP,
        "covered": False,
    }
    assert got["never"]["last_age"] is None and not got["never"]["covered"]
    # one interaction fewer and the task's newest input is still in the ring, its older one is not
    shorter = history[:-1]
    kept = g.ring_census(shorter, [k for k, _ in shorter[-_REPLAY_CAP:]])
    assert kept["A"]["covered"] and kept["A"]["inputs_in_ring"] == 1
    assert kept["A"]["last_age"] == _REPLAY_CAP - 1 and kept["B"]["last_age"] == 0
    # taught again, it is back
    again = [*history, ("old one", "A")]
    assert g.ring_census(again, [k for k, _ in again[-_REPLAY_CAP:]])["A"]["last_age"] == 0


@pytest.mark.pool
def test_home_ring_census_reads_the_ring_a_real_brain_holds(monkeypatch):
    from test_r2_replay_hydration import _private_brain

    from snn_data_lake.readout import interaction_learning as il
    from snn_data_lake.substrate import home

    with _private_brain() as (brain, _):
        monkeypatch.setattr(il, "_REPLAY_CAP", 3)
        ixn = brain.brain._ixn
        brain.brain.teach("the oldest lesson", "GREET")
        ixn.learn_turn("a second line", "GOAL")
        assert brain._flush_interaction_learner()
        assert all(r["covered"] for r in _census(home).values())
        for i in range(3):
            ixn.learn_turn(f"newer line {i}", "GOAL")
        assert brain._flush_interaction_learner()
        got = _census(home)
        ring = [key for *_, key in ixn._replay]
        assert not got["GREET"]["covered"] and got["GREET"]["last_age"] == 4
        assert got["GOAL"]["ring_entries"] == len(ring) == 3
        assert got["GOAL"]["inputs"] == 4 and got["GOAL"]["last_age"] == 0


@pytest.mark.pool
def test_the_rebuilt_ring_is_the_brains_own_at_every_length_and_after_a_night(monkeypatch):
    """Reviewer D, 2026-12-28: below, at and one past the cap; a refused lesson; a night."""
    from test_r2_replay_hydration import _private_brain
    from test_r2_sleep_bout import STAGES

    from snn_data_lake.engine.staged_sleep_bout import run_bout
    from snn_data_lake.readout import interaction_learning as il
    from snn_data_lake.substrate import home

    lines = [f"line number {i}" for i in range(5)]

    def same(brain):
        assert brain._flush_interaction_learner()
        saved = home.load_state("interaction_learner.json")
        got = g.home_ring_census(saved, {k: {k} for k in lines})
        ring = [key for *_, key in brain.brain._ixn._replay]
        assert {k: got[k]["ring_entries"] for k in lines} == {k: ring.count(k) for k in lines}
        return len(ring)

    with _private_brain() as (brain, _):
        monkeypatch.setattr(il, "_REPLAY_CAP", 3)
        lengths = []
        for i, line in enumerate(lines[:4]):
            if i % 2:
                brain.brain.teach(line, "GREET")
            else:
                brain.brain._ixn.learn_turn(line, "GOAL")
            lengths.append(same(brain))
        assert lengths == [1, 2, 3, 3]
        with pytest.raises(ValueError, match="unknown response label"):
            brain.brain._ixn.learn_turn(lines[4], "GOAL", feedback="no such label")
        same(brain)
        run_bout(brain, STAGES, rng_seed=0)
        same(brain)
        brain.brain.teach(lines[1], "GOAL")  # an input already in the ring
        same(brain)


def _census(home):
    return g.home_ring_census(home.load_state("interaction_learner.json"))


def test_the_work_meter_puts_the_kernel_and_the_return_port_back_on_exit():
    from snn_data_lake.growth import grown_code

    psp, prune = grown_code._psp, grown_code.GrownReturnPort.prune_pending
    counter = g.WorkCounter()
    with counter.installed():
        assert grown_code._psp is not psp and grown_code.GrownReturnPort.prune_pending is not prune
        grown_code._psp(1.0, 2.0)  # a forward-step call
        port = grown_code.GrownReturnPort.__new__(grown_code.GrownReturnPort)
        port.clock, port.pending = 0, [(0, -100.0), (1, 0.5)]
        port.prune_pending(2.0)  # bookkeeping: counted apart, never dropped
    assert grown_code._psp is psp and grown_code.GrownReturnPort.prune_pending is prune
    assert counter.ops == 1 and counter.bookkeeping_ops == 1


def test_amendment_j_every_arm_row_carries_its_bookkeeping_beside_its_work(ledger):
    bound, _ = g.planted_bound(SEED)
    res = g.run_bound_instance(bound, SEED, g.FinalJudgmentLog(ledger))
    arms = [a for a in (*jms.COMPETITORS, "no_prune") if a in res]
    assert arms and all(tuple(res[a].mask) in bound.bookkeeping_per_tick for a in arms)
    for a in arms:
        assert res[a].bookkeeping_per_tick == bound.bookkeeping_per_tick[tuple(res[a].mask)]


def test_amendment_j_a_dead_bookkeeping_meter_refuses(ledger):
    bound, _ = g.planted_bound(SEED)
    bound.bookkeeping_per_tick = type("Dead", (dict,), {"__setitem__": lambda *a: None})()
    with pytest.raises(g.MaskRefused, match="amendment J"):
        g.run_bound_instance(bound, SEED, g.FinalJudgmentLog(ledger))


# closed-mask rule (reviewers C+D, 2026-12-05): one red per G6 silencing site
def _linked(factory, reader, source, *, active=True):
    for row in factory["units"]:
        if row["unit_id"] == reader:
            row["pre"], row["active"] = [{"source": source}], active


def test_closed_mask_rule_apply_mask_refuses_a_root_off_with_its_active_reader_on():
    from snn_data_lake.growth.grown_cascade import SILENCING_SITES

    assert SILENCING_SITES["instruments/g6_mask_binding.py::apply_mask"]
    factory, birth, _ = g.planted_population(SEED, dup=1)
    dom = g.solved_domain(factory, birth, "c1d")
    a, b = [e[1] for e in dom if e[0] == "unit"][:2]
    _linked(factory, b, a)
    bit = {e: 1 for e in dom}
    with pytest.raises(g.MaskRefused, match=f"closed-mask rule: unit {a} is off"):
        g.apply_mask(factory, dom, tuple(0 if e == ("unit", a) else 1 for e in dom))
    both = tuple(0 if e in (("unit", a), ("unit", b)) else bit[e] for e in dom)
    assert g.check_closed(factory, dom, both) == {
        a: 2,
        b: 1,
    }  # the subtree size each result carries
    g.apply_mask(factory, dom, both)
    _linked(
        factory, b, a, active=False
    )  # a silenced reader is no descendant: the root may go alone
    assert g.check_closed(factory, dom, tuple(0 if e == ("unit", a) else 1 for e in dom)) == {a: 1}


def test_closed_mask_rule_a_reader_outside_the_domain_keeps_its_root_on():
    factory, birth, _ = g.planted_population(SEED, dup=1)
    dom = g.solved_domain(factory, birth, "c1d")
    a = next(e[1] for e in dom if e[0] == "unit")
    outside = max(r["unit_id"] for r in factory["units"]) + 1
    factory["units"].append({"unit_id": outside, "active": True, "pre": [{"source": a}]})
    with pytest.raises(g.MaskRefused, match=rf"descendants \[{outside}\]"):
        g.check_closed(factory, dom, tuple(0 if e == ("unit", a) else 1 for e in dom))


def test_closed_mask_rule_save_winner_refuses_an_open_winner_before_any_row(ledger):
    from snn_data_lake.growth.grown_cascade import SILENCING_SITES

    assert SILENCING_SITES["instruments/g6_mask_binding.py::save_winner"]
    bound, _ = g.planted_bound(SEED)
    res = g.run_bound_instance(bound, SEED, g.FinalJudgmentLog(ledger))
    passed = [a for a in res["_prepared"] if res[a].future_ok and res[a].retention_ok]
    row = next(r for a, r in res["_prepared"].items() if a in passed and r["pruned"])
    factory = copy.deepcopy(bound.factory)
    root = next(e[1] for e in bound.domain if e[0] == "unit" and str(e[1]) == row["pruned"][0])
    outside = max(r["unit_id"] for r in factory["units"]) + 1
    factory["units"].append({"unit_id": outside, "active": True, "pre": [{"source": root}]})
    n = len(ledger.events())
    store = {"checkpoint": g.MaskedNetwork(bound.factory, bound.domain).checkpoint()}
    with pytest.raises(g.MaskRefused, match="closed-mask rule"):
        g.save_winner(ledger, factory, bound.domain, row, store=store)
    assert len(ledger.events()) == n, "an open winner writes no row"


def test_amendment_k_the_bound_problem_projects_to_closed_and_pins_outside_readers():
    factory, birth, _ = g.planted_population(SEED, dup=1)
    dom = g.solved_domain(factory, birth, "c1d")
    a, b, c = [e[1] for e in dom if e[0] == "unit"][:3]
    _linked(factory, b, a)
    outside = max(r["unit_id"] for r in factory["units"]) + 1
    factory["units"].append({"unit_id": outside, "active": True, "pre": [{"source": c}]})
    bound = g.BoundMaskProblem.__new__(g.BoundMaskProblem)
    bound.factory, bound.domain = factory, dom
    raw = tuple(0 if e in (("unit", a), ("unit", c)) else 1 for e in dom)
    got = bound.close(raw)
    assert got[dom.index(("unit", b))] == 0 and got[dom.index(("unit", c))] == 1
    g.check_closed(factory, dom, got)
    assert bound.close(got) == got


def test_amendment_k_the_pinned_set_is_exactly_the_units_reaching_outside_and_is_fixed():
    factory, birth, _ = g.planted_population(SEED, dup=1)
    dom = g.solved_domain(factory, birth, "c1d")
    a, b, c, d = [e[1] for e in dom if e[0] == "unit"][:4]
    _linked(
        factory, b, a
    )  # a <- b, and b has an active reader outside: b pinned, and a (its ancestor)
    outside = max(r["unit_id"] for r in factory["units"]) + 1
    factory["units"].append({"unit_id": outside, "active": True, "pre": [{"source": b}]})
    factory["units"].append({"unit_id": outside + 1, "active": False, "pre": [{"source": c}]})
    bound = g.BoundMaskProblem.__new__(g.BoundMaskProblem)
    bound.factory, bound.domain, bound.n = factory, dom, len(dom)
    plan = bound._plan()
    in_dom = {e[1] for e in dom if e[0] == "unit"}
    reach = sorted(u for u in in_dom if g.subtree(factory, u) - in_dom)
    assert (
        plan["pinned_units"] == reach == sorted([a, b])
    )  # c's outside reader is inactive: not pinned
    assert bound.pinned == tuple(sorted(dom.index(("unit", u)) for u in (a, b)))
    m = jms.Meter(bound)
    m.propose(tuple(0 if e == ("unit", d) else 1 for e in dom))
    assert m.proposals[-1] == (bound.n - 3, bound.n - 3, 0)  # sizes count free elements only
    rec = g.pinned_record(bound)
    n_units = len(in_dom)
    assert (rec["count"], rec["domain_units"], rec["near_trivial"]) == (
        2,
        n_units,
        2 / n_units > 0.5,
    )
    factory["units"][-1]["active"] = True  # a reader set moving mid-search refuses, never re-pins
    with pytest.raises(g.MaskRefused, match="reader set changed"):
        bound.close(jms._full(bound.n))


def test_amendment_k_a_mostly_pinned_domain_is_recorded_as_near_trivial():
    factory, birth, _ = g.planted_population(SEED, dup=1)
    dom = g.solved_domain(factory, birth, "c1d")
    units = [e[1] for e in dom if e[0] == "unit"]
    top = max(r["unit_id"] for r in factory["units"])
    for k, u in enumerate(units[: len(units) // 2 + 1]):
        factory["units"].append({"unit_id": top + 1 + k, "active": True, "pre": [{"source": u}]})
    bound = g.BoundMaskProblem.__new__(g.BoundMaskProblem)
    bound.factory, bound.domain, bound.n = factory, dom, len(dom)
    rec = g.pinned_record(bound)
    assert rec["count"] == len(units) // 2 + 1 and rec["near_trivial"]
