"""Multi-problem posed port, build step 2b (A+B 2026-12-05 21:36Z, option P): the opt-in
`multi_problem_port` flag. Every red here runs flag-on on a throwaway home; nothing touches a live
home. Fixture units only; nothing here is a measurement."""

import ast
import datetime
import gc
import inspect
import json
from contextlib import contextmanager
from pathlib import Path

import pytest
from test_g9_posed_actor import _bind, _episode, _teach
from test_multi_problem_port import _pin, _trace
from test_r2_replay_hydration import _close_for_restart, _private_brain

from snn_data_lake.readout.posed_problem import PosedRefused

# DATED 2026-12-15 (A+B joint recommendation, multi-problem-port-P3-RECOMMENDATION-1215.md, under
# Luan's standing rule; NOT "Adopted"): re-dated with the brain.py P3 text to Luan's answer, G10's
# cap4d carry verdict or 2027-03-31, whichever comes first
EXPIRY = datetime.date(2027, 3, 31)
#: the ONLY src callers that may pass the port (A+B sign, 2026-12-15): engine_generation scratch
#: home boots, each passing exactly `multi_problem_port=home_port(...)` (marker; live refused)
PORT_CALLERS = {
    "instruments/engine_generation.py": 2
}  # _boot, the examinee; _CHILD is scanned as text


