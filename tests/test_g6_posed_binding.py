"""G6 / T114 part (b): the real reader/refit binding to the posed actors (Luan's Dec 5 ruling:
the per-mask refit is ONE teaching pass with the brain's own rule). Two standalone born PosedActors
on one ledger lake; no Brain. The population is NOT taught to solve its problem: mechanics only."""

import copy

import pytest

from snn_data_lake.growth.growth_loop import BudgetValues, Ledger
from snn_data_lake.instruments import g6_mask_binding as g
from snn_data_lake.instruments import g6_posed_binding as pb
from snn_data_lake.instruments import joint_mask_search as jms


def _factory(ledger, pid, ids, *, arm="RSTDP_BRAIN"):
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.growth.growth_loop import make_admission
    from snn_data_lake.readout import _IXN_INTENTS
    from snn_data_lake.readout.posed_problem import unit_rows
    from snn_data_lake.readout.taught_problems import PROBLEMS

    labels = tuple(_IXN_INTENTS)
    units = tuple(GrownUnit(i, (0.1,) * 52, 0.5, 12, 1, (0.0,) * len(labels)) for i in ids)
    ledger.open_problem(pid, PROBLEMS[pid].n_teach_codes(0))
    admission = make_admission(
        site=(0.5 / 14, 1.5 / 4), centre_um=(0.0, 0.0), density_per_mm2=2.7e4, seed=9000
    )
    rows, ticket = admission(
        units, pid, 0, resolve_problem=lambda p: p == pid, known_unit=ledger.known_unit
    )
    ledger.record_units(units, rows, pid, 0)
    ledger.record_spend(pid, len(units), 3)
    ticket.consume(rows)
    w_feed = [[0.0] * len(units) for _ in range(256)]
    for j in range(len(units)):
        w_feed[j][j], w_feed[j + 7][j] = 0.3, 0.2
    return {
        "problem_id": pid,
        "labels": list(labels),
        "seed": 0,
        "arm": arm,
        "population_origin": "born",
        "units": unit_rows(units),
        "birth_rows": [r for r in ledger.birth_records().values() if r["problem_id"] == pid],
        "w_feed": w_feed,
        "t_post_g": 15.0,
        "source_signs": {label: 1 for label in labels},
        "attachments": [
            {
                "source": label,
                "target": u.unit_id,
                "sign": 1,
                "weight": 0.2,
                "delay": 0,
                "receipt": "1" * 64,
            }
            for label in labels[:2]
            for u in units
        ],
        "out_eligible": [[True] * len(labels) for _ in units],
        # eligibility row r1 (A+B 2026-12-06 21:42Z): every live bind carries the per-event trace
        # marker (Brain._g9_trace_marker); a pre-marker return port refuses to learn
        # (G9_RETURN_TRACE_PREFIX)
        "trace": "per_event",
    }


@pytest.fixture
def registry(tmp_path, monkeypatch):
    from snn_data_lake.readout.posed_problem import PosedActor

    monkeypatch.setenv("NORD_HOME", str(tmp_path / "home"))
    (tmp_path / "home").mkdir()
    ledger = Ledger(tmp_path / "lake.bin", BudgetValues(52, None))
    f1, f2 = _factory(ledger, "ii.xor", [0, 1]), _factory(ledger, "ii.twin", [2, 3])
    births = ledger.birth_records()
    from snn_data_lake.engine.brain import make_reservoir

    pool = make_reservoir(12101)  # the brain's own factory; staged reads fork it (F32)
    actors = {
        pid: PosedActor(f, births, lambda: pool) for pid, f in (("ii.xor", f1), ("ii.twin", f2))
    }
    return actors, births, ledger


def test_domain_is_the_actors_real_units_feeds_readouts_and_returns(registry):
    actors, births, _ = registry
    bound = pb.posed_bound(actors, "ii.xor", births)
    assert {e[1] for e in bound.domain} == {0, 1}, (
        "the other problem's units are never in the domain"
    )
    # per unit: 1 unit + 2 nonzero feeds + 2 return attachments. No brain is passed, so nothing
    # reads the label weights: all 18 readout elements LEAVE the domain, by name (fail closed).
    assert bound.n == 2 * (1 + 2 + 2)
    assert len(bound.excluded["readout"]) == 18
    assert not any(e[0] == "readout" for e in bound.domain)
    assert bound.cost(jms._full(bound.n)) == bound.n


def test_a_registry_with_no_old_problem_is_refused(registry):
    actors, births, _ = registry
    with pytest.raises(g.MaskRefused, match="no old posed problem"):
        pb.posed_bound({"ii.xor": actors["ii.xor"]}, "ii.xor", births)


