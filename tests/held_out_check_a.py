"""CHECK A for held_out.v1 (A+B 08:16Z), cloud, no seeds: on the build with the src digest row,
(1) replay the SPENT run 50166 i.S0C1 with tests/alpha_retention_port.py unchanged: its row must be
byte-identical to the stored line in the read-once evidence; (2) replay it again with held_out.v1
records for Q and both parts taken before and after phase 2 (P's join and teaching), beside the old
population held_digest. Report-only.

Usage: PYTHONPATH=src:tests python tests/held_out_check_a.py STORED_JSONL OUT.json
"""

import json
import pathlib
import sys

import alpha_retention_port as drv

JOB = (50166, "i.S0C1")


PLANTED = "planted part (fixture): drives = indicator of the planted answer, not a real read"


def _tolerate_planted():
    """The driver's plant answers the xor reader's `respond` without `_argmax_label`, so the capture
    seam sees no drives and held_out.v1 refuses (fail-closed, kept in src). For this check only,
    a planted reader's items carry an indicator vector of its planted answer, labelled."""
    from snn_data_lake.readout import posed_problem as pp

    real = pp.PosedActor.held_output
    used = []

    def held_output(self, episodes, parts_list=None):
        try:
            return real(self, episodes, parts_list)
        except pp.PosedRefused as exc:
            if "produced no drives" not in str(exc):
                raise
            used.append(self.factory["problem_id"])
            labels = list(self.reader.learner.responses)
            items = []
            for k, turns in enumerate(episodes):
                ans = self.read_held(turns, parts=None if parts_list is None else parts_list[k])
                items.append([ans, [float(lab == ans).hex() for lab in labels]])
            return items

    pp.PosedActor.held_output = held_output
    return used


def main(stored, out):
    planted_used = _tolerate_planted()
    lines = {
        (json.loads(x)["seed"], json.loads(x)["P"]): x
        for x in pathlib.Path(stored).read_text().splitlines()
        if x.strip()
    }
    again = json.dumps(drv.one_run(JOB), sort_keys=True, default=repr)
    byte_identical = again == lines[JOB]

    real = drv._digests
    pids = (*drv.base.PARTS, drv.base.Q)

    def digests(home, q):
        d = real(home, q)
        d["held_out"] = {p: home.brain.held_output_record(p) for p in pids}
        d["held_digest_old"] = {p: home.brain._g9_actors[p].held_digest() for p in pids}
        return d

    drv._digests = digests
    try:
        r = drv.one_run(JOB)
    finally:
        drv._digests = real
    b, a = r["digests"]["before"], r["digests"]["after"]
    doc = {
        "job": list(JOB),
        "replay_byte_identical": byte_identical,
        "p_bind": r.get("p_bind") or r.get("p_bind_refused"),
        "held_out_unchanged": {p: b["held_out"][p] == a["held_out"][p] for p in pids},
        "held_out_digest": {p: a["held_out"][p]["digest"] for p in pids},
        "held_out_key": a["held_out"][pids[0]]["key"],
        "held_digest_old_moved": {
            p: b["held_digest_old"][p] != a["held_digest_old"][p] for p in pids
        },
        "verdict_as_driver": r.get("verdict"),
        "planted_indicator_used_for": sorted(set(planted_used)),
        "planted_label": PLANTED,
    }
    pathlib.Path(out).write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(json.dumps(doc))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
