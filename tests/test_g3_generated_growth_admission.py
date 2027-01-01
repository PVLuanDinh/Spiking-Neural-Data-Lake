"""G3 amendment (l) (g3-growth-loop.md, 2026-12-15; g3-generated-growth-AMENDMENTS-DRAFT-1215.md
(l), (l) r1 L1-L8, r2 L9-L12): generated cap4d ids posed for growth. Reds, intents committed before
the build. Nothing here is a measurement; C16g itself is not run here."""

import inspect
import pathlib
import re

import pytest

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.readout import problem_generator_pure as pg
from snn_data_lake.readout import taught_problems as tp


def _served(family="cap4d", world=0):
    table = pg.cap_table()[family][world]
    position = next(i for i, q in enumerate(table) if q is not None)
    return f"gen.{family}.v1.w{world}.i{10 * position}"


@pytest.fixture
def opened(monkeypatch):
    """CAP_IN_SET on (G2 line) and a C16g PASS naming this table: monkeypatched, never set here."""
    monkeypatch.setattr(tp, "CAP_SCOREABLE", frozenset({"cap4d"}))  # G2 sec 8 switch
    monkeypatch.setitem(
        tp.C16G_PASSED, "cap4d", {"table": tp.capacity_table_digest(), "record": "fixture"}
    )


# L-R1: registered problems resolve exactly as before
def test_registered_problems_resolve_to_the_same_object():
    for pid, problem in tp.PROBLEMS.items():
        assert tp.growth_refusal(pid) is None
        assert tp.growth_problem(pid) is problem
        assert tp.is_growth_problem(problem)


# L-R2: a served cap4d id is refused today, and by each condition in turn
def test_a_served_cap4d_id_is_refused_today():
    pid = _served()
    assert tp.CAP_SCOREABLE == {"cap4d"} and tp.C16G_PASSED == {}  # flipped; no C16g
    assert tp.growth_refusal(pid) is not None
    with pytest.raises(KeyError):
        tp.growth_problem(pid)


def test_refused_without_a_c16g_pass(monkeypatch):
    monkeypatch.setattr(tp, "CAP_SCOREABLE", frozenset({"cap4d"}))  # G2 sec 8 switch
    assert "C16g" in tp.growth_refusal(_served())


def test_refused_when_the_c16g_pass_names_another_table(monkeypatch):
    monkeypatch.setattr(tp, "CAP_SCOREABLE", frozenset({"cap4d"}))  # G2 sec 8 switch
    monkeypatch.setitem(tp.C16G_PASSED, "cap4d", {"table": "0" * 64, "record": "x"})
    assert "another capacity table" in tp.growth_refusal(_served())


def test_admitted_with_every_condition(opened):
    pid = _served()
    assert tp.growth_refusal(pid) is None
    problem = tp.growth_problem(pid)
    assert problem.id == pid and problem.kind == "gen"


# L-R3: the list is closed: cap4r and cap4 stay out even with CAP_IN_SET True (L8)
@pytest.mark.parametrize("family", ["cap4r", "cap4"])
def test_other_capacity_families_stay_refused(opened, family, monkeypatch):
    monkeypatch.setitem(tp.C16G_PASSED, family, {"table": tp.capacity_table_digest()})
    assert "GENERATED_GROWTH_FAMILIES" in tp.growth_refusal(_served(family))


# L-R4: an id not served in the committed table is refused
def test_an_unserved_index_is_refused(opened):
    assert tp.growth_refusal("gen.cap4d.v1.w0.i99990") is not None
    assert tp.growth_refusal("gen.cap4d.v1.w7.i0") is not None


# L-R6 (L6): identity by id and kind, never by object
def test_generated_problem_objects_compare_by_id(opened):
    pid = _served()
    a, b = tp.growth_problem(pid), tp.growth_problem(pid)
    assert a is not b and tp.is_growth_problem(a) and tp.is_growth_problem(b)


# L-R5: the canonical adapter's identity check is unchanged; the generated one admits only (l) ids
def _learner(seed=9000):
    return tp.canonical_incumbent(seed)


def test_the_canonical_adapter_still_refuses_a_generated_problem(opened):
    with pytest.raises(ValueError, match="ii.xor/ii.twin/c1d"):
        gl.CanonicalGrowthAdapter(_learner(), tp.growth_problem(_served()), seed=9000)


def test_the_generated_adapter_refuses_a_registered_problem():
    with pytest.raises(ValueError, match="generated problem required"):
        gl.GeneratedGrowthAdapter(_learner(), tp.PROBLEMS["c1d"], seed=9000)