def test_only_the_brains_own_rule_arm_is_bound(registry, tmp_path):
    from snn_data_lake.readout.posed_problem import PosedActor

    actors, births, ledger = registry
    other = PosedActor(
        _factory(ledger, "aii", [4], arm="RSTDP_D"),  # production, not the brain's own rule
        ledger.birth_records(),
        actors["ii.xor"].reader.reservoir_of,
    )
    with pytest.raises(g.MaskRefused, match="RSTDP_BRAIN arm only"):
        pb.PosedReader({**actors, "aii": other}, "aii", ledger.birth_records())


def test_refit_teaches_a_staged_copy_and_never_the_live_actors(registry):
    actors, births, _ = registry
    before = {pid: copy.deepcopy(a.state_dict()) for pid, a in actors.items()}
    bound = pb.posed_bound(actors, "ii.xor", births)
    full = jms._full(bound.n)
    staged = bound.reader.refit(g.apply_mask(bound.factory, bound.domain, full), bound._teach)
    assert staged["ii.xor"] is not actors["ii.xor"]
    assert staged["ii.xor"].teaches == sum(len(epoch) for epoch in bound._teach) > 0
    assert staged["ii.twin"].teaches == 0, "an old problem is restored and masked, never taught"
    bound.evaluate(full)
    assert {pid: a.state_dict() for pid, a in actors.items()} == before
    bound.check_reversible()


def test_the_mask_reaches_the_staged_actor_and_a_masked_return_is_not_relearned(registry):
    actors, births, _ = registry
    bound = pb.posed_bound(actors, "ii.xor", births)
    mask = list(jms._full(bound.n))
    dom = bound.domain
    unit1 = dom.index(("unit", 1))
    feed0 = next(i for i, e in enumerate(dom) if e[:2] == ("feed", 0))
    ret0 = next(i for i, e in enumerate(dom) if e[:2] == ("return", 0))
    mask[unit1] = mask[feed0] = mask[ret0] = False
    staged = bound.reader.refit(g.apply_mask(bound.factory, dom, mask), bound._teach)["ii.xor"]
    assert [u.active for u in staged.units] == [True, False]
    assert staged.feed[dom[feed0][2]][0] == 0.0
    k = [(r["target"], r["source"]) for r in staged.port.rows].index((0, dom[ret0][2]))
    assert staged.port.weights[k] == 0.0


def test_reads_are_repeatable_and_silencing_every_unit_removes_all_kernel_work(registry):
    actors, births, _ = registry
    bound = pb.posed_bound(actors, "ii.xor", births)
    full = jms._full(bound.n)
    assert bound.evaluate(full) == bound.evaluate(full), "each read starts from the same state"
    assert bound.work_per_tick(full) > 0.0
    silenced = tuple(e[0] != "unit" for e in bound.domain)
    assert bound.work_per_tick(silenced) == 0.0 and bound.cost(silenced) == 0


def test_every_arm_runs_on_the_real_binding_and_final_judgments_are_durable(registry):
    actors, births, ledger = registry
    bound = pb.posed_bound(actors, "ii.xor", births)
    log = g.FinalJudgmentLog(ledger)
    res = g.run_bound_instance(bound, 0, log)
    arms = {k for k in res if not k.startswith("_")}
    assert arms == {"no_prune", "incumbent", "greedy", "random", "SA"}
    assert bound.reads["future"] == bound.reads["retention_final"] == len(arms)
    assert all(log.consumed(0, arm) for arm in arms)
    bound.check_reversible()


class _Ixn:
    responses = ["A", "B"]

    def __init__(self):
        self._replay = [([float(i)], "A" if i % 2 else "B", f"k{i}") for i in range(5)]
        self._replay.append(([9.0], 0.5, "scalar"))  # a scalar reward is not a taught pair

    def respond(self, stimulus):
        return "A" if int(stimulus[0]) % 2 else "B"


class _LL:
    def classify(self, x):
        return x


def _stub_brain(actors, ll_learned=1):
    from types import SimpleNamespace

    return SimpleNamespace(
        _g9_actors=actors,
        brain=SimpleNamespace(_ixn=_Ixn()),
        _ll=_LL(),
        _ll_i=ll_learned,
        _ll_tasks=[{"test": [(i, i) for i in range(4)]}, {"test": [(0, 0)]}],
    )


