"""Round 3 software controls; constructed parameters, no deciding campaign."""

import copy
import json
from dataclasses import replace

import pytest
from test_r2_replay_hydration import _close_for_restart, _private_brain, _restart, _semantic

from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2
from snn_data_lake.readout import posed_problem
from snn_data_lake.readout.posed_problem import PosedRefused


def _bind(
    brain,
    *,
    n=2,
    origin="born",
    arm="RSTDP_BRAIN",
    population=None,
    routing=None,
    problem_id="ii.xor",
    first=0,
    feed=0.0,
):
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
    from snn_data_lake.readout.posed_problem import unit_rows
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    problem = PROBLEMS[problem_id]
    labels = tuple(brain.brain._ixn.responses)
    units = (
        tuple(
            GrownUnit(
                first + i, (0.1,) * 52, 0.5, 12, -1 if i == n - 1 else 1, (0.0,) * len(labels)
            )
            for i in range(n)
        )
        if population is None
        else population
    )
    ledger = Ledger(home.knowledge_path(), BudgetValues(52, None))
    ledger.open_problem(problem.id, problem.n_teach_codes(0))
    births = []
    if origin == "born":
        admission = make_admission(
            site=(0.5 / 14, 1.5 / 4),
            centre_um=(0.0, 0.0),
            density_per_mm2=DENSITY_FIXTURE_PER_MM2,
            seed=9000,
        )
        rows, ticket = admission(
            units,
            problem.id,
            0,
            resolve_problem=lambda p: p == problem.id,
            known_unit=ledger.known_unit,
        )
        ledger.record_units(units, rows, problem.id, 0)
        ledger.record_spend(problem.id, n, 3)
        # Bind is a first installation of already journaled births; the receipt
        # comes from this same lake, and the real G7 admission ticket is consumed.
        ticket.consume(rows)
        births = list(ledger.birth_records().values())
    factory = {
        "problem_id": problem.id,
        "labels": list(labels),
        "seed": 0,
        "arm": arm,
        "population_origin": origin,
        "units": unit_rows(units),
        "birth_rows": births,
        "w_feed": [[float(feed) * u.sign if feed else 0.0 for u in units] for _ in range(256)],
        "t_post_g": float(max(u.window for u in units) + 3),
        "source_signs": {label: 1 for label in labels},
        "attachments": [
            {
                "source": label,
                "target": unit.unit_id,
                "sign": 1,
                "weight": 0.2,
                "delay": 0,
                "receipt": "1" * 64,
            }
            for label in labels
            for unit in units
        ],
        "out_eligible": [[True] * len(labels) for _ in units],
    }
    if routing is not None:
        factory["attachments"] = routing
    brain.bind_part_d_reader(factory)
    assert brain._r2_fault is None
    return ledger, factory, brain._g9_actors[problem.id]


def _count_pool_constructions(monkeypatch):
    """Every pool class derives from `_Pool`; copy.deepcopy never runs a constructor, so the
    returned list names each pool BUILT (not forked) from here on."""
    from snn_data_lake.reservoir import recurrent_pool

    built, init = [], recurrent_pool._Pool.__init__

    def counted(self, *args, **kwargs):
        built.append(type(self).__name__)
        return init(self, *args, **kwargs)

    monkeypatch.setattr(recurrent_pool._Pool, "__init__", counted)
    return built


def test_the_posed_door_builds_no_pool_and_holds_only_tagged_forks(monkeypatch):
    """The retirement gate (owner ruling 2026-12-05, P2 adopt): after boot, bind, teach, read,
    admit, a constructed comparator and a carrier restore construct ZERO pools, and every pool
    a posed actor holds is a tagged fork of THE reservoir with its parameters. Red: before the
    retirement a provider-less actor built `pd_pool(seed, "carry")`, one construction."""
    from snn_data_lake.instruments.g5_readout_cells import pd_pool
    from snn_data_lake.readout.posed_problem import PosedActor
    from snn_data_lake.readout.taught_problems import Turn

    with _private_brain() as (brain, _):
        built = _count_pool_constructions(monkeypatch)
        ledger, factory, actor = _bind(brain)
        _teach(brain, actor)
        brain.read_part_d_episode(
            actor.factory["problem_id"],
            tuple(Turn(t.text, t.role, None) for t in _episode()),
            neuron_mask=[False] * len(actor.reader.learner.neurons),
            return_mask=[False] * len(actor.port.rows),
            return_neutered=False,
        )
        constructed = copy.deepcopy(factory)
        constructed.update(population_origin="constructed", birth_rows=[])
        control = PosedActor(constructed, {}, brain._reservoir_of)
        restored = PosedActor.restore(
            actor.state_dict(), brain._g9_birth_records(), brain._reservoir_of
        )
        enlarged = _admit(brain, ledger, actor)
        assert built == []
        for held in (control, restored, enlarged):
            pool = held.reader.drive._pool
            assert pool.posed_fork is True and pool is not brain.reservoir
            assert pool.params_fingerprint() == brain.reservoir.params_fingerprint()
        assert not hasattr(brain.reservoir, "posed_fork")  # the tag marks forks only
        # control: the counter fires on a real construction
        pd_pool(0, "carry")
        assert built == ["KernelLsmPool"]


def _episode():
    from snn_data_lake.readout.taught_problems import PROBLEMS

    return next(iter(PROBLEMS["ii.xor"].teach_epochs(0, 1)))[0]


def _admit(brain, ledger, actor):
    from snn_data_lake.growth.growth_loop import make_admission
    from snn_data_lake.readout.posed_problem import unit_rows

    new = replace(actor.units[0], unit_id=max(u.unit_id for u in actor.units) + 1)
    admission = make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=9000,
    )
    pid, batch = actor.factory["problem_id"], ledger.next_batch_id()
    labels, ticket = admission(
        (new,), pid, batch, resolve_problem=lambda p: p == pid, known_unit=ledger.known_unit
    )
    ledger.record_units((new,), labels, pid, batch)
    ledger.record_spend(pid, 1, 1)
    attachments = copy.deepcopy(actor.factory["attachments"])
    attachments += [
        {
            "source": label,
            "target": new.unit_id,
            "sign": 1,
            "weight": 0.2,
            "delay": 0,
            "receipt": "2" * 64,
        }
        for label in actor.reader.labels
    ]
    brain._g9_apply_source(
        {
            "op": "admit",
            "problem_id": pid,
            "units": unit_rows((*actor.units, new)),
            "birth_rows": list(ledger.birth_records().values()),
            "w_feed": [row + [0.0] for row in actor.feed],
            "attachments": attachments,
        },
        ticket=ticket,
    )
    assert ticket.consumed
    return brain._g9_actors[pid]


def _teach(brain, actor, episode=None):
    return brain.learn_part_d_episode(
        actor.factory["problem_id"],
        _episode() if episode is None else episode,
        neuron_mask=[True] * len(actor.reader.learner.neurons),
        return_mask=[True] * len(actor.port.rows),
        return_neutered=False,
    )


@pytest.mark.pool
def test_posed_checkpoint_and_pending_event_survive_real_restart():
    with _private_brain() as (brain, private):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        assert brain._flush_interaction_learner()
        _teach(brain, actor)
        expected = _semantic(brain)
        brain._r2_close("constructed_crash", RuntimeError("before checkpoint"))
        _close_for_restart(brain)
        restarted = _restart(private)
        assert restarted["fault"] is None
        assert restarted["semantic"] == expected
        assert restarted["redo"] == 1


@pytest.mark.pool
def test_a_real_restart_reports_a_resumed_actor_in_state_and_on_the_boot_line(capfd):
    """Reviewer D, restart condition 1: after a NEW process boots on a carrier saved at another
    reservoir structure, the re-read owed is in the brain's own state (the carrier every
    checkpoint holds), with both digests, and on the boot line."""
    from snn_data_lake.substrate import home

    with _private_brain() as (brain, private):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        now = actor.reader.drive._pool.params_fingerprint()
        assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        rec = home.load_state("interaction_learner.json")
        carrier = rec["tree"]["attrs"]["_g9_carriers"]["items"]["ii.xor"]
        pool = carrier["items"]["reader"]["items"]["pool"]["items"]
        assert pool["params_crc"] == now
        pool["params_crc"] = now ^ 1  # as if it had been saved at another structure
        assert home.save_state("interaction_learner.json", rec)
        capfd.readouterr()
        restarted = _restart(private)
        assert restarted["fault"] is None
        reader = restarted["semantic"]["posed"]["ii.xor"]["reader"]
        assert reader["reread_owed"]["params"] == [now ^ 1, now] and reader["resumes"] == 1
        line = f"posed actor ii.xor resumed on a changed reservoir, re-read owed: params {now ^ 1}"
        assert line in capfd.readouterr().err


def test_learning_off_read_preserves_weights_and_traces():
    from snn_data_lake.readout.taught_problems import Turn

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        before = actor.reader.learner.state_dict()
        weights = list(actor.port.weights)
        episode = tuple(Turn(t.text, t.role, None) for t in _episode())
        brain.read_part_d_episode(
            actor.factory["problem_id"],
            episode,
            neuron_mask=[False] * len(actor.reader.learner.neurons),
            return_mask=[False] * len(actor.port.rows),
            return_neutered=False,
        )
        assert actor.reader.learner.state_dict() == before
        assert actor.port.weights == weights


def test_complete_actor_carrier_keeps_real_replay_ring_and_clock_join(monkeypatch):
    from snn_data_lake.readout.posed_problem import PosedActor, PosedRefused

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        expected = actor.reader.learner._snapshot()
        assert actor.reader.learner._replay_ids == [actor.last_event_id]
        saved = actor.state_dict()
        restored = PosedActor.restore(saved, brain._g9_birth_records(), brain._reservoir_of)
        assert restored.reader.learner._snapshot() == expected
        # the posed door's factory pool is retired: no provider, no actor, and no pool is built
        built = _count_pool_constructions(monkeypatch)
        with pytest.raises(PosedRefused, match="POSED_POOL_RETIRED"):
            PosedActor.restore(saved, brain._g9_birth_records(), None)
        assert built == []
        broken = copy.deepcopy(saved)
        broken["clock"] += 1.0
        with pytest.raises(PosedRefused, match="G9_RETURN_CLOCK_JOIN"):
            PosedActor.restore(broken, brain._g9_birth_records(), brain._reservoir_of)


