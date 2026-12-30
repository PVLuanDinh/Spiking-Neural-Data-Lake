"""R2 live widening r1 (docs/handoff/R2-LIVE-WIDENING-DESIGN-DRAFT-1217.md, lenses A+B 12-17): an
open posed reader takes one block-form line per join, behind R2_LIVE (held, False). The reds here
run the held path as built and the live path under a monkeypatched R2_LIVE = True."""

import copy
import inspect

import pytest
from test_g9_posed_actor import _bind, _episode, _teach
from test_join_leave import _admitted, _born, _feed, _Reader, _row
from test_r1_solved_line_set import _read, _reset, _solve
from test_r2_replay_hydration import _private_brain

import snn_data_lake.readout.posed_problem as pp
from snn_data_lake.growth import feed_readout as fr
from snn_data_lake.readout.block_rank import BlockRankLearner, adopt_block_rank
from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner


def _join_unit(brain, unit_id):
    pool = brain.reservoir
    record = dict(  # the live row's coin marker (feed_readout): a record replay redraws coin-off
        pool.draw_join(1, unit_id, pool.w_in[0].copy(), coin=False),
        unit_id=unit_id,
        repoint=fr.REPOINT_RULE,
    )
    return pool.apply_join(record)


def _births(brain, *joined):
    """The brain's birth records plus a row for each planted joined unit (owner "other")."""
    return {**brain._g9_birth_records(), **{u: {"problem_id": "other"} for u in joined}}


def _live(monkeypatch):
    monkeypatch.setattr(pp, "R2_LIVE", True)


def test_r2_is_held_as_built():
    assert pp.R2_LIVE is False
    assert pp.BLOCK_RULE != pp.RANK_RULE and pp.OWNER_SCHEMA_V5 != "g9.part_d.owner.v4"


def test_held_reader_refuses_to_widen_and_join_still_waits(tmp_path):
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        with pytest.raises(pp.PosedRefused, match="R2_HELD"):
            actor.reader.widen_for_join(900, "other")
        assert actor.reader.joined == [] and type(actor.reader.learner) is SpikingInteractionLearner
    ledger, batch = _admitted(tmp_path)
    with pytest.raises(fr.JoinWaits):
        fr.join_in_transaction(
            _born(),
            _feed(256, batch),
            batch,
            41,
            _row(_born()),
            ledger,
            pool_tag="t",
            read_held=lambda c, left: {},
            readers=(_Reader("open", (), solved=False),),
        )


def test_widen_site_reaches_only_the_block_form():
    """Lens A Q2 / lens B Q2: GF-W's incumbent-rank widen_lines is withdrawn for live use; the one
    live widening is the block form, reached through the reader's hook from the join site."""
    hook = inspect.getsource(pp.OwnedPartDReader.widen_for_join)
    assert "adopt_block_rank" in hook and "widen_lines" not in hook
    assert "widen_lines" not in inspect.getsource(fr) and "widen_lines" not in inspect.getsource(pp)
    assert "widen_for_join" in inspect.getsource(fr.join_in_transaction)
    assert fr.GUARDED_SITES["widen"] is None  # rides the join trial; no site of its own (held)


def test_k0_block_form_saves_and_restores_as_the_incumbent_byte_for_byte():
    """Lens B Q3: adopting the block form with no joined line changes nothing."""
    import random

    rng = random.Random(4)
    inc = SpikingInteractionLearner(["a", "b"], 16, seed=2)
    for _ in range(60):
        x = [float(rng.random() < 0.3) for _ in range(16)]
        inc.interact(x, "a" if x[1] else "b")
    blk = adopt_block_rank(copy.deepcopy(inc))
    assert type(blk) is BlockRankLearner and blk.born == 16
    # the snapshots differ only in the class name the codec records
    snap = copy.deepcopy(blk._snapshot())
    snap["state"]["tree"]["__cls__"] = inc._snapshot()["state"]["tree"]["__cls__"]
    born = snap["state"]["tree"]["attrs"].pop("born")
    assert born == 16 and snap == inc._snapshot()
    fresh = adopt_block_rank(SpikingInteractionLearner(["a", "b"], 16, seed=2))
    fresh._restore_snapshot(blk._snapshot())
    probe = [[float(rng.random() < 0.3) for _ in range(16)] for _ in range(20)]
    assert [[fresh._drive(n, fresh.encode(p)) for n in fresh.neurons] for p in probe] == [
        [blk._drive(n, blk.encode(p)) for n in blk.neurons] for p in probe
    ]


