"""COPY-INVARIANT FIXTURE PLANT (owed row, posed-sleep-install-DESIGN-1207.md sec 15 A (2); DESIGN
specs/022-unified-brain-arc/evidence/fixture-copy-invariant-plant-DESIGN-1210.md r0). Reds written
before the helper (own commit). Test code only.

API pinned here (the build follows it):
- `posed_plant.planted(plant)`: a context manager. `plant` is a dict problem id -> label (the caller
  may change it while active). Inside it, every PosedActor whose `factory["problem_id"]` is planted
  answers the planted label from `SpikingInteractionLearner.respond`, whatever object it is (live,
  staged, codec copy, restored); when the learner carries `_g9_capture`, the indicator drives of the
  planted label are appended. Every other actor reads unchanged.
- `posed_plant.identity_planted(brain, plant)`: the OLD plant (keyed on the live learner object),
  kept only as the mutant these reds must catch."""

import copy

import pytest
from test_g10_composite_port import Q, _bind_q, _quiet_parts
from test_multi_problem_port_2b import _port_brain
from test_multi_problem_port_2di import _teach

XOR, TWIN = "ii.xor", "ii.twin"


def _solved_port(brain):
    a, _b = _quiet_parts(brain)
    _teach(brain, a)
    _bind_q(brain, w_target=0.9)
    for pid in (XOR, TWIN, Q):
        brain._g9_apply_source({"op": "solved", "problem_id": pid})


def _digests(brain, actors=None):
    return {p: brain.held_output_record(p, actors)["digest"] for p in brain._g9_actors}


def test_p1_a_codec_copy_of_a_planted_actor_reads_the_plant():
    """P1: under `planted`, codec copies (`_g9_copy_slice`) of the slice read held_out byte-equal to
    the live actors, one at a time and all together, and the plant really moved xor (its digest
    differs from the unplanted read). Under the old identity plant the copies differ (mutant)."""
    import posed_plant

    with _port_brain() as (brain, _):
        _solved_port(brain)
        bare = _digests(brain)
        with posed_plant.planted({XOR: "GREET"}):
            live = _digests(brain)
            assert live[XOR] != bare[XOR]  # the plant is real
            copies, _ = brain._g9_copy_slice(brain._g9_slice_pids(Q))
            assert _digests(brain, {**brain._g9_actors, **copies}) == live
            for one in copies:
                assert _digests(brain, {**brain._g9_actors, one: copies[one]}) == live
        with posed_plant.identity_planted(brain, {XOR: "GREET"}):
            live = _digests(brain)
            copies, _ = brain._g9_copy_slice(brain._g9_slice_pids(Q))
            assert _digests(brain, {**brain._g9_actors, **copies}) != live  # the mutant is caught


def test_p2_a_restored_actor_outside_the_registry_reads_the_plant():
    """P2: a fresh `PosedActor.restore` of xor's deep-copied state, never placed in a registry,
    answers the planted label on every held item."""
    import posed_plant

    from snn_data_lake.readout.posed_problem import PosedActor

    with _port_brain() as (brain, _):
        _solved_port(brain)
        live = brain._g9_actors[XOR]
        with posed_plant.planted({XOR: "GREET"}):
            want = brain.held_output_record(XOR)["digest"]
            pop = brain._g9_population
            copy_ = PosedActor.restore(
                copy.deepcopy(live.state_dict()),
                brain._g9_birth_records(),
                brain._reservoir_of,
                accept_code_change=brain._g9_accept_code_change,
                population=(
                    None if pop is None else type(pop).from_state(copy.deepcopy(pop.state()))
                ),
            )
            assert copy_ is not live and copy_.reader.learner is not live.reader.learner
            assert brain.held_output_record(XOR, {**brain._g9_actors, XOR: copy_})["digest"] == want


def test_p3_unplanted_actors_read_byte_equal_with_the_helper_on_or_off():
    """P3: twin and the composite (unplanted) read byte-equal with the helper active on an empty
    plant; with xor planted, twin still reads byte-equal (only xor and its dependents move)."""
    import posed_plant

    with _port_brain() as (brain, _):
        _solved_port(brain)
        bare = _digests(brain)
        with posed_plant.planted({}):
            assert _digests(brain) == bare
        with posed_plant.planted({XOR: "GREET"}):
            assert _digests(brain)[TWIN] == bare[TWIN]