def test_the_generated_adapter_refuses_an_unadmitted_id():
    problem = pg.problem(_served())
    with pytest.raises(ValueError, match="admitted generated problem required"):
        gl.GeneratedGrowthAdapter(_learner(), problem, seed=9000)


def test_the_generated_adapter_admits_and_keeps_the_item_set_check(opened):
    problem = tp.growth_problem(_served())
    adapter = gl.GeneratedGrowthAdapter(_learner(), problem, seed=9000)
    assert len(adapter._texts) == problem.n_teach_codes(9000) == 4
    with pytest.raises(ValueError, match="SEED_BLOCK"):
        gl.GeneratedGrowthAdapter(_learner(54000), problem, seed=54000)


# L-R7 (L7): every registered-id site named by the lenses reads the one resolver
def test_the_sites_read_the_resolver():
    root = pathlib.Path(gl.__file__).resolve().parents[1]
    posed = (root / "readout" / "posed_problem.py").read_text(encoding="utf-8")
    left = re.findall(r"tp\.PROBLEMS(?:\[|\.get\(| for| *\n)", posed)
    # registered on purpose: the composite-parts check, and (landing batch 4, 2026-12-23) G2 2.19's
    # two compose reads: no generated id is a compose, and is_compose answers False for one
    assert posed.count("tp.PROBLEMS") == 3, left
    assert posed.count("tp.PROBLEMS.get(problem_id)") == 1  # is_compose
    assert posed.count('tp.PROBLEMS[factory["problem_id"]], "parts"') == 1  # compose_bind_check
    from snn_data_lake.readout import posed_problem as pp

    assert not pp.is_compose(_served())
    brain = (root / "engine" / "brain.py").read_text(encoding="utf-8")
    # composite held parts of a compose Q stay registered; the composite probe reads the resolver
    # (its parts may be problems of the shared home, 2026-12-27)
    assert brain.count("PROBLEMS[") == 1
    assert "lambda p: growth_refusal(p) is None" in brain
    eg = (root / "instruments" / "engine_generation.py").read_text(encoding="utf-8")
    assert "tp.PROBLEMS[" not in eg
    assert "tp.growth_problem(pid), actor.factory" in inspect.getsource(gl.CanonicalGrowthAdapter)


def test_pose_taught_dispatches_generated_ids():
    from snn_data_lake.growth.grower import Grower

    assert "GeneratedGrowthAdapter" in inspect.getsource(Grower.pose_taught)


def test_the_pin_is_unchanged():
    assert gl.CANONICAL_PROBLEMS == ("ii.xor", "ii.twin", "c1d")
    assert tp.GENERATED_GROWTH_FAMILIES == ("cap4d",)


# ---- as-built lens folds (A4, B2; 2026-12-15): reds' intents first ----


class _Stop(Exception):
    """Raised by the resolver spy once a site resolved its id: the site read the ONE resolver."""


@pytest.fixture
def spy(monkeypatch):
    """Wrap tp.growth_problem: record the id, resolve it for real, then stop the site."""
    seen = []
    real = tp.growth_problem

    def growth_problem(pid):
        seen.append(pid)
        real(pid)
        raise _Stop(pid)

    monkeypatch.setattr(tp, "growth_problem", growth_problem)
    return seen


def _actor(solved=None, pid=None):
    from types import SimpleNamespace

    from snn_data_lake.readout.posed_problem import PosedActor

    # `pre=()`: a fixture field only (T6c DESIGN-1221 r2, lens A 5): the retire op now reads every
    # carrier unit's links strictly, as a real carrier's GrownUnits carry them; no assertion changed
    actor = SimpleNamespace(
        factory={"seed": 9000, "problem_id": pid},
        population=SimpleNamespace(scopes=()),
        reader=SimpleNamespace(solved=solved),
        units=[SimpleNamespace(unit_id=1, out=(0.0,), pre=())],
        consolidate_check=lambda: None,
    )
    actor.first_round = lambda: PosedActor.first_round(actor)  # the real one: it asks the resolver
    return actor


# L-R7b bind family: the bind's teach cap reads a generated id's own texts once admitted
def test_bind_family_teach_cap(opened):
    from snn_data_lake.readout.posed_problem import teach_cap_for

    assert teach_cap_for(_served(), 9000) > 0


def test_bind_family_teach_cap_refuses_an_unadmitted_id():
    from snn_data_lake.readout.posed_problem import PosedRefused, teach_cap_for

    with pytest.raises(PosedRefused, match="teach_cap: a registered problem"):
        teach_cap_for(_served(), 9000)


# L-R7c held-read family
def test_held_read_family_resolves_a_generated_id(opened, spy):
    from snn_data_lake.engine.brain import Brain

    pid = _served()
    with pytest.raises(_Stop):
        Brain.held_output_record(object(), pid, actors={pid: _actor(pid=pid)})
    assert spy == [pid]


