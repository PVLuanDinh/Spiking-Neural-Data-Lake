"""LANE E2b (gap-analysis 2.3 item 2, the honest phase 2): one red per readiness piece.

The orchestrator's finding is binding: e2-round1-src.patch relaxes require_ready and
BREAKS the two restart tests that pin readiness() to the four pieces that are still
UNBUILT (tests/test_g9_growth_adapter.py:158-165, and the restart child at :122-124).
Relaxing the gate would declare readiness for capabilities that do not exist
(docs/POLICIES.md P3/P8), so phase 2 BUILDS the four pieces; DESIGN-E2b.md (worktree
root) is that build design, and this file pins each piece with a red that fails on the
base BECAUSE THE CAPABILITY IS ABSENT at its own API -- an AttributeError, an
ImportError, or the piece's own named refusal -- never because a gate was relaxed.
The round-1 patch creates none of the four capabilities, so it cannot make these
reds green; a stub cannot either, because every red carries its own control polarity
(both feasibility directions, an independently computed cost, a durable lake change).

Dependency order (DESIGN-E2b.md section 2): the grown-source binding feeds the loop;
the select-read verdict feeds the carrier; the carrier freezes the winner whose
identity keys the durable final-read record.

What this file does NOT show: that anything here passes (this lane cannot run tests);
that readiness()'s four-name tuple is amended (that belongs to the build commit, with
the two restart tests' pins updated in the same change); or that G6's frozen campaign
(seeds 12111-12118, A3's decide_b) ever runs -- that is G6's P4 and an owner decision.
"""

import gc
from contextlib import contextmanager
from pathlib import Path

import pytest

from snn_data_lake.growth import growth_loop
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2

SEED = 9900


