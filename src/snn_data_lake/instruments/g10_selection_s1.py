r"""G10 selection-learning row, step S1 (criteria g10-selection-learning-row-DRAFT r1, PR 28 6cebe3e0, section 4;
A+B 21:49Z): a DEV, REPORT-ONLY read of cause B's two arms against a control, on the same 64 spent N-B runs
(seeds 9922, 9923; ids as stored), band ON in every arm. It cannot adopt anything: adoption needs a fresh
confirmatory block written before data.

Arms (each a switch on the instrument's own run; nothing in the engine changes):
- 1-0: band ON, the rule untouched (the control every arm is read against).
- 1a error-gated: the +1 deposit on the target's grown outputs is made only when the learner's answer was wrong;
  today's -1 on the wrong answer stays.
- 1b global centring: d minus a running per-label mean of d (the cumulative mean of the d values that label's
  grown deposits received before this one, causal: the current d is excluded; builder's choice, disclosed: no
  rate parameter, so early transients persist in the mean).
Only the GROWN output deposit (`posed_problem.chat_grown_deposit`) sees the changed d; the readout neurons'
own R-STDP deposit is today's rule in every arm (the row is about grown outputs).

Band ON = the population's `out_band` (the ratchet clip at the stack's w_max) plus the band-keyed stop
(`GrowthLoop(stop_rule="band")`), set by wrapping `ArmLearner._install` and `Grower.pose_arm` for the run.
Each run goes through `g10_why_not_learned.nb_run` (the N-B row shape) under S0's recording (the fixed item
table, PR 44 daed9ba5, with the band clip classified). NO CONSUMER (P3): its tests and the one dev read.
"""

import contextlib
import json
import pathlib
import sys

LOOK = "G10 selection S1 dev read (report only; cannot adopt)"
ARMS = ("1-0", "1a", "1b")


class Rule:
    """The grown deposit's d under one arm."""

    def __init__(self, arm):
        if arm not in ARMS:
            raise ValueError(f"unknown arm {arm!r}; arms are {ARMS}")
        self.arm = arm
        self._sum, self._n = {}, {}
        self.first = None  # the first grown deposit's raw and centred d: the causal red reads it

    def d(self, *, li, d, target, answer):
        if self.arm == "1a":
            out = 0.0 if (li == target and answer == target) else d
        elif (
            self.arm == "1b"
        ):  # causal: the mean of EARLIER d on this label (the current d excluded)
            n = self._n.get(li, 0)
            mean = self._sum.get(li, 0.0) / n if n else 0.0
            self._sum[li] = self._sum.get(li, 0.0) + d
            self._n[li] = n + 1
            out = d - mean
        else:
            out = d
        if self.first is None:
            self.first = {"raw": d, "centred": out}
        return out


@contextlib.contextmanager
def arm_switches(arm, seen):
    """Band ON + the arm's grown-deposit rule for one run; every original restored on exit. `seen` collects
    what was actually switched (the band red reads it)."""
    from snn_data_lake.growth import grower
    from snn_data_lake.growth.grown_code import label_band
    from snn_data_lake.instruments import growth_campaign as gc
    from snn_data_lake.readout import interaction_learning as il
    from snn_data_lake.readout import posed_problem as pp

    rule = Rule(arm)
    seen.update(argmax_before_deposit={}, answers_checked=0, answers_agree=0)
    trial = {}  # the current teaching trial: target and the learner's own answer
    o_install, o_pose = gc.ArmLearner._install, grower.Grower.pose_arm
    o_argmax, o_interact = (
        il.SpikingInteractionLearner._argmax_label,
        il.SpikingInteractionLearner.interact,
    )
    o_deposit = pp.chat_grown_deposit

    def install(self, units):
        o_install(self, units)
        self.learner._g9_context["out_band"] = True
        seen["out_band"] = True
        seen["w_max"] = label_band(self.learner)

    def pose_arm(self, *args, **kwargs):
        kwargs["stop_rule"] = "band"
        seen["stop_rule"] = "band"
        return o_pose(self, *args, **kwargs)

    def argmax(self, code):
        pred = o_argmax(self, code)
        if trial.get("open") and not trial.get("deposited"):
            trial["calls"] = trial.get("calls", 0) + 1
            trial.setdefault("answer", pred)  # interact's first call: the answer before the update
        return pred

    def interact(self, stimulus, feedback, *args, **kwargs):
        taught = isinstance(feedback, str) and feedback in self.responses
        trial.clear()
        if taught:
            trial.update(open=True, target=self.responses.index(feedback))
        try:
            given = o_interact(self, stimulus, feedback, *args, **kwargs)
            if taught:  # the 1a red: one pre-deposit call, and its answer is interact's own
                calls = str(trial.get("calls", 0))
                hist = seen["argmax_before_deposit"]
                hist[calls] = hist.get(calls, 0) + 1
                seen["answers_checked"] += 1
                seen["answers_agree"] += trial.get("answer") == self.responses.index(given)
            return given
        finally:
            trial.clear()

    def deposit(ixn, li, code, reward):
        if trial.get("open"):
            trial["deposited"] = True
        if "answer" in trial:
            reward = rule.d(li=li, d=float(reward), target=trial["target"], answer=trial["answer"])
        return o_deposit(ixn, li, code, reward)

    gc.ArmLearner._install, grower.Grower.pose_arm = install, pose_arm
    il.SpikingInteractionLearner._argmax_label = argmax
    il.SpikingInteractionLearner.interact = interact
    pp.chat_grown_deposit = deposit
    try:
        yield rule
    finally:
        gc.ArmLearner._install, grower.Grower.pose_arm = o_install, o_pose
        il.SpikingInteractionLearner._argmax_label = o_argmax
        il.SpikingInteractionLearner.interact = o_interact
        pp.chat_grown_deposit = o_deposit