def test_real_resource_unit_and_silencing_reds():
    from snn_data_lake.readout.posed_problem import (
        PosedActor,
        PosedRefused,
        resource_receipt,
        unit_rows,
    )

    with _private_brain() as (brain, _):
        ledger, factory, engine = _bind(brain)
        constructed = copy.deepcopy(factory)
        constructed.update(population_origin="constructed", birth_rows=[])
        control = PosedActor(constructed, {}, brain._reservoir_of)
        receipt = resource_receipt({"engine": engine, "presized": control}, "engine", ledger)
        assert receipt["arms"]["engine"]["U"] == 2
        assert receipt["arms"]["engine"]["I"] == 1
        assert receipt["arms"]["engine"]["candidate_evaluations"] == 3
        assert receipt["arms"]["presized"]["candidate_evaluations"] == 0
        enlarged = _admit(brain, ledger, engine)
        with pytest.raises(PosedRefused, match="G9_RQ1_UNIT_COUNT_MISMATCH"):
            resource_receipt({"engine": enlarged, "presized": control}, "engine", ledger)
        # A separately constructed real comparator matches the now-admitted size.
        constructed.update(
            units=unit_rows(enlarged.units),
            w_feed=copy.deepcopy(enlarged.feed),
            attachments=copy.deepcopy(enlarged.factory["attachments"]),
            out_eligible=copy.deepcopy(enlarged.factory["out_eligible"]),
        )
        control = PosedActor(constructed, {}, brain._reservoir_of)
        engine = enlarged
        engine.units = tuple(u.silenced() if u.unit_id == 0 else u for u in engine.units)
        control.units = tuple(u.silenced() for u in control.units)
        engine.factory["units"] = unit_rows(engine.units)
        control.factory["units"] = unit_rows(control.units)
        with pytest.raises(PosedRefused, match="G9_RQ2_SILENCING_COUNT_MISMATCH"):
            resource_receipt(
                {"engine": engine, "presized": control},
                "engine",
                ledger,
                silenced={"engine": (0,), "presized": (0, 1, 2)},
            )
        # Challenger #2186: actual inactive counts are 1 versus 3, but the
        # caller lists only one in each arm. The complete intervention must refuse.
        assert sum(not u.active for u in engine.units) == 1
        assert sum(not u.active for u in control.units) == 3
        with pytest.raises(PosedRefused, match="G9_RQ2_UNLISTED_INACTIVE_UNITS: presized"):
            resource_receipt(
                {"engine": engine, "presized": control},
                "engine",
                ledger,
                silenced={"engine": (0,), "presized": (0,)},
            )
        # Actual matched green: restore the comparator and silence one other ID.
        control.units = tuple(replace(u, active=u.unit_id != 1) for u in control.units)
        control.factory["units"] = unit_rows(control.units)
        receipt = resource_receipt(
            {"engine": engine, "presized": control},
            "engine",
            ledger,
            silenced={"engine": (0,), "presized": (1,)},
        )
        assert receipt["equalized"] == ["U", "silenced_N"]
        assert receipt["arms"]["engine"]["silenced_N"] == 1
        assert receipt["arms"]["presized"]["silenced_N"] == 1


@pytest.mark.parametrize("omitted_arm", ["engine", "presized"])
def test_resource_silencing_refuses_unlisted_inactive_even_at_equal_actual_count(omitted_arm):
    from snn_data_lake.readout.posed_problem import PosedActor, PosedRefused, resource_receipt

    with _private_brain() as (brain, _):
        ledger, factory, engine = _bind(brain)
        constructed = copy.deepcopy(factory)
        constructed.update(population_origin="constructed", birth_rows=[])
        control = PosedActor(constructed, {}, brain._reservoir_of)
        # Both actual interventions silence two units; a subset declaration
        # still cannot certify completeness, including an empty subset.
        engine.units = tuple(u.silenced() for u in engine.units)
        control.units = tuple(u.silenced() for u in control.units)
        arms = {"engine": engine, "presized": control}
        for omitted in ((0,), ()):
            declared = {"engine": (0, 1), "presized": (0, 1)}
            declared[omitted_arm] = omitted
            with pytest.raises(
                PosedRefused, match=f"G9_RQ2_UNLISTED_INACTIVE_UNITS: {omitted_arm}"
            ):
                resource_receipt(arms, "engine", ledger, silenced=declared)
        receipt = resource_receipt(
            arms, "engine", ledger, silenced={"engine": (0, 1), "presized": (0, 1)}
        )
        assert receipt["arms"]["engine"]["silenced_N"] == 2
        assert receipt["arms"]["presized"]["silenced_N"] == 2


@pytest.mark.pool
def test_new_admission_is_journaled_before_install_and_survives_restart():
    with _private_brain() as (brain, private):
        ledger, _, actor = _bind(brain)
        _teach(brain, actor)
        assert brain._flush_interaction_learner()
        actor = _admit(brain, ledger, actor)
        assert len(actor.units) == 3
        expected = _semantic(brain)
        brain._r2_close("constructed_crash", RuntimeError("after admitted birth"))
        _close_for_restart(brain)
        restarted = _restart(private)
        assert restarted["fault"] is None
        assert restarted["semantic"] == expected


@pytest.mark.pool
def test_no_checkpoint_complete_prefix_rebuilds_first_actor_and_births():
    with _private_brain() as (brain, private):
        ledger, _, actor = _bind(brain)
        actor = _admit(brain, ledger, actor)
        _teach(brain, actor)
        expected = _semantic(brain)
        brain._r2_close("constructed_crash", RuntimeError("no first checkpoint"))
        _close_for_restart(brain)
        restarted = _restart(private)
        assert restarted["fault"] is None
        assert restarted["semantic"] == expected
        assert restarted["redo"] == 3  # bind + actual admission + teach


def test_readout_and_return_masks_freeze_actual_weights():
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        before = [list(n.w) for n in actor.reader.learner.neurons]
        return_before = list(actor.port.weights)
        brain.learn_part_d_episode(
            actor.factory["problem_id"],
            _episode(),
            neuron_mask=[False] * len(actor.reader.learner.neurons),
            return_mask=[False] * len(actor.port.rows),
            return_neutered=False,
        )
        assert [n.w for n in actor.reader.learner.neurons] == before
        assert actor.port.weights == return_before


@pytest.mark.pool
def test_posed_payload_tamper_preserves_full_prefix_refusal():
    import json

    from snn_data_lake.substrate import home
    from snn_data_lake.substrate.binlog import pack_episode, unpack_episode

    with _private_brain() as (brain, private):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        records = list(home._log().replay())
        changed = False
        for i, row in enumerate(records):
            if row[:1] != home._T_EPISODE:
                continue
            event = unpack_episode(row[1:])
            if event["kind"] == "posed_problem":
                value = json.loads(event["source"])
                if value["op"] != "teach":
                    continue
                value["turns"][-1][0] += " payload red"
                event["source"] = json.dumps(value, sort_keys=True, separators=(",", ":"))
                records[i] = home._T_EPISODE + pack_episode(event)
                changed = True
                break
        assert changed
        home._log().rewrite(records)
        restarted = _restart(private)
        assert restarted["fault"] is not None
        assert "canonical prefix digest mismatch" in restarted["fault"]["cause"]
        assert restarted["cursor"] is None and restarted["hydrations"] == 0


def test_a_structure_change_between_save_and_restore_keeps_the_actor_and_counts_it():
    """Carrier design note item 3, the same-width leg: the carrier names the STRUCTURE its fork was
    taken at, never the fork's running state, so a changed reservoir resumes the actor on a fresh
    reset fork as a counted disposition. A changed WIDTH is refused by name (no widening law)."""
    from snn_data_lake.readout.posed_problem import PosedActor, PosedRefused

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        expected = actor.reader.learner._snapshot()
        saved = actor.state_dict()
        assert set(saved["reader"]["pool"]) == {"params_crc", "input_crc", "host", "n"}
        same = PosedActor.restore(saved, brain._g9_birth_records(), brain._reservoir_of)
        assert same.reader.structure_resumes == 0  # the control: no change, no disposition
        assert same.reader.reread_owed is None
        old = saved["reader"]["pool"]
        w = brain.reservoir.w.copy()
        w[0, 1] += 1.0
        brain.reservoir.w = w  # a parameter change at the same width
        assert brain.reservoir.params_fingerprint() != saved["reader"]["pool"]["params_crc"]
        kept = PosedActor.restore(saved, brain._g9_birth_records(), brain._reservoir_of)
        assert kept.reader.structure_resumes == 1
        assert kept.reader.learner._snapshot() == expected
        pool = kept.reader.drive._pool
        assert pool.params_fingerprint() == brain.reservoir.params_fingerprint()
        assert kept.state_dict()["reader"]["resumes"] == 1
        # folds C+D: the resume is named with old and new digests and stays owed across a save
        owed = {
            "params": [old["params_crc"], brain.reservoir.params_fingerprint()],
            "input": [old["input_crc"], old["input_crc"]],
        }
        assert kept.reader.reread_owed == owed
        born = brain._g9_birth_records()
        again = PosedActor.restore(kept.state_dict(), born, brain._reservoir_of)
        assert again.reader.structure_resumes == 1 and again.reader.reread_owed == owed
        wider = copy.deepcopy(saved)
        wider["reader"]["pool"]["n"] += 1
        with pytest.raises(PosedRefused, match="G9_POOL_WIDTH_CHANGED"):
            PosedActor.restore(wider, brain._g9_birth_records(), brain._reservoir_of)


def test_a_restored_carrier_continues_like_its_uninterrupted_twin(monkeypatch):
    """Fold D on b27f2764: the carrier holds no running pool state, so after save + restore the
    next event must leave the fork (percept count included) and the learner where the
    uninterrupted actor's are. Red before the count was zeroed at the event reset."""
    from snn_data_lake.readout.posed_problem import PosedActor

    seen = []
    effect = PosedActor._effect

    def spy(self, value, *, event_id):
        seen.append(copy.deepcopy(value))
        return effect(self, value, event_id=event_id)

    monkeypatch.setattr(PosedActor, "_effect", spy)
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        teach = next(v for v in seen if v["op"] == "teach")
        born = brain._g9_birth_records()
        twin = PosedActor.restore(actor.state_dict(), born, brain._reservoir_of)
        twin._effect(teach, event_id="900-1")  # mid-run: no reset op between the events
        cut = PosedActor.restore(twin.state_dict(), born, brain._reservoir_of)
        answers = [a._effect(teach, event_id="900-2") for a in (twin, cut)]
        assert answers[0] == answers[1]
        assert cut.reader.drive._pool.fingerprint() == twin.reader.drive._pool.fingerprint()
        assert cut.reader.learner._snapshot() == twin.reader.learner._snapshot()


def test_a_posed_fork_refuses_a_pool_whose_state_is_not_structure_alone():
    """Folds D + C on b27f2764: any other form or window makes the percept count behavioural, and
    a lesion changes params with no journal row; each is refused by name at the fork."""
    from snn_data_lake.instruments.g5_readout_cells import PD_POOL_CONFIG
    from snn_data_lake.readout.posed_problem import PosedRefused, reservoir_fork
    from snn_data_lake.reservoir.recurrent_pool import make_pool

    assert reservoir_fork(make_pool("lsm", PD_POOL_CONFIG, 1, "carried", window=0)).count == 0
    lesioned = make_pool("lsm", PD_POOL_CONFIG, 1, "carried", window=0)
    lesioned.lesion_record = {"params": 0, "changed": []}
    for bad in (
        make_pool("lsm", PD_POOL_CONFIG, 1, "reset", window=0),
        make_pool("lsm", PD_POOL_CONFIG, 1, "carried", window=3),
        lesioned,
    ):
        with pytest.raises(PosedRefused, match="G9_POSED_POOL_FORM"):
            reservoir_fork(bad)


