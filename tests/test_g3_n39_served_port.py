"""G10 N39 B3 (prereg section 28; G3 design g3-n39-b3-served-port-DESIGN-1215.md r2, A+B round 2
folded; port P3 re-date per multi-problem-port-P3-RECOMMENDATION-1215.md): a served sitting on a
multi-problem-port EXAM COPY joins the one population (carry), its admissions judged on the served
id only; the port is read off the scratch home's marker at every engine boot; the door refuses the
limited judge off an exam copy; the live home refuses the port. Reds' intents, committed first;
fixture units on throwaway homes; nothing measured."""

import re
from pathlib import Path

import pytest
from test_g3_served_sitting import ADMISSION, JOB, _gen_id, _items_script, _no_items, _opened, _play

from snn_data_lake.instruments import engine_generation as eg

SEED = 9900


@pytest.fixture
def root():
    from snn_data_lake.substrate import home as H

    with H.throwaway_home() as d:
        yield d


def _engine(root, port=True, **kw):
    from test_engine_generation import TeachArm

    kw = {
        "bind": TeachArm,
        "B": 400,
        "G": 10_000,
        "teach_ticks": 1,
        "wake_ticks": 3,
        "sleep_ticks": 3,
        "fresh_process": False,
        "port": port,
        **kw,
    }
    return eg.carried_lake_engine(root, SEED, "CARRIED", **kw)


def _train(brain):
    """A TRAIN actor (ii.xor) with two admitted fixture units on the carried home."""
    from test_g9_posed_actor import _bind

    _bind(brain, n=2, problem_id="ii.xor")
    return sorted(u.unit_id for u in brain._g9_actors["ii.xor"].units)


def _served(pose="test_g3_served_sitting:_served_pose"):
    return {"problem_id": _gen_id(), "job": JOB, "pose": pose, "admission_seed": ADMISSION}


def _sitting(copy, script, served=None, B=400):
    h = eg.saved_harness(Path(copy).parent)
    out = []
    receipt = eg.examinee_session(
        copy, SEED, B, 1, {}, None, None, out, _play(script), h, served=served or _served()
    )
    return receipt, out


# ---- the marker and the port reader -------------------------------------------------------------


def test_home_port_reads_the_scratch_homes_marker(tmp_path):
    assert eg.home_port(tmp_path) is False  # absent: off (legacy homes; replay mismatch backstops)
    (tmp_path / ".multi_problem_port").write_text("1")
    assert eg.home_port(tmp_path) is True
    (tmp_path / ".multi_problem_port").write_text("0")
    assert eg.home_port(tmp_path) is False
    (tmp_path / ".multi_problem_port").write_text("yes")
    with pytest.raises(eg.EngineRefused, match="multi_problem_port marker"):
        eg.home_port(tmp_path)


def test_home_port_refuses_the_live_home():
    with pytest.raises(Exception, match="(?i)live|refused"):
        eg.home_port(Path.home() / ".snn_data_lake")


def test_the_engine_writes_the_marker_and_a_disagreeing_engine_refuses(root):
    e = _engine(root, port=True)
    assert (e.home(0) / ".multi_problem_port").read_text() == "1"
    other = Path(root) / "marked"
    (other / "carried").mkdir(parents=True)
    (other / "carried" / ".multi_problem_port").write_text("1")
    with pytest.raises(eg.EngineRefused, match="multi_problem_port"):
        _engine(other, port=False).home(0)
    assert (
        _engine(Path(root) / "other", port=False).home(0) / ".multi_problem_port"
    ).read_text() == "0"


def test_only_the_engine_writes_the_markers():
    """B (ii): CarriedLakeEngine is the only writer of `.multi_problem_port` and `.exam_copy`; the
    brain door only reads `.exam_copy`."""
    import snn_data_lake

    root = Path(snn_data_lake.__file__).parent
    seen = {}
    for p in root.rglob("*.py"):
        text = p.read_text(encoding="utf-8")
        for name in (".multi_problem_port", ".exam_copy"):
            if f'"{name}"' in text:  # the quoted marker name (not the exam_copy() method)
                seen.setdefault(name, set()).add(p.relative_to(root).as_posix())
    assert seen == {
        ".multi_problem_port": {"instruments/engine_generation.py"},
        ".exam_copy": {"instruments/engine_generation.py", "engine/brain.py"},
    }
    brain_src = (root / "engine/brain.py").read_text(encoding="utf-8")
    assert "write_text" not in brain_src.split("def _g9_exam_copy_home")[1].split("\n    def ")[0]


