"""Gate 10 build reds (design gate10-posed-certificate-DESIGN-1206.md r1, A+B confirmed for build
2026-12-06): the certificate on the code the posed read uses. Fixtures and throwaway homes only."""

import json
import random

import pytest
from test_g9_posed_actor import _bind, _teach
from test_multi_problem_port_2b import _port_brain
from test_multi_problem_port_2di import _bind_b

from snn_data_lake.growth import capacity_certificate as cc
from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner
from snn_data_lake.readout.posed_problem import PosedRefused, afferent_digest, reservoir_fork
from snn_data_lake.readout.taught_problems import PROBLEMS


def _toy():
    return SpikingInteractionLearner(["A", "B"], 4, seed=1)


def _xor_ranks(p, q):
    """Four lines: lines 0-1 hold ranks {0,1} ordered by p, lines 2-3 hold ranks {2,3} ordered by
    q. The one-hot lifts satisfy lift(0,0) + lift(1,1) == lift(0,1) + lift(1,0)."""
    return (p, 1 - p, 2 + q, 3 - q)


ITEMS = [(0, 0), (0, 1), (1, 0), (1, 1)]
TURNS = [((f"t{p}{q}", "user"),) for p, q in ITEMS]


def test_a_planted_inseparable_layout_is_certified_capacity_with_an_exact_witness():
    learner = _toy()
    labels = ["A" if p == q else "B" for p, q in ITEMS]  # XOR
    d = cc.diagnose_posed(learner, [_xor_ranks(*i) for i in ITEMS], TURNS, labels)
    assert d.kind == "CAPACITY" and d.witness is not None
    keys = [cc.lift_keys(_xor_ranks(*i)) for i in ITEMS]
    ys = [learner.responses.index(lab) for lab in labels]
    assert cc.check_farkas(keys, ys, d.witness.lam)  # exact Fraction arithmetic
    assert d.log["code"] == "posed"


def test_a_planted_separable_layout_is_never_capacity_and_never_separable_on_part_d():
    learner = _toy()
    labels = ["A" if p == 0 else "B" for p, _ in ITEMS]  # separable on line 0
    d = cc.diagnose_posed(learner, [_xor_ranks(*i) for i in ITEMS], TURNS, labels)
    assert d.kind == "UNRESOLVED" and d.log["why"] == cc.PART_D_CONE  # r1 point 6


def test_part_d_never_reads_separable_so_no_learning_rule_deficit_can_be_written():
    """r1 point 6: until the cone is reviewed, Part D reads CAPACITY, DATA or UNRESOLVED only."""
    learner = SpikingInteractionLearner(["A", "B", "C"], 6, seed=2)
    rng = random.Random(0)
    for _ in range(60):
        n = rng.randint(2, 7)
        ranks = [tuple(rng.sample(range(6), 6)) for _ in range(n)]
        labels = [rng.choice("ABC") for _ in range(n)]
        turns = [((str(r), "user"),) for r in ranks]
        assert cc.diagnose_posed(learner, ranks, turns, labels).kind in (
            "CAPACITY",
            "DATA",
            "UNRESOLVED",
        )


def test_equal_keys_under_different_labels_read_data_on_equal_turns_and_state_otherwise():
    learner = _toy()
    r = _xor_ranks(0, 0)
    data = cc.diagnose_posed(learner, [r, r], [TURNS[0], TURNS[0]], ["A", "B"])
    assert data.kind == "DATA" and data.k == 2
    state = cc.diagnose_posed(learner, [r, r], [TURNS[0], TURNS[1]], ["A", "B"])
    assert state.kind == "UNRESOLVED"  # r1 point 5: STATE licenses no growth
    assert state.log["part_d_kind"] == "STATE" and state.log["why"] == cc.PART_D_STATE


def _episodes(problem_id, seed=0):
    (epoch,) = PROBLEMS[problem_id].teach_epochs(seed, 1)
    return [[(t.text, t.role) for t in ep] for ep in epoch]


def _keys(actor, eps):
    return actor.posed_keys(eps, return_neutered=False)


def _fingerprints(actor):
    return (
        actor.reader.drive._pool.fingerprint(),
        list(actor.port.pending),
        [list(n.w) for n in actor.reader.learner.neurons],
    )