def test_legacy_tasks_freeze_taught_pairs_and_learned_lifelong_tasks_split_by_parity():
    from snn_data_lake.instruments import g6_legacy_adapters as la

    brain = _stub_brain({})
    tasks = la.legacy_tasks(brain)
    assert [it[2] for it in tasks["ixn"]] == ["B", "A", "B", "A", "B"] and set(tasks) == {
        "ixn",
        "ll:0",
    }
    select, final, bound = la.legacy_task_sets({**tasks, "ll:9": [("ll", 0, 0)]})
    assert bound == ("ixn", "ll:0"), "a one-item task cannot fill both sets and is not bound"
    assert len(select) == 3 + 2 and len(final) == 2 + 2
    assert all(la.read_legacy(brain, it) for it in select + final)
    assert not la.read_legacy(brain, ("ll", 1, 2))


class _Toy:
    def __init__(self):
        self.W = [[0.0, 1.0], [1.0, 0.0]]


def _toy_adapters(la, units_at):
    """Zero-unit overlays everywhere, a 2-unit toy at each `units_at` path -> (adapters, toys)."""
    ads, toys = {p: la.UnitOverlay(p, [("unit", 0, [])]) for p in la.BUILDERS}, {}
    for path in units_at:
        toys[path] = _Toy()
        acc = la.Accessor(toys[path], "W")
        ads[path] = la.UnitOverlay(path, [("neuron", 2, [(acc, 0), (acc, 1)])])
    return ads, toys


def test_the_staged_arm_refuses_a_population_that_is_neither_judged_nor_on_the_list(
    registry, monkeypatch
):
    from snn_data_lake.instruments import g6_legacy_adapters as la

    actors, births, _ = registry
    brain = _stub_brain(actors)
    brain.brain._ixn._replay = []  # no taught pairs: the learner is unjudged, and not on the list
    ads, _ = _toy_adapters(la, ["Brain.brain._ixn"])
    monkeypatch.setattr(la, "adapters_for", lambda b: ads)
    with pytest.raises(g.MaskRefused, match="neither judged nor on the list"):
        pb.eligible_judged_bound(brain, "ii.xor", births, today="2026-12-05")
    assert set(pb.LEFT_OUT) < set(la.BUILDERS) and "Brain.brain._ixn" not in pb.LEFT_OUT


def test_the_staged_arm_expires_with_its_list(registry, monkeypatch):
    from snn_data_lake.instruments import g6_legacy_adapters as la

    actors, births, _ = registry
    monkeypatch.setattr(la, "adapters_for", lambda b: _toy_adapters(la, [])[0])
    with pytest.raises(g.MaskRefused, match="expired"):
        pb.eligible_judged_bound(_stub_brain(actors), "ii.xor", births, today="2027-03-01")


def test_the_staged_arm_masks_born_and_judged_units_and_watches_the_left_out_ones(
    registry, monkeypatch
):
    from snn_data_lake.instruments import g6_legacy_adapters as la

    actors, births, _ = registry
    ads, toys = _toy_adapters(la, ["Brain.brain._ixn", "Brain.attractor"])
    monkeypatch.setattr(la, "adapters_for", lambda b: ads)
    bound = pb.eligible_judged_bound(_stub_brain(actors), "ii.xor", births, today="2026-12-05")
    assert {e[1] for e in bound.domain if e[0] == "unit"} == {0, 1, 2, 3}
    assert {e[1] for e in bound.domain if e[0] == "legacy"} == {"Brain.brain._ixn"}
    assert bound.excluded["left_out"]["Brain.attractor"] == 2, (
        "left out by name, with its unit count"
    )
    assert set(bound.excluded["left_out"]) == set(la.BUILDERS) - {"Brain.brain._ixn"}
    full = list(jms._full(bound.n))
    first = bound.evaluate(full)
    off_old = full[:]
    off_old[bound.domain.index(("unit", 2))] = False
    bound.evaluate(
        off_old
    )  # an old problem's unit is silenced on ITS staged actor for the old-task read
    staged = bound.reader.refit(g.apply_mask(bound.factory, bound.domain, off_old), bound._teach)
    assert [u.active for u in staged["ii.twin"].units] == [False, True]
    assert bound.evaluate(full) == first
    bound.check_reversible()
    # the guard: a left-out population whose state moves during a masked read refuses the read
    toys["Brain.attractor"].W[0][1] = 7.0
    with pytest.raises(g.MaskRefused, match="left-out population changed"):
        bound.evaluate(full)