def test_one_unrestorable_carrier_refuses_only_its_actor():
    """Binding note item 1: a saved posed carrier restore cannot accept is refused BY NAME and
    alone. Its carrier stays in every later checkpoint untouched, the other actor and chat still
    learn, and a new event for it is refused before the journal append. Red before: the one
    refusal closed the common learning latch at boot."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout.posed_problem import PosedRefused
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    def saved_carriers():
        tree = home.load_state("interaction_learner.json")["tree"]
        return tree["attrs"]["_g9_carriers"]["items"]

    with _private_brain() as (brain, _):
        _, _, bad = _bind(brain)
        _, _, good = _bind(brain, origin="constructed", problem_id="ii.twin", first=10)
        _teach(brain, bad)
        assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        rec = home.load_state("interaction_learner.json")
        carrier = rec["tree"]["attrs"]["_g9_carriers"]["items"]["ii.xor"]
        # as if this carrier's learner no longer behaves the way it did when it was saved
        carrier["items"]["reader"]["items"]["behaviour"]["items"]["digest"] = "0" * 64
        assert home.save_state("interaction_learner.json", rec)
        kept = copy.deepcopy(saved_carriers()["ii.xor"])
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None
            assert sorted(again._g9_refused) == ["ii.xor"] and sorted(again._g9_actors) == [
                "ii.twin"
            ]
            assert "G9_BEHAVIOUR_CHANGED" in again._g9_refused["ii.xor"]["reason"]
            assert again._g9_refused_unit_ids() == {0, 1}  # an admission may not reuse them
            before = _semantic(again)
            twin = again._g9_actors["ii.twin"]
            episode = next(iter(PROBLEMS["ii.twin"].teach_epochs(0, 1)))[0]
            _teach(again, twin, episode)
            assert again._g9_actors["ii.twin"].teaches == 1
            again.brain.teach("hello private r2", "GREET")
            assert _semantic(again) != before and again._r2_fault is None
            rows = len(list(home._log().replay()))
            with pytest.raises(PosedRefused, match="G9_ACTOR_REFUSED"):
                again.learn_part_d_episode(
                    "ii.xor",
                    _episode(),
                    neuron_mask=[True] * len(twin.reader.learner.neurons),
                    return_mask=[True] * len(twin.port.rows),
                    return_neutered=False,
                )
            assert len(list(home._log().replay())) == rows and again._r2_fault is None
            assert again._flush_interaction_learner()
            assert saved_carriers()["ii.xor"] == kept
        finally:
            again.close()


def _tamper_behaviour(pid):
    """As if this one saved carrier's learner no longer behaved as it did when it was saved."""
    from snn_data_lake.substrate import home

    rec = home.load_state("interaction_learner.json")
    carrier = rec["tree"]["attrs"]["_g9_carriers"]["items"][pid]
    carrier["items"]["reader"]["items"]["behaviour"]["items"]["digest"] = "0" * 64
    assert home.save_state("interaction_learner.json", rec)


def _saved(pid):
    from snn_data_lake.substrate import home

    rec = home.load_state("interaction_learner.json")
    return rec, rec["tree"]["attrs"]["_g9_carriers"]["items"][pid]["items"]


def test_a_carrier_damaged_inside_is_refused_alone_and_its_unit_ids_stay_held(monkeypatch):
    """Second C+D fold. A plain error inside one carrier's restore (not a posed refusal) still
    refuses that carrier alone. DISCLOSED: the error is injected; two file damages tried (a
    missing factory field, a non-dict reader) are both caught as posed refusals before any plain
    error. Unit ids stay held from the birth records even when the carrier's unit rows are gone,
    and a live admission may not take a held id."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger
    from snn_data_lake.readout.posed_problem import PosedActor, PosedRefused
    from snn_data_lake.substrate import home

    real = PosedActor.restore.__func__

    def restore(cls, saved, born, reservoir_of, **kw):
        if saved["factory"]["problem_id"] == "ii.twin":
            raise KeyError("t_post_g")
        return real(cls, saved, born, reservoir_of, **kw)

    with _private_brain() as (brain, _):
        _, _, bad = _bind(brain, first=8)
        _bind(brain, origin="constructed", problem_id="ii.twin", first=10)
        _teach(brain, bad)
        assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        monkeypatch.setattr(PosedActor, "restore", classmethod(restore))
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None and sorted(again._g9_refused) == ["ii.twin"]
            assert again._g9_refused["ii.twin"]["reason"] == "KeyError: 't_post_g'"
            assert again._g9_refused_unit_ids() == {10, 11}
            ledger = Ledger(home.knowledge_path(), BudgetValues(52, None))
            with pytest.raises(PosedRefused, match="G9_UNIT_ID_HELD"):
                _admit(again, ledger, again._g9_actors["ii.xor"])  # the next id is 10
        finally:
            again.close()
    monkeypatch.undo()
    with _private_brain() as (brain, _):
        _, _, bad = _bind(brain)
        _teach(brain, bad)
        assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        rec, carrier = _saved("ii.xor")
        carrier["factory"]["items"].pop("t_post_g")
        carrier["units"] = None
        assert home.save_state("interaction_learner.json", rec)
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None and sorted(again._g9_refused) == ["ii.xor"]
            assert again._g9_refused_unit_ids() == {0, 1}  # from the birth records alone
        finally:
            again.close()


def test_every_carrier_failing_with_a_code_fault_closes_the_latch_and_writes_no_ledger(
    monkeypatch,
):
    """Reviewer C on 0bad1774: one plain failure beside a good carrier is per actor (the test
    above); two or more carriers ALL failing with a non-posed error is this build's fault, so the
    latch closes and the checkpoint is left as it was. A MemoryError or OSError is never caught."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout.posed_problem import PosedActor
    from snn_data_lake.substrate import home

    with _private_brain() as (brain, _):
        _, _, bad = _bind(brain)
        _bind(brain, origin="constructed", problem_id="ii.twin", first=10)
        _teach(brain, bad)
        assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        before = home.load_state("interaction_learner.json")

        def broken(cls, saved, born, reservoir_of):
            raise KeyError("t_post_g")

        monkeypatch.setattr(PosedActor, "restore", classmethod(broken))
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is not None and not again._g9_refused
            assert not again._flush_interaction_learner()
        finally:
            again.close()
        assert home.load_state("interaction_learner.json") == before

        def no_memory(cls, saved, born, reservoir_of):
            raise MemoryError()

        monkeypatch.setattr(PosedActor, "restore", classmethod(no_memory))
        third = make_brain(seed=0, persist=True)
        try:
            assert third._r2_fault is not None and not third._g9_refused
        finally:
            third.close()
        assert home.load_state("interaction_learner.json") == before


def _pre_p11b_context(brain, actor):
    """Dated 2026-12-15 (merge of origin/main bd479a81a, P11b): the live door no longer publishes a
    posed context to chat, so a checkpoint holds one only if it was written before P11b. This
    installs the actor's context as such a checkpoint held it; boot sets a refused problem's aside
    and drops every one. Returns a copy of the installed context."""
    from snn_data_lake.readout.posed_problem import actor_context

    brain.brain._ixn._g9_context = actor_context(actor)
    return copy.deepcopy(brain.brain._ixn._g9_context)


def test_an_admission_the_refused_actor_missed_withdraws_its_chat_context():
    """Stated case: units admitted after the checkpoint have birth rows but are absent from the
    checkpoint's context, so it cannot check against the birth records and is withdrawn.
    Dated 2026-12-15 (P11b merge, lens B fold 5): the birth-record check this argues from is
    removed with P11b (boot drops every posed context, validated or not), so this test, the
    cannot-validate test and the set-aside-at-boot test now assert the same thing: the refused
    problem's checkpoint context is set aside "withdrawn" and chat holds none."""
    from snn_data_lake.engine.brain import make_brain

    with _private_brain() as (brain, _):
        ledger, _, bad = _bind(brain)
        _teach(brain, bad)
        owned = _pre_p11b_context(brain, bad)
        assert brain._flush_interaction_learner()
        _admit(brain, ledger, bad)
        brain._r2_close("constructed_crash", RuntimeError("after admitted birth"))
        _close_for_restart(brain)
        _tamper_behaviour("ii.xor")
        again = make_brain(seed=0, persist=True)
        try:
            entry = again._g9_refused["ii.xor"]
            assert again._r2_fault is None and again.brain._ixn._g9_context is None
            assert (entry["context"], entry["context_state"]) == (owned, "withdrawn")
            assert entry["skipped"] == 1 and again._g9_refused_unit_ids() == {0, 1, 2}
        finally:
            again.close()


def test_a_refused_actor_with_nothing_held_back_returns_by_name(capsys):
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    with _private_brain() as (brain, _):
        _bind(brain)
        _, _, twin = _bind(brain, origin="constructed", problem_id="ii.twin", first=10)
        _teach(brain, twin, next(iter(PROBLEMS["ii.twin"].teach_epochs(0, 1)))[0])
        assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        rec, carrier = _saved("ii.xor")
        bound = carrier["reader"]["items"]["behaviour"]["items"]
        real, bound["digest"] = bound["digest"], "0" * 64
        assert home.save_state("interaction_learner.json", rec)
        again = make_brain(seed=0, persist=True)
        try:
            assert sorted(again._g9_refused) == ["ii.xor"]
            assert again._flush_interaction_learner()
        finally:
            again.close()
        rec, carrier = _saved("ii.xor")
        carrier["reader"]["items"]["behaviour"]["items"]["digest"] = real
        assert home.save_state("interaction_learner.json", rec)
        capsys.readouterr()
        third = make_brain(seed=0, persist=True)
        try:
            assert third._r2_fault is None and not third._g9_refused
            assert sorted(third._g9_actors) == ["ii.twin", "ii.xor"]
            assert "posed actor ii.xor restored after an earlier refusal" in capsys.readouterr().err
        finally:
            third.close()


def _grown_drives(brain):
    from snn_data_lake.readout.posed_problem import chat_grown_drives

    return [chat_grown_drives(brain.brain._ixn, [x] * 52) for x in (1.0, 0.5)]


def test_a_refused_actors_chat_context_is_set_aside_at_boot_and_never_dropped():
    """C+D fold on item 1, in its P11b form (dated 2026-12-15, merge of origin/main bd479a81a: the
    H' version kept a validated refused context LIVE in chat across the restart, which P11b removes:
    unnamed chat holds no posed context, and boot drops any). A refusal still never drops learning:
    the refused problem's checkpoint context is set aside in the ledger at boot, chat holds none,
    events the refused actor missed are counted with their ids, and a second restart leaves the
    carrier as saved and the set-aside context and counts as they were. Owed: a reviewer reading
    of this form."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    def saved_carriers():
        tree = home.load_state("interaction_learner.json")["tree"]
        return tree["attrs"]["_g9_carriers"]["items"]

    with _private_brain() as (brain, _):
        _, _, bad = _bind(brain)
        _bind(brain, origin="constructed", problem_id="ii.twin", first=10)
        _teach(brain, bad)
        owned = _pre_p11b_context(brain, bad)
        assert brain._flush_interaction_learner()
        _teach(brain, bad)  # journaled after the checkpoint: the refused actor misses it
        missed = brain._g9_actors["ii.xor"].last_event_id
        assert brain.brain._ixn._g9_context is None  # P11b: the live door publishes none
        brain._r2_close("constructed_crash", RuntimeError("before checkpoint"))
        _close_for_restart(brain)
        _tamper_behaviour("ii.xor")
        kept = copy.deepcopy(saved_carriers()["ii.xor"])
        again = make_brain(seed=0, persist=True)
        try:
            entry = again._g9_refused["ii.xor"]
            assert again._r2_fault is None and again.brain._ixn._g9_context is None
            assert (entry["context"], entry["context_state"]) == (owned, "withdrawn")
            assert (entry["skipped"], entry["first"], entry["last"]) == (1, missed, missed)
            assert again._flush_interaction_learner()
            assert saved_carriers()["ii.xor"] == kept
            counts = {k: entry[k] for k in ("skipped", "first", "last", "unsynced")}
        finally:
            again.close()
        third = make_brain(seed=0, persist=True)
        try:
            entry = third._g9_refused["ii.xor"]
            assert third._r2_fault is None and sorted(third._g9_actors) == ["ii.twin"]
            assert (entry["context"], entry["context_state"]) == (owned, "withdrawn")
            assert {k: entry[k] for k in counts} == counts
            assert third._flush_interaction_learner()
            assert saved_carriers()["ii.xor"] == kept
        finally:
            third.close()


def test_a_refused_context_that_cannot_validate_is_withdrawn_and_named(capsys):
    """A constructed population has no birth rows, so its chat context cannot be checked without
    the refused carrier: boot withdraws it, saves it beside the carrier and says so.
    Dated 2026-12-15 (P11b merge, lens B fold 5): the birth-record check this argues from is
    removed with P11b (boot drops every posed context, validated or not), so this test, the
    admission test and the set-aside-at-boot test now assert the same thing: the refused
    problem's checkpoint context is set aside "withdrawn" and chat holds none."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout.taught_problems import PROBLEMS

    with _private_brain() as (brain, _):
        _bind(brain)
        _, _, twin = _bind(brain, origin="constructed", problem_id="ii.twin", first=10)
        _teach(brain, twin, next(iter(PROBLEMS["ii.twin"].teach_epochs(0, 1)))[0])
        owned = _pre_p11b_context(brain, twin)
        assert owned["problem_id"] == "ii.twin" and brain._flush_interaction_learner()
        _close_for_restart(brain)
        _tamper_behaviour("ii.twin")
        capsys.readouterr()
        again = make_brain(seed=0, persist=True)
        try:
            entry = again._g9_refused["ii.twin"]
            assert again._r2_fault is None and again.brain._ixn._g9_context is None
            assert (entry["context"], entry["context_state"]) == (owned, "withdrawn")
            assert "posed actor ii.twin refused alone" in capsys.readouterr().err
            again.brain.teach("hello private r2", "GREET")
            assert again._r2_fault is None
        finally:
            again.close()


