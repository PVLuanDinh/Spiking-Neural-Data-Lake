"""Report-only dev checks on dev seed 0's staged state after the 'oak fox' admit (A+B 16:17Z).
Resumes the dev rows truncated at draw:2; the first live certificate call is recert:2, where the
three checks run; then the run is stopped. Writes /tmp/l2/chk/result.json."""

import json
import sys

import posed_reader_rule_run as rr
import unit_source_recut as R

from snn_data_lake.growth import capacity_certificate as cc
from snn_data_lake.readout import posed_problem as pp

OUT = {}


class Done(Exception):
    pass


def centred_label_1a():
    """label_margin_v2 candidate (band DESIGN sec 8 Q4.1, pre-stated): the thin-right step is
    +1 on the target AND -1/(n-1) on every other label; wrong steps unchanged."""
    real = pp.PosedActor._reader_label_1a

    def step(self, value, event_id, features, answer, label):
        learner = self.reader.learner
        tgt, pred = learner.responses.index(label), learner.responses.index(answer)
        thin = False
        if pred == tgt:
            code = learner.encode(features)
            drives = [learner._drive(n, code) for n in learner.neurons]
            lead = drives[tgt] - max(v for k, v in enumerate(drives) if k != tgt)
            thin = lead < self.factory["m_r"]
        real(self, value, event_id, features, answer, label)
        if thin:
            n = len(learner.neurons)
            old = learner._g9_neuron_mask
            learner._g9_neuron_mask = list(value["neuron_mask"])
            try:
                for k in range(n):
                    if k != tgt:
                        learner._deposit(k, code, -1.0 / (n - 1))
            finally:
                learner._g9_neuron_mask = old
            OUT.setdefault("centred_thin_steps", 0)
            OUT["centred_thin_steps"] += 1

    return real, step


def cert(brain, seed):
    a = brain._g9_actors[R.P]
    d1 = a.factory["m_r"]
    eps, episodes, labels = R._episodes(seed)
    r = a.posed_keys(episodes)
    d = cc.diagnose_posed(
        a.reader.learner,
        r["keys"],
        r["turns"],
        tuple(labels),
        units=tuple(a.units),
        digests=r["digests"],
        arm=a.reader.arm,
        teach_mask=[True] * len(a.reader.learner.neurons),
    )
    lg = d.log or {}
    sep = d.separator
    w = None if sep is None else sep.weights if hasattr(sep, "weights") else sep[0]
    OUT["check1"] = {
        "kind": d.kind,
        "margin": lg.get("margin"),
        "T": lg.get("threshold"),
        "split": lg.get("sensitivity_split"),
        "w_max": lg.get("w_max"),
        "w_max_source": lg.get("w_max_source"),
        "max_abs_w_separator": None if w is None else max(abs(v) for row in w for v in row),
        "band_edge": lg.get("band_edge"),
        "superset": lg.get("superset"),
        "real_read_reached": lg.get("real_read_reached"),
        "segment": a.segment_ids(),
        "d1": d1,
        "log_keys": sorted(lg),
    }
    print("CHECK1", json.dumps(OUT["check1"], default=str)[:800], flush=True)
    # check 2: install the separator clipped to the band as the reader's weights; real held read
    snap = a.snapshot()
    try:
        band = 4.0
        for n, row in zip(a.reader.learner.neurons, w, strict=True):
            n.w = [max(-band, min(band, float(v))) for v in row]
        OUT["check2"] = R._read_p(brain, seed, d1)
        _, items = rr._read(brain, R.P, seed)
        OUT["check2"]["items"] = [{k: i.get(k) for k in ("got", "want", "lead")} for i in items]
    finally:
        a.rollback(snap)
    print("CHECK2", json.dumps(OUT["check2"], default=str)[:800], flush=True)
    OUT["state_back"] = R._read_p(brain, seed, d1)
    # check 3: centred thin step from this staged state, same band and cap (400) + 40 held
    real, step = centred_label_1a()
    pp.PosedActor._reader_label_1a = step
    try:
        epoch, solved_at, reads = 50, None, []
        while epoch < 400:
            rr._teach(brain, a, R.P, seed, 1, start=epoch)
            epoch += 1
            if epoch % 25 == 0:
                now = R._read_p(brain, seed, d1)
                reads.append(
                    {
                        "epoch": epoch,
                        **now,
                        "max_abs_w": max(abs(v) for n in a.reader.learner.neurons for v in n.w),
                    }
                )
                print("C3", reads[-1], flush=True)
                if now["all_right"] and now["floors"]:
                    solved_at = epoch
                    break
        held = None
        if solved_at is not None:
            for _ in range(40):
                rr._teach(brain, a, R.P, seed, 1, start=epoch)
                epoch += 1
            held = R._read_p(brain, seed, d1)
        OUT["check3"] = {
            "solved_at": solved_at,
            "held": held,
            "reads": reads,
            "tier": "SOLVED-HELD"
            if held and held["all_right"]
            else "SOLVED-THIN"
            if solved_at
            else "NOT SOLVED",
        }
    finally:
        pp.PosedActor._reader_label_1a = real
    json.dump(OUT, open(sys.argv[2], "w"), indent=1, default=str)
    raise Done


if __name__ == "__main__":
    try:
        R.run(0, "GROWTH", sys.argv[1], hooks={"certificate": cert})
    except Done:
        print("DONE")
    sys.exit(0)