def test_planted_red_dropping_a_label_weight_a_taught_pair_uses_fails_retention(registry):
    from snn_data_lake.readout.posed_problem import actor_context

    actors, births, _ = registry
    brain = _stub_brain(actors)
    ixn = brain.brain._ixn
    ixn._replay = [([float(i)], "A", f"k{i}") for i in range(4)]
    ixn._g9_context = actor_context(actors["ii.xor"])
    # the chat read answers "A" only through unit 0's label weight 0 being eligible
    ixn.respond = lambda stim: "A" if ixn._g9_context["out_eligible"][0][0] else "B"
    bound = pb.posed_bound(actors, "ii.xor", births, brain=brain)
    weight = bound.domain.index(("readout", 0, 0))
    assert not bound.excluded["readout"], "a read consumes this problem's label weights: they stay"
    full = list(jms._full(bound.n))
    kept = bound._retention(
        bound.reader.refit(g.apply_mask(bound.factory, bound.domain, full), bound._teach),
        final=False,
    )
    dropped = full[:]
    dropped[weight] = False
    red = bound._retention(
        bound.reader.refit(g.apply_mask(bound.factory, bound.domain, dropped), bound._teach),
        final=False,
    )
    taught = slice(
        len(kept) - 2, None
    )  # the two select-set taught pairs follow the old posed episodes
    assert all(kept[taught]) and not any(red[taught])
    assert kept[: len(kept) - 2] == red[: len(red) - 2], (
        "the posed old-task reads never see that weight"
    )


def test_label_weights_leave_the_domain_when_the_chat_learner_reads_another_problem(registry):
    from snn_data_lake.readout.posed_problem import actor_context

    actors, births, _ = registry
    brain = _stub_brain(actors)
    brain.brain._ixn._g9_context = actor_context(actors["ii.twin"])
    bound = pb.posed_bound(actors, "ii.xor", births, brain=brain)
    assert len(bound.excluded["readout"]) == 18 and bound.n == 10


def test_a_taught_pair_read_goes_through_the_masked_grown_context(registry):
    from snn_data_lake.readout.posed_problem import actor_context

    actors, births, _ = registry
    brain = _stub_brain(actors)
    ixn = brain.brain._ixn
    live = ixn._g9_context = actor_context(actors["ii.xor"])
    seen = []
    respond = ixn.respond

    def spy(stimulus):
        seen.append([u["active"] for u in ixn._g9_context["units"]])
        return respond(stimulus)

    ixn.respond = spy
    bound = pb.posed_bound(actors, "ii.xor", births, brain=brain)
    mask = list(jms._full(bound.n))
    mask[bound.domain.index(("unit", 1))] = False
    bound.evaluate(mask)
    assert seen and all(row == [True, False] for row in seen), "the read saw the MASKED units"
    assert ixn._g9_context is live, "the live grown context is put back after every read"


# ---- a grown brain: every posed actor reads ONE population (port step 2d-i)
@pytest.fixture
def grown(registry):
    """The registry's two problems on one population, joined as `Brain._g9_port_join` joins them.
    Each unit is heard by its own problem alone, as every grown unit is today, and ii.xor is
    solved and frozen."""
    from snn_data_lake.readout.posed_problem import PosedActor

    apart, births, _ = registry
    first = apart["ii.xor"]
    reservoir = first.reader.reservoir_of
    second = PosedActor(apart["ii.twin"].factory, births, reservoir, first.population)
    first.shared = True
    first.grow_view()
    people = first.population
    people.scopes = {u: ("ii.xor",) if u < 2 else ("ii.twin",) for u in range(4)}
    people.freeze("ii.xor", [0, 1])
    first.reader.solved = first.reader.line_stamp()
    return {"ii.xor": first, "ii.twin": second}, births


def _staged(bound, *off):
    mask = list(jms._full(bound.n))
    for element in off:
        mask[bound.domain.index(element)] = False
    return bound.reader.refit(g.apply_mask(bound.factory, bound.domain, mask), bound._teach)


def test_a_shared_population_lists_each_unit_once_as_separate_ones_did(registry, grown):
    apart, births, _ = registry
    actors, _ = grown
    assert [len(a.units) for a in actors.values()] == [4, 4], "both actors read all four units"
    # `apart`'s ii.twin never joined: its own segment is what the shared carrier must hold for it
    alone, both = pb.carrier({"ii.twin": apart["ii.twin"]}), pb.carrier(actors)
    assert [r["unit_id"] for r in both["units"]] == [0, 1, 2, 3]
    assert both["units"][2:] == alone["units"]
    assert [row[2:] for row in both["w_feed"]] == alone["w_feed"]
    assert [a for a in both["attachments"] if a["target"] > 1] == alone["attachments"]
    assert len(both["attachments"]) == 8
    bound = pb.posed_bound(actors, "ii.xor", births)
    assert {e[1] for e in bound.domain} == {0, 1}, "the other problem's units are never masked"