def test_a_hand_installed_refused_context_is_set_aside_displaced_live_and_on_replay():
    """Lens B fold 4 (dated 2026-12-15, P11b merge, origin/main bd479a81a): under P11b a refused
    problem's context reaches chat only by a hand-installed named read (or a pre-P11b checkpoint),
    and the next posed event clears it. It is never dropped: both clears set it aside in the ledger
    as "displaced", the live door's publish (`_g9_publish_context`) and replay's effect body
    (`_g9_replay_event`). Control: a context naming a live problem is cleared and nothing is set
    aside, so the red is not vacuous."""
    from snn_data_lake.readout.posed_problem import actor_context
    from snn_data_lake.substrate import home
    from snn_data_lake.substrate.binlog import unpack_episode

    with _private_brain() as (brain, _):
        _bind(brain)
        _, _, twin = _bind(brain, origin="constructed", problem_id="ii.twin", first=10)
        _teach(brain, twin)
        xor = brain._g9_actors["ii.xor"]
        carriers = brain._g9_carrier_map(brain._g9_actors)
        carriers["ii.xor"]["units"][0]["threshold"] = 0.25  # damaged: ii.xor is refused alone
        brain._g9_actors, brain._g9_refused = brain._g9_restore_carriers(carriers)
        assert sorted(brain._g9_refused) == ["ii.xor"] and sorted(brain._g9_actors) == ["ii.twin"]
        entry = brain._g9_refused["ii.xor"]
        assert (entry["context"], entry["context_state"]) == (None, None)
        ixn = brain.brain._ixn

        # control: a live problem's context is cleared with nothing set aside
        ixn._g9_context = actor_context(brain._g9_actors["ii.twin"])
        _teach(brain, brain._g9_actors["ii.twin"])
        assert ixn._g9_context is None and entry["context"] is None

        # live: the door's publish sets the refused context aside, "displaced"
        pre = brain._g9_carrier_map(brain._g9_actors)  # the registry before this teach
        ixn._g9_context = actor_context(xor)
        owned = copy.deepcopy(ixn._g9_context)
        assert owned["problem_id"] == "ii.xor"
        _teach(brain, brain._g9_actors["ii.twin"])
        assert ixn._g9_context is None
        assert (entry["context"], entry["context_state"]) == (owned, "displaced")

        # replay: the boot's effect body does the same on the staged learner, replaying that teach
        # onto the registry as it was before it (ii.xor refused again from its damaged carrier)
        actors, brain._g9_refused = brain._g9_restore_carriers(pre)
        entry = brain._g9_refused["ii.xor"]
        assert (entry["context"], entry["context_state"]) == (None, None)
        rows = [unpack_episode(r[1:]) for r in home._log().replay() if r[:1] == home._T_EPISODE]
        event = [e for e in rows if e["kind"] == "posed_problem"][-1]
        assert json.loads(event["source"])["op"] == "teach"
        ixn._g9_context = copy.deepcopy(owned)
        brain._g9_replay_event(ixn, actors, event, False)
        assert ixn._g9_context is None
        assert (entry["context"], entry["context_state"]) == (owned, "displaced")


def test_named_width_refusal_leaves_writer_untouched():
    from snn_data_lake.readout.posed_problem import PosedRefused

    with _private_brain() as (brain, _):
        _, factory, _ = _bind(brain)
        before = brain._r2_seq
        factory["units"][0]["w_in"] = [0.0] * 64
        with pytest.raises(PosedRefused, match="G9_CHAT52_WIDTH"):
            brain.bind_part_d_reader(factory)
        assert brain._r2_seq == before


def test_pool_width_refusal_is_named_before_writer_effect():
    from snn_data_lake.readout.posed_problem import PosedRefused

    with _private_brain() as (brain, _):
        _, factory, _ = _bind(brain)
        before = brain._r2_seq
        factory["w_feed"] = factory["w_feed"][:64]
        with pytest.raises(PosedRefused, match="G9_POOL256_WIDTH"):
            brain.bind_part_d_reader(factory)
        assert brain._r2_seq == before


def test_actual_snapshot_failure_closes_all_learning_before_append(monkeypatch):
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        sequence = brain._r2_seq

        def broken():
            raise ValueError("constructed actual snapshot refusal")

        monkeypatch.setattr(actor, "snapshot", broken)
        with pytest.raises(ValueError, match="snapshot refusal"):
            _teach(brain, actor)
        assert brain._r2_seq == sequence
        assert brain._r2_fault["phase"] == "g9_snapshot"
        assert not brain._flush_interaction_learner()


def test_posed_entry_uses_existing_common_chat_carrier_guard():
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        sequence = brain._r2_seq
        brain.brain._ixn.n_in = 64  # planted unsupported owner profile after boot
        with pytest.raises(ValueError, match="52-input chat carrier"):
            _teach(brain, actor)
        assert brain._r2_seq == sequence
        assert brain._r2_fault["phase"] == "g9_snapshot"
        brain.brain._ixn.n_in = 52


def test_landed_append_failure_rolls_back_and_closes_common_latch(monkeypatch):
    from snn_data_lake.substrate import home

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        before = _semantic(brain)
        original = home.save_episode

        def landed(row):
            assert original(row)
            raise OSError("constructed landed append failure")

        monkeypatch.setattr(home, "save_episode", landed)
        with pytest.raises(OSError, match="landed append failure"):
            _teach(brain, actor)
        assert brain._r2_fault is not None
        assert _semantic(brain) == before
        assert not brain._flush_interaction_learner()


def test_learned_return_changes_brains_own_next_answer_untrained_and_random_do_not():
    """Constructed causal software positive; no claim of G-R9 campaign success.

    Choose a single rank coordinate with a known train/evaluation distinction.
    A zero-born return learns via actual canonical anti-causal R-STDP, then
    enables a previously silent grown output in the actual chat learner.
    Under P11b every chat-side read here NAMES the actor: the test installs its
    context itself, since the owner publishes none to unnamed chat.
    """
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.instruments import inseparable_mapping as im
    from snn_data_lake.readout.posed_problem import actor_context

    query = "hello unseen return receiver"
    with _private_brain() as (brain, _):
        baseline = brain.brain._ixn.route_text(query)
        target = next(label for label in brain.brain._ixn.responses if label != baseline)
        episode = _episode()
        ranks, future = im.ranks(episode[-1].text), im.ranks(query)
        index = next(i for i, (a, b) in enumerate(zip(ranks, future, strict=True)) if a < b)
        # Part D's real post time is 256. Its unchanged anti-causal kernel
        # gives a tiny first update at the early grown crossing; use an
        # explicit constructed threshold below that update, not a new rule.
        w = tuple(1e-17 if i == index else 0.0 for i in range(52))
        window = ranks[index] + 1
        output = tuple(10000.0 if label == target else 0.0 for label in brain.brain._ixn.responses)
        units = (
            GrownUnit(0, w, 5e-18, window, 1, output),
            GrownUnit(1, w, 5e-18, window, -1, (0.0,) * len(output)),
        )
        labels = brain.brain._ixn.responses
        routing = [
            {
                "source": label,
                "target": uid,
                "sign": 1,
                "weight": 0.0,
                "delay": 0,
                "receipt": "3" * 64,
            }
            for label in labels
            for uid in (0, 1)
        ]
        _, _, actor = _bind(brain, population=units, routing=routing)
        brain.brain._ixn._g9_context = actor_context(actor)
        assert brain.brain._ixn.route_text(query) == baseline
        # Use actual frozen teaching episodes until a genuine wrong-answer
        # scalar reaches the real return receiver; do not assign a reward.
        _teach(brain, actor, episode)
        assert max(actor.port.weights) > 0.0, "the real learning positive must move return weights"
        brain.brain._ixn._g9_context = actor_context(actor)
        intact = brain.brain._ixn.route_text(query)
        actor.return_neutered = True
        brain.brain._ixn._g9_context = actor_context(actor)
        neutered = brain.brain._ixn.route_text(query)
        assert intact == target and neutered == baseline, {
            "intact": intact,
            "target": target,
            "neutered": neutered,
            "baseline": baseline,
            "weights": actor.port.weights,
            "clock": actor.clock,
            "window": window,
            "rank": ranks[index],
            "future_rank": future[index],
            "context": actor.port.context(actor.units, actor.clock),
        }
        emitted = {
            row["source"]
            for row, weight in zip(actor.port.rows, actor.port.weights, strict=True)
            if row["target"] == 0 and weight > 0.0
        }
        assert emitted
        # Untrained carrier has identical born parameters, but no learned
        # positive return: replay the actual arrivals with zero-born weights.
        zero = copy.deepcopy(actor_context(actor))
        zero["afferents"] = [
            [uid, [[t, 0.0] for t, _ in values]] for uid, values in zero["afferents"]
        ]
        brain.brain._ixn._g9_context = zero
        assert brain.brain._ixn.route_text(query) == baseline
        # Equal-count wrong-target control delivers the same actual learned
        # arrivals to the pre-existing inhibitory unit with zero output.
        random_context = copy.deepcopy(zero)
        actual = actor.port.context(actor.units, actor.clock)
        import random

        permutation = [0, 1]
        random.Random(1).shuffle(permutation)  # constructed, reproducible random routing control
        assert permutation == [1, 0]
        random_context["afferents"] = [
            [uid, [list(pair) for pair in actual[permutation[uid]]] if uid == 1 else []]
            for uid in (0, 1)
        ]
        brain.brain._ixn._g9_context = random_context
        assert brain.brain._ixn.route_text(query) == baseline
        actor.return_neutered = False
        brain.brain._ixn._g9_context = None


