"""Strict receipt census (reviewers A+B, 2026-12-06): every record pass 1 walks is counted in
exactly one bucket, so "excluded by design" is a number, not a reading of the code.

- A learner event that lost only its `kind` is NOT autobiographical: its schema slot still marks
  it a learner event, so it is refused `unbound_kind`. With its schema gone too it carries no
  learner marker and lands in `autobiographical_count` (RED: count it anywhere but crow-None).
- classified + autobiographical + foreign + decode-refused == rows_count (RED: drop any increment).
"""

import json

from snn_data_lake.substrate import home
from snn_data_lake.substrate.learner_events import KIND_SPECS, scan_learner_events


def _turn(seq, **kw):
    e = {"kind": "turn", "event_id": f"1-{seq}", "stream": "chat", "session": "1", "seq": str(seq),
         "schema": "r2.v1", "valid": "1", "split": "train", "source": f"hello {seq % 3}",
         "target": "GREET", "provenance": "self", "encoder": "text_features n_in=52"}  # fmt: skip
    e.update(kw)
    return e


def _receipt():
    _, _, _, receipt = scan_learner_events(tuple(KIND_SPECS), strict=True, return_receipt=True)
    return json.loads(receipt)


def test_every_walked_record_lands_in_exactly_one_bucket():
    with home.throwaway_home():
        for seq in (1, 2):
            home.save_episode(_turn(seq))
        auto = {"who": "self", "what": "ENGAGE", "where": "6", "when": "0", "affect": "boredom"}
        home.save_episode(auto)
        no_kind = _turn(3)
        del no_kind["kind"]
        home.save_episode(no_kind)  # schema kept: still a learner event
        bare = _turn(4)
        del bare["kind"], bare["schema"]
        home.save_episode(bare)  # no learner marker left
        home._log().append(b"\x7fforeign")
        home._log().append(home._T_EPISODE + b"\x02")  # truncated: decode refused
        r = _receipt()
    assert r["autobiographical_count"] == 2, r["autobiographical_count"]
    assert r["foreign_count"] == 1
    assert len(r["refused_rows"]) == 1
    assert [row["reason"] for row in r["refused_classified_rows"]] == ["unbound_kind"]
    assert r["classified_count"] == 3  # two eligible turns + the kind-less learner event
    total = (
        r["classified_count"]
        + r["autobiographical_count"]
        + r["foreign_count"]
        + len(r["refused_rows"])
    )
    assert total == r["rows_count"] == 7
