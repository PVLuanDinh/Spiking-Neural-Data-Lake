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
