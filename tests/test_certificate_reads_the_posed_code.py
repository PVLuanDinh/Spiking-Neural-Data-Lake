"""Gate 10 hazard red (A+B DECIDED 2026-12-06 01:40Z, form T/X): with another problem's units on the
multi-problem port, the certificate must read the code the posed read uses. Today it does not:
CanonicalGrowthAdapter is bound to the Brain's chat learner (growth_loop.py `for_brain`,
`cls(owner.brain._ixn, ...)`) and certifies its keys over the chat context's units
(`_chat_context`, = the operated actor's own SEGMENT, posed_problem.actor_context), while the
posed read runs the actor's OWN Part D learner (OwnedPartDReader.learner, over the actor's pool
fork) with EVERY population unit driving it. The two reads live in different code spaces (52
text-feature lines vs pool lines), so the red asserts the structural equality the keys need: the
certified learner IS the posed reader's learner, and the certified units ARE the units that drive
the posed read. STRICT xfail until the owed design row lands (owner: G3 runners thread, PR 23;
dated 2026-12-06, expires 2026-12-31, then re-panelled)."""

import pytest
from test_multi_problem_port_2b import _port_brain
from test_multi_problem_port_2di import _two


def _certified(brain):
    """What CanonicalGrowthAdapter.diagnose would read on this Brain, by its own lines: the chat
    learner and the units of its own context (growth_loop.py, CanonicalGrowthAdapter.diagnose)."""
    from snn_data_lake.readout.posed_problem import _chat_context

    learner = brain.brain._ixn
    units = () if learner._g9_context is None else _chat_context(learner)[1]
    return learner, {u.unit_id for u in units}


@pytest.mark.xfail(
    strict=True,
    reason="gate 10 owed (expires 2026-12-31): the certificate reads the chat learner and the "
    "operated actor's own segment, not the posed reader with every unit that drives it",
)
def test_with_another_problems_units_the_certificate_reads_the_posed_code():
    with _port_brain() as (brain, _):
        _, xor, twin = _two(brain)
        assert len(brain._g9_actors) == 2  # another problem's units are on the port
        for actor in (xor, twin):
            driving = {u.unit_id for u in actor.units}  # every unit drives every read (2d-i)
            assert len(driving) > len(actor.segment_ids())  # other problems' units drive it
            learner, certified = _certified(brain)
            assert learner is actor.reader.learner
            assert certified == driving