def test_a_live_home_refuses_the_port(monkeypatch):
    """A+B condition 2: the Brain itself refuses multi_problem_port=True on the live home."""
    from snn_data_lake.engine.brain import Brain, make_brain
    from snn_data_lake.substrate import home as H

    monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: True)
    with H.throwaway_home():
        with pytest.raises(Exception, match="MULTI_PROBLEM_PORT_LIVE"):
            make_brain(seed=0, persist=True, multi_problem_port=True)


def test_an_arm_home_holding_the_exam_copy_marker_refuses_to_boot(root):
    """B6: a leaked `.exam_copy` on an arm home is caught at boot."""
    e = _engine(root)
    (e.home(0) / ".exam_copy").write_text("")
    with e, pytest.raises(eg.EngineRefused, match="exam_copy"):
        e.make_learner()


# ---- the served sitting on a port-on exam copy ---------------------------------------------------


def _spies(monkeypatch):
    from snn_data_lake.engine.brain import Brain
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.readout import posed_problem as pp

    calls = []

    def wrap(owner, name, tag=None):
        real = getattr(owner, name)

        def spy(self, *a, **k):
            calls.append((tag or name, getattr(self, "factory", {}).get("problem_id")))
            return real(self, *a, **k)

        monkeypatch.setattr(owner, name, spy)

    for name in ("fires_on_taught", "may_fire_on_taught"):
        wrap(pp.PosedActor, name)
    for name in (
        "held_output_record",
        "_g9_composite_probe",
        "retire_posed_unit",
        "consolidate_posed",
    ):
        wrap(Brain, name)
    wrap(gl.CanonicalGrowthAdapter, "trial_open")
    return calls


def test_a_served_sitting_on_a_port_copy_carries_train_units_and_judges_only_the_served_id(
    root, monkeypatch
):
    """R-B3a/b/e: the served actor joins the ONE population (the TRAIN units are in it at the end,
    and no TRAIN birth row carries an excluding scope); during the whole sitting no other problem's
    items, held reads, held_out records, composite probes, trials, retires or consolidations run;
    the receipt says the port was on and names the actors the judge skipped."""
    from snn_data_lake.engine.brain import Brain

    _opened(monkeypatch)
    script = _items_script(_gen_id(), SEED, epochs=3)
    seen_pop = []
    real_close = Brain.close

    def close(self, *a, **k):
        a_ = self._g9_actors.get(_gen_id())
        if a_ is not None:
            seen_pop.append(sorted(u.unit_id for u in a_.population.units))
        return real_close(self, *a, **k)

    with _engine(root) as e:
        e.make_learner()
        train_units = _train(e.brain)
        train_port_lr = float(e.brain._g9_actors["ii.xor"].port.factory["rule"]["lr"])
        e.finish()
        with e.exam_copy(0) as copy:
            assert (Path(copy) / ".exam_copy").exists()
            _no_items(monkeypatch)
            calls = _spies(monkeypatch)
            monkeypatch.setattr(Brain, "close", close)
            receipt, out = _sitting(copy, script)
    assert len(out) == len(script)
    assert seen_pop and set(train_units) <= set(seen_pop[-1])  # carry: the TRAIN units are read
    others = [c for c in calls if c[1] not in (_gen_id(), None)]
    assert others == [] and not [
        c for c in calls if c[0] in ("trial_open", "retire_posed_unit", "consolidate_posed")
    ]
    assert receipt["multi_problem_port"] is True
    assert receipt["judge_skipped"] == ["ii.xor"]
    assert receipt["not_retention"] == ["ii.xor"]  # F5 lift: R-F5-EXAM label
    assert receipt["units_admitted"] > 0  # the served id grew on the shared population
    # N40 rate lever: the return port's (founder's) rate is recorded beside examinee_reader_lr
    assert receipt["port_rule_lr"] == train_port_lr  # the founder's (TRAIN's) port rate
    assert receipt["scoped_units"] == {"count": 0, "declared_served": []}  # O4 item 5: unscoped