@contextmanager
def _port_brain(home_dir=None):
    """A throwaway home and a Brain built with multi_problem_port=True."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home() as private:
        home.require_isolated_home()
        brain = make_brain(seed=0, persist=True, multi_problem_port=True)
        try:
            yield brain, Path(private)
        finally:
            if not getattr(brain, "_r2_draft_closed", False):
                brain.close()
            del brain
            gc.collect()


def _sources():
    from snn_data_lake.substrate import home
    from snn_data_lake.substrate.binlog import unpack_episode

    rows = [unpack_episode(r[1:]) for r in home._log().replay() if r[:1] == home._T_EPISODE]
    return [json.loads(e["source"]) for e in rows if e["kind"] == "posed_problem"]


def test_flag_on_one_problem_is_byte_identical():
    """R-SINGLE-IDENTICAL with the flag on: the on path equals the off path until a second
    problem binds. The claim is RELATIVE (pin rule, A+B 2026-12-06): flag-on trace == flag-off
    trace on this machine, byte for byte; the platform-keyed pin stays as a tripwire."""
    import hashlib

    from trace_compare import leaf_diff

    on, off = _trace(_port_brain), _trace(_private_brain)
    assert on == off, leaf_diff(json.loads(on), json.loads(off))[:5]
    assert hashlib.sha256(on.encode()).hexdigest() == _pin("GOLDEN")


def test_flag_on_records_the_bind_and_pins_t_post_g():
    """(2b's "second bind refused" leg was lifted by step 2d-i, A+B 21:56Z: the join and its
    refusals are pinned in tests/test_multi_problem_port_2di.py.)"""
    from snn_data_lake.growth.grown_code import GrownUnit

    with _port_brain() as (brain, _):
        _, _, actor = _bind(brain)
        assert _sources()[0]["op"] == "bind" and _sources()[0]["population"] is True
        assert "population" not in actor.factory  # bookkeeping on the row only
    with _port_brain() as (brain, _):
        short = tuple(
            GrownUnit(i, (0.1,) * 52, 0.5, 10, 1, (0.0,) * 9) for i in range(2)
        )  # window 10 -> the fixture's t_post_g is 13.0
        with pytest.raises(PosedRefused, match="pinned at 15.0"):
            _bind(brain, population=short)
        assert _sources() == []


def test_the_solve_row_carries_the_freeze_set_and_a_restart_reads_it_back():
    from snn_data_lake.engine.brain import make_brain

    with _port_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        expected = actor.freeze_set()
        brain._g9_apply_source({"op": "solved", "problem_id": "ii.xor"})
        row = _sources()[-1]
        assert row["op"] == "solved" and row["frozen"] == expected
        assert brain._g9_actors["ii.xor"].population.frozen == frozenset(expected)
        assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        again = make_brain(seed=0, persist=True, multi_problem_port=True)
        try:
            assert again._r2_fault is None
            assert again._g9_actors["ii.xor"].population.frozen == frozenset(expected)
        finally:
            again.close()


def test_flag_off_rows_are_unchanged():
    from test_r2_replay_hydration import _private_brain

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        brain._g9_apply_source({"op": "solved", "problem_id": "ii.xor"})
        assert "population" not in _sources()[0] and set(_sources()[-1]) == {"op", "problem_id"}
        assert actor.population.frozen == frozenset()


def _boot_refusal(flag):
    """Boot the current throwaway home with `flag`; return the refusal text, or None."""
    from snn_data_lake.engine.brain import make_brain

    try:
        again = make_brain(seed=0, persist=True, multi_problem_port=flag)
    except Exception as exc:  # the boot refuses as a whole
        return str(exc)
    try:
        if again._r2_fault is not None:
            return repr(again._r2_fault)
        refused = getattr(again, "_g9_refused", {}) or {}
        return repr(refused) if refused else None
    finally:
        again.close()


def test_a_flag_mismatch_is_refused_both_ways():
    from test_r2_replay_hydration import _private_brain

    with _port_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        text = _boot_refusal(False)
        assert text is not None and "MULTI_PROBLEM_PORT_MISMATCH" in text, text
        assert _boot_refusal(True) is None  # control: the same home with the flag on
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        text = _boot_refusal(True)
        assert text is not None and "migration step" in text, text
        assert _boot_refusal(False) is None  # control
    with _port_brain() as (brain, _):  # no bind row yet: the constructor's value is taken
        _close_for_restart(brain)
        assert _boot_refusal(False) is None


def test_chat_deposits_are_off_and_chat_drives_unchanged():
    """R-CHAT-OFF (design r2 item 5) with the chat context on the operated actor's segment
    (A+B (iii)): the published mask is all off, units/afferents/t_post_g as today, so the chat
    drives equal those of the true-mask context, and a chat deposit moves no unit's out weight.
    Dated 2026-12-15 (P11b merge, origin/main bd479a81a): the posed door publishes no context to
    unnamed chat any more, so the context is installed by a named read through
    `Brain._g9_actor_context`, the one home of the R-CHAT-OFF mask; every assertion is unchanged."""
    import copy

    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout.posed_problem import (
        actor_context,
        chat_grown_deposit,
        chat_grown_drives,
    )

    with _port_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        ixn = brain.brain._ixn
        assert ixn._g9_context is None  # P11b: the posed door publishes nothing to unnamed chat
        published = brain._g9_actor_context(actor, actor_context)  # a named chat-side read
        ixn._g9_context = published
        today = actor_context(actor)
        assert {k: v for k, v in published.items() if k != "out_eligible"} == {
            k: v for k, v in today.items() if k != "out_eligible"
        }
        assert all(not b for m in published["out_eligible"] for b in m)
        code = ip.ranks(_episode()[0].text)
        drives = chat_grown_drives(ixn, code)
        saved = ixn._g9_context
        ixn._g9_context = copy.deepcopy(today)
        assert chat_grown_drives(ixn, code) == drives
        ixn._g9_context = saved
        before = copy.deepcopy(ixn._g9_context["units"])
        for li in range(len(ixn.responses)):
            chat_grown_deposit(ixn, li, code, 1.0)
        assert ixn._g9_context["units"] == before


def test_an_episode_carrier_naming_a_row_the_port_lacks_is_refused():
    """A (episode persistence): a pending arrival naming a row the population does not hold is
    refused at restore, never dropped (planted carrier)."""
    with _port_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        carrier = actor.port.state_dict()
        bad = json.loads(json.dumps(carrier))
        attrs = bad["tree"]["attrs"]
        n = len(actor.port.rows)
        attrs["pending"] = {"__kind__": "dict", "items": {}}  # wrong shape is refused too
        with pytest.raises(ValueError):
            actor.port.load_state_dict(bad)
        attrs["pending"] = [{"__kind__": "tuple", "items": [n, 1.0]}]  # row index n: absent
        with pytest.raises(ValueError, match="pending"):
            actor.port.load_state_dict(bad)
        actor.port.load_state_dict(carrier)  # control


def _port_kw_ok(kw):
    """`multi_problem_port=False` (literal) or `multi_problem_port=home_port(...)` (bare name)."""
    v = kw.value
    if isinstance(v, ast.Constant) and v.value is False:
        return "false"
    if isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id == "home_port":
        return "home_port"
    return None


def test_no_src_caller_turns_the_port_on():
    """P3 census (A+B; amended 2026-12-15, A+B sign): under src, `multi_problem_port=` is a literal
    False everywhere except exactly the engine_generation boots, which pass `home_port(...)` (the
    scratch home's marker, live home refused). Location and count are pinned; the `_CHILD` script
    text (a string, unseen by the AST walk) is scanned too, with a planted-positive control."""
    import snn_data_lake
    from snn_data_lake.instruments import engine_generation as eg
    from snn_data_lake.instruments import growth_confirm

    root = Path(snn_data_lake.__file__).parent
    hits, marker_calls, confirm = [], {}, []
    for p in root.rglob("*.py"):
        rel = p.relative_to(root).as_posix()
        tree = ast.parse(p.read_text(encoding="utf-8"))
        local_home_port = any(
            isinstance(n, ast.FunctionDef) and n.name == "home_port" for n in ast.walk(tree)
        )
        for node in ast.walk(tree):
            for kw in getattr(node, "keywords", ()) if isinstance(node, ast.Call) else ():
                if kw.arg != "multi_problem_port":
                    continue
                form = _port_kw_ok(kw)
                # 2026-12-23 (A+B sign): the growth confirmation's one boot, on a throwaway home
                literal = isinstance(kw.value, ast.Constant) and kw.value.value is True
                if literal and rel == "instruments/growth_confirm.py":
                    confirm.append(rel)
                    continue
                if form == "home_port" and rel in PORT_CALLERS and local_home_port:
                    marker_calls[rel] = marker_calls.get(rel, 0) + 1
                elif form != "false":
                    hits.append(rel)
    assert hits == [], hits
    assert marker_calls == PORT_CALLERS
    assert len(confirm) == 1 and "require_isolated_home()" in inspect.getsource(growth_confirm.make)
    assert eg.home_port.__module__ == "snn_data_lake.instruments.engine_generation"
    # the _CHILD script: its one port keyword is home_port(...)
    child = ast.parse(eg._CHILD.format(seed=0))
    forms = [
        _port_kw_ok(k)
        for n in ast.walk(child)
        if isinstance(n, ast.Call)
        for k in n.keywords
        if k.arg == "multi_problem_port"
    ]
    assert forms == ["home_port"]
    # controls: a planted True is seen by the AST scan, and by the text scan
    planted = ast.parse("make_brain(multi_problem_port=True)")
    assert [k.arg for n in ast.walk(planted) if isinstance(n, ast.Call) for k in n.keywords] == [
        "multi_problem_port"
    ]
    assert [
        _port_kw_ok(k) for n in ast.walk(planted) if isinstance(n, ast.Call) for k in n.keywords
    ] == [None]


def test_the_port_flag_has_not_outlived_its_expiry():
    assert datetime.date.today() <= EXPIRY, (
        "the multi_problem_port P3 line is past 2026-12-31: Luan's answer decides which path stays"
    )


def test_the_freeze_set_equals_the_crossings_inside_real_held_reads(monkeypatch):
    """Fold 1 (A+B 21:52Z): the freeze set is computed under the held read's own conditions.
    Every latency call made inside real `read_held` reads over the taught episodes is recorded
    (with whatever afferents the read passes); the units crossing there are exactly freeze_set()."""
    from snn_data_lake.growth import grown_code
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.readout.taught_problems import PROBLEMS

    units = tuple(
        GrownUnit(i, (0.1,) * 52, 0.5 if i < 2 else 1e6, 12, 1, (0.0,) * 9) for i in range(3)
    )  # unit 2 can never cross: the set must leave it out
    with _port_brain() as (brain, _):
        _, _, actor = _bind(brain, n=3, population=units)
        for _ in range(2):
            _teach(brain, actor)
        expected = set(actor.freeze_set())
        assert expected == {0, 1}
        seen, real = set(), grown_code.kept_latencies

        def spy(units, ranks, tau, *, afferents=None):
            out = real(units, ranks, tau, afferents=afferents)
            assert not any(afferents.values()) if afferents else True, "a held read had arrivals"
            ids = [u.unit_id for u in sorted(units, key=lambda u: u.unit_id)]
            seen.update(uid for uid, t in zip(ids, out, strict=True) if t is not None)
            return out

        monkeypatch.setattr(grown_code, "kept_latencies", spy)
        (epoch,) = PROBLEMS["ii.xor"].teach_epochs(actor.factory["seed"], 1)
        for ep in epoch:
            actor.read_held([[t.text, t.role, None] for t in ep])
        assert seen == expected


def test_the_first_teach_epoch_holds_every_taught_text():
    """Fold 2 (A, 21:52Z): epochs reorder the same items, so epoch 1's texts are the whole taught
    set, for every registered problem over 8 epochs."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    for pid, problem in PROBLEMS.items():
        if pid == "hx.draw":  # G10 X1 sec 13 B-2: labelling refuses
            continue
        epochs = list(problem.teach_epochs(0, 8))
        first = {t.text for ep in epochs[0] for t in ep}
        assert first == {t.text for e in epochs for ep in e for t in ep}, pid
