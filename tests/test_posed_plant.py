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


# C0 to C2 (the sleep install's guard on a composite that computes) left with the install on
# 2027-01-02; their results stand in fixture-copy-invariant-plant-DESIGN-1210.md.