def test_open_reader_widens_old_answers_hold_and_owner_is_masked(monkeypatch):
    _live(monkeypatch)
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        reader = actor.reader
        answer = _read(brain, actor)
        # R3: the problem's own unit takes no line
        assert reader.widen_for_join(900, reader.problem_id) is False and reader.joined == []
        assert reader.masked == [900]
        _join_unit(brain, 901)
        assert reader.widen_for_join(901, "other") is True
        assert reader.joined == [[901, "live"]] and reader.learner.n_in == 257
        assert type(reader.learner) is BlockRankLearner and reader.learner.born == 256
        with pytest.raises(pp.PosedRefused, match="already holds a line"):
            reader.widen_for_join(901, "other")
        _reset(brain)  # a fresh fork of the wider pool
        assert _read(brain, actor) == answer  # W-R5 at the actor: the old answer holds
        _teach(brain, actor)  # an open widened learner still learns on the wider pool
        stamp = reader.line_stamp()
        assert stamp["rule"] == pp.BLOCK_RULE and stamp["joined"] == [[901, "live"]]
        _solve(brain)
        assert reader.line_map[-1] == (901, "live") and len(reader.line_map) == 257
        assert reader.widen_for_join(902, "other") is False  # R1: solved keeps its set


def test_two_open_readers_on_one_join_each_with_its_owner_mask(tmp_path, monkeypatch):
    _live(monkeypatch)

    class Hooked(_Reader):
        def __init__(self, pid):
            super().__init__(pid, (), solved=False)
            self.widened = []

        def widen_for_join(self, unit_id, owner, *, dry=False):
            if not dry:
                self.widened.append((unit_id, owner))
            return owner != self.problem_id

    ledger, batch = _admitted(tmp_path)  # units 40-42 born to problem "p"
    pool = _born()
    readers = (Hooked("p"), Hooked("q"))
    fr.join_in_transaction(
        pool,
        _feed(256, batch),
        batch,
        41,
        _row(pool),
        ledger,
        pool_tag="t",
        read_held=lambda c, left: {"p": (), "q": ()},
        readers=readers,
    )
    assert [r.widened for r in readers] == [[(41, "p")], [(41, "p")]]
    with pytest.raises(ValueError, match="no widen_for_join"):
        fr.join_in_transaction(
            pool,
            _feed(257, batch),
            batch,
            42,
            _row(pool),
            ledger,
            pool_tag="t",
            read_held=lambda c, left: {},
            readers=(_Reader("open", (), solved=False),),
        )


def test_v5_carrier_round_trips_and_an_older_build_refuses_it(monkeypatch):
    _live(monkeypatch)
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        _join_unit(brain, 901)
        actor.reader.widen_for_join(901, "other")
        saved = actor.state_dict()
        r = saved["reader"]
        assert r["schema"] == pp.OWNER_SCHEMA_V5
        assert r["lines"] == {"born": 256, "joined": [[901, "live"]], "masked": []}
        kept = pp.PosedActor.restore(saved, brain._g9_birth_records(), brain._reservoir_of)
        assert kept.reader.joined == [[901, "live"]] and kept.reader.learner.n_in == 257
        assert kept.reader.learner._snapshot() == actor.reader.learner._snapshot()
        # the one-way door: an older build accepts v4 only and knows no "lines" key
        old = copy.deepcopy(saved)
        old["reader"]["schema"] = "g9.part_d.owner.v4"
        with pytest.raises(pp.PosedRefused, match="malformed posed carrier"):
            pp.PosedActor.restore(old, brain._g9_birth_records(), brain._reservoir_of)


def test_restore_widens_over_a_join_a_leave_and_a_second_join_in_pool_order(monkeypatch):
    """W-R2: an open carrier saved at 256 restores onto a pool that took joins after the save."""
    _live(monkeypatch)
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        saved = actor.state_dict()
        assert saved["reader"]["schema"] == "g9.part_d.owner.v4"
        pool = brain.reservoir
        _join_unit(brain, 901)
        pool.apply_leave(pool.plan_leave(256))
        _join_unit(brain, 902)
        assert pool.n == 258 and 256 in pool._left
        kept = pp.PosedActor.restore(saved, _births(brain, 901, 902), brain._reservoir_of)
        assert kept.reader.joined == [[901, "left"], [902, "live"]]
        assert kept.reader.learner.n_in == 258 and kept.reader.learner.born == 256
        # the held path refuses the same carrier by name, as before
        monkeypatch.setattr(pp, "R2_LIVE", False)
        with pytest.raises(pp.PosedRefused, match="G9_POOL_WIDTH_CHANGED"):
            pp.PosedActor.restore(saved, brain._g9_birth_records(), brain._reservoir_of)