def test_p4_the_context_nests_and_restores():
    """P4: the context pid is restored after every wrapped call, also when the call raises, and the
    patches are gone after the helper exits (respond, read_held and effect are the originals)."""
    import posed_plant

    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner as SIL
    from snn_data_lake.readout.posed_problem import PosedActor

    before = (SIL.respond, PosedActor.read_held, PosedActor.effect)
    with _port_brain() as (brain, _):
        _solved_port(brain)
        with posed_plant.planted({XOR: "GREET"}):
            assert posed_plant.current() is None
            brain.held_output_record(Q)
            assert posed_plant.current() is None
            with pytest.raises(TypeError):
                brain._g9_actors[XOR].read_held()  # missing turns: raises inside the wrapper
            assert posed_plant.current() is None
    assert (SIL.respond, PosedActor.read_held, PosedActor.effect) == before


def test_p5_respond_outside_any_actor_call_raises_while_the_helper_is_active():
    """P5 (A 1, B MEDIUM): with the helper active, `respond` called with no problem id in the
    context raises PLANT_NO_CONTEXT, and `unscoped` counts the call."""
    import posed_plant

    with _port_brain() as (brain, _):
        _solved_port(brain)
        learner = brain._g9_actors[TWIN].reader.learner
        with posed_plant.planted({XOR: "GREET"}):
            n = posed_plant.unscoped
            with pytest.raises(RuntimeError, match="PLANT_NO_CONTEXT"):
                learner.respond([0.0] * learner.n_in)
            assert posed_plant.unscoped == n + 1


def test_p6_an_exception_in_a_nested_part_read_restores_the_outer_id():
    """P6 (B LOW): the wrapper restores the composite's id when a nested part call raises."""
    import posed_plant

    class Stand:
        def __init__(self, pid, inner=None):
            self.factory, self.inner = {"problem_id": pid}, inner

    seen = []

    def call(self):
        if self.inner is None:
            raise ValueError("part read failed")
        try:
            wrapped(self.inner)
        except ValueError:
            seen.append(posed_plant.current())

    wrapped = posed_plant.scoped(call)
    wrapped(Stand("c1d", Stand("ii.xor")))
    assert seen == ["c1d"] and posed_plant.current() is None


# ---- C0-C2: the guard on a composite that computes (design r1 sec 6.4) -----------------------
def _alpha_home(brain, *, with_q=True):
    """Private brain: xor bound (planted), twin a capped unsolved label_margin_v1 reader, Q = c1d
    with the (c) learned-vote factory taught 40 epochs over the 4 combos with both parts planted per
    combo; afterwards only xor stays planted (GOAL). Returns (home, plant)."""
    import random
    import zlib

    import alpha_learnability as base
    import alpha_learned_vote  # noqa: F401  installs the (c) q_factory on alpha_path_learnability
    import alpha_path_learnability as apl
    import posed_plant
    from test_g9_posed_actor import _bind
    from test_posed_sleep_install import _bind_capped

    from snn_data_lake.readout.taught_problems import PROBLEMS

    class Home(apl.Home):
        def __init__(self):
            self.brain, self.plant = brain, {}
            _bind(brain, problem_id=XOR, first=0, origin="constructed")
            _bind_capped(brain, key=False, first=10)
            self.labels = tuple(brain.brain._ixn.responses)
            if with_q:
                f = apl.q_factory(self.labels, 0, base.STARTS["S-high"], "plain")
                brain.bind_part_d_reader(f)
                self.q = brain._g9_actors[base.Q]
                self.q_ep = next(iter(PROBLEMS[base.Q].teach_epochs(0, 1)))[0]
            self.part_eps = {
                pid: next(iter(PROBLEMS[pid].teach_epochs(0, 1)))[0] for pid in base.PARTS
            }

    home = Home()
    with posed_plant.planted(home.plant):
        if with_q:
            for epoch in range(base.EPOCHS):
                rng = random.Random(zlib.crc32(f"0:alpha-order:{epoch}".encode()))
                for a, b in rng.sample(base.COMBOS, len(base.COMBOS)):
                    home.teach(a, b)
            right = [home.read(a, b) for a, b in base.COMBOS]
            assert right == [base.and_label(a, b) for a, b in base.COMBOS]  # Q right x4 (real)
    home.plant.pop(TWIN, None)
    home.plant[XOR] = "GOAL"
    return home, home.plant


def _answers(brain, pid):
    return [a for a, _ in brain.held_output_record(pid)["items"]]


