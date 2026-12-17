"""G10 alpha (c) UNIT-ABLATION READ (A+B 2026-12-07 04:46Z), report-only, no new seeds.

Replays each spent plain S-high run of the (c) learned-vote run (seeds 50150-50157, build 52dbc85e,
driver 9cd62eaa) to epoch 40 with the driver's own loop, checks the end state against the recorded
result (identity red: out, keyed rows, 4 reads, 4 reader leads, byte-equal through JSON), then
silences Q's unit AT READ TIME ONLY and re-reads all 4 combos:
  A1 out AND feed zeroed (the unit reaches neither the vote nor the reader's pool lines)
  A2 out zeroed only (vote cut, feed kept)      A3 feed zeroed only (feed cut, vote kept)
Then restores and re-reads (restore red: equal to the pre-ablation reads and drives).
Expected (A): under A1 the reader's 4 codes collapse together and at least one combo reads wrong;
if A1 reads all 4 right the result is "reader solves Q directly", not "combines".

Usage: PYTHONPATH=src:tests python tests/alpha_vote_ablation.py RECORDED.json OUT.json
"""

import json
import multiprocessing
import pathlib
import random
import sys
import zlib
from dataclasses import replace

import alpha_learnability as base
import alpha_learned_vote as v  # installs the (c) q_factory on the path driver
import alpha_path_learnability as apl

ARM, START = "plain", "S-high"


def one(seed):
    def body(make, log):
        home = make(seed, START, ARM)
        labels = list(home.labels)
        rows = home.q.port.rows
        idx = {r["source"]: k for k, r in enumerate(rows)}
        p0, p1 = base.PARTS
        x_keys = [f"{p0}:GOAL", f"{p1}:GOAL", f"{p0}:GREET", f"{p1}:GREET"]
        for epoch in range(base.EPOCHS):
            order = random.Random(zlib.crc32(f"{seed}:alpha-order:{epoch}".encode())).sample(
                base.COMBOS, len(base.COMBOS)
            )
            for a, b in order:
                home.teach(a, b)

        def read_all():
            n = len(log)
            got = [home.read(a, b) for a, b in base.COMBOS]
            evs = log[n:]
            return {
                "reads": got,
                "drives": [ev["reader_drives"] for ev in evs],
                "out_term": [
                    ev["grown_calls"][-1]["value"] if ev["grown_calls"] else None for ev in evs
                ],
                "leads": [
                    v._lead(ev["reader_drives"], labels, base.and_label(a, b))
                    for ev, (a, b) in zip(evs, base.COMBOS, strict=True)
                ],
            }

        q = home.q
        end = {
            "out_end": {k: o for k, o in zip(labels, q.units[0].out, strict=True) if o != 0.0},
            "x_end": [q.port.weights[idx[s]] for s in x_keys],
        }
        normal = read_all()
        units0, feed0 = q.units, q.feed
        zero_feed = [[0.0] * len(r) for r in feed0]
        zero_out = tuple(replace(u, out=type(u.out)([0.0] * len(u.out))) for u in units0)
        ablated = {}
        for name, units, feed in (
            ("A1_out_and_feed", zero_out, zero_feed),
            ("A2_out_only", zero_out, feed0),
            ("A3_feed_only", units0, zero_feed),
        ):
            q.units, q.feed = units, feed
            try:
                ablated[name] = read_all()
            finally:
                q.units, q.feed = units0, feed0
        restored = read_all()
        return {
            "labels": labels,
            "end": end,
            "normal": normal,
            "ablated": ablated,
            "restored": restored,
        }

    r = apl._instrumented(body)
    return {"seed": seed, **r}


def main(recorded, out):
    out = pathlib.Path(out)
    if out.exists():
        sys.exit("REFUSED: OUT exists")
    rec = {
        x["seed"]: x
        for x in json.loads(pathlib.Path(recorded).read_text())["runs"]
        if x["arm"] == ARM and x["start"] == START
    }
    with multiprocessing.get_context("spawn").Pool(4) as pool:
        res = pool.map(one, sorted(rec))
    rows = []
    for r in res:
        x = rec[r["seed"]]
        rt = lambda o: json.loads(json.dumps(o))  # noqa: E731
        identity = {
            "out_end": rt(r["end"]["out_end"]) == x["out_end"],
            "x_end": rt(r["end"]["x_end"]) == x["x_end"],
            "reads": r["normal"]["reads"] == x["reads"],
            "leads": rt(r["normal"]["leads"]) == x["reader_leads_40"],
        }
        restore = r["restored"] == r["normal"]
        want = [base.and_label(a, b) for a, b in base.COMBOS]
        abl = {}
        for name, a in r["ablated"].items():
            d = a["drives"]
            spread = max(
                max(abs(d[i][k] - d[j][k]) for k in range(len(d[0])))
                for i in range(4)
                for j in range(4)
            )
            abl[name] = {
                "reads": a["reads"],
                "right": [g == w for g, w in zip(a["reads"], want, strict=True)],
                "all_right": a["reads"] == want,
                "leads": a["leads"],
                "max_drive_spread_across_combos": spread,
            }
        d = r["normal"]["drives"]
        normal_spread = max(
            max(abs(d[i][k] - d[j][k]) for k in range(len(d[0])))
            for i in range(4)
            for j in range(4)
        )
        verdict = (
            "INSTRUMENT FAULT"
            if not (all(identity.values()) and restore)
            else "READER SOLVES Q DIRECTLY"
            if abl["A1_out_and_feed"]["all_right"]
            else "UNIT NEEDED (A1 fails a combo)"
        )
        rows.append(
            {
                "seed": r["seed"],
                "verdict": verdict,
                "identity": identity,
                "restore_equal": restore,
                "normal": {
                    "reads": r["normal"]["reads"],
                    "leads": r["normal"]["leads"],
                    "max_drive_spread_across_combos": normal_spread,
                },
                "ablated": abl,
                "combos": [list(c) for c in base.COMBOS],
            }
        )
        print(
            r["seed"],
            verdict,
            {
                k: (a["reads"], round(a["max_drive_spread_across_combos"], 6))
                for k, a in abl.items()
            },
            flush=True,
        )
    doc = {
        "recorded": str(recorded),
        "runs": rows,
        "verdicts": {
            v_: sum(x["verdict"] == v_ for x in rows) for v_ in {x["verdict"] for x in rows}
        },
    }
    out.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(json.dumps(doc["verdicts"]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
