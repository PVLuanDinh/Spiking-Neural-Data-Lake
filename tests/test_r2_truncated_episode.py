"""F29 (lanes/REMAINING-FIXES.md): a truncated episode payload is REFUSED by the strict boot read,
with a cause in the receipt, instead of raising out of it (P4b: a restart is not amnesia).

`binlog.unpack_episode` raises `struct.error` on a payload cut short; the strict pass used to catch
only TypeError/ValueError/IndexError/OverflowError/UnicodeError, so one such record made every later
boot raise. RED: drop `struct.error` from `home._strict_record`'s except list and this test raises.
"""

import json

from snn_data_lake.substrate import home
from snn_data_lake.substrate.learner_events import KIND_SPECS, scan_learner_events


def test_truncated_last_episode_is_refused_not_raised():
    with home.throwaway_home():
        home.save_episode({"kind": "visit", "who": "x", "session": "1"})
        home._log().append(home._T_EPISODE + b"\x02\x00")  # slot count 2, then nothing
        events = []
        proof = home.strict_episode_pass(lambda row, ep: ep is not None and events.append(ep))
        _, _, _, scan_receipt = scan_learner_events(
            tuple(KIND_SPECS), strict=True, return_receipt=True
        )
    assert events == [{"kind": "visit", "who": "x", "session": "1"}]
    assert proof["rows_count"] == 2
    last = proof["refused_rows"][-1]
    assert last["reason"] == "episode_decode_refused"
    assert last["cause"].startswith("error: ")  # struct.error's type name
    assert proof["critical_ordinals"] == [last["ordinal"]]
    assert proof["complete"] is False
    assert json.loads(scan_receipt)["complete"] is False  # refused, so R2 does not rearm
