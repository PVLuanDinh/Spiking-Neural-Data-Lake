"""Round 3 software controls; constructed parameters, no deciding campaign."""

import copy
from dataclasses import replace

import pytest
from test_r2_replay_hydration import _close_for_restart, _private_brain, _restart, _semantic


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
            site=(0.5 / 14, 1.5 / 4), centre_um=(0.0, 0.0), density_per_mm2=2.7e4, seed=9000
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
        "w_feed": [[0.0] * n for _ in range(256)],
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
        site=(0.5 / 14, 1.5 / 4), centre_um=(0.0, 0.0), density_per_mm2=2.7e4, seed=9000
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
        receipt = carrier["items"]["reader"]["items"]["source_receipt"]["items"]
        receipt[sorted(receipt)[0]] = "0" * 64  # as if one bound source file had changed
        assert home.save_state("interaction_learner.json", rec)
        kept = copy.deepcopy(saved_carriers()["ii.xor"])
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None
            assert sorted(again._g9_refused) == ["ii.xor"] and sorted(again._g9_actors) == [
                "ii.twin"
            ]
            assert "identity changed" in again._g9_refused["ii.xor"]["reason"]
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


def _tamper_receipt(pid):
    """As if one bound source file had changed for this one saved carrier."""
    from snn_data_lake.substrate import home

    rec = home.load_state("interaction_learner.json")
    carrier = rec["tree"]["attrs"]["_g9_carriers"]["items"][pid]
    receipt = carrier["items"]["reader"]["items"]["source_receipt"]["items"]
    receipt[sorted(receipt)[0]] = "0" * 64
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

    def restore(cls, saved, born, reservoir_of):
        if saved["factory"]["problem_id"] == "ii.twin":
            raise KeyError("t_post_g")
        return real(cls, saved, born, reservoir_of)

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


def test_an_admission_the_refused_actor_missed_withdraws_its_chat_context():
    """Stated case: units admitted after the checkpoint have birth rows but are absent from the
    checkpoint's context, so it cannot check against the birth records and is withdrawn."""
    from snn_data_lake.engine.brain import make_brain

    with _private_brain() as (brain, _):
        ledger, _, bad = _bind(brain)
        _teach(brain, bad)
        assert brain._flush_interaction_learner()
        owned = copy.deepcopy(brain.brain._ixn._g9_context)
        _admit(brain, ledger, bad)
        brain._r2_close("constructed_crash", RuntimeError("after admitted birth"))
        _close_for_restart(brain)
        _tamper_receipt("ii.xor")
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
        receipt = carrier["reader"]["items"]["source_receipt"]["items"]
        name = sorted(receipt)[0]
        real, receipt[name] = receipt[name], "0" * 64
        assert home.save_state("interaction_learner.json", rec)
        again = make_brain(seed=0, persist=True)
        try:
            assert sorted(again._g9_refused) == ["ii.xor"]
            assert again._flush_interaction_learner()
        finally:
            again.close()
        rec, carrier = _saved("ii.xor")
        carrier["reader"]["items"]["source_receipt"]["items"][name] = real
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


def test_a_refused_actors_chat_context_is_kept_then_saved_when_displaced():
    """C+D fold on item 1. The refused problem's chat context stays live only because it checks
    against the birth records; chat answers the fixed probes as before the restart; events the
    refused actor missed are counted with their ids; when another problem publishes, the
    displaced context (chat's own updates included) is on disk beside the carrier after the next
    checkpoint; and a second restart leaves the carrier as saved and the counts as they were."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    def saved_carriers():
        tree = home.load_state("interaction_learner.json")["tree"]
        return tree["attrs"]["_g9_carriers"]["items"]

    with _private_brain() as (brain, _):
        _, _, bad = _bind(brain)
        _bind(brain, origin="constructed", problem_id="ii.twin", first=10)
        _teach(brain, bad)
        for _ in range(4):
            brain.brain.teach("hello private r2", "GREET")
        assert brain._flush_interaction_learner()
        probes = _grown_drives(brain)  # at the checkpoint: the missed event below is lost
        _teach(brain, bad)  # journaled after the checkpoint: the refused actor misses it
        missed = brain._g9_actors["ii.xor"].last_event_id
        assert brain.brain._ixn._g9_context["problem_id"] == "ii.xor"
        brain._r2_close("constructed_crash", RuntimeError("before checkpoint"))
        _close_for_restart(brain)
        _tamper_receipt("ii.xor")
        kept = copy.deepcopy(saved_carriers()["ii.xor"])
        again = make_brain(seed=0, persist=True)
        try:
            ixn = again.brain._ixn
            entry = again._g9_refused["ii.xor"]
            assert again._r2_fault is None and ixn._g9_context["problem_id"] == "ii.xor"
            assert _grown_drives(again) == probes
            live, ixn._g9_context = ixn._g9_context, None  # control: the probes read the context
            assert _grown_drives(again) != probes
            ixn._g9_context = live
            assert (entry["skipped"], entry["first"], entry["last"]) == (1, missed, missed)
            before = copy.deepcopy(ixn._g9_context)
            again.brain.teach("hello private r2", "GREET")  # chat keeps writing the kept context
            mine = copy.deepcopy(ixn._g9_context)
            assert mine != before  # the update exists nowhere but in this context
            _teach(
                again,
                again._g9_actors["ii.twin"],
                next(iter(PROBLEMS["ii.twin"].teach_epochs(0, 1)))[0],
            )
            assert ixn._g9_context["problem_id"] == "ii.twin"
            assert again._flush_interaction_learner()
            assert saved_carriers()["ii.xor"] == kept
            counts = {k: entry[k] for k in ("skipped", "first", "last", "unsynced")}
        finally:
            again.close()
        third = make_brain(seed=0, persist=True)
        try:
            entry = third._g9_refused["ii.xor"]
            assert third._r2_fault is None and sorted(third._g9_actors) == ["ii.twin"]
            assert (entry["context"], entry["context_state"]) == (mine, "displaced")
            assert {k: entry[k] for k in counts} == counts
            assert third._flush_interaction_learner()
            assert saved_carriers()["ii.xor"] == kept
        finally:
            third.close()


def test_a_refused_context_that_cannot_validate_is_withdrawn_and_named(capsys):
    """A constructed population has no birth rows, so its chat context cannot be checked without
    the refused carrier: boot withdraws it, saves it beside the carrier and says so."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout.taught_problems import PROBLEMS

    with _private_brain() as (brain, _):
        _bind(brain)
        _, _, twin = _bind(brain, origin="constructed", problem_id="ii.twin", first=10)
        _teach(brain, twin, next(iter(PROBLEMS["ii.twin"].teach_epochs(0, 1)))[0])
        owned = copy.deepcopy(brain.brain._ixn._g9_context)
        assert owned["problem_id"] == "ii.twin" and brain._flush_interaction_learner()
        _close_for_restart(brain)
        _tamper_receipt("ii.twin")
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
        assert brain.brain._ixn.route_text(query) == baseline
        # Use actual frozen teaching episodes until a genuine wrong-answer
        # scalar reaches the real return receiver; do not assign a reward.
        _teach(brain, actor, episode)
        assert max(actor.port.weights) > 0.0, "the real learning positive must move return weights"
        intact = brain.brain._ixn.route_text(query)
        actor.return_neutered = True
        brain._g9_publish_context(actor)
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
        brain._g9_publish_context(actor)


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
