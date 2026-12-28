"""G6 part (d): the saved network re-solves its problem on `future_d` in a fresh process
(`g6_mask_binding.resolve_saved`, `decide_d`). Fixture only: the planted population, on (d)'s own
dev and red seeds (12301, 12331)."""

import copy
import json
import subprocess
import sys

import pytest

from snn_data_lake.growth.growth_loop import BudgetValues, Ledger
from snn_data_lake.instruments import g6_mask_binding as g
from snn_data_lake.instruments import joint_mask_search as jms
from snn_data_lake.readout import taught_problems as tp

DEV, RED = 12301, 12331
VALUES = BudgetValues(first=52, beta=1.5, k_max=3)
C1D = tp.PROBLEMS["c1d"]


def _as_another_process(monkeypatch):
    """The reds below run both arms here; only the first test starts a real second process."""
    monkeypatch.setattr(g, "PROCESS_ID", "another process")


def _save(tmp_path, seed, *, keep=None):
    """A judged, committed winner. `keep(e)` picks the mask by hand (a red); None = the first
    arm of a real search that solved `future` (a winner may instead memorise validation)."""
    ledger = Ledger(tmp_path / "brain_lake.bin", VALUES)
    bound, spec = g.planted_bound(seed, ledger=ledger, dup=1)
    log = g.FinalJudgmentLog(ledger)
    if keep is None:
        prepared = g.run_bound_instance(bound, seed, log)["_prepared"]
        row = next(
            prepared[r["arm"]]
            for r in ledger.events()
            if r["kind"] == g.FINAL_KIND and r["stage"] == "result" and r["future_ok"]
        )
    else:
        mask = tuple(int(keep(e)) for e in bound.domain)
        row = g.prepared_row(bound.domain, mask, f"g6d:{seed}:red", 0)
        log.consume(seed, "red", row, mask, lambda m: (True, True))
    store = {"checkpoint": g.MaskedNetwork(bound.factory, bound.domain).checkpoint()}
    _, net = g.save_winner(ledger, bound.factory, bound.domain, row, store=store)
    return ledger, bound, net, row, g.PlantedReader(spec)


FRESH = """
import json, sys
from pathlib import Path
from test_g6_saved_resolve import C1D, VALUES, Ledger, g
home, seed = Path(sys.argv[1]), int(sys.argv[2])
ledger = Ledger(home / "brain_lake.bin", VALUES)
base = json.loads((home / "population.json").read_text(encoding="utf-8"))
row = [r for r in ledger.events() if r["kind"] == "sleep_mask_prepared"][-1]
net = g.MaskedNetwork(base, g.solved_domain(base, ledger.birth_records(), "c1d"))
net.apply_mask(row)
reader = g.PlantedReader(g.planted_population(seed, dup=1)[2])
got = g.resolve_saved(ledger, net, row, reader, C1D, seed)
print("solved", got["solved"])
"""


@pytest.mark.pool  # a child python beside xdist workers
def test_a_fresh_process_re_solves_from_the_saved_home_and_matches_the_twin(tmp_path):
    ledger, bound, net, row, reader = _save(tmp_path, DEV)
    (tmp_path / "population.json").write_text(json.dumps(bound.factory), encoding="utf-8")
    assert g.decide_d(ledger, DEV, row)[0] == "REFUSED"
    twin = g.resolve_saved(ledger, net, row, reader, C1D, DEV, arm="twin")
    assert twin["solved"] and len(twin["answers"]) == 48
    out = subprocess.run(
        [sys.executable, "-B", "-c", FRESH, str(tmp_path), str(DEV)],
        cwd=__file__.rsplit("test_g6", 1)[0],
        capture_output=True,
        text=True,
        timeout=300,
        check=False,
    )
    assert out.returncode == 0, out.stdout + out.stderr
    assert out.stdout.strip().endswith("solved True")
    again = Ledger(tmp_path / "brain_lake.bin", VALUES)
    assert g.decide_d(again, DEV, row) == ("PASS", "")
    with pytest.raises(jms.SelectionLeak, match="already read"):
        g.resolve_saved(again, net, row, reader, C1D, DEV)


def test_a_save_that_omits_the_feed_synapses_does_not_re_solve(tmp_path, monkeypatch):
    """C14: the units and their readouts are saved, their feed is not."""
    ledger, _, net, row, reader = _save(tmp_path, RED, keep=lambda e: e[0] != "feed")
    for arm in g.RESOLVE_ARMS:
        assert not g.resolve_saved(ledger, net, row, reader, C1D, RED, arm=arm)["solved"]
        _as_another_process(monkeypatch)
    assert g.decide_d(ledger, RED, row) == (
        "FAIL",
        "the saved network does not solve its problem on future_d",
    )


def test_a_restored_network_that_lost_a_carrier_is_refused_before_the_set_is_opened(tmp_path):
    ledger, _, net, row, reader = _save(tmp_path, RED, keep=lambda e: True)
    net.factory["w_feed"][0][0] = 0.0
    with pytest.raises(g.MaskRefused, match="not the committed one"):
        g.resolve_saved(ledger, net, row, reader, C1D, RED)
    assert not [r for r in ledger.events() if r["kind"] == g.RESOLVE_KIND]


def _leaves(node, path=()):
    """Every number, flag, text or None in a nested carrier, as (path, value)."""
    if isinstance(node, dict):
        for k in node:
            yield from _leaves(node[k], (*path, k))
    elif isinstance(node, (list, tuple)):
        for i, v in enumerate(node):
            yield from _leaves(v, (*path, i))
    else:
        yield path, node


