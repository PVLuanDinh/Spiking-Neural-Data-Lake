"""Multi-problem posed port, build step 1 (design: multi-problem-port-design-1205.md on PR 30, confirmed
by reviewers A and B at b86631ef; build record specs/022-unified-brain-arc/evidence/
multi-problem-port-build-1205.md). R-SINGLE-IDENTICAL first: one problem, default wiring, the actor's
answers and full state are byte-identical to the single-actor build before the port existed. The
golden digest below was computed on PR 23 at ddbd7ebd (before any port code) by `_trace` itself."""

import hashlib
import json

from test_g9_posed_actor import _admit, _bind, _episode, _teach
from test_r2_replay_hydration import _private_brain

#: sha256 of `_trace` on PR 23 ddbd7ebd, the last commit with no port code (computed twice, equal;
#: cloud value: float formatting is platform-stable, but re-check it on Luan's machine before relying on it)
GOLDEN = "c4987487ccc64479ab7d570fa03dd216284910e8f5ad071126c20bec085418be"


def _trace():
    """Bind ii.xor (2 born units), teach twice, read once with learning off, admit one unit, teach
    again: every answer and the actor's full state_dict after each step, as one canonical string."""
    from snn_data_lake.readout.taught_problems import Turn

    out = []
    with _private_brain() as (brain, _):
        ledger, _factory, actor = _bind(brain)

        def snap(tag, answer=None):
            out.append([tag, answer, actor.state_dict()])

        snap("bind")
        snap("teach1", _teach(brain, actor))
        snap("teach2", _teach(brain, actor))
        episode = tuple(Turn(t.text, t.role, None) for t in _episode())
        answer = brain.read_part_d_episode(
            actor.factory["problem_id"],
            episode,
            neuron_mask=[False] * len(actor.reader.learner.neurons),
            return_mask=[False] * len(actor.port.rows),
            return_neutered=False,
        )
        snap("read", answer)
        _admit(brain, ledger, actor)
        actor = brain._g9_actors[actor.factory["problem_id"]]
        snap("admit")
        snap("teach3", _teach(brain, actor))
    return json.dumps(out, sort_keys=True, default=repr)


def test_r_single_identical_one_problem_default_wiring():
    digest = hashlib.sha256(_trace().encode()).hexdigest()
    assert GOLDEN is not None and digest == GOLDEN, digest