def test_the_behaviour_probe_follows_the_block_form(monkeypatch):
    _live(monkeypatch)
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        before = pp.behaviour_digest(actor.reader)
        _join_unit(brain, 901)
        actor.reader.widen_for_join(901, "other")
        after = pp.behaviour_digest(actor.reader)  # does not raise on a 257-line learner
        assert type(after) is str and after != before
        assert actor.state_dict(bind=True)["reader"]["behaviour"] is not None
    _ = _episode


def test_nothing_refuses_after_the_commit_a_dry_refusal_stops_the_join(tmp_path, monkeypatch):
    """Build review A1/B1: the second open reader refuses in the dry run, so nothing commits."""
    _live(monkeypatch)

    class Ok(_Reader):
        def __init__(self, pid):
            super().__init__(pid, (), solved=False)
            self.calls = []

        def widen_for_join(self, unit_id, owner, *, dry=False):
            self.calls.append(dry)
            return True

    class Refuses(Ok):
        def widen_for_join(self, unit_id, owner, *, dry=False):
            raise pp.PosedRefused("READOUT_LINE_MAP_MISMATCH: planted")

    ledger, batch = _admitted(tmp_path)
    pool = _born()
    digest, n = pool.params_fingerprint(), pool.n
    first = Ok("q")
    with pytest.raises(pp.PosedRefused, match="planted"):
        fr.join_in_transaction(
            pool,
            _feed(256, batch),
            batch,
            41,
            _row(pool),
            ledger,
            pool_tag="t",
            read_held=lambda c, left: {"q": (), "r": ()},
            readers=(first, Refuses("r")),
        )
    assert pool.n == n and pool.params_fingerprint() == digest
    assert first.calls == [True]  # dry only: never widened
    assert not [r for r in ledger.events() if r["kind"] in ("join", "trial_cost")]


def test_a_reader_that_missed_a_widen_refuses_by_name(monkeypatch):
    """Build review A2: the width tripwire outside the trial."""
    _live(monkeypatch)
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        _join_unit(brain, 901)  # planted: the join committed, the widen skipped
        _reset(brain)
        assert actor.reader.open_width_ok() is False
        with pytest.raises(pp.PosedRefused, match="G9_POOL_WIDTH_CHANGED"):
            _read(brain, actor)
        turns = [[t.text, t.role, None] for t in _episode()]
        copy_pool = copy.deepcopy(brain.reservoir)
        # B low 4: a staged copy admits only the units under trial; 901 is not under trial
        with pytest.raises(pp.PosedRefused, match="G9_POOL_WIDTH_CHANGED"):
            actor.read_held(turns, pool=copy_pool)
        assert actor.reader._staged_read == frozenset()


def test_live_widen_equals_restore_after_a_crash_between_commit_and_widen(monkeypatch):
    """Build review A owed (a) + B (a), with B's low 2: the carrier is WRITTEN between the join's
    commit and its widen (the fork already holds the join, the learner is unwidened), then
    restored; it equals the reader widened live on the same join."""
    _live(monkeypatch)
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        _join_unit(brain, 901)  # committed; the crash comes before the widen
        _reset(brain)  # the fork now holds the join
        saved = actor.state_dict()
        assert saved["reader"]["pool"]["n"] == 257 and saved["reader"]["schema"].endswith("v4")
        restored = pp.PosedActor.restore(saved, _births(brain, 901), brain._reservoir_of)
        actor.reader.widen_for_join(901, "other")  # the live path, on the same join
        assert restored.reader.line_stamp() == actor.reader.line_stamp()
        assert restored.reader.learner._snapshot() == actor.reader.learner._snapshot()


