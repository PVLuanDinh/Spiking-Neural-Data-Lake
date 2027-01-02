"""A night step writes the posed carriers out once per map, and its digest keeps its bytes."""

import ast
import copy
import pathlib

import pytest

import snn_data_lake.engine.learner_records as records
import snn_data_lake.substrate.learner_events as le
from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

CARRIERS = {
    "gs.b": {"schema": "x", "mask": [True, False] * 50, "w": [0.1, -2.5e-17], "ids": ("a", 1)},
    "gs.a": {'quote " and ~the posed carriers': None, "deep": [{"k": [1, 2]}]},
}


@pytest.fixture
def learner():
    out = SpikingInteractionLearner(("A", "B"), 8, seed=3)
    out._g9_carriers = copy.deepcopy(CARRIERS)
    return out


def _whole(learner):
    return le._sha(le._state_without_counters(learner))


def test_the_digest_is_the_whole_states_own(learner):
    for _ in range(2):
        assert le.sleep_digests(learner, None)["weights_digest"] == _whole(learner)
        learner._cursor = (4, 2)  # the place in the journal moves at every step
    learner.neurons[0].w[0] += 1e-9
    assert le.sleep_digests(learner, None)["weights_digest"] == _whole(learner)
    learner._g9_carriers = {**learner._g9_carriers, "gs.c": {"w": [3.0]}}  # a publish: a new map
    assert le.sleep_digests(learner, None)["weights_digest"] == _whole(learner)
    learner._g9_carriers = {}
    assert le.sleep_digests(learner, None)["weights_digest"] == _whole(learner)


def test_the_carriers_are_written_out_once_per_map(learner, monkeypatch):
    seen, real = [], records.encode_carriers

    def encode(obj):
        seen.append(obj is learner._g9_carriers)
        return real(obj)

    monkeypatch.setattr(records, "encode_carriers", encode)
    for _ in range(3):
        le.sleep_digests(learner, None)
    assert sum(seen) == 1


def test_a_rollback_brings_the_same_carriers_back(tmp_path, monkeypatch):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    from snn_data_lake.engine.brain import make_brain

    b = make_brain(seed=0, persist=True)
    ixn = b.brain._ixn
    ixn._g9_carriers = carriers = copy.deepcopy(CARRIERS)
    before = _whole(ixn)
    saved = b._r2_snapshot(ixn)
    assert saved["carriers"] is carriers and ixn._g9_carriers is carriers
    ixn.neurons[0].w[0] += 0.5
    ixn._g9_carriers = {}
    b._r2_restore(ixn, saved)
    assert ixn._g9_carriers is carriers and _whole(ixn) == before


_EDITS = {"update", "pop", "popitem", "clear", "setdefault", "append", "extend", "insert", "remove"}


def _map_edits(source):
    """The lines that write into a published carrier map or a carrier read out of it."""
    bad = []
    tree = ast.parse(source)
    for fn in [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]:

        def published(node, names):
            return any(
                (isinstance(n, ast.Attribute) and n.attr == "_g9_carriers")
                or (isinstance(n, ast.Name) and n.id in names)
                for n in ast.walk(node)
            )

        names = set()
        for n in ast.walk(fn):
            if isinstance(n, ast.Assign) and isinstance(
                n.value, (ast.Attribute, ast.BoolOp, ast.Tuple)
            ):
                value, targets = n.value, n.targets
            elif isinstance(n, ast.For):
                value, targets = n.iter, [n.target]
            else:
                continue
            if published(value, set()):
                names |= {t.id for x in targets for t in ast.walk(x) if isinstance(t, ast.Name)}
        names -= {"ixn", "self"}  # the learner itself, in `carriers, ixn._g9_carriers = ...`
        for n in ast.walk(fn):
            if isinstance(n, ast.Subscript) and not isinstance(n.ctx, ast.Load):
                hit = published(n.value, names)
            elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute):
                hit = n.func.attr in _EDITS and published(n.func.value, names)
            else:
                continue
            if hit:
                bad.append((fn.name, ast.unparse(n)))
    return bad


def test_no_source_line_writes_into_a_published_carrier_map():
    """The digest keeps a map's text while it is the same object (reviewer B, 2027-01-02)."""
    for line in (
        "ixn._g9_carriers['p'] = {}",
        "ixn._g9_carriers.pop('p')",
        "now = ixn._g9_carriers or {}\n    now['p']['w'] = 1",
        "for p, c in ixn._g9_carriers.items():\n        c.update(w=1)",
    ):
        assert _map_edits(f"def f(ixn):\n    {line}\n"), line
    src = pathlib.Path(le.__file__).parents[1]
    found = {}
    for path in src.rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        if "_g9_carriers" in text and (bad := _map_edits(text)):
            found[path.name] = bad
    assert found == {}


def test_a_page_of_an_earlier_daemon_hears_that_its_stop_is_not_confirmed():
    """Reviewer A, 2027-01-02: it would wait for a ticket this process never gave."""
    import json
    import urllib.request
    from types import SimpleNamespace

    from snn_data_lake.infra import cockpit

    acts = cockpit.Acts()
    server = cockpit.serve(
        SimpleNamespace(correction_intents=lambda: ()), port=0, acts=acts, block=False
    )
    try:
        url = f"http://127.0.0.1:{server.server_address[1]}/api/act?id=7"

        def ask(**headers):
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers)) as got:
                return json.loads(got.read())

        assert ask() == ask(**{cockpit._ACT_HEADER: cockpit._ACT_TOKEN}) == {"pending": True}
        assert ask(**{cockpit._ACT_HEADER: "another process"}) == {
            "error": "the brain was restarted"
        }
    finally:
        server.shutdown()
        server.server_close()