def test_read_carry_every_served_grown_read_crosses_the_train_units_and_they_fire(
    root, monkeypatch
):
    """READ-LEVEL carry probe (G10 N37.8 / P3 lapse rule): holding the TRAIN units in the population
    is not enough; during the sitting every grown-segment read (kept_latencies) includes the TRAIN
    units, and they produce spikes (a non-None latency) on the served items. Only the served actor
    reads in a sitting (the judge spies above), so these reads are the served actor's."""
    import snn_data_lake.growth.grown_code as gcode

    _opened(monkeypatch)
    script = _items_script(_gen_id(), SEED, epochs=3)
    seen, real = [], gcode.kept_latencies

    def spy(units, *r, **k):
        out = real(units, *r, **k)
        seen.append(([u.unit_id for u in sorted(units, key=lambda u: u.unit_id)], out))
        return out

    with _engine(root) as e:
        e.make_learner()
        train = set(_train(e.brain))
        e.finish()
        with e.exam_copy(0) as copy:
            _no_items(monkeypatch)
            monkeypatch.setattr(gcode, "kept_latencies", spy)
            _sitting(copy, script)
    assert seen and all(train <= set(ids) for ids, _ in seen)
    fired = [t for ids, out in seen for i, t in zip(ids, out, strict=True) if i in train]
    assert any(t is not None for t in fired)


def test_train_birth_rows_carry_no_scope_that_excludes_the_served_id(root):
    with _engine(root) as e:
        e.make_learner()
        _train(e.brain)
        rows = [r for r in e.brain.grower.ledger.units() if r["problem_id"] == "ii.xor"]
        e.finish()
    assert rows and all("scope" not in r or _gen_id() in r["scope"] for r in rows)


def test_a_port_off_boot_of_a_port_on_copy_refuses(root, monkeypatch):
    """R-B3c: the copy's marker removed, the examinee boots off; the home's bind rows say on."""
    _opened(monkeypatch)
    with _engine(root) as e:
        e.make_learner()
        _train(e.brain)
        e.finish()
        script = _items_script(_gen_id(), SEED, epochs=1)
        with e.exam_copy(0) as copy:
            (Path(copy) / ".multi_problem_port").unlink()
            _no_items(monkeypatch)
            with pytest.raises(Exception, match="MULTI_PROBLEM_PORT_MISMATCH|refused"):
                _sitting(copy, script)


def test_a_served_sitting_on_an_arm_home_refuses_at_the_examinee_and_at_the_door(root, monkeypatch):
    """D5'/B1: off an exam copy the limited judge never runs: the examinee refuses by name, and with
    that check bypassed the brain door still refuses the served bind on a port Brain."""
    _opened(monkeypatch)
    with _engine(root) as e:
        e.make_learner()
        _train(e.brain)
        e.finish()
        home = e.home(0)
        script = _items_script(_gen_id(), SEED, epochs=1)
        _no_items(monkeypatch)
        with pytest.raises(eg.EngineRefused, match="exam copy"):
            _sitting(home, script)
        monkeypatch.setattr(eg, "_require_exam_copy", lambda home: None)
        with pytest.raises(Exception, match="SERVED_PORT_EXAM_COPY"):
            _sitting(home, script)


def test_c2_a_served_sitting_on_an_exam_copy_that_reads_live_is_refused_at_the_door(
    root, monkeypatch
):
    """C2 census site `_g9_exam_copy_home`, its live red (lenses A+B r3, 2026-12-21): an exam copy
    whose home reads live is no exam copy, so the served door refuses SERVED_PORT_EXAM_COPY. The
    predicate reads live only from inside `_g9_exam_copy_home`, so boot's own live refusals stay out
    of the way and the refusal seen is the door's."""
    import sys

    from snn_data_lake.engine.brain import Brain

    real = Brain._g9_on_live_home

    def live_for_exam_copy(self):
        if sys._getframe(1).f_code.co_name == "_g9_exam_copy_home":
            return True
        return real(self)

    _opened(monkeypatch)
    with _engine(root) as e:
        e.make_learner()
        _train(e.brain)
        e.finish()
        script = _items_script(_gen_id(), SEED, epochs=1)
        with e.exam_copy(0) as copy:
            _no_items(monkeypatch)
            monkeypatch.setattr(Brain, "_g9_on_live_home", live_for_exam_copy)
            with pytest.raises(Exception, match="SERVED_PORT_EXAM_COPY"):
                _sitting(copy, script)


def _units_pose(brain, problem, seed, admission_seed):
    from test_g3_served_sitting import _served_pose

    kw = _served_pose(brain, problem, seed, admission_seed)
    kw["factory"]["attachments"] = [{"source": "GREET", "target": 0, "weight": 0.1}]
    return kw