def test_the_trial_read_equals_the_widened_read(monkeypatch):
    """Build review A owed (b): the unwidened learner on the staged wider copy answers as the
    widened learner on the live pool, on the same held items."""
    _live(monkeypatch)
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        from snn_data_lake.readout.taught_problems import PROBLEMS

        episodes = [e for e, *_ in PROBLEMS["ii.xor"].teach_epochs(0, 1)][:8]
        copy_pool = copy.deepcopy(brain.reservoir)
        rec = dict(copy_pool.draw_join(1, 901, copy_pool.w_in[0].copy(), coin=False), unit_id=901)
        copy_pool.apply_join(rec)
        drives, seen = [], []  # B low 5: drives too, and the joined line's value as read
        drive = SpikingInteractionLearner._drive
        lines = pp.OwnedPartDReader.lines

        def firing(self, f):
            # the joined line is read as FIRING in both arms: this fixture's joined unit stays
            # silent on its own (recorded in the design note), so the value is planted at the read
            f = list(f)
            if len(f) > 256:
                f[-1] = 1.0
            seen.append(f[-1] if len(f) > 256 else None)
            return lines(self, f)

        monkeypatch.setattr(pp.OwnedPartDReader, "lines", firing)
        monkeypatch.setattr(
            SpikingInteractionLearner,
            "_drive",
            lambda self, n, code: drives.append(drive(self, n, code)) or drives[-1],
        )

        def held(pool=None):
            drives.clear()
            got = [
                actor.read_held([[t.text, t.role, None] for t in e], pool=pool) for e in episodes
            ]
            return got, list(drives)

        trial = held(copy_pool)
        seen.clear()
        brain.reservoir.apply_join(copy.deepcopy(rec))
        actor.reader.widen_for_join(901, "other")
        _reset(brain)
        live = held()
        assert trial[1] and trial == live  # answers and every drive, byte for byte
        assert any(v for v in seen if v is not None), "the joined line never fired: no teeth"


def test_restore_refuses_a_carrier_whose_joined_unit_is_not_in_the_pool(monkeypatch):
    """B low 1: never narrower, refused at restore by name, not at the first read."""
    _live(monkeypatch)
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        _join_unit(brain, 901)
        actor.reader.widen_for_join(901, "other")
        saved = actor.state_dict()
        saved["reader"]["lines"]["joined"][0][0] = 999  # a unit the rebuilt pool never took
        with pytest.raises(pp.PosedRefused, match="READOUT_LINE_MAP_MISMATCH.*999"):
            pp.PosedActor.restore(saved, _births(brain, 901, 999), brain._reservoir_of)


def test_open_readers_joined_lines_reach_replay_reader_leaves(monkeypatch):
    """R2 flip owed (lens B): `_lines` sees an open reader's joined lines, so the leave replay
    marks them; a line left with no leave is refused as before."""
    _live(monkeypatch)
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _join_unit(brain, 901)
        actor.reader.widen_for_join(901, "other")
        assert fr._lines(actor.reader) == ((901, "live"),)
        assert fr.replay_reader_leaves([actor.reader], None, pool_tag=None, left_units=[901]) == [
            (actor.reader.problem_id, 901)
        ]
        assert actor.reader.joined == [[901, "left"]]
        with pytest.raises(ValueError, match="left with no row"):
            fr.replay_reader_leaves([actor.reader], None, pool_tag=None, left_units=[])


def test_leaves_replay_after_the_posed_actors_restore(monkeypatch):
    """R2 flip owed (lens B): a solved reader that holds a joined line, saved before that unit
    left THE reservoir, has the line marked left at restore (leaves replayed after the actors),
    and the solved stamp is re-digested; a reader ahead of the pool is refused alone."""
    _live(monkeypatch)
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        _join_unit(brain, 901)
        actor.reader.widen_for_join(901, "other")
        _reset(brain)
        _solve(brain)
        assert actor.reader.line_map[-1] == (901, "live")
        carriers = brain._g9_carrier_map(brain._g9_actors)
        pool = brain.reservoir
        pool.apply_leave(pool.plan_leave(256))  # unit 901 leaves after the save
        actors, refused = brain._g9_restore_carriers(carriers)
        assert not refused and actors["ii.xor"].reader.line_map[-1] == (901, "left")
        assert brain._g9_leaves_replayed == [("ii.xor", 901)]
        s = actors["ii.xor"].reader.solved
        assert s["digest"] == pp._stamp_digest({k: v for k, v in s.items() if k != "digest"})
        # a carrier that holds 901 left while the pool never left it: refused alone, kept
        ahead = brain._g9_carrier_map(actors)
        brain2_pool_left = set(pool._left)
        pool._left.clear()
        try:
            actors2, refused2 = brain._g9_restore_carriers(ahead)
        finally:
            pool._left |= brain2_pool_left
        assert "ii.xor" in refused2 and "no leave in THE reservoir" in refused2["ii.xor"]["reason"]
        assert refused2["ii.xor"]["carrier"] == ahead["ii.xor"]


