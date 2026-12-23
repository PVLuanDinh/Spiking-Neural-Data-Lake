"""Check 3 on the pick under the posed-reader rule (B, 2026-12-07 12:10Z), report-only, dev seed 0,
no seeds. Same bind as the pick's check 3 (RSTDP_D, silent seed unit, brain seed 0, problem seed 0)
with the reader MARKED: reader_teach label_margin_v1, m_r = D1, teach_cap (teach_cap_for) and
reader_band ratchet_v1 at the canonical w_max, as PR 23's posed_reader_rule_run / band stage A bind.

Form of PR 23's L1 row (A1): teach to 400 epochs (the cap), read; 40 more epochs, read again; the
epoch-200 reading beside. Per epoch: right count, minimum lead (held_out.v1 drives), max|w|, band
clipped count. SOLVED-HELD = all right and every lead >= D1 at 400 and all right at 440. If the pick
reaches SOLVED-HELD with no grown unit, the pick is void and redone by the same rule (B, cond. 1).

Usage: PYTHONPATH=src:tests python tests/unit_source_check3_margin.py OUT.json [PID]
"""

import json
import sys

import posed_reader_rule_run as rr
from unit_source_step0 import CHECK3_ARM, _seed_unit, check3_arm

E_CAP, E_HELD = 400, 40


def main(out, pid="i.S1C0", seed=0):
    from test_g9_posed_actor import _bind

    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout import posed_problem as pp

    arm = check3_arm(CHECK3_ARM)
    d1 = rr._d1()
    with rr._home() as b:
        real = b.bind_part_d_reader

        def marked(f):
            f = {**f, "seed": seed, "reader_teach": rr.RULE, "m_r": d1}
            f["teach_cap"] = pp.teach_cap_for(f["problem_id"], seed)
            wm = pp.canonical_out_w_max(len(f["labels"]), f["seed"])
            f["reader_band"] = {"form": pp.READER_BAND_FORM, "w_max": wm}
            return real(f)

        b.bind_part_d_reader = marked
        try:
            unit = _seed_unit(len(ip._probe().responses))
            _bind(b, problem_id=pid, origin="constructed", arm=arm, population=(unit,))
        finally:
            del b.bind_part_d_reader
        a = b._g9_actors[pid]
        learner = a.reader.learner
        rows = rr._teach(b, a, pid, seed, E_CAP)
        _, items_cap = rr._read(b, pid, seed)
        cap_refusal = None
        try:
            held = rr._teach(b, a, pid, seed, E_HELD, start=E_CAP)
        except pp.PosedRefused as e:  # the teach cap refuses an unsolved reader past 400 epochs
            held, cap_refusal = [], str(e)
        _, items_held = rr._read(b, pid, seed)

        def ok(items):
            return all(i["got"] == i["want"] for i in items)

        floors = all(i["lead"] >= d1 for i in items_cap)
        verdict = (
            "SOLVED-HELD"
            if ok(items_cap) and floors and ok(items_held) and not cap_refusal
            else "SOLVED-THIN"
            if ok(items_cap)
            else "NOT SOLVED"
        )
        per_epoch = [
            {
                "epoch": r["epoch"],
                "right": r["right"],
                "min_lead": r["min_lead"],
                "max_abs_w": max(r["max_abs"]),
                "clipped": learner._g9_reader_clipped if r is (rows + held)[-1] else None,
            }
            for r in rows + held
        ]
        n = len(items_cap)
        res = {
            "problem": pid,
            "arm": arm,
            "rule": rr.RULE,
            "band": learner._g9_reader_band,
            "clipped_session": learner._g9_reader_clipped,
            "d1": d1,
            "verdict": verdict,
            "units": "silent seed unit only (no grown unit)",
            "right_400": sum(i["got"] == i["want"] for i in items_cap),
            "min_lead_400": min(i["lead"] for i in items_cap),
            "right_440": None if cap_refusal else sum(i["got"] == i["want"] for i in items_held),
            "held_teach_refused": cap_refusal,
            "reading_200": next(p for p in per_epoch if p["epoch"] == 200),
            "all_right_epochs": [p["epoch"] for p in per_epoch if p["right"] == n],
            "floor_epochs": [
                p["epoch"] for p in per_epoch if p["right"] == n and p["min_lead"] >= d1
            ],
            "best_min_lead": max(p["min_lead"] for p in per_epoch),
            "per_epoch": per_epoch,
        }
    with open(out, "w") as f:
        json.dump(res, f, indent=1)
    print({k: res[k] for k in ("verdict", "right_400", "min_lead_400", "right_440", "d1", "band")})
    print(
        "all-right epochs", res["all_right_epochs"][:20], "floor epochs", res["floor_epochs"][:20]
    )


if __name__ == "__main__":
    main(sys.argv[1], *(sys.argv[2:3]))