@contextmanager
def _owner():
    """A real Brain in a throwaway home (mirrors tests/test_g9_growth_adapter.py)."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home() as private:
        brain = make_brain(seed=SEED, persist=True)
        try:
            assert brain._r2_fault is None
            yield brain, private
        finally:
            if not getattr(brain, "_r2_draft_closed", False):
                brain.close()
            del brain
            gc.collect()


def _factory(brain, pid):
    """The born-population factory shape the engine tests bind (from the g9 suite)."""
    return {
        "problem_id": pid,
        "labels": list(brain.brain._ixn.responses),
        "seed": SEED,
        "arm": "RSTDP_BRAIN",
        "population_origin": "born",
        "units": [],
        "birth_rows": [],
        "w_feed": [[] for _ in range(256)],
        "t_post_g": 15.0,
        "source_signs": {label: 1 for label in brain.brain._ixn.responses},
        "attachments": [],
        "out_eligible": [],
    }


def _bind(brain, pid="ii.xor", factory=None, projections=None, *, epochs=3, population=1):
    """The bound adapter, a schedule long enough for the loop, projections for every id."""
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter
    from snn_data_lake.readout.taught_problems import PROBLEMS

    problem = PROBLEMS[pid]
    schedule = tuple(
        tuple(tuple(episode) for episode in epoch) for epoch in problem.teach_epochs(SEED, epochs)
    )
    if projections is None:
        projections = {
            str(i): {
                "feed": [0.0] * 256,
                "return": [
                    {"source": label, "sign": 1, "weight": 0.2, "delay": 0}
                    for label in brain.brain._ixn.responses
                ],
            }
            for i in range(population)
        }
    return CanonicalGrowthAdapter.for_brain(
        brain,
        problem,
        factory=_factory(brain, pid) if factory is None else factory,
        teach_schedule=schedule,
        projections=projections,
    )


def _batch(brain, adapter, *, birth=True):
    """One durable-born unit-0 batch through the real ledger (mirrors the g9 suite)."""
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
    from snn_data_lake.substrate import home

    ledger = Ledger(home.knowledge_path(), BudgetValues(52, None))
    pid = adapter.problem.id
    ledger.open_problem(pid, adapter.problem.n_teach_codes(SEED))
    unit = GrownUnit(0, (0.1,) * 52, 0.5, 12, 1, (0.0,) * len(brain.brain._ixn.responses))
    admission = make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=SEED,
    )
    rows, ticket = admission(
        (unit,),
        pid,
        ledger.next_batch_id(),
        resolve_problem=lambda p: p == pid,
        known_unit=ledger.known_unit,
    )
    if birth:
        ledger.record_units((unit,), rows, pid, ledger.next_batch_id())
        ledger.record_spend(pid, 1, 3)
    return ledger, (unit,), rows, ticket


def _frozen_items(adapter):
    """The trace rule's items from the adapter's frozen construction pairs (2.5's shape)."""
    from snn_data_lake.readout.interaction_learning import text_features

    learner = adapter.learner
    items = []
    for text, label in zip(adapter._texts, adapter._labels, strict=True):
        ranks = tuple(learner.encode(text_features(text, learner.n_in)))
        drives = [learner._drive(n, list(ranks)) for n in learner.neurons]
        onehot = [1.0 if c == label else 0.0 for c in learner.responses]
        items.append((ranks, onehot, growth_loop.label_probabilities(drives)))
    return items


def _trace_row(adapter, index):
    """The pre-registered candidate row: trace_train on the frozen items (DESIGN-E2b 3.4)."""
    return growth_loop.trace_train(
        [0.1] * adapter.learner.n_in,
        1.0,
        12,
        8.0,
        _frozen_items(adapter),
        0.05,
        20,
        seed=growth_loop.candidate_stream_key(adapter.seed, adapter.problem.id, index),
    )


# ---- piece "actual grown-source/admission binding" (RED on base) ----------------------------


def test_the_loop_grows_trace_trained_candidates_through_the_bound_adapter():
    """Red on base: the grown-source binding does not exist (AttributeError: grown_source)."""
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
    from snn_data_lake.substrate import home

    with _owner() as (brain, _):
        adapter = _bind(brain, epochs=8, population=45)
        ledger = Ledger(home.knowledge_path(), BudgetValues(52, None))
        units, evals = adapter.grown_source(ledger)(2)
        assert len(units) == 2 and evals > 0
        assert tuple(units[0].w_in) == _trace_row(adapter, 0)
        assert tuple(units[1].w_in) == _trace_row(adapter, 1)
        assert units[0].w_in != units[1].w_in and units[0].w_in != (0.1,) * 52
        assert [u.sign for u in units] == [1, -1]
        loop = growth_loop.GrowthLoop(
            adapter,
            adapter.problem.id,
            ledger,
            adapter.grown_source(ledger),
            9,
            # diagnosis=False: the chat learner's certificate is orthogonal to the engine
            # path (actor teaching never touches it), and a fresh learner's kind is not
            # readable without running; the loop then grows until the budget pauses.
            diagnosis=False,
            epochs=1,
            n_codes=adapter.problem.n_teach_codes(SEED),
            admission=make_admission(
                site=(0.5 / 14, 1.5 / 4),
                centre_um=(0.0, 0.0),
                density_per_mm2=DENSITY_FIXTURE_PER_MM2,
                seed=SEED,
            ),
            resolve_problem=lambda p: p == adapter.problem.id,
        )
        rec = loop.run()
        assert rec.state in ("SOLVED", "UNSOLVED")
        assert 9 <= rec.spend_units <= rec.budget
        born = [r for r in ledger.units() if r["problem_id"] == adapter.problem.id]
        assert len(born) == rec.spend_units
        assert len(adapter.segment) == rec.spend_units


def test_a_single_candidate_draw_marks_its_one_unit_inhibitory_the_last():
    """Round 2 (review fix 1): count == 1 draws ONE inhibitory unit, the LAST of one (3.4)."""
    with _owner() as (brain, _):
        from snn_data_lake.growth.growth_loop import BudgetValues, Ledger
        from snn_data_lake.substrate import home

        adapter = _bind(brain)
        ledger = Ledger(home.knowledge_path(), BudgetValues(52, None))
        units, evals = adapter.grown_source(ledger)(1)
        assert len(units) == 1
        # the pre-registered batch shape holds for EVERY count >= 1: a single-unit
        # batch is its own last unit, so it is the one inhibitory unit (DESIGN-E2b 3.4).
        # Round 1's `max(1, count - 1)` made this draw all-excitatory; this reds there.
        assert units[0].sign == -1
        assert tuple(units[0].w_in) == _trace_row(adapter, 0)
        assert evals == 20 * len(adapter._texts)  # candidates x items x epochs


def test_a_second_pass_on_one_lake_shares_no_unit_id_and_no_candidate_stream():
    """G9 R-KEY-UNIQUE. Planted: a second source on a lake that already holds births. Red on the
    old source: its counter restarts at 0, so unit 0 and stream "g9:candidate:<s>:0" repeat (and
    the ledger refuses the batch as already born). Second red: with lake-unique ids but the old
    id-keyed projection lookup, admit refuses G9_PROJECTION_REQUIRED (the campaign froze "0").
    Third red (G10 twins): keyed by the lake-unique id, the same problem and seed draw DIFFERENT
    candidates on two lakes whose prior birth counts differ."""
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
    from snn_data_lake.substrate import home

    with _owner() as (brain, _):  # lake A: no prior births
        adapter = _bind(brain)
        ledger = Ledger(home.knowledge_path(), BudgetValues(52, None))
        fresh = adapter.grown_source(ledger)(1)[0][0]
        assert fresh.unit_id == 0
    with _owner() as (brain, _):  # lake B: one prior birth, by another problem
        adapter = _bind(brain)  # projections frozen for ordinal "0" only
        ledger = Ledger(home.knowledge_path(), BudgetValues(52, None))
        admission = make_admission(
            site=(0.5 / 14, 1.5 / 4), centre_um=(0.0, 0.0), density_per_mm2=2.7e4, seed=SEED
        )
        # an earlier pass: ANOTHER problem's unit 0 is already born in this lake
        ledger.open_problem("ii.twin", 4)
        first = GrownUnit(0, (0.1,) * 52, 0.5, 12, 1, (0.0,) * len(brain.brain._ixn.responses))
        rows, _ = admission(
            (first,),
            "ii.twin",
            ledger.next_batch_id(),
            resolve_problem=lambda p: p == "ii.twin",
            known_unit=ledger.known_unit,
        )
        ledger.record_units((first,), rows, "ii.twin", ledger.next_batch_id())
        assert ledger.next_unit_id() == 1

        pid = adapter.problem.id
        units, _ = adapter.grown_source(ledger)(1)
        assert [u.unit_id for u in units] == [1]  # the identity is lake-unique
        # ... and the candidate is lake A's: another problem's births move no draw
        assert tuple(units[0].w_in) == tuple(fresh.w_in) == _trace_row(adapter, 0)
        ledger.open_problem(pid, adapter.problem.n_teach_codes(SEED))
        rows, ticket = admission(
            tuple(units),
            pid,
            ledger.next_batch_id(),
            resolve_problem=lambda p: p == pid,
            known_unit=ledger.known_unit,
        )
        ledger.record_units(units, rows, pid, ledger.next_batch_id())
        ledger.record_spend(pid, 1, 3)
        adapter.admit(units, rows, ticket)  # ordinal 0 of ITS problem: the frozen column
        assert [u.unit_id for u in adapter.segment] == [1]
        # a third source after that birth continues again; the same source never re-mints
        again = adapter.grown_source(ledger)
        second = again(2)[0]
        assert [u.unit_id for u in second] == [2, 3]
        # the SAME problem's second pass shares no stream with its first (ordinals 1, 2)
        assert [tuple(u.w_in) for u in second] == [_trace_row(adapter, 1), _trace_row(adapter, 2)]
        assert _trace_row(adapter, 0) not in [tuple(u.w_in) for u in second]
        third = again(1)[0]  # unborn draws still advance this source
        assert [u.unit_id for u in third] == [4] and tuple(third[0].w_in) == _trace_row(adapter, 3)


# ---- piece "retention_select" (RED on base) -------------------------------------------------


def test_an_old_tasks_select_read_decides_retention_feasibility():
    """Red on base: the select-read verdict does not exist (AttributeError: retention_feasible)."""
    with _owner() as (brain, _):
        old_adapter = _bind(brain, "ii.twin")
        _, units, rows, ticket = _batch(brain, old_adapter)
        old_adapter.admit(units, rows, ticket)
        old_adapter.attempt(1)
        adapter = _bind(brain)
        old = brain._g9_actors["ii.twin"]
        before = old.state_dict()
        observed = sum(answer == label for answer, label in adapter.read_retention("ii.twin"))
        assert adapter.retention_feasible("ii.twin", before=observed)
        assert not adapter.retention_feasible("ii.twin", before=observed + 1)
        assert adapter.retention_feasible("ii.twin", before=observed + 1, f_bound=1)
        assert old.state_dict() == before


def test_read_retention_returns_flat_answer_label_pairs():
    """Round 2 (review fix 4): the select read's DELIBERATE flat (answer, label) shape, pinned."""
    # Base returned RetentionSets._read's per-episode grouping (one entry per frozen
    # select episode); pieces 1-3 consume flat pairs. Reds on BASE f93f94f9 at the
    # shape itself: every select episode of an (ii) problem carries exactly one probe
    # turn, so each base entry is a length-1 tuple CONTAINING a pair -- the len == 2
    # assert fails there. DESIGN-E2b.md 4.8 names the change.
    from snn_data_lake.readout import taught_problems as tp

    with _owner() as (brain, _):
        _bind(brain, "ii.twin")
        adapter = _bind(brain)
        pairs = adapter.read_retention("ii.twin")
        assert type(pairs) is tuple and pairs
        assert all(type(p) is tuple and len(p) == 2 for p in pairs)
        assert all(isinstance(p[0], str) and isinstance(p[1], str) for p in pairs)
        # the count equals the frozen validation schedule's probe turns, recomputed
        # from the Problem record alone -- independent of RetentionSets._read
        probes = sum(
            1
            for episode in tp.PROBLEMS["ii.twin"].episodes(SEED, "validation")
            for turn in episode
            if turn.role == "probe"
        )
        assert len(pairs) == probes


# ---- piece "G6 deciding mask/progress carrier" (RED on base) ---------------------------------


def test_a_record_builds_the_real_mask_problem_over_the_admitted_population():
    """Red on base: the G6 deciding carrier does not exist (ImportError: SolvedMaskProblem)."""
    from snn_data_lake.instruments.joint_mask_search import (
        Meter,
        SelectionLeak,
        SolvedMaskProblem,
    )

    with _owner() as (brain, _):
        adapter = _bind(brain)
        ledger, units, rows, ticket = _batch(brain, adapter)
        adapter.admit(units, rows, ticket)
        # the record is whatever the real writer produced (SOLVED or still OPEN with the
        # attempt row): the carrier takes it as provenance and re-derives solved itself.
        ledger.record_attempt(adapter.problem.id, adapter.attempt(1))
        record = ledger.ledger(adapter.problem.id)
        problem = SolvedMaskProblem(adapter, record)
        full = [1] * problem.n
        actor = brain._g9_actors[adapter.problem.id]
        expected = len(adapter.segment)
        expected += sum(len(u.w_in) + len(u.out) for u in adapter.segment)
        expected += sum(len(row) for row in actor.feed)
        expected += len(actor.port.rows)
        assert problem.n == len(adapter.segment)
        assert problem.cost(full) == expected
        assert problem.cost([0] * problem.n) == 0
        # Round 2 (review fix 5): the feasibility pair is pinned against an INDEPENDENTLY
        # COMPUTED value, not a type check. The same full-schedule refit and validation
        # read are replayed by hand through the owner's DURABLE teach/read route (the
        # route adapter.attempt drives: a different code path from the carrier's
        # transient effects, applying the same _effect body), and the raw (answer,
        # label) pairs are counted by the test -- a fake evaluate cannot agree with it.
        from snn_data_lake.readout import taught_problems as tp

        schedule = adapter._engine_binding["schedule"]
        n_mask = [True] * len(actor.reader.learner.neurons)
        r_mask = [True] * (0 if actor.port is None else len(actor.port.rows))
        with brain._r2_lock:
            state = actor.snapshot()
            try:
                for epoch in schedule:
                    for episode in epoch:
                        brain.learn_part_d_episode(
                            adapter.problem.id,
                            episode,
                            neuron_mask=n_mask,
                            return_mask=r_mask,
                            return_neutered=False,
                        )
                reads = tp.read_split(
                    adapter.problem,
                    SEED,
                    "validation",
                    lambda episode: brain.read_part_d_episode(
                        adapter.problem.id,
                        episode,
                        neuron_mask=n_mask,
                        return_mask=r_mask,
                        return_neutered=False,
                    ),
                )
            finally:
                actor.rollback(state)
        expected_score = sum(answer == label for answer, label in reads)
        feasible, score = problem.evaluate(full)
        assert type(feasible) is bool and type(score) is int
        assert score == expected_score
        total = adapter.problem.presentations(SEED, "validation")
        # feasibility IS the solved predicate over the same refit (no old tasks in this
        # red's shape): every one of the presentation count's probes answered correctly
        assert feasible == (expected_score == total)
        assert problem.work_per_tick([0] * problem.n) < problem.work_per_tick(full)
        meter = Meter(problem)
        with pytest.raises(SelectionLeak, match="before the winner"):
            meter.judge(full)


def test_judge_judges_only_the_winner_the_search_froze_and_refuses_any_other_mask():
    """Round 2 (review fix 2): the carrier judges only the winner its search froze."""
    # Red on the round-1 code: `SolvedMaskProblem.judge(mask)` took no meter (TypeError)
    # and minted its own, freezing whatever it was handed -- a non-winner mask sailed
    # through. Every control is a refusal at the guard, BEFORE any engine effect runs.
    from snn_data_lake.instruments.joint_mask_search import Meter, SelectionLeak, SolvedMaskProblem

    with _owner() as (brain, _):
        adapter = _bind(brain)
        ledger, units, rows, ticket = _batch(brain, adapter)
        adapter.admit(units, rows, ticket)
        ledger.record_attempt(adapter.problem.id, adapter.attempt(1))
        problem = SolvedMaskProblem(adapter, ledger.ledger(adapter.problem.id))
        winner = tuple([1] * problem.n)
        meter = Meter(problem)
        with pytest.raises(SelectionLeak, match="frozen to the winner"):
            problem.judge(winner, meter=meter)  # the search has not frozen ANY winner yet
        meter.freeze(winner)
        with pytest.raises(SelectionLeak, match="not the frozen winner"):
            problem.judge(tuple([0] * problem.n), meter=meter)  # a different mask
        stranger = Meter(object())
        stranger.freeze(winner)
        with pytest.raises(ValueError, match="different problem"):
            problem.judge(winner, meter=stranger)  # a meter frozen over another problem
        assert not problem._judged  # a guard refusal is no consumed judgment


# ---- piece "retention final read ... until durable consumption exists" (RED on base) --------


def test_the_final_judgment_consumes_once_and_the_durable_record_refuses_every_later_read():
    """Red on base: the final read still raises G9_RETENTION_FINAL_UNRECORDED (no record)."""
    from snn_data_lake.growth.growth_loop import LedgerError
    from snn_data_lake.instruments.joint_mask_search import Meter, SelectionLeak
    from snn_data_lake.substrate import home

    with _owner() as (brain, _):
        _bind(brain, "ii.twin")
        adapter = _bind(brain)
        meter = Meter(object())
        meter.freeze((True,))
        lake = Path(home.knowledge_path()).read_bytes()
        first = adapter.read_retention("ii.twin", meter=meter)
        assert first
        assert Path(home.knowledge_path()).read_bytes() != lake
        with pytest.raises(LedgerError, match="G9_RETENTION_FINAL"):
            adapter.read_retention("ii.twin", meter=meter)
        rebound = _bind(brain, factory=brain._g9_actors["ii.xor"].factory)
        fresh = Meter(object())
        fresh.freeze((True,))
        with pytest.raises(LedgerError, match="G9_RETENTION_FINAL"):
            # a fresh adapter's in-memory flag cannot refuse this: ONLY the record can
            rebound.read_retention("ii.twin", meter=fresh)
        assert rebound.read_retention("ii.twin")
        with pytest.raises(SelectionLeak, match="before the winner"):
            rebound.read_retention("ii.twin", meter=Meter(object()))


# ---- piece 4, E2e review fix 1: the once-only final read is serialized in-process ------------


def test_two_concurrent_metered_reads_under_one_key_consume_exactly_once(monkeypatch):
    """E2e review fix 1: the R2 lock spans the absent-check, the append and the read."""
    # Red on the E2d base (fe3e17f2): the meter branch's absent-check and write-ahead
    # append ran OUTSIDE any lock, so two concurrent metered reads under one key both
    # pass the check, both append consumption rows and BOTH return final pairs (the
    # durable record then claims the judgment was consumed twice). The second reader is
    # a REBOUND adapter with a fresh Meter: it shares no in-memory RetentionSets with
    # the first reader -- a one-adapter race lets the in-memory once-guard hide the
    # record race behind a SelectionLeak -- so only serialization can stop it. The
    # 0.3 s wrapper around BinLog.append is FAULT INJECTION, not a fake: the REAL
    # durable append still runs; the sleep only widens the window between each reader's
    # absent-check and its own write-ahead row far beyond a whole lake fold, so both
    # checks land inside it on any interpreter (free-threaded or GIL). It does NOT
    # show the production race's timing distribution: the window exists at
    # microsecond width in production, and the un-widened interleaving is not measured.
    import threading
    import time as _time

    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, LedgerError
    from snn_data_lake.instruments.joint_mask_search import Meter
    from snn_data_lake.substrate import home
    from snn_data_lake.substrate.binlog import BinLog

    real_append = BinLog.append

    def widened(self, payload):
        _time.sleep(0.3)
        return real_append(self, payload)

    with _owner() as (brain, _):
        _bind(brain, "ii.twin")
        adapter = _bind(brain)
        rebound = _bind(brain, factory=brain._g9_actors["ii.xor"].factory)
        old = brain._g9_actors["ii.twin"]
        before = old.state_dict()
        meter = Meter(object())
        meter.freeze((True,))
        fresh = Meter(object())
        fresh.freeze((True,))
        pairs, errors = [], []
        gate = threading.Barrier(2)

        def reader(target, its):
            gate.wait()
            try:
                pairs.append(target.read_retention("ii.twin", meter=its))
            except BaseException as exc:
                errors.append(exc)

        with monkeypatch.context() as patch:
            patch.setattr(BinLog, "append", widened)
            reads = ((adapter, meter), (rebound, fresh))
            threads = [threading.Thread(target=reader, args=pair) for pair in reads]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(timeout=180.0)
                assert not thread.is_alive(), "a concurrent metered reader did not finish"
        # exactly one gets the untouched final pairs; the loser is refused BY THE RECORD
        assert len(pairs) == 1 and pairs[0]
        assert len(errors) == 1
        assert isinstance(errors[0], LedgerError)
        assert "G9_RETENTION_FINAL_CONSUMED" in str(errors[0])
        # the lake holds EXACTLY ONE durable consumption row for this key (base: two)
        rows = [
            row
            for row in Ledger(home.knowledge_path(), BudgetValues(52, None)).events()
            if row.get("kind") == "retention_final"
            and row.get("problem_id") == "ii.twin"
            and tuple(row.get("winner") or ()) == (True,)
        ]
        assert len(rows) == 1
        # controls, not the method: the old task is restored byte-equal through the
        # race (both readers' snapshot/restore discipline survived the concurrency)...
        assert old.state_dict() == before
        # ... the serialization is PER KEY, not a metered denial: a third fresh meter
        # under a different winner still consumes once on its own key and is refused
        # by its own row afterwards
        control = _bind(brain, factory=brain._g9_actors["ii.xor"].factory)
        other = Meter(object())
        other.freeze((True, False))
        assert control.read_retention("ii.twin", meter=other)
        with pytest.raises(LedgerError, match="G9_RETENTION_FINAL_CONSUMED"):
            control.read_retention("ii.twin", meter=other)
        assert old.state_dict() == before