def test_a_pool_with_a_leave_flushes_and_its_record_carries_the_leave():
    """R2 flip owed (lens A HIGH, 2026-12-21): a joined unit's leave no longer stops the reservoir
    flushing; the record carries the leave row, and the record alone restores the pool with it."""
    from snn_data_lake.engine.brain import reservoir_carrier, restore_reservoir

    with _private_brain() as (brain, _):
        _join_unit(brain, 901)
        pool = brain.reservoir
        pool.apply_leave(pool.plan_leave(256))
        _join_unit(brain, 902)
        failed = brain._reservoir_flush_failed
        assert brain._flush_reservoir() and brain._reservoir_flush_failed == failed
        rec = reservoir_carrier(pool, brain._seed, brain._reservoir_ticks)
        assert [r["unit"] for r in rec["leaves"]] == [256] and rec["leaves"][0]["n"] == 257
        again, _ = restore_reservoir(rec, brain._seed)
        assert again.left_unit_ids() == [901] and again.fingerprint() == pool.fingerprint()
        assert len(again.joins) == 2 and len(again.leaves) == 1
        forged = copy.deepcopy(rec)
        forged["leaves"][0]["n"] = 258  # misplaced after the second join: its redraw differs
        with pytest.raises(ValueError, match="REFUSED"):
            restore_reservoir(forged, brain._seed)
        pool.apply_leave(pool.plan_leave(257))  # 902 leaves too: a leave row after every join
        forged = copy.deepcopy(reservoir_carrier(pool, brain._seed, brain._reservoir_ticks))
        forged["leaves"][1]["n"] = 300  # no place among the join rows
        with pytest.raises(ValueError, match="no place among its join rows"):
            restore_reservoir(forged, brain._seed)


def test_a_leave_reaches_the_reader_through_a_fresh_boot(monkeypatch):
    """R2 flip owed (lens A HIGH): leave -> flush -> fresh boot from the lake: the saved solved,
    widened reader comes back with its line marked left and its stamp re-digested."""
    from test_r2_replay_hydration import _close_for_restart

    from snn_data_lake.engine.brain import make_brain

    _live(monkeypatch)
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        _join_unit(brain, 901)
        actor.reader.widen_for_join(901, "other")
        _reset(brain)
        _solve(brain)
        assert brain._flush_interaction_learner()
        pool = brain.reservoir
        pool.apply_leave(pool.plan_leave(256))  # unit 901 leaves after the reader was saved
        assert brain._flush_reservoir()
        _close_for_restart(brain)
        again = make_brain(seed=0, persist=True)
        try:
            assert again._reservoir_restore_note is None
            assert again.reservoir.left_unit_ids() == [901]
            assert not again._g9_refused, again._g9_refused
            reader = again._g9_actors["ii.xor"].reader
            assert again._g9_leaves_replayed == [("ii.xor", 901)], again._g9_leaves_replayed
            assert reader.line_map[-1] == (901, "left")
            s = reader.solved
            assert s["digest"] == pp._stamp_digest({k: v for k, v in s.items() if k != "digest"})
        finally:
            again.close()


def test_mark_left_on_a_solved_reader_refuses_a_disagreeing_stamp():
    """Lens A + B lows: a solved reader whose unit is in its joined rows but not in its stamp is
    REFUSED by name and nothing changes; a unit in neither is False, nothing changed."""
    reader = pp.OwnedPartDReader.__new__(pp.OwnedPartDReader)
    reader.joined = [[901, "live"]]
    reader.solved = {"joined": [], "digest": "x"}
    with pytest.raises(Exception, match="READOUT_LINE_MAP_MISMATCH"):
        reader.mark_left(901)
    assert reader.mark_left(902) is False
    assert reader.joined == [[901, "live"]] and reader.solved == {"joined": [], "digest": "x"}


def test_left_unit_ids_refuses_a_left_index_with_no_unit_id():
    """Lens B (b): the pool's accessor refuses a left index with no unit id, never drops it."""
    from snn_data_lake.engine.brain import make_reservoir

    pool = make_reservoir(0)
    pool.apply_join(dict(pool.draw_join(1, 5, pool.w_in[0].copy(), coin=False)))  # no unit_id
    pool.apply_leave(pool.plan_leave(256))
    with pytest.raises(ValueError, match="have no unit id"):
        pool.left_unit_ids()