def s1_run(seed, pid, arm, *, epochs=None):
    """One (seed, id, arm): the N-B row under the arm's switches, with S0's log (item table carried)."""
    from snn_data_lake.instruments import g10_selection_s0 as s0
    from snn_data_lake.instruments import g10_why_not_learned as wnl

    if arm not in ARMS:
        raise ValueError(f"unknown arm {arm!r}; arms are {ARMS}")
    seen = {}
    log = s0.Log()
    # order: the arm's deposit wraps S0's recorder, so the log sees the d the arm deposits
    with s0.recording(log), arm_switches(arm, seen) as rule:
        row = wnl.nb_run(seed, pid, epochs=epochs)
    rec = log.record()
    out = {
        "look": LOOK,
        "arm": arm,
        "seed": seed,
        "id": pid,
        "band": {"out_band": seen.get("out_band", False), "stop_rule": seen.get("stop_rule")},
        "w_max": seen.get("w_max"),
        "max_abs_out": rec["max_abs_out"],
        "first_trial": rec["trials"][0] if rec["trials"] else None,
        "first_deposit": rule.first,
        "answers_checked": seen["answers_checked"],
        "answers_agree": seen["answers_agree"],
        "argmax_before_deposit": seen["argmax_before_deposit"],
        "nb": row,
        "log": rec,
    }
    out["fault"] = fault(out)
    return out


def fault(row):
    """A+B 22:03Z: max |grown out| above w_max (or no band at all) = INSTRUMENT FAULT; that arm's read
    is refused."""
    w = row["w_max"]
    return "INSTRUMENT FAULT" if w is None or row["max_abs_out"] > w else None


def s1_all(stored_path, arm, out):
    """Every stored N-B (seed, id) of one seed file, in stored order, once, under one arm."""
    out = pathlib.Path(out)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists (each arm runs once)")
    rows = [json.loads(x) for x in open(stored_path) if x.strip()]
    with out.open("x") as sink:
        for stored in rows:
            sink.write(json.dumps(s1_run(stored["seed"], stored["id"], arm), sort_keys=True) + "\n")
            sink.flush()


def selfcheck():
    assert Rule("1a").d(li=0, d=1.0, target=0, answer=0) == 0.0
    c = Rule("1b")
    assert (
        c.d(li=0, d=1.0, target=0, answer=1) == 1.0 and c.d(li=0, d=1.0, target=0, answer=0) == 0.0
    )
    assert Rule("1-0").d(li=1, d=-1.0, target=0, answer=1) == -1.0
    print("g10_selection_s1 self-check OK")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        selfcheck()
        return 0
    if argv[0] == "run":  # run STORED_ROWS ARM OUT
        s1_all(argv[1], argv[2], argv[3])
        return 0
    raise SystemExit(f"unknown command {argv[0]!r}")


if __name__ == "__main__":
    sys.exit(main())
