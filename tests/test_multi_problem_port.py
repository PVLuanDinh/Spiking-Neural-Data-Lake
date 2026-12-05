"""Multi-problem posed port, build step 1 (design: multi-problem-port-design-1205.md on PR 30,
confirmed by reviewers A and B at b86631ef; build record multi-problem-port-build-1205.md).
R-SINGLE-IDENTICAL first: one problem, default wiring, the actor's answers and full state are
byte-identical to the single-actor build before the port existed. The golden digest below was
computed on PR 23 at ddbd7ebd (before any port code) by `_trace` itself."""

import hashlib
import json

from test_g9_posed_actor import _admit, _bind, _episode, _teach
from test_r2_replay_hydration import _private_brain

#: sha256 of `_trace` (source receipts dropped), recorded 2026-12-05 on 7d25db27 (after the PR 48
#: merge, before any port code); equal on 71b99aeb, so the retire fix changed nothing on this path
#: (merge invariance is NOT shown: both commits sit on merge cb5c50db). The first golden
#: (c4987487...) hashed source receipts and went red on the retire fix alone.
#: A cloud value: re-check it on Luan's machine before relying on it there.
GOLDEN = "30ebdfec041cde8d71e58c29b7e0fd64501ebadd91ac2252d5ceb9672f4969f0"


def _no_receipt(value):
    """Drop every ``source_receipt`` (a hash of the source files): the red pins behaviour and
    state, and must not turn red on a source edit that changes neither."""
    if isinstance(value, dict):
        return {k: _no_receipt(v) for k, v in value.items() if k != "source_receipt"}
    if isinstance(value, (list, tuple)):
        return [_no_receipt(v) for v in value]
    return value


def _trace():
    """Bind ii.xor (2 born units), teach twice, read once with learning off, admit one unit, teach
    again: every answer and the actor's full state_dict after each step, as one canonical string."""
    from snn_data_lake.readout.taught_problems import Turn

    out = []
    with _private_brain() as (brain, _):
        ledger, _factory, actor = _bind(brain)

        def snap(tag, answer=None):
            out.append([tag, answer, _no_receipt(actor.state_dict())])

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