def _leave_and_boot(monkeypatch, point):
    """Lens B item 4: through the real writer and boot. Join, widen, solve, checkpoint; then unit
    901 leaves THE reservoir and the reader marks it (as leave_joined_unit does); then, by `point`,
    a carrier checkpoint or a graceful close, or neither, and a new Brain on the same home without
    closing the first (a kill). Returns (left unit ids, reader line state of 901, refused, flush
    failures of the first brain)."""
    from test_r2_replay_hydration import _close_for_restart

    from snn_data_lake.engine.brain import make_brain

    _live(monkeypatch)
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        _join_unit(brain, 901)
        actor.reader.widen_for_join(901, "other")
        _reset(brain)
        _solve(brain)
        assert brain._flush_interaction_learner()  # the join reaches the lake first (item 2)
        pool = brain.reservoir
        pool.apply_leave(pool.plan_leave(256))
        assert actor.reader.mark_left(901)
        if point == "carrier":
            assert brain._flush_interaction_learner()  # the reservoir's leave is written first
        failed = brain._reservoir_flush_failed
        if point == "close":
            _close_for_restart(brain)
        else:
            brain._r2_draft_closed = True  # a kill: the first brain is never closed
        again = make_brain(seed=0, persist=True)
        try:
            line = dict(again._g9_actors["ii.xor"].reader.line_map).get(901)
            return again.reservoir.left_unit_ids(), line, dict(again._g9_refused), failed
        finally:
            again.close()


@pytest.mark.parametrize("point", ["close", "carrier"])
def test_a_leave_survives_the_real_writer_and_boot(monkeypatch, point):
    left, line, refused, failed = _leave_and_boot(monkeypatch, point)
    assert (left, line, refused, failed) == ([901], "left", {}, 0)


def test_a_kill_before_any_flush_restores_the_pool_and_reader_before_the_leave(monkeypatch):
    """Consistent, never ahead: neither the pool nor the reader holds the leave."""
    left, line, refused, failed = _leave_and_boot(monkeypatch, "kill")
    assert (left, line, refused, failed) == ([], "live", {}, 0)


@pytest.mark.xfail(
    strict=True,
    reason="OWED (lens B item 1, journal route): a leave is durable at the next reservoir flush, "
    "not at its write-ahead row; equal-to-the-unkilled-twin after a kill needs the v4 writer and "
    "the boot replaying the reservoir's journaled join and leave rows (one-way door, A+B). This "
    "test applies the leave with no journaled row: when the journal route lands it must go "
    "through leave_joined_unit with THE reservoir's journal",
)
def test_a_kill_after_the_leave_restores_the_unkilled_twin(monkeypatch):
    left, line, refused, _ = _leave_and_boot(monkeypatch, "kill")
    assert (left, line, refused) == ([901], "left", {})


def test_the_live_leave_marks_an_open_readers_joined_line(tmp_path):
    """Lens B low: through `_lines`, the live leave_joined_unit also marks an OPEN reader's joined
    line left (before R2 an open reader's None line map held no line)."""

    class Open:
        problem_id, line_map, state_mark, solved = "open", None, 0, None

        def __init__(self):
            self.joined = [[40, "live"]]

        def check_mark_left(self, unit_id):
            return []

        def mark_left(self, unit_id):
            for row in self.joined:
                if row[0] == unit_id:
                    row[1] = "left"
            return True

    ledger, batch = _admitted(tmp_path)
    live, w = _born(), _feed(256, batch)
    fr.join_fed_unit(live, w, batch, 40, _row(live), ledger, pool_tag="t")
    reader = Open()
    held = lambda _pool, _left: {"open": (True,)}  # noqa: E731 - nothing lost
    fr.leave_joined_unit(live, 40, ledger, pool_tag="t", read_held=held, readers=(reader,))
    assert reader.joined == [[40, "left"]]


