"""Shared-admit row (y) first-use item 1 (design g10-shared-admit-DESIGN-1207.md sec 10.1,
A 08:53Z): a replay of a shared admit row whose OWNER's carrier is refused at a later boot must
never stop the boot. The population change replays as recorded (built from the owner's kept
factory and the row's own segment fields); only the owner's actor-local half is skipped and
counted. When the owner's kept factory cannot rebuild the row, the port enters a NAMED degraded
state (every posed actor refused by name, carriers kept, every later posed row skipped and
counted); the brain still boots.

Boots are driven through `_boot_from` (test_multi_problem_port_2dii): restore a checkpoint's
carrier map after damaging one carrier, then replay every later posed row through
`_g9_replay_event`."""

import json

import pytest
from test_g10_shared_admit import _live_true, _pop, _unit, _value_and_ticket
from test_multi_problem_port_2b import _port_brain
from test_multi_problem_port_2di import _two
from test_multi_problem_port_2dii import _boot_from, _checkpoint, _damage, _posed_events


def _admitted(brain, monkeypatch):
    """ii.xor solved, ii.twin unsolved; a checkpoint BEFORE ii.twin's shared admit of unit 12."""
    _two(brain)
    carriers, n = _checkpoint(brain)
    with monkeypatch.context() as m:
        _live_true(m)
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
        brain._g9_apply_source(value, ticket=ticket)
    return carriers, n


def test_owner_refused_at_boot_the_other_actors_still_boot_and_the_population_replays(monkeypatch):
    with _port_brain() as (brain, _):
        carriers, n = _admitted(brain, monkeypatch)
        pop = _pop(brain)
        rec = brain.held_output_record("ii.xor")
        actors = _boot_from(brain, carriers, n, _damage("ii.twin"))  # never raises
        brain._g9_actors = actors
        assert set(actors) == {"ii.xor"} and set(brain._g9_refused) == {"ii.twin"}
        assert brain._g9_port_degraded is None
        assert _pop(brain) == pop  # the population change replayed as recorded
        assert actors["ii.xor"].population is brain._g9_population
        assert [u.unit_id for u in actors["ii.xor"].units] == [0, 1, 2, 10, 11, 12]
        assert brain.held_output_record("ii.xor") == rec  # the solved actor reads bit-identical
        entry = brain._g9_refused["ii.twin"]
        assert entry["skipped"] == 1  # the owner's own half (its factory) is held back, counted
        assert entry["first"] == entry["last"] == _posed_events()[-1]["event_id"]


def test_owner_refused_boot_is_replay_consistent_and_the_next_boot_keeps_it(monkeypatch):
    """Crash/replay consistency: the same checkpoint + rows boot to the same bytes every time, and a
    checkpoint written by that boot restores to the same population with the owner still refused."""
    with _port_brain() as (brain, _):
        carriers, n = _admitted(brain, monkeypatch)
        first = _boot_from(brain, json.loads(json.dumps(carriers)), n, _damage("ii.twin"))
        once = json.dumps(brain._g9_carrier_map(first), sort_keys=True, default=repr)
        second = _boot_from(brain, json.loads(json.dumps(carriers)), n, _damage("ii.twin"))
        assert json.dumps(brain._g9_carrier_map(second), sort_keys=True, default=repr) == once
        actors, brain._g9_refused = brain._g9_restore_carriers(json.loads(once))
        assert set(actors) == {"ii.xor"} and set(brain._g9_refused) == {"ii.twin"}
        assert json.dumps(brain._g9_carrier_map(actors), sort_keys=True, default=repr) == once


def test_owner_factory_unusable_the_port_is_named_degraded_and_the_boot_completes(monkeypatch):
    """No kept factory can rebuild the row: the population cannot advance as decided, so the port
    is refused whole BY NAME (SHARED_ADMIT_REPLAY_DEGRADED), carriers kept as replayed so far, the
    population left at the last row it holds; nothing raises."""

    def tamper(c):
        _damage("ii.twin")(c)
        c["ii.twin"]["factory"]["seed"] = "damaged"

    with _port_brain() as (brain, _):
        carriers, n = _admitted(brain, monkeypatch)
        before = json.loads(json.dumps(carriers["~population"]))
        actors = _boot_from(brain, carriers, n, tamper)
        assert actors == {} and set(brain._g9_refused) == {"ii.xor", "ii.twin"}
        assert brain._g9_port_degraded.startswith("SHARED_ADMIT_REPLAY_DEGRADED")
        assert "SHARED_ADMIT_REPLAY_DEGRADED" in brain._g9_refused["ii.xor"]["reason"]
        assert brain._g9_refused["ii.xor"]["skipped"] == 1  # the row it could not take
        assert brain._g9_population.state() == before
        assert brain.posed_port_report()["degraded"] == brain._g9_port_degraded