def test_held_read_family_refuses_an_unadmitted_id():
    from snn_data_lake.engine.brain import Brain

    pid = _served()
    with pytest.raises(KeyError):
        Brain.held_output_record(object(), pid, actors={pid: _actor(pid=pid)})


# L-R7d consolidate/retire family
def _brain_stub(actors):
    import threading
    from types import SimpleNamespace

    return SimpleNamespace(
        _g9_on_live_home=lambda: False,
        _g9_actors=actors,
        _g9_consolidate_counts=lambda: {"consolidate_nights": {}, "consolidate_over_budget": {}},
        _r2_lock=threading.Lock(),
        _g9_port_mode=False,
        _g9_refused=set(),
        _g9_population=None,
        brain=SimpleNamespace(_ixn=SimpleNamespace(_g9_context=None)),
        reservoir=SimpleNamespace(_unit_ids={}, left_unit_ids=lambda: []),  # nothing joined
    )


def test_consolidate_family_resolves_a_generated_id(opened, spy):
    from snn_data_lake.engine.brain import Brain

    pid = _served()
    with pytest.raises(_Stop):
        Brain.consolidate_posed(_brain_stub({pid: _actor(pid=pid)}), pid, night=0)
    assert spy == [pid]


def test_the_sleep_install_reads_the_lessons_the_problem_was_taught(monkeypatch):
    """A problem that curiosity picked was taught fewer texts than this process's list holds."""
    from types import SimpleNamespace

    from snn_data_lake.engine.brain import Brain
    from snn_data_lake.readout import posed_problem as pp

    seen = []

    def certificate(actor, episodes, labels):
        seen.append((episodes, labels))
        raise _Stop

    monkeypatch.setattr(pp, "consolidate_certificate", certificate)
    schedule = [[[["a", "probe", "+"]], [["b", "probe", "-"]]]]
    factory = {"problem_id": "ii.xor", "seed": 0, "engine_binding": {"schedule": schedule}}
    actor = SimpleNamespace(factory=factory, consolidate_check=lambda: None)
    actor.first_round = lambda: pp.PosedActor.first_round(actor)
    with pytest.raises(_Stop):
        Brain.consolidate_posed(_brain_stub({"ii.xor": actor}), "ii.xor", night=0)
    assert seen == [([[("a", "probe", None)], [("b", "probe", None)]], ["+", "-"])]


def test_retire_family_resolves_and_refuses(opened, spy, monkeypatch):
    from types import SimpleNamespace

    from snn_data_lake.engine.brain import Brain

    pid = _served()
    rows = []
    ledger = SimpleNamespace(record_event=rows.append)
    with pytest.raises(_Stop):
        Brain.retire_posed_unit(
            _brain_stub({pid: _actor(solved=1, pid=pid)}), pid, 1, ledger=ledger
        )
    assert spy == [pid] and rows == []
    monkeypatch.delitem(tp.C16G_PASSED, "cap4d")
    got = Brain.retire_posed_unit(
        _brain_stub({pid: _actor(solved=1, pid=pid)}), pid, 1, ledger=ledger
    )
    assert got["reason"] == "no registered held texts for a solved owner"


# L-R7e admit/birth family
def test_admit_family_admits_a_solved_generated_actor(opened, monkeypatch):
    from snn_data_lake.engine.brain import Brain

    pid = _served()
    stub = _brain_stub({pid: _actor(solved=1, pid=pid)})

    def held_output_record(p, **_):
        raise _Stop(p)

    stub.held_output_record = held_output_record
    stub._g9_trial, stub._g9_judged, stub._practice_rest = None, {}, None  # nothing kept
    stub._g9_group_outputs = lambda *_, **__: {}  # the limited check is off
    with pytest.raises(_Stop):
        Brain._g9_shared_admit_judge(stub, {"problem_id": pid}, ())
    monkeypatch.delitem(tp.C16G_PASSED, "cap4d")
    from snn_data_lake.readout.posed_problem import PosedRefused

    with pytest.raises(PosedRefused, match="no registered held texts"):
        Brain._g9_shared_admit_judge(stub, {"problem_id": pid}, ())


# L-R7f fork family: the fork's bind resolves through the one resolver (static: a fork needs a
# whole engine generation; disclosed as the one site family without a behaviour red)
def test_fork_family_reads_the_resolver():
    from snn_data_lake.instruments import engine_generation as eg

    # PR 103: the fork binds through problem_for, which takes G3's resolver under a taught pose
    assert "fork.bind(ixn, self.problem_for(pid), sd)" in inspect.getsource(eg)
    assert "return tp.growth_problem(pid)" in inspect.getsource(eg.CarriedLakeEngine.problem_for)