def test_the_record_refuses_leave_rows_that_are_not_the_pools_left_units():
    """Lens A lows 1 and 2: which units left (not how many) must match; a leave row that is not a
    row is refused by name at restore."""
    from snn_data_lake.engine.brain import make_reservoir, reservoir_carrier, restore_reservoir

    pool = make_reservoir(0)
    pool.apply_join(
        dict(pool.draw_join(1, 5, pool.w_in[0].copy(), coin=False), repoint=fr.REPOINT_RULE)
    )
    pool.apply_leave(pool.plan_leave(256))
    rec = copy.deepcopy(reservoir_carrier(pool, 0, 0))
    pool.leaves[0]["unit"] = 999
    with pytest.raises(ValueError, match="history is not whole"):
        reservoir_carrier(pool, 0, 0)
    rec["leaves"] = ["not a row"]
    with pytest.raises(ValueError, match="malformed reservoir leave rows"):
        restore_reservoir(rec, 0)


def test_a_pool_level_fault_is_named_as_the_pools(monkeypatch):
    """Lens A low 3: the left units are read once; a pool fault refuses each actor naming THE
    reservoir, not as a reader's own fault."""
    _live(monkeypatch)
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        carriers = brain._g9_carrier_map(brain._g9_actors)

        def broken():
            raise ValueError("REFUSED: left pool indices [300] have no unit id")

        monkeypatch.setattr(brain.reservoir, "left_unit_ids", broken)
        _, refused = brain._g9_restore_carriers(carriers)
        assert "THE reservoir's left units" in refused["ii.xor"]["reason"]


def test_checkpoints_held_back_for_the_reservoir_are_counted_and_latch(monkeypatch):
    """Lens B item 2: a reservoir that keeps refusing after a join defers the learner checkpoint,
    counted in state(); after RESERVOIR_DEFER_LATCH in a row R2 latches by name."""
    import snn_data_lake.engine.brain as B

    with _private_brain() as (brain, _):
        _join_unit(brain, 901)
        monkeypatch.setattr(brain, "_flush_reservoir", lambda: False)
        for i in range(1, B.RESERVOIR_DEFER_LATCH + 1):
            assert brain._flush_interaction_learner() is False
            assert brain.state()["reservoir_checkpoint_deferrals"] == i
        assert brain._r2_fault["phase"] == "reservoir_structure"


def test_a_successful_reservoir_flush_anywhere_resets_the_deferrals(monkeypatch):
    """Lens A low (dba46988): fail, a direct flush OK (the night's block or close), then fail: the
    count is 1, not 2. With RESERVOIR_DEFER_LATCH 1 each failure latches, so the R2 latch is lifted
    by hand between them to read the count."""
    import snn_data_lake.engine.brain as B

    with _private_brain() as (brain, _):
        _join_unit(brain, 901)
        real = brain._flush_reservoir
        monkeypatch.setattr(brain, "_flush_reservoir", lambda: False)
        assert brain._flush_interaction_learner() is False
        assert brain.state()["reservoir_checkpoint_deferrals"] == 1
        brain._r2_fault = None  # read the count past the latch
        monkeypatch.setattr(brain, "_flush_reservoir", real)
        assert brain._flush_reservoir()  # a flush outside the checkpoint path
        assert brain.state()["reservoir_checkpoint_deferrals"] == 0
        _join_unit(brain, 902)
        monkeypatch.setattr(brain, "_flush_reservoir", lambda: False)
        assert brain._flush_interaction_learner() is False
        assert brain.state()["reservoir_checkpoint_deferrals"] == 1
        assert brain._r2_fault["phase"] == "reservoir_structure" and B.RESERVOIR_DEFER_LATCH == 1


@pytest.mark.parametrize("joined", [True, False])
def test_a_faulted_reservoir_with_an_unsaved_join_stops_learning_until_a_restart(joined, capsys):
    """Landing batch 2 (PR 108/152 x PR 137): a faulted kernel refuses its save, so a join the lake
    does not hold latches all learning, named in state() and on stderr; the restart restores the
    pool as saved and learns again. With no unsaved join the fault alone latches nothing."""
    from snn_data_lake.engine.brain import make_brain

    with _private_brain() as (brain, _):
        assert brain._flush_reservoir() and brain.state()["r2_fault"] is None
        n = brain.reservoir.n
        if joined:
            _join_unit(brain, 901)
        brain.reservoir._kt.faulted = True  # the plant: the latch a raising tick sets
        assert brain._flush_interaction_learner() is not joined
        st = brain.state()
        assert st["reservoir_faulted"] is True
        assert (st["r2_fault"] or {}).get("phase") == ("reservoir_structure" if joined else None)
        assert st["reservoir_flush_refused_faulted"] == int(joined)
        assert ("the reservoir's structure is not durable" in capsys.readouterr().err) is joined
        if not joined:
            return
        refused = brain.brain._ixn._unjournaled_refused
        ixn = brain.brain._ixn
        brain._record_learner_event("teach", "k", ixn.responses[0], [0.5] * ixn.n_in)
        assert brain.brain._ixn._unjournaled_refused == refused + 1  # answered, not learned
        brain.close()
        brain._r2_draft_closed = True
        again = make_brain(seed=0, persist=True)
        try:
            st = again.state()
            assert st["r2_fault"] is None and st["reservoir_faulted"] is False
            assert again.reservoir.n == n and st["reservoir_restore"] is None
            assert again._flush_interaction_learner() is True
        finally:
            again.close()