def _malformed_teaches(actor):
    """Deterministic input errors that the actor itself refuses (finding A1)."""
    from snn_data_lake.readout.taught_problems import Turn

    width, rows = len(actor.reader.learner.neurons), len(actor.port.rows)
    episode = _episode()
    bad_target = [*episode[:-1], Turn(episode[-1].text, episode[-1].role, "NO_SUCH_LABEL")]
    return {
        "empty neuron mask": dict(neuron_mask=[], return_mask=[True] * rows),
        "short return mask": dict(neuron_mask=[True] * width, return_mask=[True] * (rows - 1)),
        "long neuron mask": dict(neuron_mask=[True] * (width + 1), return_mask=[True] * rows),
        "unregistered target": dict(
            neuron_mask=[True] * width, return_mask=[True] * rows, episode=bad_target
        ),
        "unregistered shuffle": dict(
            neuron_mask=[True] * width, return_mask=[True] * rows, shifted_label="NO_SUCH_LABEL"
        ),
    }


@pytest.mark.pool
def test_malformed_effect_is_refused_before_append_and_restart_recovers():
    from snn_data_lake.readout.posed_problem import PosedRefused

    with _private_brain() as (brain, private):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        assert brain._flush_interaction_learner()
        for name, kw in _malformed_teaches(actor).items():
            sequence, teaches = brain._r2_seq, actor.teaches
            episode = kw.pop("episode", None) or _episode()
            with pytest.raises(PosedRefused):
                brain.learn_part_d_episode(
                    actor.factory["problem_id"], episode, return_neutered=False, **kw
                )
            assert brain._r2_seq == sequence, name
            assert actor.teaches == teaches, name
            assert brain._r2_fault is None, name
        _teach(brain, actor)
        expected = _semantic(brain)
        brain._r2_close("constructed_crash", RuntimeError("before checkpoint"))
        _close_for_restart(brain)
        restarted = _restart(private)
        assert restarted["fault"] is None
        assert restarted["semantic"] == expected


def _linked_pair():
    from snn_data_lake.growth.grown_cascade import Link
    from snn_data_lake.growth.grown_code import GrownUnit

    src = GrownUnit(1, (0.0,) * 52, 1.0, 12, 1, (0.0,) * 6)
    link = Link(source=1, sign=1, weight=0.5, delay=0, distance_um=5.0, um_per_step=10.0)
    reader = GrownUnit(2, (0.0,) * 52, 1.0, 12, 1, (0.0,) * 6, pre=(link,), depth=1, chain=2)
    return src, reader


def test_linked_unit_rows_round_trip_and_a_dropped_or_altered_link_changes_equality():
    """Rows carry links (grown cascade, 2026-12-05; replaces the interim refusal of 59c47ca5):
    a linked unit saves "pre", "depth" and "chain" and restores equal. The staged and restore
    checks compare unit_rows output, so a dropped or altered link must change that output
    (reviewer D's high)."""
    from dataclasses import replace

    from snn_data_lake.readout.posed_problem import unit_rows, units_from_rows

    src, reader = _linked_pair()
    rows = unit_rows((reader, src))
    assert list(rows[0]) == ["unit_id", "w_in", "threshold", "window", "sign", "out", "active"]
    assert set(rows[1]) >= {"pre", "depth", "chain"}
    assert units_from_rows(rows, 6) == (src, reader)
    dropped = replace(reader, pre=(), depth=0, chain=0)
    altered = replace(reader, pre=(replace(reader.pre[0], weight=0.25),))
    for broken in (dropped, altered):
        assert unit_rows((src, broken)) != rows


def test_linked_unit_rows_one_saved_form_and_the_cascade_checker_on_restore():
    from snn_data_lake.readout.posed_problem import PosedRefused, unit_rows, units_from_rows

    src, reader = _linked_pair()
    rows = unit_rows((src, reader))
    link = rows[1]["pre"][0]
    bad_rows = [
        ([rows[0], {**rows[1], "pre": []}], "non-empty pre"),  # explicit empty pre
        ([{**rows[0], "pre": [], "depth": 0, "chain": 0}, rows[1]], "non-empty pre"),
        ([rows[0], {k: v for k, v in rows[1].items() if k != "chain"}], "unit carrier fields"),
        ([rows[0], {**rows[1], "extra": 1}], "unit carrier fields"),
        ([rows[0], {**rows[1], "pre": [{**link, "delay": 3}]}], "not the rule's"),
        ([rows[0], {**rows[1], "pre": [{**link, "weight": 1}]}], "field types"),  # never coerced
        ([rows[1]], "unknown"),
        ([rows[0], {**rows[1], "chain": 3}], "stored chain"),
        ([rows[0], {**rows[1], "depth": 2}], "stored depth"),
    ]
    for bad, why in bad_rows:
        with pytest.raises(PosedRefused, match=why):
            units_from_rows(bad, 6)


def test_unit_rows_refuses_depth_or_chain_without_links():
    from snn_data_lake.readout.posed_problem import PosedRefused, unit_rows

    src, _ = _linked_pair()
    for broken in (replace(src, depth=3, chain=4), replace(src, chain=2), replace(src, depth=1)):
        with pytest.raises(PosedRefused, match="depth or chain but no links"):
            unit_rows((broken,))


def test_snapshot_restore_does_not_rerun_the_source_active_at_admit_check():
    """A chain retired leaf first (reader silenced, then source) restores from its saved state; an
    ACTIVE reader of a silenced source is refused (the silencing rule's invariant, reviewer D)."""
    from dataclasses import replace

    from snn_data_lake.readout.posed_problem import PosedRefused, unit_rows, units_from_rows

    src, reader = _linked_pair()
    retired = unit_rows((src.silenced(), reader.silenced()))
    assert units_from_rows(retired, 6) == (src.silenced(), reader.silenced())
    with pytest.raises(PosedRefused, match="not active"):
        units_from_rows(unit_rows((src.silenced(), replace(reader))), 6)


def test_unlinked_unit_rows_bytes_are_pinned():
    """The saved form of an unlinked unit, pinned on the code of 2026-12-05 (no link keys):
    seven keys in this order, units sorted by id. A format change that adds optional link keys must
    leave these bytes alone. The digest was computed on the parent of the refusal commit."""
    import hashlib
    import json

    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.readout.posed_problem import unit_rows

    w_in, out = tuple(i / 64 for i in range(52)), (0.5, -0.25, 0.0, 1.0, 0.125, 2.0)
    units = (
        GrownUnit(3, w_in, 0.75, 12, -1, out, False),
        GrownUnit(1, (0.1,) * 52, 0.5, 12, 1, (0.0,) * 6),
    )
    rows = unit_rows(units)
    assert [r["unit_id"] for r in rows] == [1, 3]
    assert list(rows[0]) == ["unit_id", "w_in", "threshold", "window", "sign", "out", "active"]
    digest = hashlib.sha256(json.dumps(rows).encode()).hexdigest()
    assert digest == "f1e8d826a181437280f217bd911b2142e86b997f35eca151c0627a6bdc6b7069"
    rows[1]["depth"] = 0  # control: one extra key moves the digest
    assert hashlib.sha256(json.dumps(rows).encode()).hexdigest() != digest


def test_chat_deposit_times_a_linked_unit_by_the_cascade_like_the_read():
    """Reviewers C + D (2026-12-05): the deposit took each unit's latency alone, so a linked unit
    was deposited on a spike without its links while the read (segment_psp) used the cascade.
    Through a REAL posed actor's chat context: the reader fires only through its link; the deposit
    must use the cascade's latency."""
    from snn_data_lake.growth.grown_cascade import Link
    from snn_data_lake.growth.grown_code import GrownUnit, clip_to_sign, latencies
    from snn_data_lake.plasticity.r_stdp import accumulate_causal, reward_deltas
    from snn_data_lake.readout.posed_problem import (
        _chat_context,
        actor_context,
        chat_grown_deposit,
        units_from_rows,
    )

    with _private_brain() as (brain, private):
        ixn = brain.brain._ixn
        n_labels = len(ixn.responses)
        src = GrownUnit(0, (2.0,) * 52, 1.0, 12, 1, (0.0,) * n_labels)
        link = Link(source=0, sign=1, weight=1.5, delay=0, distance_um=0.0, um_per_step=10.0)
        reader = GrownUnit(
            1, (0.0,) * 52, 1.0, 12, 1, (0.0,) * n_labels, pre=(link,), depth=1, chain=2
        )
        routing = [  # all attached; reader return ~0: its spike comes from its link
            {"source": label, "target": t, "sign": 1, "weight": w, "delay": 0, "receipt": "1" * 64}
            for label in ixn.responses
            for t, w in ((0, 0.2), (1, 1e-6))
        ]
        _, _, actor = _bind(brain, origin="constructed", population=(src, reader), routing=routing)
        ixn._g9_context = actor_context(actor)
        code = list(range(52))
        c, units, aff = _chat_context(ixn)
        times = latencies(units, code, ixn.tau, afferents=aff)
        unlinked = latencies(
            (src, replace(reader, pre=(), depth=0, chain=0)), code, ixn.tau, afferents=aff
        )
        assert times[1] is not None and unlinked[1] is None  # the link decides the reader's spike
        li = 0
        chat_grown_deposit(ixn, li, code, 1.0)
        after = units_from_rows(ixn._g9_context["units"], n_labels)
        n = ixn.neurons[li]
        e = [0.0]
        accumulate_causal(e, ((0, c["t_post_g"] - times[1]),), n.a_plus, n.tau_plus)
        expected = clip_to_sign([reader.out[li] + reward_deltas(e, 1.0, n.lr)[0]], 1, 1)[0]
        assert after[1].out[li] == expected != reader.out[li]
        # owner's owed row (2026-12-05): the first commit passing a linked unit into a PosedActor
        # lands a PosedActor-level save and a FRESH-PROCESS restore red in the same commit
        import json
        import subprocess
        import sys

        from snn_data_lake.readout.posed_problem import unit_rows

        saved = json.loads(json.dumps(actor.state_dict()))
        assert any("pre" in r for r in saved["units"])
        path = private / "linked_actor.json"
        path.write_text(json.dumps(saved))
        script = (
            "import json, sys\n"
            "from snn_data_lake.engine.brain import make_reservoir\n"
            "from snn_data_lake.readout.posed_problem import PosedActor, unit_rows\n"
            "saved = json.loads(open(sys.argv[1]).read())\n"
            "pool = make_reservoir(0)\n"  # the brain factory, fixture seed (F32)
            "actor = PosedActor.restore(saved, {}, lambda: pool)\n"
            "print(json.dumps(unit_rows(actor.units)))\n"
        )
        out = subprocess.run(
            [sys.executable, "-c", script, str(path)], capture_output=True, text=True, check=True
        )
        assert json.loads(out.stdout.strip().splitlines()[-1]) == unit_rows(actor.units)
        broken = copy.deepcopy(saved)
        broken["units"][1]["pre"][0]["weight"] = 0.75
        path.write_text(json.dumps(broken))
        bad = subprocess.run(
            [sys.executable, "-c", script, str(path)], capture_output=True, text=True
        )
        assert bad.returncode != 0 and "PosedRefused" in bad.stderr
        assert "admitted population/feed differs from the saved factory" in bad.stderr


