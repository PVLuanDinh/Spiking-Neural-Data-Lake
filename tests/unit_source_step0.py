"""G3 unit-source row, STEP 0 tool (DESIGN g3-unit-source-row-DESIGN-1207.md r1, sections 6, 12, 13,
14).

Report-only dev tool (fixture only; lives in tests/ like branch_k_exact_lp.py, per the AGENTS.md
module rule). No seed is claimed, no live home is touched. Step 0 is a STOP point: its readings go
to A+B before any source code.

P0-1 (selective-unit witness, existence): for one target probe text, an LP over the unit's input row
w (|w_i| <= W_IN, threshold THETA, window WINDOW, tau TAU: the grower's draw shape) asking for a
crossing on the target at some step t* and NO crossing at any step on every text that must stay
silent, maximising the margin m (in units of theta, capped at theta). The LP rows are exactly the
PSP factors `grown_code._drive` multiplies each weight by (R-P0-INPUT), so the LP's drive is the
unit's drive. Enumerated over t*; the best t* is kept. An EXISTS reading is confirmed by the code's
own `grown_code.latency` on every text (the float truth); a silent text whose rank code is identical
to the target's is CODE-LIMITED by identity (exact, no LP needed). Input weights carry no Dale sign
(the sign is the output's), so P0-1 is sign-free (build record line 5).

Usage: PYTHONPATH=src:tests python tests/unit_source_step0.py OUT.jsonl   (resumes: finished keys
skipped)
"""

import json
import os
import sys

W_IN = 2.0  # = 2 theta; fixed in the reds commit (f33ad00a) before any read
THETA = 1.0
WINDOW = 12
TAU = 8.0
#: P0-1 targets: (problem, the problems whose held texts must stay silent). xor: the signed support
#: (270e00df). The forced driver's P (i.S0C0) and P' (i.S0C1): the forced fixture's solved actors.
SOLVED_FORCED = ("ii.xor", "ii.twin", "c1d")


def lp_rows(text, window=WINDOW, tau=TAU):
    """Per step t = 1..window, the PSP factor of each input line: exactly `_psp(t - rank, tau)` as
    `grown_code._drive` computes it, on `ip.ranks(text)` (the posed read's unit input)."""
    from snn_data_lake.growth.grown_code import _psp
    from snn_data_lake.readout import inseparable_problem as ip

    ranks = ip.ranks(text)
    return [[_psp(t - r, tau) for r in ranks] for t in range(1, window + 1)]


def episode_texts(pid, seed=0):
    """Every turn text of the problem's teach epoch 1 (what the door's silence judge reads), in
    order."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    (epoch,) = PROBLEMS[pid].teach_epochs(seed, 1)
    return [[(t.text, t.role, t.label) for t in ep] for ep in epoch]


def negative_texts(fixture, seed=0, exclude=()):
    """The held texts of the fixture's solved actors (distinct, in order), minus `exclude`."""
    assert fixture == "forced"
    out = []
    for pid in SOLVED_FORCED:
        if pid in exclude:
            continue
        for ep in episode_texts(pid, seed):
            for text, _role, _label in ep:
                if text not in out:
                    out.append(text)
    return out


