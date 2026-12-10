"""Copy-invariant fixture plant (DESIGN specs/022-unified-brain-arc/evidence/
fixture-copy-invariant-plant-DESIGN-1210.md; reds tests/test_posed_plant.py). Test code only.

The plant is keyed on the problem id of the PosedActor whose call is running, set by wrapping
`PosedActor.read_held` and `PosedActor.effect`, so every actor object with that id (live, staged,
codec copy, restored) answers the same planted label."""

import contextlib
import contextvars

_PID = contextvars.ContextVar("posed_plant_pid", default=None)
LABEL = (  # design sec 8 (A + B 2026-12-10): the label every guard result on this helper carries
    "fixture plants by problem id: ii.xor's own held reads cannot move (planted); the plant "
    "applies "
    "to answers; weight and key reads see xor's real learner; ii.twin's answers are learned"
)
unscoped = 0  # respond calls with no actor in the context while `planted` is active (r1 sec 6.1)


def current():
    return _PID.get()


def _capture(learner, label):
    cap = learner.__dict__.get("_g9_capture")
    if cap is not None:
        cap.append([1.0 if c == label else 0.0 for c in learner.responses])


def scoped(real):
    """`real` run with the calling actor's problem id as the context; restored on any exit."""

    def call(self, *args, **kw):
        token = _PID.set(self.factory["problem_id"])
        try:
            return real(self, *args, **kw)
        finally:
            _PID.reset(token)

    return call


@contextlib.contextmanager
def _patched(answer, *, strict):
    """`answer(learner)` -> planted label or None (read for real). `strict`: a respond with no actor
    in the context raises (fail closed, A 12-10 (1))."""
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner as SIL
    from snn_data_lake.readout.posed_problem import PosedActor

    real_respond, real_read, real_effect = SIL.respond, PosedActor.read_held, PosedActor.effect

    def respond(self, features):
        global unscoped
        if strict and _PID.get() is None:
            unscoped += 1
            raise RuntimeError("PLANT_NO_CONTEXT: respond outside any actor call under the plant")
        label = answer(self)
        if label is None:
            return real_respond(self, features)
        _capture(self, label)
        return label

    SIL.respond = respond
    PosedActor.read_held, PosedActor.effect = scoped(real_read), scoped(real_effect)
    try:
        yield
    finally:
        SIL.respond = real_respond
        PosedActor.read_held, PosedActor.effect = real_read, real_effect


def planted(plant):
    """Every actor whose problem id is in `plant` answers `plant[pid]` (the dict may change while
    active)."""
    return _patched(lambda learner: plant.get(_PID.get()), strict=True)


def identity_planted(brain, plant):
    """The OLD plant, keyed on the live learner object: the mutant the reds must catch."""

    def answer(learner):
        for pid, label in plant.items():
            if learner is brain._g9_actors[pid].reader.learner:
                return label
        return None

    return _patched(answer, strict=False)