def test_the_live_leave_checks_every_reader_before_journaling(tmp_path):
    """Lens B low: a reader whose mark would refuse stops the leave before any row or change."""

    class Bad:
        problem_id, line_map, state_mark, solved = "bad", ((40, "live"),), 0, {}

        def check_mark_left(self, unit_id):
            raise ValueError("READOUT_LINE_MAP_MISMATCH: planted")

        def mark_left(self, unit_id):
            raise AssertionError("never reached")

    ledger, batch = _admitted(tmp_path)
    live, w = _born(), _feed(256, batch)
    fr.join_fed_unit(live, w, batch, 40, _row(live), ledger, pool_tag="t")
    held = lambda _pool, _left: {"bad": (True,)}  # noqa: E731 - nothing lost
    with pytest.raises(ValueError, match="planted"):
        fr.leave_joined_unit(live, 40, ledger, pool_tag="t", read_held=held, readers=(Bad(),))
    assert not [r for r in ledger.events() if r["kind"] == "leave"] and not live._left


def test_a_persisted_brain_with_neuron_models_boots_its_own_pool_again():
    """Lens A low 4 / B (older finding): the R2 boot's early pool carries the brain's neuron
    models, so the next boot restores its record instead of refusing it."""
    from test_r2_replay_hydration import _close_for_restart

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.growth.neuron_zoo import NeuronSpec
    from snn_data_lake.substrate import home

    spec = NeuronSpec(("lif", "alif"), "mixed_r")
    with home.throwaway_home():
        home.require_isolated_home()
        brain = make_brain(seed=0, persist=True, neuron_models=spec)
        assert brain._flush_reservoir()
        _close_for_restart(brain)
        again = make_brain(seed=0, persist=True, neuron_models=spec)
        try:
            assert again._reservoir_restore_note is None, again._reservoir_restore_note
        finally:
            again.close()


def test_the_live_leave_refuses_a_reader_without_the_check(tmp_path):
    """Lens B re-read low: a reader holding the unit with no check_mark_left is refused before any
    row is journaled."""

    class Old:
        problem_id, line_map, state_mark, solved = "old", ((40, "live"),), 0, {}

        def mark_left(self, unit_id):
            raise AssertionError("never reached")

    ledger, batch = _admitted(tmp_path)
    live, w = _born(), _feed(256, batch)
    fr.join_fed_unit(live, w, batch, 40, _row(live), ledger, pool_tag="t")
    held = lambda _pool, _left: {"old": (True,)}  # noqa: E731 - nothing lost
    with pytest.raises(ValueError, match="no check_mark_left"):
        fr.leave_joined_unit(live, 40, ledger, pool_tag="t", read_held=held, readers=(Old(),))
    assert not [r for r in ledger.events() if r["kind"] == "leave"] and not live._left


def test_a_saved_pool_is_durable_though_the_input_map_did_not_change():
    """Reviewer C on PR 158: an unchanged input map's save returns False, so `_flush_reservoir`
    does too; the checkpoint after a join reads the saved structure and does not latch R2."""
    from test_ci1_arms import _map
    from test_r1_solved_line_set import _solve

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        brain = make_brain(seed=0, persist=True, input_map=_map())
        try:
            _, _, actor = _bind(brain)
            _teach(brain, actor)
            _solve(brain)
            brain._flush_reservoir()  # the lake now holds the map as it is
            _join_unit(brain, 901)
            assert brain._flush_interaction_learner()
            assert brain._r2_fault is None and brain._reservoir_checkpoint_deferrals == 0
            assert brain._reservoir_structure() == brain._reservoir_flushed_structure
        finally:
            brain.close()