def test_a_posed_episode_reads_a_fork_and_leaves_the_live_reservoir_untouched():
    """F32 (owner 2026-12-05 04:56Z): the actor's pool is a fork of THE reservoir (same parameters,
    not the same object); a whole taught posed episode leaves the live pool's state unchanged."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        pool = actor.reader.drive._pool
        assert pool is not brain.reservoir
        assert pool.params_fingerprint() == brain.reservoir.params_fingerprint()
        before = brain.reservoir.fingerprint()
        _teach(brain, actor)
        assert brain.reservoir.fingerprint() == before


def _saved_one_actor(brain):
    """One taught, checkpointed actor, closed as a restart would find it."""
    _, _, actor = _bind(brain)
    _teach(brain, actor)
    assert brain._flush_interaction_learner()
    _close_for_restart(brain)


def _change_one_file_hash():
    from snn_data_lake.substrate import home

    rec, carrier = _saved("ii.xor")
    receipt = carrier["reader"]["items"]["source_receipt"]["items"]
    name = sorted(receipt)[0]
    receipt[name] = "0" * 64
    assert home.save_state("interaction_learner.json", rec)
    return name


def test_a_changed_source_file_with_an_equal_probe_keeps_the_actor_and_is_counted(capsys):
    """Carrier binding item 2. A source file hash that differs no longer refuses: the saved
    learner still answers the probe as saved, so the actor is kept and learns, and the boot
    line counts the mismatch and names the actor. On the commit before this one it is refused."""
    from snn_data_lake.engine.brain import make_brain

    with _private_brain() as (brain, _):
        _saved_one_actor(brain)
        name = _change_one_file_hash()
        capsys.readouterr()
        again = make_brain(seed=0, persist=True, posed_code_crossing=True)
        try:
            assert again._r2_fault is None and not again._g9_refused
            reader = again._g9_actors["ii.xor"].reader
            assert reader.code_changed == [name] and reader.probe == "equal"
            err = capsys.readouterr().err
            assert (
                f"posed carriers: 1 source file hash mismatch(es) ({name}) across 1 actor(s)" in err
            )
            assert "posed actor ii.xor: code changed, probe equal" in err
            _teach(again, again._g9_actors["ii.xor"])
            assert again._r2_fault is None and again._flush_interaction_learner()
        finally:
            again.close()


@pytest.mark.pool
def test_a_checkpoint_write_leaves_the_live_learner_byte_identical():
    """Ruling (a), C+D 2026-12-06: the checkpoint writer stamps the behaviour digest in the
    payload only. Red before: it assigned the stamped map to the live learner, so in-memory
    state depended on whether a checkpoint or an event came last."""
    import json

    from snn_data_lake.substrate import home

    def live(b):
        return json.dumps(b.brain._ixn.state_dict(), sort_keys=True)

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        before = live(brain)
        assert brain._flush_interaction_learner()
        assert live(brain) == before
        saved = home.load_state("interaction_learner.json")["tree"]["attrs"]["_g9_carriers"]
        assert (
            saved["items"]["ii.xor"]["items"]["reader"]["items"]["behaviour"] is not None
        )  # the disk copy binds


def test_a_learner_that_no_longer_behaves_as_saved_is_refused_with_its_files_unchanged(
    monkeypatch,
):
    """The probe's reachable red: every file hash is as saved, the drive rule is not."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    with _private_brain() as (brain, _):
        _saved_one_actor(brain)
        drive = SpikingInteractionLearner._drive
        monkeypatch.setattr(
            SpikingInteractionLearner, "_drive", lambda self, *a, **k: 2.0 * drive(self, *a, **k)
        )
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None and sorted(again._g9_refused) == ["ii.xor"]
            assert "G9_BEHAVIOUR_CHANGED" in again._g9_refused["ii.xor"]["reason"]
        finally:
            again.close()


def test_the_probe_does_not_see_the_pool_and_says_so(monkeypatch):
    """Stated limit, pinned: with every pool method broken the probe still returns the same
    digest, so a pool change with the learner files unchanged reads 'probe equal'."""
    from snn_data_lake.readout.posed_problem import behaviour_digest
    from snn_data_lake.reservoir import recurrent_pool

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        before = behaviour_digest(actor.reader)

        def broken(*args, **kwargs):
            raise AssertionError("the probe reached the pool")

        pool = type(actor.reader.drive._pool)
        assert issubclass(pool, recurrent_pool._Pool)
        for cls in pool.__mro__[:-1]:  # the actor's own pool class and every base of it
            for name, value in list(vars(cls).items()):
                if callable(value) and not name.startswith("__"):
                    monkeypatch.setattr(cls, name, broken)
        assert behaviour_digest(actor.reader) == before


def test_the_probe_runs_at_checkpoint_write_and_never_per_event(monkeypatch):
    from snn_data_lake.readout import posed_problem

    calls, real = [], posed_problem.behaviour_digest

    def counted(reader):
        calls.append(reader.problem_id)
        return real(reader)

    monkeypatch.setattr(posed_problem, "behaviour_digest", counted)
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _bind(brain, origin="constructed", problem_id="ii.twin", first=10)
        for _ in range(3):
            _teach(brain, actor)
        assert calls == []
        assert brain._flush_interaction_learner()
        assert sorted(calls) == ["ii.twin", "ii.xor"]
        # a healthy flush on a producer arm binds: no silent unbound save
        assert actor.reader.producer is not None
        for pid in calls:
            assert _saved(pid)[1]["reader"]["items"]["behaviour"]["items"]["digest"]


def test_a_probe_fault_at_save_writes_the_carrier_unbound_and_checkpointing_goes_on(
    monkeypatch, capsys
):
    """An unbound carrier restores while its files are as saved and is refused, alone and by
    name, once one of them differs: nothing then says the learner still behaves as saved."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout import posed_problem
    from snn_data_lake.substrate import home

    def raising(reader):
        raise ZeroDivisionError("planted")

    with _private_brain() as (brain, _):
        with monkeypatch.context() as m:
            m.setattr(posed_problem, "behaviour_digest", raising)
            _saved_one_actor(brain)
        assert brain._r2_fault is None
        assert "posed carrier ii.xor saved UNBOUND" in capsys.readouterr().err
        assert _saved("ii.xor")[1]["reader"]["items"]["behaviour"] is None
        again = make_brain(seed=0, persist=True)
        try:
            assert not again._g9_refused and again._g9_actors["ii.xor"].reader.probe is None
        finally:
            again.close()
        # a healthy probe binds it again at the next checkpoint (the close above wrote one)
        rec, carrier = _saved("ii.xor")
        assert carrier["reader"]["items"]["behaviour"] is not None
        carrier["reader"]["items"]["behaviour"] = None
        assert home.save_state("interaction_learner.json", rec)
        _change_one_file_hash()
        third = make_brain(seed=0, persist=True, posed_code_crossing=True)
        try:
            assert third._r2_fault is None
            assert "G9_CODE_CHANGED_UNBOUND" in third._g9_refused["ii.xor"]["reason"]
        finally:
            third.close()


def test_a_teach_rule_that_changed_is_refused_with_its_files_unchanged(monkeypatch):
    """The probe's teach leg has its own red: reads are untouched, the deposit is doubled."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    with _private_brain() as (brain, _):
        _saved_one_actor(brain)
        deposit = SpikingInteractionLearner._deposit
        monkeypatch.setattr(
            SpikingInteractionLearner,
            "_deposit",
            lambda self, li, code, d: deposit(self, li, code, 2.0 * d),
        )
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None
            assert "G9_BEHAVIOUR_CHANGED" in again._g9_refused["ii.xor"]["reason"]
        finally:
            again.close()


def _change_saved_host():
    from snn_data_lake.substrate import home

    rec, carrier = _saved("ii.xor")
    carrier["reader"]["items"]["behaviour"]["items"]["host"] = ["another", "host", "0.0.0"]
    assert home.save_state("interaction_learner.json", rec)


def test_a_digest_from_another_host_keeps_the_actor_only_while_its_files_are_as_saved(capsys):
    from snn_data_lake.engine.brain import make_brain

    with _private_brain() as (brain, _):
        _saved_one_actor(brain)
        _change_saved_host()
        capsys.readouterr()
        again = make_brain(seed=0, persist=True)
        try:
            assert not again._g9_refused
            assert again._g9_actors["ii.xor"].reader.probe == "host changed"
            assert "posed actor ii.xor: code unchanged, probe host changed" in (
                capsys.readouterr().err
            )
        finally:
            again.close()
        # the close above bound it on this host again; plant the other host once more
        _change_saved_host()
        _change_one_file_hash()
        third = make_brain(seed=0, persist=True, posed_code_crossing=True)
        try:
            assert third._r2_fault is None
            assert "G9_HOST_AND_CODE_CHANGED" in third._g9_refused["ii.xor"]["reason"]
        finally:
            third.close()


def test_a_host_fault_in_the_probe_is_not_swallowed_at_save(monkeypatch):
    from snn_data_lake.readout import posed_problem

    def no_memory(reader):
        raise MemoryError()

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        with monkeypatch.context() as m:
            m.setattr(posed_problem, "behaviour_digest", no_memory)
            with pytest.raises(MemoryError):
                actor.reader.state_dict(bind=True)


def test_a_campaign_run_is_void_when_a_hashed_file_changed_between_save_and_restore():
    """Carrier binding item 4 (rule D). A live home keeps an actor whose file hash moved while
    its probe is equal; a campaign run that crossed that restart is void, by file and by actor.
    Controls in the same test: the clean restart is not void, and a moved harness sha is."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.instruments import growth_campaign as gc

    with _private_brain() as (brain, _):
        _saved_one_actor(brain)
        start = gc.harness_sha()
        clean = make_brain(seed=0, persist=True)
        try:
            gc.void_on_crossing(clean, start)
            with pytest.raises(PermissionError, match="harness sha at start"):
                gc.void_on_crossing(clean, "0" * 64)
            assert clean._flush_interaction_learner()
        finally:
            _close_for_restart(clean)
        name = _change_one_file_hash()
        again = make_brain(seed=0, persist=True, posed_code_crossing=True)
        try:
            assert not again._g9_refused and "ii.xor" in again._g9_actors  # the live rule keeps it
            with pytest.raises(PermissionError) as void:
                gc.void_on_crossing(again, start)
            assert "campaign run VOID" in str(void.value)
            assert f"posed actor ii.xor: kept across 1 code crossing(s) ({name})" in str(void.value)
            assert again._flush_interaction_learner()  # re-stamps today's hashes
        finally:
            _close_for_restart(again)
        later = make_brain(seed=0, persist=True)  # default boot, files as saved now
        try:
            assert not later._g9_refused and later._g9_actors["ii.xor"].reader.code_changed == []
            with pytest.raises(PermissionError, match=r"kept across 1 code crossing\(s\)$"):
                gc.void_on_crossing(later, start)  # the crossing survived the flush
        finally:
            _close_for_restart(later)
        _tamper_behaviour("ii.xor")
        third = make_brain(seed=0, persist=True)
        try:
            with pytest.raises(PermissionError, match="posed actor ii.xor was refused at restore"):
                gc.void_on_crossing(third, start)
        finally:
            third.close()


def test_a_default_boot_refuses_a_changed_file_with_an_equal_probe_by_name():
    """Joint text point 4. Strict is the default on every home: the same carrier the opt-in boot
    keeps is refused here, alone and by name, and its carrier is kept."""
    from snn_data_lake.engine.brain import make_brain

    with _private_brain() as (brain, _):
        _saved_one_actor(brain)
        rec, carrier = _saved("ii.xor")
        receipt = carrier["reader"]["items"]["source_receipt"]["items"]
        name = sorted(receipt)[0]
        receipt[name] = "0" * 64
        from snn_data_lake.substrate import home

        assert home.save_state("interaction_learner.json", rec)
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None and "ii.xor" not in again._g9_actors
            assert (
                f"G9_CODE_CHANGED: source files changed since the save ({name})"
                in (again._g9_refused["ii.xor"]["reason"])
            )
        finally:
            again.close()


def test_only_named_call_sites_opt_in_to_a_posed_code_crossing():
    """Static red (joint text point 2). The opt-in is passed by this file only. The live daemon's
    boot is NOT in the set: adding it is part of the first live restart, which is the owner's."""
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    needle = "posed_code_" + "crossing=True"
    found = {
        p.relative_to(root).as_posix()
        for top in ("src", "tests", "tools", "integrations")
        for p in (root / top).rglob("*.py")
        if needle in p.read_text(encoding="utf-8", errors="replace")
    }
    found |= {p.name for p in root.glob("*.py") if needle in p.read_text(encoding="utf-8")}
    assert found == {"tests/test_g9_posed_actor.py"}, found