def test_a_served_factory_holding_anything_on_a_port_brain_is_refused(root, monkeypatch):
    _opened(monkeypatch)
    with _engine(root) as e:
        e.make_learner()
        _train(e.brain)
        e.finish()
        script = _items_script(_gen_id(), SEED, epochs=1)
        with e.exam_copy(0) as copy:
            _no_items(monkeypatch)
            with pytest.raises(Exception, match="SERVED: a served factory on a port Brain"):
                _sitting(copy, script, _served("test_g3_n39_served_port:_units_pose"))


def test_a_served_sitting_refuses_when_a_posed_actor_was_refused_at_boot(root, monkeypatch):
    """D7': a boot that refused an actor by name (e.g. a port mismatch) is no sitting."""
    from snn_data_lake.engine import brain as brain_mod

    _opened(monkeypatch)
    real = brain_mod.make_brain

    def make(**kw):
        b = real(**kw)
        b._g9_refused = {"ii.xor": {"reason": "planted"}}
        return b

    with _engine(root) as e:
        e.make_learner()
        _train(e.brain)
        e.finish()
        script = _items_script(_gen_id(), SEED, epochs=1)
        with e.exam_copy(0) as copy:
            _no_items(monkeypatch)
            monkeypatch.setattr(brain_mod, "make_brain", make)
            with pytest.raises(eg.EngineRefused, match="refused at boot"):
                _sitting(copy, script)


def test_a_non_served_join_still_runs_the_silence_loop(monkeypatch):
    """D7 pin: the port's other binds are judged as before (fires_on_taught runs, solved actor)."""
    from test_multi_problem_port_2b import _port_brain
    from test_multi_problem_port_2di import _two

    from snn_data_lake.readout import posed_problem as pp

    seen = []
    real = pp.PosedActor.fires_on_taught
    monkeypatch.setattr(pp.PosedActor, "fires_on_taught", lambda s, u: seen.append(1) or real(s, u))
    with _port_brain() as (brain, _):
        _two(brain)
    assert seen


# ---- O4 served pin, behavioural (o4-scoped-train-DESIGN-1215.md sec 7 owed item 1) ---------------


def _train_scoped(brain, scope, monkeypatch):
    """_train with every TRAIN birth row stamped `scope` (as an O4 scoped TRAIN pose writes it)."""
    from snn_data_lake.growth.growth_loop import Ledger

    real = Ledger.record_units
    with monkeypatch.context() as m:
        m.setattr(
            Ledger,
            "record_units",
            lambda self, units, *a, **k: real(
                self, units, *a, extra={u.unit_id: {"scope": scope} for u in units}, **k
            ),
        )
        units = _train(brain)
    assert dict(brain._g9_actors["ii.xor"].population.scopes) == {u: tuple(scope) for u in units}
    return units


def test_o4_served_pin_refuses_a_sitting_whose_train_units_exclude_the_served_id(root, monkeypatch):
    """TRAIN units scoped ['ii.xor'] (served id undeclared): the served bind on the exam copy is
    refused by O4_SERVED_EXCLUDED and the copy's served id grows nothing."""
    from snn_data_lake.growth.growth_loop import Ledger

    _opened(monkeypatch)
    script = _items_script(_gen_id(), SEED, epochs=3)
    born, real = [], Ledger.record_units

    def spy(self, units, rows, pid, *a, **k):
        born.append(pid)
        return real(self, units, rows, pid, *a, **k)

    with _engine(root) as e:
        e.make_learner()
        _train_scoped(e.brain, ["ii.xor"], monkeypatch)
        e.finish()
        with e.exam_copy(0) as copy:
            _no_items(monkeypatch)
            monkeypatch.setattr(Ledger, "record_units", spy)
            with pytest.raises(Exception, match="O4_SERVED_EXCLUDED") as info:
                _sitting(copy, script)
    assert _gen_id() in str(info.value)
    assert _gen_id() not in born  # lens A3: refused before any birth of the served id


