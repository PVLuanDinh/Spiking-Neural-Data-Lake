"""G3 learnability round 3, A's (a) and B's adds (report-only, 2026-12-08).

Runs 50193 GROWTH on the cold key (the replay harness, MODE cold) to the checkpoint CERT_EPOCH. At
that
certificate it also keeps the cone separator W* (diagnose_posed's SEPARABLE_IN_CONE separator),
reports
||W*||, ||W_now||, the normalised perceptron bound, and, for items 0 and 7, each separator's lead
split
into the lines that separate the pair (|phi0 - phi7| above 1% of its max) and the shared lines.
Then it
plants W* clipped to the band as the reader's weights (as tests/unit_source_preclaim_checks.py
check 2),
runs the real held read, rolls back, and stops.

usage: python g3-learnability-separator-1208.py OUT.json [CERT_EPOCH]   (from the repo root)
"""

import importlib.util
import json
import math
import sys

sys.path[:0] = ["src", "tests"]
import posed_reader_rule_run as rr  # noqa: E402
import unit_source_recut as R  # noqa: E402

from snn_data_lake.growth import capacity_certificate as cc  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "replay", "specs/022-unified-brain-arc/evidence/g3-learnability-replay-1208.py"
)
H = importlib.util.module_from_spec(spec)
spec.loader.exec_module(H)
OUT = {}


def norm(v):
    return math.sqrt(sum(x * x for x in v))


def main(out, cert_epoch=50):
    cert_epoch = int(cert_epoch)
    real_cert = R.certificate

    def cert(brain, seed):
        res = real_cert(brain, seed)
        a = brain._g9_actors[R.P]
        if not any(f"cert:{cert_epoch}" == s for s in [H_step[0]]):
            return res
        learner = a.reader.learner
        eps, episodes, labels = R._episodes(seed)
        r = a.posed_keys(episodes)
        d = cc.diagnose_posed(
            learner,
            r["keys"],
            r["turns"],
            tuple(labels),
            units=tuple(a.units),
            digests=r["digests"],
            arm=a.reader.arm,
            teach_mask=[True] * len(learner.neurons),
        )
        lg = d.log or {}
        W = (
            [list(map(float, row)) for row in d.separator.weights]
            if d.separator is not None
            else None
        )
        W0 = [list(n.w) for n in learner.neurons]
        phi = [[learner._psp(learner.t_post - t) for t in k] for k in r["keys"]]
        R_ = max(norm(p) for p in phi)
        resp = list(learner.responses)
        rep = {
            "kind": d.kind,
            "margin": lg.get("margin"),
            "T": lg.get("threshold"),
            "w_max": lg.get("w_max"),
            "R": R_,
            "labels": resp,
        }
        if W is not None:
            nW = math.sqrt(sum(v * v for row in W for v in row))
            gam = lg.get("margin")
            rep.update(
                {
                    "norm_W_star": nW,
                    "norm_W_now": math.sqrt(sum(v * v for row in W0 for v in row)),
                    "max_abs_W_star": max(abs(v) for row in W for v in row),
                    # multiclass (Kesler) perceptron: mistakes <= (sqrt(2) R ||W*||_F / gamma)^2
                    "bound_kesler": (math.sqrt(2) * R_ * nW / gam) ** 2 if gam else None,
                    "bound_binary_form": (R_ * nW / gam) ** 2 if gam else None,
                }
            )
            dphi = [x - y for x, y in zip(phi[0], phi[7], strict=False)]
            cut = 0.01 * max(abs(x) for x in dphi)
            sep_lines = [j for j, x in enumerate(dphi) if abs(x) > cut]
            g, o = resp.index(labels[0]), resp.index(labels[7])
            for name, w in (("W_star", W), ("W_now", W0)):
                diff = [a_ - b_ for a_, b_ in zip(w[g], w[o], strict=False)]
                for k in (0, 7):
                    sign = 1 if k == 0 else -1  # item 7 wants the other label
                    sep = sign * sum(diff[j] * phi[k][j] for j in sep_lines)
                    shared = sign * sum(
                        diff[j] * phi[k][j] for j in range(len(diff)) if j not in sep_lines
                    )
                    rep[f"{name}_item{k}_lead_from_pair_lines"] = sep
                    rep[f"{name}_item{k}_lead_from_shared_lines"] = shared
                dot = sum(x * y for x, y in zip(diff, dphi, strict=False))
                rep[f"{name}_diff_dot_dphi_hat"] = dot / norm(dphi)
            rep["pair_lines"] = sep_lines
            rep["norm_dphi"] = norm(dphi)
            # check 2 (preclaim pattern): plant W* clipped to the band, real held read, roll back
            snap = a.snapshot()
            try:
                band = lg.get("w_max") or 4.0
                for n, row in zip(learner.neurons, W, strict=True):
                    n.w = [max(-band, min(band, v)) for v in row]
                _, items = rr._read(brain, R.P, seed)
                rep["planted_held_read"] = [
                    {k: i.get(k) for k in ("want", "got", "lead")} for i in items
                ]
            finally:
                a.rollback(snap)
            _, back = rr._read(brain, R.P, seed)
            rep["state_back_leads"] = [i["lead"] for i in back]
        OUT.update(rep)
        json.dump(OUT, open(out, "w"), indent=1, default=str)
        print(
            json.dumps({k: v for k, v in OUT.items() if not isinstance(v, list)}, default=str),
            flush=True,
        )
        raise H.Stop(f"cert:{cert_epoch}")

    H_step = [None]
    real_step = R.Stepper.step

    def step(self, name, compute=None, apply=None):
        H_step[0] = name
        return real_step(self, name, compute, apply)

    R.certificate = cert
    R.Stepper.step = step  # the harness wraps this again inside H.main
    try:
        H.main(50193, "GROWTH", out + ".log.jsonl", cert_epoch + 1, "cold")
    finally:
        R.certificate, R.Stepper.step = real_cert, real_step


if __name__ == "__main__":
    main(*sys.argv[1:])