def _brain_sites(root):
    """Every file outside brain.py with a Brain construction not pinned to persist=False, and how
    it may persist: "true" (persist=True), "expr" (a computed persist), "kw" (**kwargs), "env"
    (no persist argument, so the operator's environment decides)."""
    import re

    call = re.compile(r"(?<!\w)(?:make_brain|Brain)\(")
    found = {}
    files = [p for top in ("src", "tools", "integrations") for p in (root / top).rglob("*.py")]
    for p in files + list(root.glob("*.py")):
        if p.name == "brain.py":
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        code = "\n".join(
            line
            for line in text.splitlines()
            if not line.lstrip().startswith(("def ", "class ", "#"))
        )
        kinds = set()
        for m in call.finditer(code):
            end, depth = m.end(), 1
            while depth and end < len(code):
                depth += (code[end] == "(") - (code[end] == ")")
                end += 1
            args = code[m.end() : end - 1]
            if re.search(r"persist\s*=\s*False\b", args):
                continue
            if re.search(r"persist\s*=\s*True\b", args):
                kinds.add("true")
            elif "persist" in args:
                kinds.add("expr")
            else:
                kinds.add("kw" if "**" in args else "env")
        if kinds:
            found[p.relative_to(root).as_posix()] = (
                "+".join(sorted(kinds)),
                "void_on_crossing(" in text,
            )
    return found


def test_every_persisting_brain_caller_is_listed_with_its_campaign_disposition():
    """Static red (joint text point 3; reviewer D's follow-up 2). Keyed on Brain CONSTRUCTION,
    not on the literal text persist=True: with no persist argument the environment decides, so
    every construction not pinned to persist=False is a site that may persist. Each is listed
    with how it may persist and whether it reads campaign numbers across a restart; a site that
    does must call the one shared crossing check. A new site, or one whose kind changes, is red.
    Scope (reviewers C and D, 2026-12-05): the scan covers src, tools, integrations and the repo
    root. Runners under docs/handoff or research that build a persisting Brain are outside it,
    which is acceptable only while they run on scratch homes. No listed site reads campaign
    numbers today, so that branch has fired only on the planted site in the test below."""
    from pathlib import Path

    s = "src/snn_data_lake/"
    # the second field is NOT persist: it says whether the site reads G9 campaign numbers across a
    # restart (every listed site may persist; the kind says how)
    NO_CAMPAIGN = False
    listed = {  # file: (how it may persist, reads campaign numbers across a restart)
        s + "engine/autonomous_loop.py": ("env", False),
        s + "engine/learn_daemon.py": ("env", False),  # the live boot: strict, the owner's opt-in
        s + "gates/move_gate.py": ("true", False),
        s + "gates/perf_baseline.py": ("env", False),
        s + "gates/replication_guard.py": ("env", False),
        s + "infra/brain_bundle.py": ("env", False),
        s + "infra/brain_telemetry.py": ("env", False),
        s + "infra/device.py": ("env", False),
        s + "infra/nengo_bridge.py": ("env", False),
        # main CI1 driver (compose 2026-12-10, renamed per A+B): kind "kw" = it PERSISTS, through
        # **ci1_arms.brain_kwargs, whose "persist" is True (ci1_arms.py), and the driver refuses a
        # brain whose _persist is not True (R-PERSIST). NO_CAMPAIGN: a scratch home per seed and
        # arm, reopened per task; it reads its own restored model, no G9 campaign numbers.
        s + "instruments/ci1_driver.py": ("kw", NO_CAMPAIGN),
        s + "instruments/engine_generation.py": ("true", True),  # C+D 2026-12-06, rule D caller
        # G5 D2 PD-P2 planted seeds: make_brain(persist=True) inside home.throwaway_home(), one
        # private Brain per seed, no restart, no G9 campaign numbers read
        s + "instruments/g5_part_d2.py": ("true", False),
        # exam X1 B2/B3b compose examinee: make_brain(persist=True) inside the throwaway home of one
        # sealed sitting (main()), no restart, no G9 campaign numbers read
        s + "instruments/hx_examinee.py": ("true", False),
        s + "instruments/g5_readout_cells.py": ("env", False),
        # main's G9 re-cut run driver (merged 2026-12-15 from origin/main bd479a81a): run_row and
        # fresh_read, both make_brain(persist=True) on a throwaway home; the fresh process reads
        # the saved scratch brain. NO_CAMPAIGN: only the nondeciding fixture seeds 0 and 9900 (G3's
        # RED_SEEDS block) are accepted before the freeze (SEEDS), so it reads no G9 campaign
        # numbers across the restart today.
        s + "instruments/g9_recut_run.py": ("true", NO_CAMPAIGN),
        # PR 118 G11 scale run (combined landing 2026-12-17): worker() make_brain(persist=True)
        # in a chain of fresh processes on one scratch home (require_scratch refuses an unset
        # NORD_HOME, an unset SNDL_LIVE_HOME_GUARD, or a live home); reads only its own
        # reservoir record, no G9 campaign numbers.
        s + "instruments/g11_scale_run.py": ("true", NO_CAMPAIGN),
        # G3 growth confirmation (2026-12-23): make() persists in throwaway homes; every arm boots a
        # copy of one saved brain and reads its answers, so run_arm calls void_on_crossing
        s + "instruments/growth_confirm.py": ("true", True),
        s + "instruments/replay_hydration.py": ("true", False),
        # G6 night-length arms (landing batch 19): run_process() on a scratch home of its own
        # (require_scratch_home), a second process goes on with the night; no G9 campaign numbers
        s + "instruments/sleep_length_arms.py": ("env", False),
        s + "instruments/sleep_plasticity_ab.py": ("env", False),
        s + "instruments/sleep_pressure.py": ("env", False),
        s + "instruments/sleep_pruner_census.py": ("env", False),
        s + "readout/interaction_learning.py": ("expr", False),
        s + "sensorimotor/afferent_boundary.py": ("env", False),
        s + "sensorimotor/trained_brain.py": ("env", False),
        "tools/charge_probe.py": ("env", False),
        "tools/instrument_guard.py": ("env+kw", False),
        "tools/timing_heldout.py": ("true", False),
    }
    found = _brain_sites(Path(__file__).resolve().parents[1])
    assert {k: v[0] for k, v in found.items()} == {k: v[0] for k, v in listed.items()}
    assert all(found[name][1] for name, (_, campaign) in listed.items() if campaign)


def test_the_brain_site_census_sees_a_planted_site_and_skips_a_pinned_one(tmp_path):
    """The census's own red: an aliased construction with no persist argument is found, and one
    pinned to persist=False is not (the old text match missed the first)."""
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "a.py").write_text("b = mod.make_brain(\n    seed=1,\n)\n", "utf-8")
    (tmp_path / "src" / "b.py").write_text("b = make_brain(seed=1, persist=False)\n", "utf-8")
    (tmp_path / "c.py").write_text("b = Brain(**kw)\nx = gc.void_on_crossing(b, h)\n", "utf-8")
    assert _brain_sites(tmp_path) == {"src/a.py": ("env", False), "c.py": ("kw", True)}


@pytest.mark.pool
def test_pin_return_afferents_carry_across_taught_episodes_today():
    """PIN of today's behaviour, NOT a ruling (A+B 2026-12-06 02:29Z; design row
    RETURN-EPISODE-BOUNDARY in docs/handoff/BATTERY-OWED-f32.md). F32 resets the POOL per
    event; the return port is not reset unless a "reset" op is sent, and the teach loop sends
    none. So after a taught episode the port's pending arrivals feed the NEXT episode's
    grown-unit drive: F32 holds for the pool only. This test flips (and is rewritten) when the
    boundary rule lands. Control: an explicit reset op clears the carried arrivals."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        actor = brain._g9_actors["ii.xor"]
        assert actor.port is not None and actor.port.pending, (
            "the taught episode left no return arrivals"
        )
        carried = actor.port.context(actor.units, actor.clock)
        assert any(carried.values()), "the next event would see no carried arrival"
        brain._g9_apply_source({"op": "reset", "problem_id": "ii.xor"})
        actor = brain._g9_actors["ii.xor"]
        assert not actor.port.pending
        assert not any(actor.port.context(actor.units, actor.clock).values())


def _read_source(actor, *, cold=True):
    value = {
        "op": "read",
        "problem_id": actor.factory["problem_id"],
        "turns": [[t.text, t.role, None] for t in _episode()],
        "shifted_label": None,
        "neuron_mask": [True] * len(actor.reader.learner.neurons),
        "return_mask": [True] * len(actor.port.rows),
        "return_neutered": False,
    }
    return {**value, "read_v": 2} if cold else value


@pytest.mark.pool
def test_a_judged_read_leaves_the_port_byte_identical():
    """H (A+B 2026-12-06 02:35Z), condition 1: a judged read runs on a copy with pending, pre
    and post empty and is discarded whole; the port and the actor clock are as they were."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        actor = brain._g9_actors["ii.xor"]
        assert actor.port.pending  # carried arrivals exist (the pin's state)
        before = (copy.deepcopy(actor.port.state_dict()), actor.clock)
        brain._g9_apply_source(_read_source(actor))
        actor.read_held([[t.text, t.role, None] for t in _episode()])
        actor = brain._g9_actors["ii.xor"]
        assert (actor.port.state_dict(), actor.clock) == before
        # control: the pre-H read on the same state leaves carry behind (what H removes)
        snap = actor.snapshot()
        try:
            actor._effect(_read_source(actor, cold=False), event_id="control pre-H read")
            assert (actor.port.state_dict(), actor.clock) != before
        finally:
            actor.rollback(snap)


@pytest.mark.pool
def test_a_judged_read_does_not_depend_on_carried_arrivals(monkeypatch):
    """H, condition 2: the same held read gives the same reader input whatever arrivals the
    taught episodes left (carried vs none, same weights). Control: the pre-H read on the same
    two states sees different input, so the comparison is sensitive."""
    with _private_brain() as (brain, _):
        # a non-zero, sign-unbalanced feed: the default fixture's zero feed (and a +1/-1 pair with
        # equal drive) hides the grown drive from the reader, so the comparison would be blind
        _, _, actor = _bind(brain, n=3, feed=0.5)
        _teach(brain, actor)
        learner_cls = type(brain._g9_actors["ii.xor"].reader.learner)
        seen, respond = [], learner_cls.respond
        monkeypatch.setattr(
            learner_cls,
            "respond",
            lambda self, f, *a, **k: (seen.append(list(f)), respond(self, f, *a, **k))[1],
        )

        def features(value, *, journal):
            seen.clear()
            a = brain._g9_actors["ii.xor"]
            if journal:
                brain._g9_apply_source(value)
            else:
                snap = a.snapshot()
                try:
                    a._effect(value, event_id=f"control after {a.last_event_id}")
                finally:
                    a.rollback(snap)
            return seen[0]

        a = brain._g9_actors["ii.xor"]
        carried = (
            features(_read_source(a), journal=True),
            features(_read_source(a, cold=False), journal=False),
        )
        brain._g9_apply_source(
            {"op": "reset", "problem_id": "ii.xor"}
        )  # weights kept, arrivals gone
        a = brain._g9_actors["ii.xor"]
        assert not a.port.pending
        empty = (
            features(_read_source(a), journal=True),
            features(_read_source(a, cold=False), journal=False),
        )
        assert carried[0] == empty[0], "a cold read saw the carried arrivals"
        assert carried[1] != empty[1], "control: the pre-H read must see them"