def test_o4_served_pin_a_declared_served_id_sits_and_reads_the_scoped_train_units(
    root, monkeypatch
):
    """The same TRAIN units scoped ['ii.xor', served id]: the sitting runs, the TRAIN units are in
    every served grown read and fire (the B3 carry reds are non-vacuous under a declared scope)."""
    import snn_data_lake.growth.grown_code as gcode
    from snn_data_lake.engine.brain import Brain

    _opened(monkeypatch)
    script = _items_script(_gen_id(), SEED, epochs=3)
    seen, real = [], gcode.kept_latencies

    def spy(units, *r, **k):
        out = real(units, *r, **k)
        seen.append(([u.unit_id for u in sorted(units, key=lambda u: u.unit_id)], out))
        return out

    scopes_seen, real_close = [], Brain.close

    def close(self, *a, **k):  # R-O4-2: the exam copy rebuilds the same scopes from birth rows
        if self._g9_population is not None:
            scopes_seen.append(dict(self._g9_population.scopes))
        return real_close(self, *a, **k)

    with _engine(root) as e:
        e.make_learner()
        train = set(_train_scoped(e.brain, sorted(["ii.xor", _gen_id()]), monkeypatch))
        e.finish()
        with e.exam_copy(0) as copy:
            _no_items(monkeypatch)
            monkeypatch.setattr(gcode, "kept_latencies", spy)
            monkeypatch.setattr(Brain, "close", close)
            receipt, out = _sitting(copy, script)
    assert len(out) == len(script) and receipt["units_admitted"] > 0
    # O4 item 5; the scopes here are PLANTED on the birth rows (no binding declares them), so
    # declared_served is [] on this red; the real-declaration red is test_g3_o4_scoped_train's
    assert receipt["scoped_units"] == {"count": len(train), "declared_served": []}
    assert seen and all(train <= set(ids) for ids, _ in seen)
    want = tuple(sorted(["ii.xor", _gen_id()]))
    assert scopes_seen and all(scopes_seen[-1].get(u) == want for u in train)
    fired = [t for ids, o in seen for i, t in zip(ids, o, strict=True) if i in train]
    assert any(t is not None for t in fired)


def test_o4_scoped_units_field_counts_scoped_units_and_unions_the_declared_served_lists():
    """O4 item 5: `scoped_units` = the served actor's population's scoped-unit count plus the
    union of every other actor's binding-declared served list (sorted); no scope adds none."""
    from types import SimpleNamespace as N

    pop = N(scopes={3: ("a", "g"), 4: ("a", "g")})

    def actor(binding):
        return N(population=pop, factory={"engine_binding": binding})

    actors = {
        "g": actor({"schedule": "scorer_v1"}),
        "a": actor({"scope": {"train": ["a"], "served": ["g", "h"]}}),
        "b": actor({"scope": {"train": ["b"], "served": ["g"]}}),
        "c": actor({}),
        "d": N(population=pop, factory={}),
    }
    assert eg.scoped_units_field(actors, "g") == {"count": 2, "declared_served": ["g", "h"]}


# ---- PR 102 reviewer folds (2026-12-21): reds' intents, committed before the build ---------------


def test_d1_a_port_off_served_sitting_judges_every_actor_not_only_the_served_id(root, monkeypatch):
    """Reviewer D1 (PR 102, 2026-12-21): the B3 limited judge (`judged = {pid: old}`) is the port
    exam copy's alone. A served sitting on a port-OFF exam copy judges each admission's held
    silence over every actor on the home, as before B3: the TRAIN actor is in every judged set."""
    from snn_data_lake.readout import posed_problem as pp

    _opened(monkeypatch)
    judged = []
    real = pp.held_silence

    def spy(actors, *a, **k):
        judged.append(sorted(actors))
        return real(actors, *a, **k)

    with _engine(root, port=False) as e:
        e.make_learner()
        _train(e.brain)
        e.finish()
        script = _items_script(_gen_id(), SEED, epochs=3)
        with e.exam_copy(0) as copy:
            _no_items(monkeypatch)
            monkeypatch.setattr(pp, "held_silence", spy)
            receipt, _ = _sitting(copy, script)
    assert receipt["multi_problem_port"] is False and receipt["units_admitted"] > 0
    assert judged and all("ii.xor" in j for j in judged), judged


def test_c2_an_exam_copy_marker_on_the_live_home_is_no_exam_copy(monkeypatch):
    """C2 census site `_g9_exam_copy_home` (2026-12-21): the marker alone is not enough; on the
    live home (predicate monkeypatched true) the predicate reads False. Its door refusal
    (SERVED_PORT_EXAM_COPY) is the next red (lenses A+B r3)."""
    from snn_data_lake.engine.brain import Brain, make_brain
    from snn_data_lake.substrate import home as H

    with H.throwaway_home():
        brain = make_brain(seed=0, persist=True)
        try:
            (Path(brain._boot_home) / ".exam_copy").write_text("", "utf-8")
            assert brain._g9_exam_copy_home() is True
            monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: True)
            assert brain._g9_exam_copy_home() is False
        finally:
            brain.close()


