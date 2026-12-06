"""G10 capacity family, latency why-look on the 3 arm-path solves (criteria r1, PR 28; REPORT ONLY).

Label: "latency why-look, arm path, not positive control B, not engine binding; cell `a`, unprotected;
exposed seeds". The replay runs `g10_shared_weights.arm_run` as it is, with the recorder swapped for one
that only RECORDS at the end of each solving attempt (the state the solve decision read) and changes no
behaviour. The identity check (every field of the spent row, byte for byte) is what proves that. This file
is the only file overlaid on the spent run's tree (dd835f59) for the replay.
"""

import argparse
import contextlib
import json
import pathlib
import sys

LABEL = (
    "latency why-look, arm path, not positive control B, not engine binding; cell `a`, "
    "unprotected; exposed seeds"
)
TARGETS = (
    (9920, "gen.cap4r.v1.w0.i10"),
    (9920, "gen.cap4.v1.w0.i30"),
    (9921, "gen.cap4r.v1.w1.i70"),
)
NOT_IDENTICAL = "REPLAY NOT IDENTICAL"
NOT_READ = "NOT READ"
FAULT = "INSTRUMENT FAULT (routed to G3, the certificate's owner)"
SEPARATES = "LATENCY SEPARATES"
NOT_LATENCY = "NOT LATENCY (firing sets suffice)"


def canonical(row):
    """The row as the spent rows.jsonl holds it (json, sorted keys)."""
    return json.dumps(row, sort_keys=True)


def flatten(real_keys):
    """The same keys with only the times dropped: ("g", j, t) -> ("g", j, 1) when t is not None."""
    return [
        tuple((k[0], k[1], 1) if k[0] == "g" and k[2] is not None else k for k in keys)
        for keys in real_keys
    ]


def unit_lifts(base_keys, lats, ys, n_labels):
    """Dated amendment 1: does this ONE unit, added to the frozen lift, leave no exact Farkas witness
    (k* = 1 form)? `lats` = its latency per item (None = silent)."""
    from snn_data_lake.growth.capacity_certificate import farkas_witness

    keys = [tuple(b) + (("g", 0, t),) for b, t in zip(base_keys, lats, strict=True)]
    return farkas_witness(keys, ys, n_labels) is None


def measure(learner, units, items):
    """At the read point: per-unit latencies (the certificate's own lift, with the return queue), the two
    key sets, the exact Farkas results, per-item drives and margins, and the real reader's answers. Every
    read of the learner that could touch state is made on a detached copy."""
    from snn_data_lake.growth import capacity_certificate as cc
    from snn_data_lake.readout.interaction_learning import text_features
    from snn_data_lake.readout.posed_problem import _chat_context, chat_grown_drives

    texts, labels = [t for t, _ in items], [y for _, y in items]
    ys = [learner.responses.index(y) for y in labels]
    n_lab = len(learner.responses)
    afferents = _chat_context(learner)[2] if learner._g9_context is not None else None
    real = cc.current_keys(learner, texts, units, afferents)
    flat = flatten(real)
    lat = [[k[2] for k in keys if k[0] == "g"] for keys in real]  # [item][unit]

    def witness(keys):
        w = cc.farkas_witness(keys, ys, n_lab)
        if w is None:
            return None
        assert cc.check_farkas(keys, ys, w.lam)
        return sum(1 for v in w.lam.values() if v != 0)

    copy = cc._detached_copy(learner)
    drives, reads = [], []
    for t, y in items:
        code = list(copy.encode(text_features(t, copy.n_in)))
        frozen = [copy._drive(n, code) for n in copy.neurons]
        grown = chat_grown_drives(copy, code)
        total = [a + b for a, b in zip(frozen, grown, strict=True)]
        yi = copy.responses.index(y)
        margin = total[yi] - max(v for k, v in enumerate(total) if k != yi)
        drives.append({"frozen": frozen, "grown": grown, "margin": margin})
        reads.append(copy.route_text(t))
    n_units = len(lat[0]) if lat else 0
    base = [tuple(k for k in keys if k[0] == "f") for keys in real]
    col = [[lat[i][j] for i in range(len(items))] for j in range(n_units)]
    lifts_real = [unit_lifts(base, c, ys, n_lab) for c in col]
    lifts_flat = [unit_lifts(base, [None if t is None else 1 for t in c], ys, n_lab) for c in col]
    unequal = 0
    for j in range(n_units):
        times = {lat[i][j] for i in range(len(items)) if lat[i][j] is not None}
        unequal += len(times) > 1
    return {
        "latencies": lat,
        "fires_on": [
            [i for i in range(len(items)) if lat[i][j] is not None] for j in range(n_units)
        ],
        "units_unequal_latency": unequal,
        "unit_lifts_real": lifts_real,
        "unit_lifts_flat": lifts_flat,
        # amendment 1 fold 1 (A+B 05:27Z): ALL the run's units' keys together on the frozen lift
        "run_lift_real": witness(real) is None,
        "run_lift_flat": witness(flat) is None,
        "real_witness": witness(real),
        "flat_witness": witness(flat),
        "drives": drives,
        "reader": reads,
        "reader_all_right": reads == labels,
    }


