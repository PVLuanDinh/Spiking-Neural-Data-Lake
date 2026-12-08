"""G10 alpha (a) FREE CHECK (A+B 2026-12-07 04:58Z, step 0): report-only, no new seeds.

On the dev fixture (non-port Brain; parts planted and marked solved; Q = (c)'s plain S-high run on
spent seed 50150 replayed to epoch 40), record every field Q's cold held read touches, then bind and
teach P = i.S0C0 and P' = i.S0C1 40 epochs each (own populations, shared pool, no admission), then
record again. Fields: Q's reader state mark (learner weights, solved stamp, port weights),
unit rows,
feed, the post-reset fork fingerprint of THE reservoir and the LIVE reservoir's full continuation
fingerprint (carriers, every KernelState array incl. thresholds/adaptive state, params, live edges),
pool size, Q's reader snapshot, the parts' held digests, and the cold read's reader inputs
(reader drives, grown term, answer) on all 4 combos.

Usage: PYTHONPATH=src:tests python tests/alpha_retention_free_check.py OUT.json
"""

import json
import pathlib
import random
import sys
import zlib

import alpha_learnability as base
import alpha_learned_vote  # noqa: F401  (installs (c)'s q_factory)
import alpha_path_learnability as apl

SEED, P_IDS, E2 = 50150, ("i.S0C0", "i.S0C1"), 40


def body(make, log):
    from test_g9_posed_actor import _bind

    from snn_data_lake.readout.posed_problem import reservoir_fork, unit_rows
    from snn_data_lake.readout.taught_problems import PROBLEMS

    home = make(SEED, "S-high", "plain")
    brain, q = home.brain, home.q
    for pid in base.PARTS:
        brain._g9_apply_source({"op": "solved", "problem_id": pid})
    for epoch in range(base.EPOCHS):
        order = random.Random(zlib.crc32(f"{SEED}:alpha-order:{epoch}".encode())).sample(
            base.COMBOS, len(base.COMBOS)
        )
        for a, b in order:
            home.teach(a, b)

    def fields():
        live = q.reader.reservoir_of()
        fork = reservoir_fork(live)
        fork.reset_carriers()
        fork.count = 0
        n = len(log)
        reads = [home.read(a, b) for a, b in base.COMBOS]
        evs = log[n:]
        return {
            "q_state_mark": json.dumps(q.reader.state_mark(), sort_keys=True, default=repr),
            "q_unit_rows": json.dumps(unit_rows(q.units), sort_keys=True),
            "q_feed": json.dumps(q.feed),
            "pool_reset_fork_fingerprint": fork.fingerprint(),
            "pool_live_fingerprint": live.fingerprint(),
            "pool_n": live.n,
            "q_reader_snapshot": json.dumps(q.reader.learner._snapshot(), sort_keys=True),
            "parts_held": [brain._g9_actors[p].held_digest() for p in base.PARTS],
            "q_held_digest": q.held_digest(),
            "cold_read_answers": reads,
            "cold_read_reader_drives": json.dumps([ev["reader_drives"] for ev in evs]),
            "cold_read_grown_terms": json.dumps([ev["grown_calls"] for ev in evs]),
        }

    before = fields()
    taught = {}
    for k, pid in enumerate(P_IDS):
        _bind(brain, problem_id=pid, first=20 + 10 * k, origin="constructed")
        masks = home.masks(pid)
        for _ in range(E2):
            for ep in next(iter(PROBLEMS[pid].teach_epochs(0, 1))):
                brain.learn_part_d_episode(pid, tuple(ep), **masks)
        taught[pid] = brain._g9_actors[pid].teaches
    after = fields()
    moved = sorted(k for k in before if before[k] != after[k])
    # planted red (P8): a 1e-9 change on one feed weight must show in the field list
    q.feed[0][0] += 1e-9
    planted = fields()
    q.feed[0][0] -= 1e-9
    planted_moved = sorted(k for k in after if after[k] != planted[k])
    return {
        "taught_events": taught,
        "moved": moved,
        "before_answers": before["cold_read_answers"],
        "after_answers": after["cold_read_answers"],
        "fields": sorted(before),
        "planted_red_moved": planted_moved,
        "pool_n": [before["pool_n"], after["pool_n"]],
        "pool_live": [before["pool_live_fingerprint"], after["pool_live_fingerprint"]],
    }


def main(out):
    out = pathlib.Path(out)
    r = apl._instrumented(body)
    r["verdict"] = "NOTHING MOVES" if not r["moved"] else "SOMETHING MOVES"
    out.write_text(json.dumps(r, indent=1, sort_keys=True) + "\n")
    print(json.dumps(r))


if __name__ == "__main__":
    main(sys.argv[1])