#: D3 (2026-12-21): every src function that writes the `.exam_copy` marker. A new writer turns
#: this red until a reviewer signs it: the brain door trusts the marker to mean "a discarded copy".
_EXAM_COPY_WRITERS = {("instruments/engine_generation.py", "CarriedLakeEngine.exam_copy")}
_WRITE_VERB = re.compile(
    r"\b(write_text|write_bytes|touch|open|copyfile|copy2?|copytree|move|rename|replace|"
    r"symlink_to|hardlink_to|link|mkdir|makedirs)\("
)


def test_d3_every_writer_of_the_exam_copy_marker_is_listed():
    """Reviewer D3: grep-style census over src. A line that names the marker (the constant
    EXAM_COPY_MARKER or the quoted ".exam_copy") and a write verb is a writer, keyed by its
    enclosing def; the set is pinned. The writer's docstring states the convention."""
    import ast

    import snn_data_lake

    root = Path(snn_data_lake.__file__).parent
    writers, namers = set(), set()
    for p in sorted(root.rglob("*.py")):
        text = p.read_text(encoding="utf-8")
        rel = p.relative_to(root).as_posix()
        lines = text.splitlines()
        hits = [
            i + 1
            for i, line in enumerate(lines)
            if ("EXAM_COPY_MARKER" in line or '".exam_copy"' in line)
            and not line.lstrip().startswith("#")
        ]
        if not hits:
            continue
        namers.add(rel)
        spans = []

        def walk(node, scope, spans=spans):
            for c in ast.iter_child_nodes(node):
                if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    inner = [*scope, c.name]
                    if not isinstance(c, ast.ClassDef):
                        spans.append((c.lineno, c.end_lineno, ".".join(inner)))
                    walk(c, inner)
                else:
                    walk(c, scope)

        walk(ast.parse(text), [])
        for i in hits:
            line = lines[i - 1].split("#")[0]
            if _WRITE_VERB.search(line):
                owner = [s for s in spans if s[0] <= i <= s[1]]
                writers.add((rel, max(owner)[2] if owner else "<module>"))
    assert writers == _EXAM_COPY_WRITERS, sorted(writers)
    assert namers == {"instruments/engine_generation.py", "engine/brain.py"}, sorted(namers)
    doc = eg.CarriedLakeEngine.exam_copy.__doc__ or ""
    assert "only writer" in doc and "_g9_exam_copy_home" in doc, doc


@pytest.mark.parametrize("solved", [False, True])
def test_13b_a_silenced_sitting_never_hears_the_carried_units(root, monkeypatch, solved):
    """G10 N43.3 item 4: with `silenced` the carried units are in the population and give no
    pulse in any read of the sitting; the receipt names the set; the arm's home is as it was.
    `solved`: the out-of-trial guard refuses a switched-off unit of a solved problem, not these."""
    import snn_data_lake.growth.grown_code as gcode

    _opened(monkeypatch)
    script = _items_script(_gen_id(), SEED, epochs=3)
    seen, real = [], gcode.kept_latencies

    def spy(units, *r, **k):
        out = real(units, *r, **k)
        seen.append(([u.unit_id for u in sorted(units, key=lambda u: u.unit_id)], out))
        return out

    with _engine(root) as e:
        e.make_learner()
        train = _train(e.brain)
        if solved:
            (pid,) = e.brain._g9_actors
            e.brain._g9_apply_source({"op": "solved", "problem_id": pid})
        e.finish()
        with e.exam_copy(0) as copy:  # its exit refuses if the home changed
            _no_items(monkeypatch)
            monkeypatch.setattr(gcode, "kept_latencies", spy)
            receipt, out = _sitting(copy, script, served={**_served(), "silenced": train})
    assert receipt["silenced"] == train and len(out) == len(script)
    assert seen
    assert not [
        t for ids, o in seen for i, t in zip(ids, o, strict=True) if i in train and t is not None
    ]


@pytest.mark.parametrize("ids", [[], (1,), ["1"], [10**6]])
def test_13b_red_a_malformed_or_unknown_set_is_refused(ids):
    from types import SimpleNamespace as NS

    from snn_data_lake.growth.grown_code import GrownUnit

    unit = GrownUnit(1, [0.1] * 256, 1.0, 12, 1, (0.0,) * 8)
    brain = NS(_g9_population=NS(units=(unit,)))
    with pytest.raises((eg.EngineRefused, KeyError)):
        eg.silence_carried(brain, ids)
    assert brain._g9_population.units == (unit,)