def label(identical, m):
    """Criteria r1, one label per target; no pooled claim."""
    if m is None or m.get("digest_before") != m.get("digest_after"):
        return NOT_READ  # no read, or measure() moved the learner's state
    if not identical:
        return NOT_IDENTICAL
    if not m["reader_all_right"] or m["real_witness"] is not None:
        return FAULT  # a fired check: the certificate contradicts an observed solve
    if m["flat_witness"] is None:
        return NOT_LATENCY
    if m["units_unequal_latency"] == 0:
        return FAULT  # equal times per unit make the two key sets the same lift
    return SEPARATES


@contextlib.contextmanager
def _recording(snaps, items):
    """Swap `arm_run`'s recorder for a subclass that records `measure` after each solving attempt."""
    from snn_data_lake.instruments import g10_shared_weights as sw

    real = sw._arm_recorder
    base = real()

    class LatencyRecorder(base):
        def attempt(self, epochs, *, stop_early=True):
            solved = super().attempt(epochs, stop_early=stop_early)
            if solved:  # A's condition: the full-state digest right before and after measure()
                before = sw.state_digest(sw.learner_state(self.learner))
                m = measure(self.learner, tuple(self.segment), items)
                m["digest_before"] = before
                m["digest_after"] = sw.state_digest(sw.learner_state(self.learner))
                snaps.append(m)
            return solved

    sw._arm_recorder = lambda: LatencyRecorder
    try:
        yield
    finally:
        sw._arm_recorder = real


def replay(seed, pid, spent, *, block=None, epochs=None):
    """One replay of the TARGETED run; never repeated. `spent` is the spent TARGETED row (dict)."""
    from snn_data_lake.instruments import capacity_family as cf
    from snn_data_lake.instruments import g10_shared_weights as sw

    snaps = []
    try:
        with _recording(snaps, cf.items(pid)):
            row = sw.arm_run(seed, pid, "TARGETED", block=block, epochs=epochs)
    except Exception as exc:  # a crash reads NOT READ for this target
        return {"seed": seed, "id": pid, "label": NOT_READ, "crash": repr(exc), "look": LABEL}
    identical = canonical(row) == canonical(spent)
    diff = sorted(
        k for k in set(row) | set(spent) if canonical(row.get(k)) != canonical(spent.get(k))
    )
    m = snaps[-1] if snaps else None
    out = {
        "seed": seed,
        "id": pid,
        "look": LABEL,
        "identical": identical,
        "differing_fields": diff,
        "solving_attempts_recorded": len(snaps),
        "label": label(identical, m) if m is not None else NOT_READ,
    }
    if identical and m is not None:
        out["read"] = m
    return out