def test_the_key_is_the_readers_own_input_code_item_by_item_and_reading_it_changes_nothing(
    monkeypatch,
):
    """B's red: the certificate's key equals the reader's input code (the reader learner's own
    `encode` of the features the real posed read computes), item by item; the key read moves no
    fork, port or weight."""
    from snn_data_lake.readout.taught_problems import Turn

    with _port_brain() as (brain, _):
        _, _, actor = _bind(brain, n=3)
        eps = _episodes("ii.xor")
        before = _fingerprints(actor)
        read = _keys(actor, eps)
        assert _fingerprints(actor) == before
        seen, learner = [], actor.reader.learner
        real = SpikingInteractionLearner.respond

        def respond(self, x):  # class level: an instance attribute would enter the checkpoint
            if self is learner:
                seen.append(tuple(self.encode(x)))
            return real(self, x)

        monkeypatch.setattr(SpikingInteractionLearner, "respond", respond)
        for ep in eps:
            actor.port.reset_context()  # the key read's afferents: the port as it stood
            brain.read_part_d_episode(
                "ii.xor",
                [Turn(text, role, None) for text, role in ep],
                neuron_mask=[True] * len(learner.neurons),
                return_mask=[True] * len(actor.port.rows),
                return_neutered=False,
            )
        monkeypatch.undo()
        assert seen[0::2] == read["keys"]  # respond runs twice per read event, same features


def test_a_changed_feed_row_or_a_swapped_encoding_reads_stale():
    """A's reds (r1 point 2; encoding form A+B 02:26Z): the digests name every input of the key; the
    encoding is "rank.v0" with the class name, n_in, t_post and tau; an unknown class is refused (an
    encoding change inside the class is caught by the key-identity red)."""

    with _port_brain() as (brain, _):
        _, _, actor = _bind(brain, n=3)
        eps = _episodes("ii.xor")
        read = _keys(actor, eps)
        d = cc.diagnose_posed(
            actor.reader.learner, read["keys"], read["turns"], ["GOAL"] * len(eps)
        )
        d.log["digests"] = read["digests"]
        assert cc.posed_stale(d, _keys(actor, eps)["digests"]) == []
        row = list(actor.feed[0])
        actor.feed[0] = [v + 1.0 for v in row]
        try:
            assert cc.posed_stale(d, _keys(actor, eps)["digests"]) == ["feed"]
        finally:
            actor.feed[0] = row
        learner = actor.reader.learner
        t_post = learner.t_post
        learner.t_post = t_post + 1.0  # a code-shaping parameter moves -> STALE
        try:
            assert "encoding" in cc.posed_stale(d, _keys(actor, eps)["digests"])
        finally:
            learner.t_post = t_post

        class Other(SpikingInteractionLearner):  # a class the certificate does not know by name
            pass

        learner.__class__ = Other
        try:
            with pytest.raises(PosedRefused, match="no known encoding"):
                _keys(actor, eps)
        finally:
            learner.__class__ = SpikingInteractionLearner


def test_held_multi_turn_keys_are_byte_identical_after_a_silent_unit_joins():
    """r1 point 4 (both): a three-turn held problem's keys, with every driving unit, do not move
    when another problem's silent units join the population."""
    with _port_brain() as (brain, _):
        _, _, held = _bind(brain, n=3, problem_id="i.S0C0")
        eps = _episodes("i.S0C0")
        assert all(len(ep) == 3 for ep in eps)
        before = _keys(held, eps)
        _bind_b(brain, quiet=True)  # ii.twin's two units, input weights too small to cross
        after = _keys(held, eps)
        assert len(held.units) == 5
        assert after["keys"] == before["keys"]
        assert after["digests"]["units"] != before["digests"]["units"]  # the set did change


@pytest.mark.parametrize("n_ticks", [50])
def test_churn_the_fork_resets_to_base_across_live_ticks_and_afferents_move_per_episode(n_ticks):
    """B's churn measurement as a red (02:14Z): (a) a fork of the live reservoir, reset, has the
    same post-reset fingerprint after N live ticks (no adaptive state survives the reset), and the
    actor's own fork digest is unchanged; (d) the afferent digest does NOT survive a taught episode
    (the return port's queue fills), so a certificate is recomputed per decision, never reused."""
    with _port_brain() as (brain, _):
        _, _, actor = _bind(brain, n=3)
        eps = _episodes("ii.xor")
        r0 = _keys(actor, eps)
        f0 = reservoir_fork(brain.reservoir)
        f0.reset_carriers()
        f0.count = 0
        count = brain.reservoir.count
        for _ in range(n_ticks):
            brain.tick()
        assert brain.reservoir.count > count  # the live reservoir really ran
        f1 = reservoir_fork(brain.reservoir)
        f1.reset_carriers()
        f1.count = 0
        assert f1.fingerprint() == f0.fingerprint()
        r1 = _keys(actor, eps)
        assert r1["digests"] == r0["digests"]
        _teach(brain, actor)
        r2 = _keys(actor, eps)
        assert r2["digests"]["afferents"] != r0["digests"]["afferents"]
        assert {k for k in r0["digests"] if r0["digests"][k] != r2["digests"][k]} == {"afferents"}


