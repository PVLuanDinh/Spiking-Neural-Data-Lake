r"""G10 selection-learning row, step S0 (criteria g10-selection-learning-row-DRAFT r1, PR 28 6cebe3e0): a LOGGING
REPLAY of the 64 spent N-B runs (seeds 9922, 9923; rows evidence/g10-capacity-why-not-learned-nb/) on the tree
they ran on (PR 44 c3c461e5), with this file as the only overlay (scratch worktree). Nothing new is taught and no
seed is spent: each run is replayed by `g10_why_not_learned.nb_run` exactly as it ran, and the replayed row must be
byte-identical to the stored row (identity red); the first mismatch stops the look.

Recording only: `posed_problem.chat_grown_deposit` and `SpikingInteractionLearner.interact` are wrapped for the run's
duration. The wrappers call the originals unchanged and keep their records in this module (never on the learner,
whose digests cover every attribute). Per grown-output deposit: unit, label, d as passed (after the stack's
pre_gain), latency, eligibility e, delta, the OBSERVED outcome (applied / clipped / skipped / mismatch, from out before and after), out after; aggregated per
(run, unit, label) and per (unit, item index = the trial stimulus by first appearance in the run). Per teaching trial: units held, target, the learner's own answer (the original call's own return value). Mask
state is counted per deposit. Cause F (sign-constrained "usable") is NOT read here (it needs the run-end lift
under a constrained LP); it is owed as its own step. NO CONSUMER (P3): its tests and the one replay.
"""

import contextlib
import json
import pathlib
import sys

LOOK = "G10 selection S0 logging replay (report only)"
OUTCOMES = ("applied", "clipped", "band_clipped", "skipped", "mismatch")  # clipped = the sign clip


def classify(before, delta, after, sign, cap=None):
    """The deposit's OBSERVED outcome: applied (after - before == delta within 1e-12), clipped (after sits at
    the sign bound 0.0 and before + delta crossed it), skipped (after == before), else mismatch. No band bound
    exists on the replayed tree (c3c461e5)."""
    if abs((after - before) - delta) <= 1e-12:
        return "applied"
    if after == 0.0 and (before + delta) * sign < 0:
        return "clipped"
    if (
        cap is not None
    ):  # the band's ratchet clip (S1 carries this hook, band ON): |out| <= max(cap, |before|)
        bound = max(float(cap), abs(before))
        if abs(after) == bound and abs(before + delta) > bound:
            return "band_clipped"
    if after == before:
        return "skipped"
    return "mismatch"


def _canon(row):
    return json.dumps(row, sort_keys=True)


class Log:
    """Aggregates for one run."""

    def __init__(self):
        self.units = {}  # (unit_id, label index) -> sums
        self.items = {}  # (unit_id, item index) -> [deposits, sum e]
        self._item_index = {}  # stimulus key -> item index (first appearance in the run)
        self.trials = []  # [units held, target index, answer index]
        self.masks = {"neuron": 0, "line": 0, "none": 0}
        self.max_abs_out = 0.0
        self._stimulus = None

    def deposit(self, uid, li, d, t, e, delta, outcome, out_after):
        """`outcome` is OBSERVED (A+B 20:32Z): applied, clipped, skipped or mismatch (see `classify`)."""
        base = {"n": 0, "sum_d": 0.0, "sum_e": 0.0, "sum_de": 0.0, "sum_delta": 0.0}
        s = self.units.setdefault((uid, li), base | dict.fromkeys(OUTCOMES, 0))
        s["n"] += 1
        s["sum_d"] += d
        s["sum_e"] += e
        s["sum_de"] += d * e
        s["sum_delta"] += delta
        s[outcome] += 1
        s.setdefault("latencies", {})
        s["latencies"][t] = s["latencies"].get(t, 0) + 1
        if self._stimulus is not None:
            it = self.items.setdefault((uid, self._stimulus), [0, 0.0])
            it[0] += 1
            it[1] += e
        self.max_abs_out = max(self.max_abs_out, abs(out_after))

    def record(self):
        def split(s):
            n = s["n"]
            mean_term = s["sum_d"] * s["sum_e"] / n  # N x mean(d) x mean(e)
            return dict(s, mean_term=mean_term, cov_term=s["sum_de"] - mean_term)  # N x cov(d, e)

        return {
            "units": [
                {"unit_id": u, "label": li, **split(s)} for (u, li), s in sorted(self.units.items())
            ],
            "items": [
                {"unit_id": u, "item": t, "n": v[0], "sum_e": v[1]}
                for (u, t), v in sorted(self.items.items())
            ],
            "trials": self.trials,
            "masks": self.masks,
            "max_abs_out": self.max_abs_out,
        }