def test_c0_without_the_composite_the_same_twin_install_goes_through():
    """C0 control: Q absent, the same capped twin installs (row returned)."""
    import posed_plant
    from test_r2_replay_hydration import _private_brain

    with _private_brain() as (brain, _):
        _home, plant = _alpha_home(brain, with_q=False)
        with posed_plant.planted(plant):
            assert _answers(brain, TWIN) == ["GOAL"] * 4
            row = brain.consolidate_posed(TWIN, night=1)
            assert row is not None and row["op"] == "consolidate"
            assert _answers(brain, TWIN) != ["GOAL"] * 4


def test_c1_an_install_that_moves_a_computing_composite_is_refused_naming_it():
    """C1: guard on -> CONSOLIDATE_GUARD_OTHERS naming exactly ['c1d']; twin's weights, the source
    journal and c1d's held_out unchanged; no unscoped respond. Mutant (both guards off): the install
    goes through, twin's held answers change and c1d's held_out moves with at least one ANSWER
    changed."""
    import posed_plant
    from test_multi_problem_port_2b import _sources
    from test_posed_sleep_install import _unchanged, _w
    from test_r2_replay_hydration import _private_brain

    from snn_data_lake.engine import brain as bm
    from snn_data_lake.readout.posed_problem import PosedRefused

    with _private_brain() as (brain, _):
        _home, plant = _alpha_home(brain)
        with posed_plant.planted(plant):
            n0 = posed_plant.unscoped
            assert _answers(brain, TWIN) == ["GOAL"] * 4
            before = brain.held_output_record(Q)
            w, n = _w(brain._g9_actors[TWIN]), len(_sources())
            with pytest.raises(PosedRefused, match=r"CONSOLIDATE_GUARD_OTHERS: .*\['c1d'\]$"):
                brain.consolidate_posed(TWIN, night=1)
            _unchanged(brain, TWIN, w, n)
            assert brain.held_output_record(Q) == before
            assert posed_plant.unscoped == n0
            # mutant: both guards blind (others read as before, probes as before)
            real_hor, real_probe = bm.Brain.held_output_record, bm.Brain._g9_composite_probe
            live = {}

            def hor(self, p, actors=None):
                r = real_hor(self, p, actors)
                if actors is None:
                    live[p] = r
                return live[p] if actors is not None and p != TWIN and p in live else r

            probes = {}

            def probe(self, q, copies):
                return probes.setdefault(q, real_probe(self, q, {}))

            bm.Brain.held_output_record, bm.Brain._g9_composite_probe = hor, probe
            try:
                assert brain.consolidate_posed(TWIN, night=2) is not None  # night 1 spent
            finally:
                bm.Brain.held_output_record, bm.Brain._g9_composite_probe = real_hor, real_probe
            assert _answers(brain, TWIN) != ["GOAL"] * 4
            after = brain.held_output_record(Q)
            assert after["digest"] != before["digest"]
            assert [x for x, _ in after["items"]] != [x for x, _ in before["items"]]


@pytest.mark.parametrize("cut", ["A1_out_and_feed", "A2_out_only", "A3_feed_only"])
def test_c2_with_the_unit_silenced_the_install_does_not_move_the_composite(cut):
    """C2 (teeth for "computes"): Q's unit silenced in the live Q (A1 = out and its feed into the
    reader zeroed), guards on: the twin install goes through and c1d's held_out is unchanged. A2 and
    A3 are report cases: they print whether the install went through (asserted only for A1)."""
    from dataclasses import replace

    import posed_plant
    from test_r2_replay_hydration import _private_brain

    from snn_data_lake.readout.posed_problem import PosedRefused

    with _private_brain() as (brain, _):
        _home, plant = _alpha_home(brain)
        q = brain._g9_actors[Q]
        zero_out = tuple(replace(u, out=type(u.out)([0.0] * len(u.out))) for u in q.units)
        zero_feed = [[0.0] * len(r) for r in q.feed]
        if cut != "A3_feed_only":
            q.units = zero_out
        if cut != "A2_out_only":
            q.feed = zero_feed
        with posed_plant.planted(plant):
            before = brain.held_output_record(Q)["digest"]
            try:
                brain.consolidate_posed(TWIN, night=1)
                outcome = "installed"
            except PosedRefused as e:
                outcome = str(e)
            print(f"C2 {cut}: {outcome}")
            if cut == "A1_out_and_feed":
                assert outcome == "installed"
                assert brain.held_output_record(Q)["digest"] == before