def test_a_unit_that_no_posed_actor_owns_is_refused(grown):
    actors, _ = grown
    with pytest.raises(g.MaskRefused, match=r"units \[2, 3\] stand in the population"):
        pb.carrier({"ii.xor": actors["ii.xor"]})


def test_staged_actors_share_one_masked_population_and_the_brains_own_is_untouched(grown):
    actors, births = grown
    people = actors["ii.xor"].population

    def state():
        return copy.deepcopy([people.state(), {p: a.state_dict() for p, a in actors.items()}])

    before = state()
    bound = pb.posed_bound(actors, "ii.xor", births)
    source = next(e[2] for e in bound.domain if e[:2] == ("return", 0))
    staged = _staged(bound, ("unit", 1), ("return", 0, source))
    xor, twin = staged["ii.xor"], staged["ii.twin"]
    assert xor.population is twin.population is not people
    assert [u.active for u in twin.units] == [True, False, True, True]
    weight = {
        (r["target"], r["source"]): w for r, w in zip(xor.port.rows, xor.port.weights, strict=True)
    }
    assert [k for k, w in weight.items() if w == 0.0 and k[0] != 1] == [(0, source)]
    assert all(weight[k] != 0.0 for k in weight if k[0] > 1), "the other problem's returns stay"
    bound.evaluate(jms._full(bound.n))
    assert state() == before and people.judged is False
    bound.check_reversible()


def test_a_solved_problem_is_taught_on_its_copy_alone(grown):
    from snn_data_lake.readout.posed_problem import PosedRefused

    actors, births = grown
    actors["ii.twin"].reader.solved = copy.deepcopy(actors["ii.xor"].reader.solved)
    bound = pb.posed_bound(actors, "ii.xor", births)
    staged = _staged(bound)
    assert staged["ii.twin"].reader.solved is not None, "the other problem's copy stays solved"
    assert staged["ii.xor"].teaches == sum(map(len, bound._teach)) > 0
    assert actors["ii.xor"].reader.solved is not None
    with pytest.raises(PosedRefused, match="G9_SOLVED_FROZEN"):  # the brain's own still refuses
        actors["ii.xor"]._effect(
            {
                "op": "teach",
                "problem_id": "ii.xor",
                "turns": [[t.text, t.role, t.label] for t in bound._teach[0][0]],
                "shifted_label": None,
                "neuron_mask": [True] * len(actors["ii.xor"].reader.learner.neurons),
                "return_mask": [True] * 8,
                "return_neutered": False,
            },
            event_id=f"{pb._EVENT_EPOCH}-0",
        )


def test_a_unit_without_a_scope_is_missed_by_every_reader_that_hears_it(grown):
    """It stays its own problem's unit; the other problem's retention read meets the mask through
    the one population. A unit with a scope reaches its own reader alone."""
    actors, births = grown
    people = actors["ii.xor"].population
    turns = [(t.text, t.role, None) for t in pb.old_task_sets(actors, "ii.xor")._select[0][1]]

    def heard(*off):
        twin, got = _staged(pb.posed_bound(actors, "ii.xor", births), *off)["ii.twin"], []
        from snn_data_lake.readout import part_d as cells

        real = cells.pool_features
        cells.pool_features = lambda pool, text, feed: (
            got.append(feed),
            real(pool, text, feed=feed),
        )[1]
        try:
            pb._read(twin, [type("T", (), {"text": t, "role": r}) for t, r, _ in turns], 1)
        finally:
            cells.pool_features = real
        return got

    off = (("unit", 0), ("unit", 1))
    assert heard() == heard(*off), "scoped to ii.xor: ii.twin never heard it"
    people.scopes = {u: s for u, s in people.scopes.items() if u > 1}
    assert heard() != heard(*off), "without a scope everybody hears it, so its loss is judged"


def test_the_second_arm_masks_both_problems_units_on_a_shared_population(grown, monkeypatch):
    from snn_data_lake.instruments import g6_legacy_adapters as la

    actors, births = grown
    ads, _ = _toy_adapters(la, ["Brain.brain._ixn"])
    monkeypatch.setattr(la, "adapters_for", lambda b: ads)
    bound = pb.eligible_judged_bound(_stub_brain(actors), "ii.xor", births, today="2026-12-05")
    assert {e[1] for e in bound.domain if e[0] == "unit"} == {0, 1, 2, 3}
    off = list(jms._full(bound.n))
    off[bound.domain.index(("unit", 2))] = False
    bound.evaluate(off)
    bound.check_reversible()