def selective_lp(target, silent):
    """P0-1 for one target text. Returns a dict: kind EXISTS / CODE-LIMITED, the margin m (theta
    units), t*, the identity conflicts, and the LP row w (EXISTS only)."""
    import numpy as np
    from scipy.optimize import linprog

    from snn_data_lake.readout import inseparable_problem as ip

    tr = ip.ranks(target)
    identical = [s for s in silent if tuple(ip.ranks(s)) == tuple(tr)]
    if identical:
        return {"kind": "CODE-LIMITED", "why": "identical rank code", "identical": identical}
    n = len(tr)
    sil = np.array([row for s in silent for row in lp_rows(s)])
    tgt = lp_rows(target)
    best = None
    for t_star in range(1, WINDOW + 1):
        # variables: w (n), m. maximise m.
        c = np.zeros(n + 1)
        c[-1] = -1.0
        a_ub = [np.append(row, 1.0) for row in sil]  # row.w + m <= theta
        b_ub = [THETA] * len(sil)
        a_ub.append(np.append(-np.array(tgt[t_star - 1]), 1.0))  # -row.w + m <= -theta
        b_ub.append(-THETA)
        bounds = [(-W_IN, W_IN)] * n + [(None, THETA)]
        r = linprog(c, A_ub=np.array(a_ub), b_ub=np.array(b_ub), bounds=bounds, method="highs")
        if r.status == 0 and (best is None or -r.fun > best[0]):
            best = (-r.fun, t_star, r.x[:n])
    if best is None or best[0] <= 0:
        return {
            "kind": "CODE-LIMITED",
            "why": "float LP max margin <= 0",
            "m": None if best is None else best[0],
            "identical": [],
        }
    m, t_star, w = best
    return {"kind": "EXISTS", "m": m, "t_star": t_star, "w": [float(x) for x in w], "identical": []}


def real_check(w, target, silent, sign=-1):
    """The float truth: the code's own latency on the LP row, on the target and each silent text."""
    from snn_data_lake.growth.grown_code import GrownUnit, latency
    from snn_data_lake.readout import inseparable_problem as ip

    unit = GrownUnit(0, tuple(w), THETA, WINDOW, sign, ())
    fires = latency(unit, ip.ranks(target), TAU)
    loud = [s for s in silent if latency(unit, ip.ranks(s), TAU) is not None]
    return {"target_latency": fires, "loud": loud}


def p0_1_items(pid, solved=SOLVED_FORCED, seed=0):
    """One reading per item of `pid`: the probe text must fire; silent = every other distinct text
    of pid's episodes (contexts included, the target's own text excluded) plus the solved actors'
    texts (pid's own excluded). Items whose probe text recurs with another label are flagged."""
    eps = episode_texts(pid, seed)
    own = []
    for ep in eps:
        for text, _r, _l in ep:
            if text not in own:
                own.append(text)
    neg = negative_texts("forced", seed, exclude=(pid,))
    rows = []
    for i, ep in enumerate(eps):
        text, _role, label = ep[-1]
        same_text_other_label = [
            j for j, e in enumerate(eps) if e[-1][0] == text and e[-1][2] != label
        ]
        silent_own = [t for t in own if t != text]
        silent_neg = [t for t in neg if t not in silent_own and t != text] + (
            [text] if text in neg else []
        )
        silent = silent_own + [t for t in silent_neg if t not in silent_own]
        lp = selective_lp(text, silent)
        row = {
            "problem": pid,
            "item": i,
            "text": text,
            "label": label,
            "context": [t for t, _r, _l in ep[:-1]],
            "same_text_other_label": same_text_other_label,
            "n_silent": len(silent),
            **{k: v for k, v in lp.items() if k != "w"},
        }
        if lp["kind"] == "EXISTS":
            row["real"] = real_check(lp["w"], text, silent)
            row["real_ok"] = row["real"]["target_latency"] is not None and not row["real"]["loud"]
            # held texts only (the door's silence judge), contexts aside
            row["w_max_abs"] = max(abs(x) for x in lp["w"])
        # beside: the same LP without the solved actors' texts (own episode texts only)
        lp_own = selective_lp(text, silent_own)
        row["own_only"] = {k: v for k, v in lp_own.items() if k != "w"}
        rows.append(row)
    return rows


def main(out):
    done = set()
    if os.path.exists(out):
        with open(out) as f:
            done = {json.loads(line)["problem"] for line in f if line.strip()}
    for pid in ("ii.xor", "i.S0C0", "i.S0C1"):
        if pid in done:
            continue
        rows = p0_1_items(pid)
        with open(out, "a") as f:
            for r in rows:
                f.write(json.dumps(r, sort_keys=True) + "\n")
        print(pid, [(r["item"], r["kind"], round(r["m"], 4) if r.get("m") else None) for r in rows])


if __name__ == "__main__":
    main(sys.argv[1])
