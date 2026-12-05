# ruff: noqa: E501
"""GAP4 build step 11, MEASURE FIRST (r21-FROZEN 3.3a item 12; reviewers A and B, 2026-12-05 18:37Z):
a READ-ONLY count of what the percept transition fold refuses on a real lake, so the home of the
restart-surviving count C is chosen on what the lake holds, not on a fixture.

Run it on a COPY of the lake file (it opens the file it is given for reading and writes nothing; a copy
keeps every handle off the live file):

    python gap4_step11_refusal_count_1205.py PATH/TO/COPY/OF/brain_lake.bin

It prints one JSON object and nothing else:
  events          eligible learner events by kind, as the shared reader gives them (compatibility
                  mode: the same schema and identity rules as the boot pass, without its receipt)
  scan_refusals   events the shared reader refused, by reason (these never reach the fold)
  fold            the fold run twice, because `stale_proto` depends on what the booting process holds
                  (hydrate_transitions' n_units and current_session), which a file read cannot know:
                    strict   no proof from the booting process (n_units None): the MOST refusals
                    lenient  the booting process proves every prototype of the last session
                             (n_units very large): the FEWEST refusals
                  each with: refusals by reason, total pairs admitted, percept events seen
  sessions        how many sessions hold a percept event

Reading: both folds refusing nothing = the fold total can be the home of C on this lake. Any refusal in
`lenient` = it cannot (one refusal anywhere makes the count unreadable), and the scope goes back to the
reviewers. A refusal only in `strict` = it depends on the boot's own proof; reported as such.
No seed, no model, no learning, no write."""

import json
import sys
from collections import Counter

from snn_data_lake.growth.neurogenesis_engine import hydrate_transitions
from snn_data_lake.substrate.learner_events import KIND_SPECS, scan_learner_events


def main(argv):
    (path,) = argv
    events, scan_refusals, next_session = scan_learner_events(tuple(KIND_SPECS), path=path)
    percepts = [e for e in events if e.get("kind") == "percept"]
    out = {
        "events": dict(Counter(e.get("kind") for e in events)),
        "scan_refusals": scan_refusals,
        "next_session": next_session,
        "sessions": len({e["session"] for e in percepts}),
        "fold": {},
    }
    for name, n_units in (("strict", None), ("lenient", 10**9)):
        fold = hydrate_transitions(
            events,
            width=None,
            n_units=n_units,
            buffer_cap=10**9,
            current_session=None if n_units is None else int(next_session),
        )
        out["fold"][name] = {
            "refusals": fold["refusals"],
            "total_pairs": len(fold["x"]),
            "percept_events": len(percepts),
        }
    print(json.dumps(out, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[1:])