# L-R9 (B2): the table digest is LF-normalised (a CRLF checkout keeps the C16g pass) and cached
def test_capacity_digest_ignores_crlf_and_is_cached(tmp_path, monkeypatch):
    rel = pathlib.Path(pg.CAP_TABLE_PATH)
    lf = (pg._PKG / rel).read_bytes().replace(b"\r\n", b"\n")
    tp.capacity_table_digest.cache_clear()
    want = tp.capacity_table_digest()
    (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / rel).write_bytes(lf.replace(b"\n", b"\r\n"))
    monkeypatch.setattr(pg, "_PKG", tmp_path)
    try:
        assert tp.capacity_table_digest() == want  # cached: the CRLF file is not re-read
        tp.capacity_table_digest.cache_clear()
        assert tp.capacity_table_digest() == want  # re-read: CRLF normalised
    finally:
        tp.capacity_table_digest.cache_clear()


# ---- lens round 2 (A1, B1; 2026-12-15): a doctored generated Problem is a custom factory ----


def _doctored(pid, how):
    problem = pg.problem(pid)
    if how == "field":
        problem.delay_turns = 5
    elif how == "intents":
        problem.intents = ("X",)
    else:
        problem._items = lambda seed, split: ()
    return problem


@pytest.mark.parametrize("how", ["field", "intents", "method"])
def test_a_doctored_generated_problem_is_refused(opened, how):
    from snn_data_lake.readout.posed_problem import OwnedPartDReader, PosedRefused

    problem = _doctored(_served(), how)
    assert not tp.is_growth_problem(problem)
    with pytest.raises(ValueError, match="admitted generated problem required"):
        gl.GeneratedGrowthAdapter(_learner(), problem, seed=9000)
    with pytest.raises(PosedRefused, match="unknown/custom Problem factory"):
        OwnedPartDReader(problem, None, 9000, None, None)


# ---- lens A round 3 (2026-12-15): an equal-comparing doctored field; a change after the check


class _AlwaysEqualInt(int):
    def __eq__(self, other):
        return True

    __hash__ = int.__hash__


class _AlwaysEqualStr(str):
    def __eq__(self, other):
        return True

    __hash__ = str.__hash__


@pytest.mark.parametrize("how", ["int", "tuple", "element"])
def test_a_lying_equal_field_is_refused(opened, how):
    problem = pg.problem(_served())
    if how == "int":
        problem.delay_turns = _AlwaysEqualInt(5)
    elif how == "tuple":
        problem.intents = type("T", (tuple,), {"__eq__": lambda s, o: True, "__hash__": None})(
            ("X",)
        )
    else:
        problem.intents = (_AlwaysEqualStr("X"),) + tuple(problem.intents[1:])
    assert not tp.is_growth_problem(problem)


def test_the_generated_adapter_keeps_a_fresh_problem_not_the_callers(opened):
    problem = tp.growth_problem(_served())
    adapter = gl.GeneratedGrowthAdapter(_learner(), problem, seed=9000)
    assert adapter.problem is not problem
    assert vars(adapter.problem) == vars(pg.problem(problem.id))
    problem.delay_turns = 5  # a change after the check never reaches the adapter
    assert adapter.problem.delay_turns == 0


# ---- lens A round 4 (2026-12-15): the id itself must be a plain str ----------------------------


class _LyingId(str):
    def __eq__(self, other):
        return True

    def __hash__(self):
        return hash("c1d")


def test_a_lying_id_is_refused_by_the_resolver_and_the_object_check(opened):
    pid = _LyingId(_served())
    assert tp.growth_refusal(pid) is not None
    with pytest.raises(KeyError):
        tp.growth_problem(pid)
    assert not tp.is_growth_problem(pg.problem(pid))
    with pytest.raises(ValueError, match="admitted generated problem required"):
        gl.GeneratedGrowthAdapter(_learner(), pg.problem(pid), seed=9000)


# lens A round 4 (minor): a generated object with a REGISTERED id is refused by name, not pg.Refused
def test_a_generated_object_with_a_registered_id_is_refused(opened):
    from snn_data_lake.readout.posed_problem import OwnedPartDReader, PosedRefused

    problem = pg.problem(_served())
    problem.id = "i.S0C0"
    assert not tp.is_growth_problem(problem)
    with pytest.raises(ValueError, match="admitted generated problem required"):
        gl.GeneratedGrowthAdapter(_learner(), problem, seed=9000)
    with pytest.raises(PosedRefused, match="unknown/custom Problem factory"):
        OwnedPartDReader(problem, None, 9000, None, None)