def test_every_kind_of_change_to_the_restored_network_is_refused(tmp_path):
    """Reviewer C, 2026-12-28: one leaf of every carrier field in turn (feed, readout weight,
    threshold, flag), then one mask entry. A digest that leaves a field out would pass one."""
    ledger, bound, net, row, reader = _save(tmp_path, RED, keep=lambda e: True)
    good, fields = net.factory, {}
    for path, value in _leaves(good):
        fields.setdefault(tuple(k for k in path if isinstance(k, str)), (path, value))
    assert ("w_feed",) in fields and len(fields) > 5
    for path, value in fields.values():
        net.factory = copy.deepcopy(good)
        node = net.factory
        for k in path[:-1]:
            node = node[k]
        if isinstance(node, tuple):
            continue  # immutable: cannot be changed in place
        node[path[-1]] = (
            (not value)
            if isinstance(value, bool)
            else (value + 1 if isinstance(value, (int, float)) else "changed")
        )
        with pytest.raises(g.MaskRefused, match="not the committed one"):
            g.resolve_saved(ledger, net, row, reader, C1D, RED)
    net.factory = good
    net.mask = (0, *net.mask[1:])
    with pytest.raises(g.MaskRefused, match="not the committed one"):
        g.resolve_saved(ledger, net, row, reader, C1D, RED)
    assert not [r for r in ledger.events() if r["kind"] == g.RESOLVE_KIND]


def test_a_crash_after_the_open_row_leaves_the_read_used(tmp_path):
    ledger, _, net, row, reader = _save(tmp_path, RED, keep=lambda e: True)

    def dies(factory, turns):
        assert all(t.label is None for t in turns), "the reader saw a label"
        raise RuntimeError("planted")

    reader.route = dies
    with pytest.raises(RuntimeError, match="planted"):
        g.resolve_saved(ledger, net, row, reader, C1D, RED)
    with pytest.raises(jms.SelectionLeak, match="already read"):
        g.resolve_saved(ledger, net, row, reader, C1D, RED)
    assert g.decide_d(ledger, RED, row)[0] == "REFUSED"


def test_an_unjudged_unsaved_or_spent_network_is_refused(tmp_path):
    ledger, bound, net, row, reader = _save(tmp_path, RED, keep=lambda e: True)
    with pytest.raises(g.MaskRefused, match="never judged"):
        g.resolve_saved(ledger, net, row, reader, C1D, RED + 1)
    with pytest.raises(g.MaskRefused, match="spent"):
        g.resolve_saved(ledger, net, row, reader, C1D, 9903)
    mask = (1,) * len(bound.domain)
    other = g.prepared_row(bound.domain, mask, "g6d:unsaved", 1)
    g.FinalJudgmentLog(ledger).consume(RED, "other", other, mask, lambda m: (True, True))
    with pytest.raises(g.MaskRefused, match="never saved"):
        g.resolve_saved(ledger, net, other, reader, C1D, RED)


def test_both_arms_in_one_process_are_refused(tmp_path):
    """Reviewer E, 2026-12-28: `fresh` was only the caller's word."""
    ledger, _, net, row, reader = _save(tmp_path, RED, keep=lambda e: True)
    for arm in g.RESOLVE_ARMS:
        assert g.resolve_saved(ledger, net, row, reader, C1D, RED, arm=arm)["solved"]
    assert g.decide_d(ledger, RED, row) == ("REFUSED", "both arms ran in one process")


def test_arms_that_read_two_problems_are_refused(tmp_path, monkeypatch):
    ledger, _, net, row, reader = _save(tmp_path, RED, keep=lambda e: True)
    g.resolve_saved(ledger, net, row, reader, C1D, RED, arm="twin")
    _as_another_process(monkeypatch)
    reader.route = lambda factory, turns: None  # the planted reader knows c1d's words only
    g.resolve_saved(ledger, net, row, reader, tp.PROBLEMS["ac1d"], RED)
    assert g.decide_d(ledger, RED, row) == ("REFUSED", "the arms read different problems")


@pytest.mark.parametrize("judged", [(False, True), (True, False)])
def test_a_mask_that_failed_its_judgment_is_neither_saved_nor_read(tmp_path, judged):
    ledger = Ledger(tmp_path / "brain_lake.bin", VALUES)
    bound, spec = g.planted_bound(RED, ledger=ledger, dup=1)
    mask = (1,) * len(bound.domain)
    row = g.prepared_row(bound.domain, mask, f"g6d:{RED}:failed", 0)
    g.FinalJudgmentLog(ledger).consume(RED, "red", row, mask, lambda m: judged)
    net = g.MaskedNetwork(bound.factory, bound.domain)
    store = {"checkpoint": net.checkpoint()}
    with pytest.raises(g.MaskRefused, match="failed its judgment"):
        g.save_winner(ledger, bound.factory, bound.domain, row, store=store)
    with pytest.raises(g.MaskRefused, match="failed its judgment"):
        g.resolve_saved(ledger, net, row, g.PlantedReader(spec), C1D, RED)


def test_a_fresh_process_that_answers_differently_fails(tmp_path, monkeypatch):
    ledger, _, net, row, reader = _save(tmp_path, RED, keep=lambda e: True)
    assert g.resolve_saved(ledger, net, row, reader, C1D, RED, arm="twin")["solved"]
    real, calls = reader.route, []

    def one_wrong(factory, turns):
        calls.append(turns)
        return None if len(calls) == 7 else real(factory, turns)

    reader.route = one_wrong
    _as_another_process(monkeypatch)
    assert not g.resolve_saved(ledger, net, row, reader, C1D, RED)["solved"]
    assert g.decide_d(ledger, RED, row)[1].startswith("the fresh process answers differently")
