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
    }


@pytest.fixture
def registry(tmp_path, monkeypatch):
    from snn_data_lake.readout.posed_problem import PosedActor

    monkeypatch.setenv("NORD_HOME", str(tmp_path / "home"))
    (tmp_path / "home").mkdir()
    ledger = Ledger(tmp_path / "lake.bin", BudgetValues(52, None))
    f1, f2 = _factory(ledger, "ii.xor", [0, 1]), _factory(ledger, "ii.twin", [2, 3])
    births = ledger.birth_records()
    actors = {"ii.xor": PosedActor(f1, births), "ii.twin": PosedActor(f2, births)}
    return actors, births, ledger


def test_domain_is_the_actors_real_units_feeds_readouts_and_returns(registry):
    actors, births, _ = registry
    bound = pb.posed_bound(actors, "ii.xor", births)
    assert {e[1] for e in bound.domain} == {0, 1}, (
        "the other problem's units are never in the domain"
    )
    # per unit: 1 unit + 2 nonzero feeds + 6 eligible readouts + 2 return attachments
    assert bound.n == 2 * (1 + 2 + 6 + 2) + 6
    assert bound.cost(jms._full(bound.n)) == bound.n


def test_a_registry_with_no_old_problem_is_refused(registry):
    actors, births, _ = registry
    with pytest.raises(g.MaskRefused, match="no old posed problem"):
        pb.posed_bound({"ii.xor": actors["ii.xor"]}, "ii.xor", births)


def test_only_the_brains_own_rule_arm_is_bound(registry, tmp_path):
    from snn_data_lake.readout.posed_problem import PosedActor

    actors, births, ledger = registry
    other = PosedActor(_factory(ledger, "aii", [4], arm="RSTDP_BYPASS"), ledger.birth_records())
    with pytest.raises(g.MaskRefused, match="RSTDP_BRAIN arm only"):
        pb.PosedReader({**actors, "aii": other}, "aii", ledger.birth_records())


def test_refit_teaches_a_staged_copy_and_never_the_live_actors(registry):
    actors, births, _ = registry
    before = {pid: copy.deepcopy(a.state_dict()) for pid, a in actors.items()}
    bound = pb.posed_bound(actors, "ii.xor", births)
    full = jms._full(bound.n)
    staged = bound.reader.refit(g.apply_mask(bound.factory, bound.domain, full), bound._teach)
    assert staged is not actors["ii.xor"]
    assert staged.teaches == sum(len(epoch) for epoch in bound._teach) > 0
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
    staged = bound.reader.refit(g.apply_mask(bound.factory, dom, mask), bound._teach)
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
