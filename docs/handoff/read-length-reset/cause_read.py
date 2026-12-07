"""Stage-2 cause read for the one-turn K1/K2 CANDIDATE HARM labels, by STAGE2-CAUSE-RULE-1207.md.
Reuses read.py/drive.py (label, stable_by, caps, voids); adds no constant.

    python cause_read.py <dir with stage-1 and stage-2 unit files>
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import drive as d  # noqa: E402
import read as rd  # noqa: E402


def main(out):
    rows = [json.loads(f.read_text()) for f in sorted(Path(out).glob("*.json"))]
    by = {rd.key(r): r for r in rows}
    assert len(by) == len(rows), "duplicate unit keys"
    vs, vu, nb = rd.voids({k: r for k, r in by.items() if r.get("stage") != 2})
    bad = vu | nb | {k for k, r in by.items() if r.get("fault") or "error" in r}
    rep = {"void_seeds": sorted(vs), "bad_units": len(bad)}
    for cell in ("K1", "K2"):
        cap = rd.EQUAL_TICKS_CAP[d.CELLS[cell][0]]  # the label's view (equal ticks)
        s = lambda k, c: rd.solved_by(by[k], c)  # noqa: E731
        harm, twin, order, zk, stage1 = [], [], [], [], []
        for p in rd.ONE_TURN:
            for b in d.SEEDS:
                if b in vs:
                    continue
                for lr in rd.LEARNERS:
                    k1, kc = (p, b, lr, "R1", "intact", False), (p, b, lr, cell, "intact", False)
                    kz, ks = (p, b, lr, cell, "ZERO", False), (p, b, lr, cell, "intact", True)
                    if {k1, kc, kz, ks} & bad or not all(k in by for k in (k1, kc, kz, ks)):
                        rep.setdefault("missing_or_bad", []).append([p, b, lr, cell])
                        continue
                    r1, c, z, sh = s(k1, d.E_MAX), s(kc, cap), s(kz, cap), s(ks, cap)
                    if r1 and not c:
                        harm.append({"unit": [p, b, lr], "K_ZERO_solves": z})
                    twin.append((b, r1, z))
                    order.append((b, c, sh))
                    stage1.append((b, r1, c))
                    zk.append((b, c, z, r1))
        n_harm, z_solves = len(harm), sum(h["K_ZERO_solves"] for h in harm)
        twin_lab = d.label(twin)
        zk_disc = [(b, r1) for b, c, z, r1 in zk if c != z]
        other = len(zk_disc) - sum(1 for h in harm if h["K_ZERO_solves"])  # discordant outside the harm set
        if n_harm != 8:
            twin_suffix = f"BACK TO C+D (harm units {n_harm}, rule signed for 8)"
        elif twin_lab["label"] == "CANDIDATE HARM":
            twin_suffix = "NOT RECURRENT"
        elif z_solves >= 6 and twin_lab["label"] == "NO SIGNAL (unpowered)":
            twin_suffix = "RECURRENT"
        else:
            twin_suffix = "UNDETERMINED"
        if other > 0 and twin_suffix in ("NOT RECURRENT", "RECURRENT"):
            twin_suffix += f" (zeroing also changed {other} other units)"
        disc = [b for b, c, sh in order if c != sh]
        order_dep = len(disc) >= d.MIN_DISCORDANT and len(set(disc)) >= d.MIN_BRAINS
        rep[f"one-turn {cell}"] = {
            "cap_epochs": cap,
            "stage1_label_recomputed": d.label(stage1),
            "harm_units": harm,
            "harm_units_n": n_harm,
            "K_ZERO_solves_harm": z_solves,
            "label_R1_vs_K_ZERO": twin_lab,
            "K_ZERO_vs_K_intact_discordant": len(zk_disc),
            "K_ZERO_vs_K_intact_discordant_outside_harm": other,
            "twin_suffix": twin_suffix,
            "shuffled_vs_K_intact": {
                "discordant": len(disc),
                "brain_seeds": len(set(disc)),
                "shuf_solves_K_not": sum(1 for b, c, sh in order if sh and not c),
                "K_solves_shuf_not": sum(1 for b, c, sh in order if c and not sh),
            },
            "order_suffix": "ORDER-DEPENDENT (the text's LEAK)" if order_dep else "none",
            "units": len(twin),
        }
    print(json.dumps(rep, indent=1, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[1])