# ---- A+B folds (09:18Z): the degraded port on a real restart ----------------------------------


def _degraded_restart(brain, monkeypatch):
    """A real restart (make_brain) that boots into SHARED_ADMIT_REPLAY_DEGRADED: ii.twin's carrier
    is refused at restore and its kept factory cannot rebuild its shared admit row (both PLANTED for
    the boot only, disclosed). Returns the restarted brain."""
    from test_g10_shared_admit import _restart

    from snn_data_lake.readout.posed_problem import PosedActor, PosedRefused

    real_restore = PosedActor.restore.__func__

    def restore(cls, state, *a, **k):
        if state["factory"]["problem_id"] == "ii.twin":
            raise PosedRefused("PLANTED: ii.twin's carrier refused at this boot")
        return real_restore(cls, state, *a, **k)

    def no_factory(self, value, old_ids):
        raise PosedRefused("PLANTED: the kept factory cannot rebuild the row")

    _two(brain)
    assert brain._flush_interaction_learner()  # the checkpoint is BEFORE the admit
    with monkeypatch.context() as m:
        _live_true(m)
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
        brain._g9_apply_source(value, ticket=ticket)
    with monkeypatch.context() as m:
        m.setattr(PosedActor, "restore", classmethod(restore))
        m.setattr(PosedActor, "admit_factory", no_factory)
        again = _restart(brain)
    assert again._r2_fault is None
    assert again._g9_port_degraded.startswith("SHARED_ADMIT_REPLAY_DEGRADED")
    assert again._g9_actors == {} and set(again._g9_refused) == {"ii.xor", "ii.twin"}
    return again


def test_a_degraded_port_writes_nothing_for_port_actors(monkeypatch):
    """B: until cleared, a degraded port appends no posed row and moves no carrier: a teach of a
    refused actor and a new bind are both refused."""
    from test_g9_posed_actor import _episode
    from test_multi_problem_port_2b import _sources
    from test_multi_problem_port_2di import _bind_b

    from snn_data_lake.readout.posed_problem import PosedRefused

    with _port_brain() as (brain, _):
        masks = len(brain.brain._ixn.responses)
        again = _degraded_restart(brain, monkeypatch)
        try:
            n = len(_sources())
            carriers = json.dumps(again._g9_carrier_map(again._g9_actors), sort_keys=True)
            pop = json.dumps(again._g9_population.state(), sort_keys=True, default=repr)
            with pytest.raises(PosedRefused):
                again.learn_part_d_episode(
                    "ii.xor",
                    _episode(),
                    neuron_mask=[True] * masks,
                    return_mask=[],
                    return_neutered=False,
                )
            with pytest.raises(PosedRefused):
                _bind_b(again, first=50, problem_id="i.S0C0")
            assert len(_sources()) == n
            assert json.dumps(again._g9_carrier_map(again._g9_actors), sort_keys=True) == carriers
            assert json.dumps(again._g9_population.state(), sort_keys=True, default=repr) == pop
        finally:
            again.close()


