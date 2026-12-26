"""Reviewer C, PR 179: the arm and its action table (q) when only one of the two cannot be built."""

import pytest

_WRITE = r"""
import json, math, os, sys
os.environ["NORD_HOME"] = sys.argv[1]
from snn_data_lake.engine.brain import PROTOTYPES_STATE, make_brain
from snn_data_lake.substrate.home import load_state
b = make_brain(seed=7, persist=True)
arm = b.brain.arm
n = 0
while (not arm.learner.n_units or not arm.q) and n < 400:
    b.tick(); n += 1
b._r2_proto_flushed = 0
ok1 = b._flush_prototypes()
counted = b._r2_proto_flushed
first = load_state(PROTOTYPES_STATE)
q_rows = {str(u): dict(r) for u, r in arm.q.items()}
arm.learner.prototypes[0][0] += 0.125
b._r2_proto_flushed = -1  # must move only when the arm record is written
for v in (0.9, 0.1, 0.5):
    b._affect_int.observe(v, 1.0 - v)  # another store moves, so a record is written
def boom():
    raise RuntimeError("planted")
if sys.argv[2] == "arm":
    arm.learner.state_dict = boom
else:
    arm.q_state_dict = boom
ok2 = b._flush_prototypes(); b._flush_prototypes()
second = load_state(PROTOTYPES_STATE)
print("PAIR " + json.dumps({"ok": [ok1, ok2], "first": first, "second": second, "q": q_rows,
      "counted": counted, "count2": b._r2_proto_flushed, "note": b._prototypes_restore_note}))
"""
_READ = r"""
import json, os, sys
os.environ["NORD_HOME"] = sys.argv[1]
from snn_data_lake.engine.brain import make_brain
b = make_brain(seed=7, persist=True)
print("BACK " + json.dumps({"arm": b.brain.arm.learner.n_units, "note": b._prototypes_restore_note,
      "q": {str(u): dict(r) for u, r in b.brain.arm.q.items()}}))
"""


@pytest.mark.pool
@pytest.mark.slow
@pytest.mark.parametrize("which", ["arm", "q"])
def test_a_fault_in_one_of_the_pair_loses_neither_at_the_next_boot(which):
    pytest.importorskip("torch")
    from test_p4b_restart_restore import _home, _run

    home = _home("pair" + which)
    got = _run(_WRITE, home, "PAIR", which)
    first, second = got["first"], got["second"]
    assert got["counted"] > 0
    assert second["arm"] == first["arm"] and second["q"] == first["q"], "the pair was parted"
    assert second["affect"] != first["affect"], "nothing was written -- vacuous"
    assert got["count2"] == -1, "counted as saved, but the arm record was not written"
    assert got["note"].count("flush fault") == 1, got["note"]
    back = _run(_READ, home, "BACK")
    assert back["note"].startswith("held at the last flush: "), back["note"]
    assert back["arm"] and back["q"] == got["q"], back