@pytest.mark.pool
def test_a_pre_h_read_replays_with_its_journaled_carried_semantics():
    """H, condition 3: a read journaled WITHOUT read_v (pre-H) replays with the carried
    semantics it ran under, so a restart reaches the recorded state."""
    with _private_brain() as (brain, private):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        assert brain._flush_interaction_learner()
        _teach(brain, actor)
        with pytest.MonkeyPatch.context() as mp:  # the journal a pre-H writer left
            mp.setattr(posed_problem, "live_read_ok", lambda value: True)
            brain._g9_apply_source(_read_source(brain._g9_actors["ii.xor"], cold=False))
        _teach(brain, actor)
        expected = _semantic(brain)
        brain._r2_close("constructed_crash", RuntimeError("before checkpoint"))
        _close_for_restart(brain)
        restarted = _restart(private)
        assert restarted["fault"] is None
        assert restarted["semantic"] == expected
        assert restarted["redo"] == 3


@pytest.mark.pool
def test_the_live_door_refuses_a_read_without_read_v_2():
    """H fold (A+B 2026-12-06 03:11Z): a live read with no read_v is refused before the append and
    changes nothing; a v2 read passes. Control: with the check off (a pre-H writer) the same v1 read
    is accepted, so the refusal is what blocks it. Replay of v1: the restart test above."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        actor = brain._g9_actors["ii.xor"]
        before = (_semantic(brain), actor.reads)
        with pytest.raises(PosedRefused, match="G9_READ_V"):
            brain._g9_apply_source(_read_source(actor, cold=False))
        assert (_semantic(brain), brain._g9_actors["ii.xor"].reads) == before
        brain._g9_apply_source(_read_source(actor))
        assert brain._g9_actors["ii.xor"].reads == before[1] + 1
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(posed_problem, "live_read_ok", lambda value: True)
            brain._g9_apply_source(_read_source(brain._g9_actors["ii.xor"], cold=False))
        assert brain._g9_actors["ii.xor"].reads == before[1] + 2


def _reads_without_v2(tree):
    import ast

    bad = found = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            pairs = zip(node.keys, node.values, strict=True)
            kv = {k.value: v for k, v in pairs if isinstance(k, ast.Constant)}
            op = kv.get("op")
            if isinstance(op, ast.Constant) and op.value == "read":
                found += 1
                rv = kv.get("read_v")
                bad += not (isinstance(rv, ast.Constant) and rv.value == 2)
    return found, bad


#: `_g9_trial_apply` named ahead of the fork door half (posed trial fork design r1, section 7)
_DOORS = {"_effect", "_g9_apply_source", "_g9_trial_apply"}
_DOOR_OWNERS = {"readout/posed_problem.py", "engine/brain.py"}


def _is_read(node):
    import ast

    return isinstance(node, ast.Constant) and node.value == "read"


def _door_flags(tree, owner):
    """Widened census (union of A+B, relay 03:39Z). B: outside the two owning modules every call to
    `._effect(` or `_g9_apply_source(` passes a dict literal (a read literal is checked by
    `_reads_without_v2`); any other argument is flagged. A: a "read" constant given to a keyword
    named op (dict(op="read"), x.update(op="read"), ...) must sit beside read_v=2 in the same call,
    and assigning "read" to an "op" key of an existing dict is flagged. Returns [(line, reason)]."""
    import ast

    flags = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            name = func.attr if isinstance(func, ast.Attribute) else None
            if name in _DOORS and not owner:
                if not node.args or not isinstance(node.args[0], ast.Dict):
                    flags.append((node.lineno, f"{name}: argument is not a dict literal"))
            kw = {k.arg: k.value for k in node.keywords if k.arg}
            if _is_read(kw.get("op")):
                rv = kw.get("read_v")
                if not (isinstance(rv, ast.Constant) and rv.value == 2):
                    flags.append((node.lineno, 'op="read" keyword without read_v=2'))
        elif isinstance(node, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                if (
                    isinstance(target, ast.Subscript)
                    and isinstance(target.slice, ast.Constant)
                    and target.slice.value == "op"
                    and _is_read(node.value)
                ):
                    flags.append((node.lineno, '"read" assigned to an "op" key'))
    return flags


#: Door calls outside the owners that pass no dict literal, on the merge of PR 48 a5d75483 into
#: PR 23. Pinned by EXACT equality (a new site fails, a fixed site fails until removed here), routed
#: to their owners, NOT accepted: replay_hydration passes a "bind" variable. (joint_mask_search's 4
#: were fixed under ruling X, 2026-12-06: its judged reads are read_v 2 literals, teach a literal.)
_DOOR_FLAGS_KNOWN = {
    ("instruments/replay_hydration.py", "_g9_apply_source: argument is not a dict literal"): 1,
    # `_trial_lesson` builds it: its op is always "teach", so no read can hide there
    ("growth/growth_loop.py", "_g9_trial_apply: argument is not a dict literal"): 1,
}


#: Read literals without read_v 2, pinned by EXACT equality like `_DOOR_FLAGS_KNOWN`: only
#: `PosedActor.read_pair` (say.back, PR 289).
#: read_v 2 empties the port, and the second text of a pair must hear the first answer
#: come back. It clears the port itself before the first text, and journals nothing.
_READS_WITHOUT_V2_KNOWN = {"readout/posed_problem.py": 1}


def test_census_every_in_tree_read_literal_carries_read_v_2():
    """H fold (A's census): `_effect` cannot tell replay from a direct caller, so every judged-read
    literal under src/ (Part D episode, read_held, growth-loop retention read) carries read_v 2.
    Control: the detector flags a read literal without it, and finds the known three."""
    import ast
    from pathlib import Path

    src = Path(__file__).resolve().parents[1] / "src" / "snn_data_lake"
    found, bad = 0, {}
    for path in sorted(src.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        f, b = _reads_without_v2(tree)
        found += f
        if b:
            bad[path.relative_to(src).as_posix()] = b
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name == "read_pair":
                assert _reads_without_v2(node) == (1, 1)  # it is that one
    assert found >= 3 and bad == _READS_WITHOUT_V2_KNOWN, (found, bad)
    assert _reads_without_v2(ast.parse('x = {"op": "read", "problem_id": "p"}')) == (1, 1)


def test_census_door_calls_pass_literals_and_no_dynamic_read_builder():
    """The widened census (A+B 03:39Z): see `_door_flags`. The tree's flags equal the pinned known
    set exactly. Controls: every form the rule names is flagged, and the allowed forms are not."""
    import ast
    from collections import Counter
    from pathlib import Path

    src = Path(__file__).resolve().parents[1] / "src" / "snn_data_lake"
    seen = Counter()
    for path in sorted(src.rglob("*.py")):
        rel = path.relative_to(src).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for _line, reason in _door_flags(tree, rel in _DOOR_OWNERS):
            seen[(rel, reason)] += 1
    assert dict(seen) == _DOOR_FLAGS_KNOWN

    def flags(code, owner=False):
        return [reason for _, reason in _door_flags(ast.parse(code), owner)]

    assert flags("a._effect(value, event_id=1)") == ["_effect: argument is not a dict literal"]
    assert flags("b._g9_apply_source(v)") == ["_g9_apply_source: argument is not a dict literal"]
    assert flags("b._g9_trial_apply(v)") == ["_g9_trial_apply: argument is not a dict literal"]
    assert flags("a._effect(value, event_id=1)", owner=True) == []
    assert flags('a._effect({"op": "read", "read_v": 2}, event_id=1)') == []
    assert flags('v = dict(op="read", problem_id="p")') == ['op="read" keyword without read_v=2']
    assert flags('v = dict(op="read", read_v=2)') == []
    assert flags('v.update(op="read")') == ['op="read" keyword without read_v=2']
    assert flags('v["op"] = "read"') == ['"read" assigned to an "op" key']
    assert flags('v["op"] = "teach"') == []


def test_the_ci1_driver_listed_as_kw_persists():
    """The census lists the CI1 driver as kind "kw": it persists through ci1_arms.brain_kwargs, not
    through a literal. Red if that kwarg ever stops persisting (the listing would then misread)."""
    from snn_data_lake.instruments import ci1_arms as ca

    for arm in ca.ARMS:
        kw = ca.brain_kwargs(arm, 1, input_map=None, percept_source=None, l_peak=4)
        assert kw["persist"] is True, arm


#: the main commit the per-unit decay build (2026-12-21) started from: its carriers are the ones a
#: real home holds when this build first boots. Needs that commit in the clone: CI's pytest job
#: checks out with fetch-depth 0; a shallow clone fails here at `git archive` (C, PR 150 L4)
PRE_DECAY = "b4480db3f"


def test_a_carrier_saved_before_the_per_unit_decay_build_is_kept_across_the_crossing(
    tmp_path, monkeypatch
):
    """N2 receipts (reviewer B, 2026-12-21): the build edits recurrent_pool.py and replay_gate.py,
    both in the posed source receipt. A carrier saved by the commit before it (its own src tree by
    `git archive`, in a child, with this build's compiled `_native`) is kept on an opt-in boot
    here: the files are named as changed and the behaviour probe reads equal (flag-off is the same
    pool)."""
    import glob
    import io
    import os
    import shutil
    import subprocess
    import sys
    import tarfile

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    tar = subprocess.run(
        ["git", "archive", PRE_DECAY, "src", "tools"], capture_output=True, check=True
    )
    tarfile.open(fileobj=io.BytesIO(tar.stdout)).extractall(tmp_path / "old", filter="data")
    pkg = os.path.dirname(os.path.dirname(home.__file__))
    for so in glob.glob(os.path.join(pkg, "_native*")):
        shutil.copy(so, tmp_path / "old" / "src" / "snn_data_lake")
    lake = tmp_path / "home"
    lake.mkdir()
    tests = os.path.dirname(os.path.abspath(__file__))
    old_root = str((tmp_path / "old").resolve())
    code = (
        "import os, sys\n"
        "from snn_data_lake.engine.brain import make_brain\n"
        "import snn_data_lake\n"
        f"assert os.path.realpath(snn_data_lake.__file__).startswith({old_root!r})\n"
        "from test_g9_posed_actor import _bind, _teach\n"
        "b = make_brain(seed=0, persist=True)\n"
        "_, _, actor = _bind(b)\n"
        "_teach(b, actor)\n"
        "assert b._flush_interaction_learner()\n"
        "b.close()\n"
        "print('SAVED')\n"
    )
    env = dict(
        os.environ,
        NORD_HOME=str(lake),
        SNDL_LIVE_HOME_GUARD="1",
        PYTHONPATH=os.pathsep.join([str(tmp_path / "old" / "src"), tests]),
    )
    out = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, env=env, timeout=900
    )
    assert "SAVED" in out.stdout, out.stderr[-3000:]
    monkeypatch.setenv("NORD_HOME", str(lake))
    again = make_brain(seed=0, persist=True, posed_code_crossing=True)
    try:
        assert again._r2_fault is None and not again._g9_refused, again._g9_refused
        reader = again._g9_actors["ii.xor"].reader
        assert "snn_data_lake.reservoir.recurrent_pool" in reader.code_changed
        assert reader.probe == "equal"
    finally:
        again.close()