def test_the_rest_of_the_brain_works_while_the_port_is_degraded(monkeypatch, capsys):
    """A: chat teaching and the sleep path run normally on a degraded port; the boot report names
    the degraded state and how to recover from it."""
    from test_multi_problem_port_2b import _sources

    with _port_brain() as (brain, _):
        again = _degraded_restart(brain, monkeypatch)
        try:
            err = capsys.readouterr().err
            assert "posed port SHARED_ADMIT_REPLAY_DEGRADED" in err and "recovery:" in err
            assert "(Luan's action)" in again.posed_port_report()["degraded_recovery"]
            seq = again._r2_seq
            again.brain.teach("hello while degraded", "GREET")
            assert again._r2_fault is None and again._r2_seq == seq + 1
            port = (
                json.dumps(again._g9_carrier_map(again._g9_actors), sort_keys=True, default=repr),
                json.dumps(again._g9_population.state(), sort_keys=True, default=repr),
                len(_sources()),
            )
            again._enter_sleep()
            assert again._r2_fault is None and again._reason_acc is not None
            # B 09:30Z: the sleep path leaves every port carrier and port row byte-unchanged
            assert port == (
                json.dumps(again._g9_carrier_map(again._g9_actors), sort_keys=True, default=repr),
                json.dumps(again._g9_population.state(), sort_keys=True, default=repr),
                len(_sources()),
            )
        finally:
            again.close()


def test_the_degraded_state_is_still_named_at_the_next_boot(monkeypatch):
    """The next boot (from the degraded boot's checkpoint) keeps every actor refused and the port
    named degraded; nothing replays onto it."""
    from test_g10_shared_admit import _restart

    with _port_brain() as (brain, _):
        again = _degraded_restart(brain, monkeypatch)
        assert again._flush_interaction_learner()
        third = _restart(again)
        try:
            assert third._r2_fault is None and third._g9_actors == {}
            assert set(third._g9_refused) == {"ii.xor", "ii.twin"}
            assert third._g9_port_degraded.startswith("SHARED_ADMIT_REPLAY_DEGRADED")
        finally:
            third.close()


# ---- first-use owed (a): a retire of the refused owner's unit, then its shared admit -----------


def test_a_retire_of_the_refused_owners_unit_then_its_shared_admit_replays_without_degrading(
    monkeypatch,
):
    """Owed before first live use (design sec 10.2 (a)): ii.twin retires unit 11 and then admits
    unit 12 onto the shared population, both after the checkpoint. At a boot where ii.twin's carrier
    is refused, its kept factory is advanced by the retire (the same edit `PosedActor.retired`
    makes) and then by the admit, so the port does NOT degrade: ii.xor boots, and the population
    equals apply's, byte for byte."""
    from test_multi_problem_port_2dii import _grower, _publish_xor

    with _port_brain() as (brain, _):
        _two(brain, solve=False)
        _publish_xor(brain)
        carriers, n = _checkpoint(brain)
        assert brain.retire_posed_unit("ii.twin", 11, ledger=_grower()) is None
        with monkeypatch.context() as m:
            _live_true(m)
            value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
            # the retired unit keeps its immortal birth row; the admit names only live units
            value["birth_rows"] = [r for r in value["birth_rows"] if r["unit_id"] in (10, 12)]
            brain._g9_apply_source(value, ticket=ticket)
        assert brain._g9_actors["ii.twin"].segment_ids() == [10, 12]
        pop = _pop(brain)
        actors = _boot_from(brain, carriers, n, _damage("ii.twin"))
        assert brain._g9_port_degraded is None
        assert set(actors) == {"ii.xor"} and set(brain._g9_refused) == {"ii.twin"}
        state, before = json.loads(_pop(brain)), json.loads(pop)
        assert state.pop("retired_over") == {"ii.twin": [11]}
        assert before.pop("retired_over") == {} and state == before
        # the retire replays as a population row (named in retired_over, not skipped); only the
        # admit's owner half is held back and counted, as in item 1
        assert brain._g9_refused["ii.twin"]["skipped"] == 1


# ---- A+B 10:49Z: `retired_over` is the one allowed difference between apply and that replay ----

#: every function that names `retired_over` (attribute or key). Writes: the two retire branches of
#: the replay (a retire replayed over a refused carrier). Codec: the population's own carrier.
#: Report: the port read's `refused_missing_units`. Digest: `_g9_slice_digest` only DELETES it.
_RETIRED_OVER_SITES = {
    ("readout/posed_problem.py", "GrownPopulation.__init__"),
    ("readout/posed_problem.py", "GrownPopulation.state"),
    ("readout/posed_problem.py", "GrownPopulation.from_state"),
    ("readout/posed_problem.py", "GrownPopulation.restore_in_place"),
    ("engine/brain.py", "Brain._g9_replay_event"),
    ("engine/brain.py", "Brain.posed_port_report"),
    ("engine/brain.py", "Brain._g9_slice_digest"),
}


