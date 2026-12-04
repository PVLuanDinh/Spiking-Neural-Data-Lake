"""F1 (lanes/REMAINING-FIXES.md): the strict boot read shares repeated strings across events.

The value contract is unchanged (equal dicts, equal canonical bytes, identical receipt); what
changes is that N events hold one copy of each key and low-cardinality value instead of N.
RED: without the per-pass memo, `binlog.unpack_episode` makes fresh strings per record and the
`is` asserts fail.
"""

from snn_data_lake.substrate import home
from snn_data_lake.substrate.binlog import pack_episode


def _ev(seq):
    return {"kind": "turn", "event_id": f"1-{seq}", "session": "1", "seq": str(seq),
            "schema": "r2.v1", "valid": "1", "split": "train", "source": f"line {seq}"}  # fmt: skip


def test_strict_read_shares_strings_and_keeps_values():
    with home.throwaway_home():
        for seq in (1, 2, 3):
            home.save_episode(_ev(seq))
        loose = home.load_episodes(all_kinds=True)
        events, receipt = home.load_episodes(all_kinds=True, strict=True, return_receipt=True)
        _, receipt2 = home.load_episodes(all_kinds=True, strict=True, return_receipt=True)
    assert events == loose == [_ev(s) for s in (1, 2, 3)]
    assert [pack_episode(e) for e in events] == [pack_episode(e) for e in loose]
    assert receipt == receipt2
    a, b = events[0], events[2]
    assert all(type(v) is str for e in events for v in e.values())
    assert a["kind"] is b["kind"] and a["schema"] is b["schema"]  # shared values
    assert next(k for k in a if k == "source") is next(k for k in b if k == "source")  # shared keys
    assert a["seq"] is not b["seq"]  # per-event-unique slots are left alone (they differ anyway)