@contextlib.contextmanager
def _recording_end(snaps, items):
    """Dated amendment 1: the full-state digest at every attempt's end (last kept), and `measure` at the
    run's end (when G3's `run_arm` returns), with the digest right before and after it."""
    from snn_data_lake.instruments import g10_shared_weights as sw
    from snn_data_lake.instruments import growth_campaign as gc

    real_rec, real_run = sw._arm_recorder, gc.run_arm
    base = real_rec()
    last = []

    class EndRecorder(base):
        def attempt(self, epochs, *, stop_early=True):
            solved = super().attempt(epochs, stop_early=stop_early)
            last[:] = [sw.state_digest(sw.learner_state(self.learner))]
            return solved

    def run_arm(arm_name, arm, *args, **kwargs):
        out = real_run(arm_name, arm, *args, **kwargs)
        before = sw.state_digest(sw.learner_state(arm.learner))
        m = measure(arm.learner, tuple(arm.segment), items)
        m["digest_before"] = before
        m["digest_after"] = sw.state_digest(sw.learner_state(arm.learner))
        m["digest_last_attempt_end"] = last[0] if last else None
        m["read_point"] = "run end"
        snaps.append(m)
        return out

    sw._arm_recorder, gc.run_arm = (lambda: EndRecorder), run_arm
    try:
        yield
    finally:
        sw._arm_recorder, gc.run_arm = real_rec, real_run


def replay_end(seed, pid, arm, spent, *, block=None, epochs=None):
    """Dated amendment 1: one replay of (seed, id, arm), read at the run's end; never repeated."""
    from snn_data_lake.instruments import capacity_family as cf
    from snn_data_lake.instruments import g10_shared_weights as sw

    snaps = []
    base = {"seed": seed, "id": pid, "arm": arm, "look": LABEL, "solved": spent.get("solved")}
    try:
        with _recording_end(snaps, cf.items(pid)):
            row = sw.arm_run(seed, pid, arm, block=block, epochs=epochs)
    except Exception as exc:
        return {**base, "label": NOT_READ, "crash": repr(exc)}
    identical = canonical(row) == canonical(spent)
    diff = sorted(
        k for k in set(row) | set(spent) if canonical(row.get(k)) != canonical(spent.get(k))
    )
    out = {**base, "identical": identical, "differing_fields": diff}
    m = snaps[-1] if snaps else None
    if not identical:
        out["label"] = NOT_IDENTICAL
    elif m is None or m["digest_before"] != m["digest_after"]:
        out["label"] = NOT_READ
    else:
        out["label"] = "READ"
        out["read"] = m
    return out


def all_runs_reading(rows):
    """Per arm: runs read, units, lifting units by latency and by firing set (one unit, k* = 1), runs whose
    whole unit set lifts (both forms), set lifts (the whole set lifts, no single unit does), unsolved runs
    with a run-level latency lift ("lift present, not learned"), and INSTRUMENT FAULTS: solved runs whose
    run-level real (latency) keys still carry a witness (A+B 05:27Z fold 3). A solved run with no single
    lifting unit is joint lifting, not a fault. Solved runs whose reader misses an item at run end are
    counted beside, unlabelled."""
    out = {}
    for arm in ("TARGETED", "SHAM"):
        rs = [r for r in rows if r["arm"] == arm]
        read = [r for r in rs if r.get("identical") and "read" in r]
        ms = [r["read"] for r in read]
        out[arm] = {
            "runs_read": len(read),
            "not_identical": sum(r.get("identical") is False for r in rs),
            "not_read": sum(r.get("identical") is not False and "read" not in r for r in rs),
            "units": sum(len(m["unit_lifts_real"]) for m in ms),
            "lifting_latency": sum(sum(m["unit_lifts_real"]) for m in ms),
            "lifting_firing_set": sum(sum(m["unit_lifts_flat"]) for m in ms),
            "runs_with_latency_lift": sum(any(m["unit_lifts_real"]) for m in ms),
            "runs_with_firing_lift": sum(any(m["unit_lifts_flat"]) for m in ms),
            "runs_set_lifts_latency": sum(m["run_lift_real"] for m in ms),
            "runs_set_lifts_firing": sum(m["run_lift_flat"] for m in ms),
            "set_lift_latency": sum(
                m["run_lift_real"] and not any(m["unit_lifts_real"]) for m in ms
            ),
            "set_lift_firing": sum(
                m["run_lift_flat"] and not any(m["unit_lifts_flat"]) for m in ms
            ),
            "lift_present_not_learned": sum(
                not r["solved"] and r["read"]["run_lift_real"] for r in read
            ),
            "solved_faults": sum(
                bool(r["solved"]) and not r["read"]["run_lift_real"] for r in read
            ),
            "solved_reader_misses": sum(
                bool(r["solved"]) and not r["read"]["reader_all_right"] for r in read
            ),
        }
    return out