@contextlib.contextmanager
def recording(log):
    """Wrap the deposit and the teaching step for one run; restore on exit."""
    import math

    from snn_data_lake.growth.grown_code import latency
    from snn_data_lake.readout import interaction_learning as il
    from snn_data_lake.readout import posed_problem as pp

    orig_deposit, orig_interact = pp.chat_grown_deposit, il.SpikingInteractionLearner.interact

    def interact(self, stimulus, feedback, *args, **kwargs):
        taught = isinstance(feedback, str) and feedback in self.responses
        if taught:
            held = 0 if self._g9_context is None else len(self._g9_context["units"])
            # the posed path passes a feature vector, not text (A+B 21:49Z): key the trial's item by value
            key = stimulus if isinstance(stimulus, str) else tuple(float(x) for x in stimulus)
            log._stimulus = log._item_index.setdefault(key, len(log._item_index))
        try:
            given = orig_interact(self, stimulus, feedback, *args, **kwargs)
        finally:
            log._stimulus = None
        if taught:  # the answer is the original call's own result (A+B 20:32Z (b))
            log.trials.append([held, self.responses.index(feedback), self.responses.index(given)])
        return given

    def deposit(ixn, li, code, reward):
        if ixn._g9_context is None:
            return orig_deposit(ixn, li, code, reward)
        key = (
            "neuron"
            if ixn._g9_neuron_mask is not None
            else "line"
            if getattr(ixn, "_g9_line_mask", None) is not None
            else "none"
        )
        log.masks[key] += 1
        c, units, aff = pp._chat_context(ixn)
        from snn_data_lake.growth.grown_code import label_band

        cap = label_band(ixn) if c.get("out_band") else None
        n = ixn.neurons[li]
        pending = []
        for k, unit in enumerate(units):
            t = latency(unit, code, ixn.tau, afferents=aff) if unit.active else None
            if t is None or not c["out_eligible"][k][li]:
                continue
            dt = c["t_post_g"] - t
            e = n.a_plus * math.exp(-dt / n.tau_plus) if dt > 0 else 0.0
            delta = n.lr * float(reward) * e
            pending.append((unit.unit_id, t, e, delta, unit.out[li], unit.sign))
        result = orig_deposit(ixn, li, code, reward)
        after = {u.unit_id: u.out[li] for u in pp._chat_context(ixn)[1]}
        for uid, t, e, delta, before, sign in pending:
            outcome = classify(before, delta, after[uid], sign, cap)
            log.deposit(uid, li, float(reward), t, e, delta, outcome, after[uid])
        return result

    pp.chat_grown_deposit, il.SpikingInteractionLearner.interact = deposit, interact
    try:
        yield log
    finally:
        pp.chat_grown_deposit, il.SpikingInteractionLearner.interact = orig_deposit, orig_interact


def replay_one(stored):
    """Replay one stored N-B row under the recording; (identical, record)."""
    from snn_data_lake.instruments import g10_why_not_learned as wnl

    log = Log()
    with recording(log):
        row = wnl.nb_run(stored["seed"], stored["id"])
    return _canon(row) == _canon(stored), {
        "seed": stored["seed"],
        "id": stored["id"],
        **log.record(),
    }


def replay_all(stored_path, out):
    """Every stored row of one seed, in stored order, once; stops at the first non-identical replay."""
    out = pathlib.Path(out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists (the replay runs once)")
    rows = [json.loads(x) for x in open(stored_path) if x.strip()]
    with out.open("x") as sink:
        for stored in rows:
            identical, rec = replay_one(stored)
            sink.write(
                json.dumps({"look": LOOK, "identical": identical, **rec}, sort_keys=True) + "\n"
            )
            sink.flush()
            if not identical:
                raise SystemExit(
                    f"IDENTITY RED: {stored['id']} seed {stored['seed']} replayed differently"
                )


def selfcheck():
    log = Log()
    log.deposit(1, 0, 1.0, 3, 0.5, 0.03, "applied", 0.03)
    log.deposit(1, 0, -1.0, 4, 0.25, -0.015, "applied", 0.015)
    assert classify(0.01, -0.03, 0.0, 1) == "clipped" and classify(0.5, 0.1, 0.5, 1) == "skipped"
    assert classify(0.5, 0.1, 0.6, 1) == "applied" and classify(0.5, 0.1, 0.7, 1) == "mismatch"
    u = log.record()["units"][0]
    assert u["n"] == 2 and abs(u["mean_term"] + u["cov_term"] - u["sum_de"]) < 1e-12
    print("g10_selection_s0 self-check OK")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        selfcheck()
        return 0
    if argv[0] == "replay":  # replay STORED_ROWS OUT
        replay_all(argv[1], argv[2])
        return 0
    raise SystemExit(f"unknown command {argv[0]!r}")


if __name__ == "__main__":
    sys.exit(main())