def test_a_held_read_stamps_the_reset_afferent_digest_whatever_the_pending_queue():
    """A+B 02:29Z afferent recording: every held read clears the return context before it reads
    (HELD_AFFERENTS), so it records the digest of the EMPTY context even after a taught episode
    filled the queue, and the read leaves that queue as it found it."""
    with _port_brain() as (brain, _):
        _, _, actor = _bind(brain, n=3)
        turns = [[text, role, None] for text, role in _episodes("ii.xor")[0]]
        assert actor.last_held_afferents is None
        actor.read_held(turns)
        empty = afferent_digest(  # one empty arrival list per driving unit
            actor.port.context(actor.units, actor.clock, neutered=True)
        )
        assert all(
            not v for v in actor.port.context(actor.units, actor.clock, neutered=True).values()
        )
        assert actor.last_held_afferents == empty
        _teach(brain, actor)
        carrier = json.dumps(actor.state_dict(), sort_keys=True, default=repr)
        pending = actor.port.context(actor.units, actor.clock, neutered=actor.return_neutered)
        assert afferent_digest(pending) != empty  # the teaching episode really left afferents
        actor.read_held(turns)
        assert actor.last_held_afferents == empty
        assert afferent_digest(
            actor.port.context(actor.units, actor.clock, neutered=actor.return_neutered)
        ) == afferent_digest(pending)  # the read rolled its reset back
        # A's check 1: the stamp survives the rollback on purpose but is no part of the carrier,
        # so a restored actor equals its twin
        assert json.dumps(actor.state_dict(), sort_keys=True, default=repr) == carrier
        assert "last_held_afferents" not in carrier


def _cold_codes(monkeypatch, actor, eps):
    """The input code the COLD judged read (read_held: reset return context) computes, per item."""
    seen, learner = [], actor.reader.learner
    real = SpikingInteractionLearner.respond

    def respond(self, x):  # class level: an instance attribute would enter the checkpoint
        if self is learner:
            seen.append(tuple(self.encode(x)))
        return real(self, x)

    monkeypatch.setattr(SpikingInteractionLearner, "respond", respond)
    for ep in eps:
        actor.read_held([[text, role, None] for text, role in ep])
    monkeypatch.undo()
    return seen[0::2]  # respond runs twice per read event, same features


def test_as_built_a_taught_episodes_queue_does_not_move_the_key_off_the_cold_code(monkeypatch):
    """B's condition (1) (relay 03:11Z), as built: after a real taught episode the queued arrivals
    are a whole event old (dt >= ~257 steps), so the key read with them equals the cold code."""
    with _port_brain() as (brain, _):
        _, _, actor = _bind(brain, n=3)
        _teach(brain, actor)
        assert actor.port.pending  # the queue is really non-empty
        eps = _episodes("ii.xor")
        assert _cold_codes(monkeypatch, actor, eps) == _keys(actor, eps)["keys"]


@pytest.mark.xfail(
    strict=True,
    reason="ruling H (PR 48): posed_keys moves to empty arrivals only after the H fold merges into "
    "PR 23; until then it reads the carried queue (compute per decision)",
)
def test_under_h_the_key_equals_the_cold_reads_input_code_even_with_a_fresh_arrival(monkeypatch):
    """B's condition (1) at the H merge, prepared now. PLANTED (disclosed): a feed of 1.0 from every
    unit to every line, and one strong arrival queued at the actor's clock onto every unit, so a key
    read with the queue differs from the cold code; under H posed_keys reads empty arrivals like the
    judged read and the codes agree."""
    with _port_brain() as (brain, _):
        _, _, actor = _bind(brain, n=3)
        actor.feed = [[1.0] * len(row) for row in actor.feed]
        for k, row in enumerate(actor.port.rows):
            actor.port.weights[k] = 50.0 if row["sign"] > 0 else -50.0
            actor.port.pending.append((k, actor.clock + 0.5))
        eps = _episodes("ii.xor")
        assert _cold_codes(monkeypatch, actor, eps) == _keys(actor, eps)["keys"]