def run_all(spent_rows, out, seed):
    """Dated amendment 1: every TARGETED and SHAM run of one spent seed, in the spent rows' order."""
    out = pathlib.Path(out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists (one replay per run, never repeated)")
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    with out.open("x") as sink:
        for r in spent_rows:
            if r["seed"] != seed:
                continue
            for arm in ("TARGETED", "SHAM"):
                row = replay_end(seed, r["id"], arm, r[arm])
                sink.write(json.dumps(row, sort_keys=True) + "\n")
                sink.flush()
                rows.append(row)
    return rows


def run(spent_rows, out):
    out = pathlib.Path(out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists (one replay per target, never repeated)")
    spent = {(r["seed"], r["id"]): r["TARGETED"] for r in spent_rows}
    rows = [replay(seed, pid, spent[(seed, pid)]) for seed, pid in TARGETS]
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("x") as sink:
        for r in rows:
            sink.write(json.dumps(r, sort_keys=True) + "\n")
    return rows


def selfcheck():
    """Bare invocation: flattening drops only times; the label table on planted reads."""
    real = [(("f", 0, 3), ("g", 0, 2), ("g", 1, None)), (("f", 0, 1), ("g", 0, 5), ("g", 1, 4))]
    assert flatten(real) == [
        (("f", 0, 3), ("g", 0, 1), ("g", 1, None)),
        (("f", 0, 1), ("g", 0, 1), ("g", 1, 1)),
    ]
    ok = {
        "reader_all_right": True,
        "real_witness": None,
        "flat_witness": 4,
        "units_unequal_latency": 1,
    }
    assert label(True, ok) == SEPARATES
    assert label(True, {**ok, "digest_before": "a", "digest_after": "b"}) == NOT_READ
    assert label(False, ok) == NOT_IDENTICAL and label(True, None) == NOT_READ
    assert label(True, {**ok, "real_witness": 4}) == FAULT
    assert label(True, {**ok, "reader_all_right": False}) == FAULT
    assert label(True, {**ok, "flat_witness": None}) == NOT_LATENCY
    assert label(True, {**ok, "units_unequal_latency": 0}) == FAULT
    print("g10_latency_look self-check OK")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("spent_rows", nargs="?")
    p.add_argument("out", nargs="?")
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "all":  # all SPENT OUT SEED
        with open(argv[1]) as src:
            spent_rows = [json.loads(line) for line in src if line.strip()]
        for r in run_all(spent_rows, argv[2], int(argv[3])):
            print(r["id"], r["arm"], r["label"], flush=True)
        return 0
    if argv and argv[0] == "readall":  # readall ROWS...
        rows = [json.loads(x) for f in argv[1:] for x in open(f) if x.strip()]
        print(json.dumps(all_runs_reading(rows), indent=1, sort_keys=True))
        return 0
    a = p.parse_args(argv)
    if a.spent_rows is None:
        selfcheck()
        return 0
    with open(a.spent_rows) as src:
        spent_rows = [json.loads(line) for line in src if line.strip()]
    for r in run(spent_rows, a.out):
        print(r["id"], r["label"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