def _retired_over_sites():
    import ast
    import pathlib

    import snn_data_lake

    root = pathlib.Path(snn_data_lake.__file__).parent
    found = set()
    for path in sorted(root.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        stack = [(tree, "")]
        while stack:
            node, qual = stack.pop()
            for child in ast.iter_child_nodes(node):
                name = qual
                if isinstance(child, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                    name = f"{qual}.{child.name}" if qual else child.name
                hit = (isinstance(child, ast.Attribute) and child.attr == "retired_over") or (
                    isinstance(child, ast.Constant) and child.value == "retired_over"
                )
                if hit:
                    found.add((path.relative_to(root).as_posix(), qual))
                stack.append((child, name))
    return found


def test_retired_over_is_read_by_no_decision_path_and_no_digest():
    """Static red (A+B 10:49Z). `retired_over` exists only because an owner was refused at boot:
    the replay of a retire over a refused carrier writes it, the population carrier keeps it (so
    the next boot's port read still names the refused carrier's missing units), the port report
    reads it. No decision path (admit, join, retention read, reach skip) and no digest (held_out.v1,
    held_digest, population prefix guard, trial slice digest) names it. A new site fails here and
    must be ruled first. The whole-population consumers of `GrownPopulation.state()` are: the
    copies (`_without`, `_with_units`), `population_prefix_holds` (named keys only), the rollback
    snapshot, the checkpoint carrier, the trial copy's round-trip check, and `_g9_slice_digest`
    (which deletes it)."""
    assert _retired_over_sites() == _RETIRED_OVER_SITES


def test_retired_over_is_the_one_allowed_difference_and_moves_no_read_digest_or_later_row(
    monkeypatch,
):
    """Red (A+B 10:49Z). The one allowed difference between apply and a refused-owner replay is
    `retired_over` (the refused carrier's missing units). On that boot: (i) poisoning it moves no
    held_out.v1 item, no held_digest, no trial slice digest and no population prefix guard; (ii) a
    later shared admit and a later retire append NO posed row (while any actor is refused both are
    refused by name, at apply as at this boot), so no written row can carry it. A trial row on
    that boot differs from apply's anyway (its slice holds the live actors only, without the
    refused one); `retired_over` is not in its digest."""
    from test_multi_problem_port_2dii import _grower, _publish_xor

    from snn_data_lake.readout.posed_problem import PosedRefused, population_prefix_holds

    with _port_brain() as (brain, _):
        _two(brain, solve=False)
        _publish_xor(brain)
        carriers, n = _checkpoint(brain)
        assert brain.retire_posed_unit("ii.twin", 11, ledger=_grower()) is None
        with monkeypatch.context() as m:
            _live_true(m)
            value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
            value["birth_rows"] = [r for r in value["birth_rows"] if r["unit_id"] in (10, 12)]
            brain._g9_apply_source(value, ticket=ticket)
        brain._g9_actors = _boot_from(brain, carriers, n, _damage("ii.twin"))
        pop, xor = brain._g9_population, brain._g9_actors["ii.xor"]
        assert pop.retired_over == {"ii.twin": [11]}

        def reads():
            before = pop.state()
            population_prefix_holds(before, pop)
            return (
                json.dumps(brain.held_output_record("ii.xor"), sort_keys=True),
                xor.held_digest(),
                brain._g9_slice_digest(brain._g9_actors, pop),
            )

        clean = reads()
        pop.retired_over = {"ii.twin": [11, 999], "ii.nobody": [7]}
        assert reads() == clean
        pop.retired_over = {"ii.twin": [11]}

        k = len(_posed_events())
        refused = brain.retire_posed_unit("ii.xor", 2, ledger=_grower())
        assert refused["kind"] == "retire_refused" and refused["refused"] == ["ii.twin"]
        with monkeypatch.context() as m, pytest.raises(PosedRefused, match="every admit is refused"):
            _live_true(m)
            value, ticket = _value_and_ticket(brain, "ii.xor", _unit(13))
            brain._g9_apply_source(value, ticket=ticket)
        assert len(_posed_events()) == k


# ---- A+B 10:56Z: the trial slice across a refusal boot --------------------------------------


def _refusing_restart(brain, monkeypatch, refuse=("ii.twin",)):
    """A real restart (make_brain) where the named carriers are refused at restore (PLANTED for
    the boot only, disclosed); `refuse=()` is a plain restart."""
    from test_g10_shared_admit import _restart

    from snn_data_lake.readout.posed_problem import PosedActor, PosedRefused

    real_restore = PosedActor.restore.__func__

    def restore(cls, state, *a, **k):
        if state["factory"]["problem_id"] in refuse:
            raise PosedRefused("PLANTED: carrier refused at this boot")
        return real_restore(cls, state, *a, **k)

    with monkeypatch.context() as m:
        m.setattr(PosedActor, "restore", classmethod(restore))
        again = _restart(brain)
    assert again._r2_fault is None
    return again


def _trial_on_xor(brain):
    from test_g9_trial_door import _teach_value

    brain._g9_trial_open("ii.xor")
    brain._g9_trial_apply(_teach_value(brain._g9_actors["ii.xor"]))
    brain._g9_trial_apply(_teach_value(brain._g9_actors["ii.xor"]))


def _commit_body():
    from test_g9_trial_door import _commit_body

    return {**_commit_body(), "unit_ids": [0, 1, 2]}


def test_a_trial_opened_before_a_restart_cannot_commit_after_a_refusal_boot(monkeypatch):
    """(1), A. The trial registry lives in memory only (`_g9_trial_open`: "Nothing is written or
    appended"); a restart drops it. After a boot that refuses ii.twin, closing it is refused by
    name (G9_NO_TRIAL) and nothing is appended."""
    from snn_data_lake.readout.posed_problem import PosedRefused

    with _port_brain() as (brain, _):
        _two(brain, solve=False)
        assert brain._flush_interaction_learner()
        _trial_on_xor(brain)
        assert brain._g9_trial is not None
        n = len(_posed_events())
        again = _refusing_restart(brain, monkeypatch)
        try:
            assert again._g9_trial is None
            with pytest.raises(PosedRefused, match="G9_NO_TRIAL"):
                again._g9_trial_commit(_commit_body())
            assert len(_posed_events()) == n
        finally:
            again.close()


def _committed_on_refusal_boot(brain, monkeypatch):
    """LEGACY bracket: ii.twin refused at boot 1; a trial on ii.xor (slice: the live shared actors,
    ii.xor alone) commits there, as builds before A+B 11:12Z allowed. PLANTED (disclosed): the
    refusal registry is hidden for the trial's span only, so this build's open rule does not fire;
    the rows written are those an older build wrote. Returns the boot-1 brain, ii.xor's carrier
    and the population after commit."""
    _two(brain, solve=False)
    assert brain._flush_interaction_learner()  # the checkpoint is before the bracket
    boot1 = _refusing_restart(brain, monkeypatch)
    assert set(boot1._g9_refused) == {"ii.twin"}
    assert boot1._g9_slice_pids("ii.xor") == ("ii.xor",)
    refused, boot1._g9_refused = boot1._g9_refused, {}
    try:
        _trial_on_xor(boot1)
        boot1._g9_trial_commit(_commit_body())
    finally:
        boot1._g9_refused = refused
    assert boot1._r2_fault is None and boot1._g9_trial is None
    xor = json.dumps(boot1._g9_actors["ii.xor"].state_dict(), sort_keys=True, default=repr)
    return boot1, xor, _pop(boot1)


def test_a_legacy_trial_committed_on_a_refusal_boot_replays_byte_identically_with_the_same_refusals(
    monkeypatch,
):
    """(2), B. The closed bracket replays at boot 2 (same refusal) and is read against the digest
    its commit recorded: equal, so ii.xor and the population are byte-identical to boot 1's after
    the commit, and nothing more is refused."""
    with _port_brain() as (brain, _):
        boot1, xor, pop = _committed_on_refusal_boot(brain, monkeypatch)
        boot2 = _refusing_restart(boot1, monkeypatch)
        try:
            assert boot2._g9_replay_open == {}  # the bracket was read to its close
            assert set(boot2._g9_actors) == {"ii.xor"} and set(boot2._g9_refused) == {"ii.twin"}
            now = boot2._g9_actors["ii.xor"].state_dict()
            assert json.dumps(now, sort_keys=True, default=repr) == xor
            assert _pop(boot2) == pop
        finally:
            boot2.close()


def test_a_later_boot_with_the_refused_owner_restored_refuses_the_trial_slice_by_name(monkeypatch):
    """(3), B; A+B 11:12Z: a LEGACY partial-slice bracket still refuses by name. At boot 2 ii.twin's carrier restores, so ii.xor's slice
    is (ii.twin, ii.xor), not the (ii.xor,) its commit recorded: the digest does not match. Every
    slice actor is refused by name (G9_TRIAL_REPLAY_MISMATCH), the close counted as held back, so
    the next boot keeps them refused; the boot completes. Never a silent accept."""
    with _port_brain() as (brain, _):
        boot1, _, _ = _committed_on_refusal_boot(brain, monkeypatch)
        boot2 = _refusing_restart(boot1, monkeypatch, refuse=())  # nothing planted: both restore
        try:
            assert boot2._g9_actors == {}
            assert set(boot2._g9_refused) == {"ii.twin", "ii.xor"}
            for pid in ("ii.twin", "ii.xor"):
                entry = boot2._g9_refused[pid]
                assert entry["reason"].startswith("G9_TRIAL_REPLAY_MISMATCH")
                assert "trial committed on a refusal boot (legacy, partial slice)" in entry["reason"]
                assert "['ii.twin', 'ii.xor']" in entry["reason"] and entry["skipped"] == 1
            report = boot2.posed_port_report()
            assert all(r.startswith("G9_TRIAL_REPLAY_MISMATCH") for r in report["refused"].values())
            assert boot2._flush_interaction_learner()  # the ledger reaches the checkpoint
            boot3 = _refusing_restart(boot2, monkeypatch, refuse=())
        finally:
            boot2.close()
        try:
            assert boot3._g9_actors == {} and set(boot3._g9_refused) == {"ii.twin", "ii.xor"}
        finally:
            boot3.close()


def test_a_trial_cannot_open_on_a_refusal_boot_and_nothing_is_appended(monkeypatch):
    """A+B 11:12Z (A's rule, as the join's for binds): on a shared population no trial opens while
    any actor is refused (its slice would be partial). Refused by name; no trial, no row."""
    from snn_data_lake.readout.posed_problem import PosedRefused

    with _port_brain() as (brain, _):
        _two(brain, solve=False)
        assert brain._flush_interaction_learner()
        boot1 = _refusing_restart(brain, monkeypatch)
        try:
            assert set(boot1._g9_refused) == {"ii.twin"}
            n = len(_posed_events())
            with pytest.raises(PosedRefused, match="G9_TRIAL_REFUSED_ACTOR.*ii.twin"):
                boot1._g9_trial_open("ii.xor")
            assert boot1._g9_trial is None and len(_posed_events()) == n
        finally:
            boot1.close()


def test_the_owner_restored_with_no_partial_slice_bracket_boots_clean_and_both_read(monkeypatch):
    """A+B 11:12Z: ii.twin refused at boot 1 (no trial, since none can open), restored at boot 2:
    the boot is clean (nothing refused) and both actors take a live read."""
    from test_g9_posed_actor import _read_source

    with _port_brain() as (brain, _):
        _two(brain, solve=False)
        assert brain._flush_interaction_learner()
        boot1 = _refusing_restart(brain, monkeypatch)
        assert set(boot1._g9_refused) == {"ii.twin"}
        boot2 = _refusing_restart(boot1, monkeypatch, refuse=())
        try:
            assert boot2._g9_refused == {} and set(boot2._g9_actors) == {"ii.twin", "ii.xor"}
            n = len(_posed_events())
            for pid in ("ii.twin", "ii.xor"):
                boot2._g9_apply_source(_read_source(boot2._g9_actors[pid]))
            rows = [json.loads(e["source"]) for e in _posed_events()[n:]]
            assert [(v["op"], v["problem_id"]) for v in rows] == [
                ("read", "ii.twin"),
                ("read", "ii.xor"),
            ]
            assert boot2._r2_fault is None and boot2._g9_refused == {}
        finally:
            boot2.close()
