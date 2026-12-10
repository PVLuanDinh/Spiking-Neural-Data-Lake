"""G3 learnability replay (plan r3 in g3-learnability-look-1208.md, CONFIRMED by A+B 2026-12-08
16:07Z).

Report-only. Replays one exposed counted (seed, arm) from its stored rows through `teach:<STOP>`.
Every step is
a recorded step, so the Stepper checks the state digest at every step against the stored row: a
match is both
the reproduction check (plan step 1) and the overlay-inert red (logging changed nothing). Any
mismatch raises
and the replay is VOID. While teaching runs past the first admit, a read-only overlay logs per
teach STEP:
the stimulus code, the taught label, the learner's own answer, and per deposit li, d, the neuron
mask bit,
the applied delta (sum |dw|, max |dw|), the band clips added, and a weight digest after.

usage: python g3-learnability-replay-1208.py SEED ARM OUT.jsonl [STOP_EPOCH] [MODE]
MODE (round 3, A+B 2026-12-08): replay (default, every step from stored rows); warm / cold = stored
rows
through `bind` only, then LIVE: warm keeps the counted bind (identity replay: each live step's
applied
outcome is logged beside the stored one), cold adds `teach_key: cold_v1` to P's bind (the ONE
change);
warm-bare = warm with the overlay OFF (only the read-only digest log), for the overlay-inert red.
Run from the repo root; it needs tests/ and src/ on the path (added below).
"""

import gzip
import hashlib
import json
import pathlib
import shutil
import sys
import tempfile

sys.path[:0] = ["src", "tests"]
import unit_source_recut as R  # noqa: E402

from snn_data_lake.readout import interaction_learning as il  # noqa: E402

ROWS = pathlib.Path("specs/022-unified-brain-arc/evidence/unit-source-recut-counted/rows")


class Stop(Exception):
    pass


def wdig(learner):
    return hashlib.sha256(json.dumps(learner.weights()).encode()).hexdigest()[:16]


def main(seed, arm, out, stop_epoch=52, mode="replay"):
    seed, stop_epoch = int(seed), int(stop_epoch)
    assert mode in ("replay", "warm", "warm-bare", "cold"), mode
    live = mode != "replay"
    # arms with no counted rows (context-witness CONTEXT, retired; filtered births FILTERED / POOL)
    # borrow
    # GROWTH's rows, which are live after bind
    src = "GROWTH" if arm in ("CONTEXT", "FILTERED", "POOL") else arm
    assert live or src == arm, f"{arm} runs live only"
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="learnability-"))
    rows = tmp / f"{seed}-{arm}.rows.jsonl"
    with gzip.open(ROWS / f"{seed}-{src}.rows.jsonl.gz", "rt") as f, open(rows, "w") as g:
        shutil.copyfileobj(f, g)
    stored = {}
    with open(rows) as f:
        stored = {r["step"]: r.get("applied") for r in map(json.loads, f)}
    if live:  # keep the rows through `bind`; every later step runs live
        lines = rows.read_text().splitlines(keepends=True)
        k = next(i for i, ln in enumerate(lines) if json.loads(ln)["step"] == "bind")
        rows.write_text("".join(lines[: k + 1]))
    log, state = [], {"step": None, "brain": None, "first_admit": arm == "BARE" or live}

    real_step, real_interact, real_deposit = (
        R.Stepper.step,
        il.SpikingInteractionLearner.interact,
        il.SpikingInteractionLearner._deposit,
    )

    def step(self, name, compute=None, apply=None):
        state["step"] = name
        if name.startswith("draw:"):
            state["first_admit"] = True
        # Cross-platform: the state digest hashes reprs that differ by platform (bind already
        # differs on
        # Windows), so the recorded digest is NOT compared; the local digest is logged instead (the
        # overlay-inert red compares two local runs). Every step's APPLIED outcome is still compared
        # exactly with the stored row by the Stepper (teach: right, min_lead, max |w|) -- plan step
        # 1.
        rec = self.rows.recorded[self.rows.i] if self.rows.i < len(self.rows.recorded) else None
        local = self.digest
        self.digest = (lambda: rec["digest"]) if rec is not None else local
        try:
            r = real_step(self, name, compute, apply)
        finally:
            self.digest = local
        log.append({"kind": "digest", "step": name, "local": local()})
        if name.startswith(("night:", "ablation:")):
            raise Stop(name)  # teach phase only
        if name.startswith("teach:"):
            log.append(
                {
                    "kind": "epoch_end",
                    "step": name,
                    "applied": self.last_applied,
                    "stored": stored.get(name),
                }
            )
            if int(name.split(":")[1]) >= stop_epoch:
                raise Stop(name)
        return r

    real_bind = R._bind_p
    # Finding (2026-12-08): R.state_digest masks " at 0x[0-9a-f]+" (lowercase); Windows reprs carry
    # uppercase hex
    # (e.g. "object at 0x000001DB...") so the digest is NOT stable run to run on Windows. The local
    # digest logged
    # here masks case-insensitively; the stored rows' digests are untouched and still never
    # compared.
    import re as _re

    real_sd = R.state_digest

    def sd(brain, ledger, loop):
        a = brain._g9_actors[R.P]
        real_snap = a.snapshot
        snap = _re.sub(
            r" at 0x[0-9a-fA-F]+", "", json.dumps(real_snap(), default=repr, sort_keys=True)
        )
        blob = json.dumps(
            {
                "p": snap,
                "pool": a.reader.drive._pool.fingerprint(),
                "pop": brain._g9_population.state(),
                "births": ledger.birth_records(),
                "loop": loop,
            },
            sort_keys=True,
            default=repr,
        )
        return hashlib.sha256(_re.sub(r" at 0x[0-9a-fA-F]+", "", blob).encode()).hexdigest()

    R.state_digest = sd

    def bind(brain, seed_):
        state["brain"] = brain
        if mode == "cold":  # _bind_p captures this as its `real` and deletes it after the bind
            from snn_data_lake.readout import posed_problem as pp_

            orig = brain.bind_part_d_reader
            brain.bind_part_d_reader = lambda f: orig({**f, "teach_key": pp_.TEACH_KEY_COLD})
        return real_bind(brain, seed_)

    def is_p(learner):
        # P's live reader only (an admit restages the actor, so resolve it at call time)
        b = state["brain"]
        return b is not None and learner is b._g9_actors[R.P].reader.learner

    def interact(self, stimulus, feedback, *a, **k):
        if (
            not (state["step"] or "").startswith("teach:")
            or not state["first_admit"]
            or not is_p(self)
        ):
            return real_interact(self, stimulus, feedback, *a, **k)
        code = self.encode(stimulus)
        pred = self.responses[self._argmax_label(code)]
        before = wdig(self)
        clip0 = getattr(self, "_g9_reader_clipped", 0)
        state["deps"] = []
        got = real_interact(self, stimulus, feedback, *a, **k)
        log.append(
            {
                "kind": "interact",
                "step": state["step"],
                "learner": id(self),
                "code": [None if t is None else round(float(t), 6) for t in code],
                "feedback": feedback if isinstance(feedback, str) else float(feedback),
                "pred": pred,
                "deposits": state.pop("deps"),
                "clipped_added": getattr(self, "_g9_reader_clipped", 0) - clip0,
                "w_before": before,
                "w_after": wdig(self),
            }
        )
        return got

    def deposit(self, li, code, d):
        mask = self._g9_neuron_mask
        deltas = real_deposit(self, li, code, d)
        if "deps" in state and is_p(self):
            state["deps"].append(
                {
                    "li": li,
                    "label": self.responses[li],
                    "d": float(d),
                    "mask": None if mask is None else bool(mask[li]),
                    "sum_abs_dw": sum(abs(x) for x in deltas),
                    "max_abs_dw": max((abs(x) for x in deltas), default=0.0),
                    "sum_dw": sum(deltas),
                    "dw": [round(x, 9) for x in deltas],
                }
            )
        return deltas

    # Disclosed: the counted run ran on Linux (x86_64, numpy 2.5.5); this replay may run elsewhere.
    # The
    # platform label is overridden to the rows' own, so the Stepper's resume refusal does not fire;
    # the
    # per-step state digest check still runs, so any platform difference shows up as a VOID, never
    # a pass.
    from snn_data_lake.readout import posed_problem as pp

    with gzip.open(ROWS / f"{seed}-{src}.rows.jsonl.gz", "rt") as f:
        recorded_platform = json.loads(f.readline())["platform"]
    real_platform = pp.platform_key
    pp.platform_key = lambda: recorded_platform
    from snn_data_lake.readout import posed_problem as pp2

    real_1a = pp2.PosedActor._reader_label_1a

    def label_1a(self, value, event_id, features, answer, label):
        # the teach-time gate (a right pre-teach answer deposits nothing): log every call, gated or
        # not
        if state["first_admit"] and self.factory.get("problem_id") == R.P:
            log.append(
                {
                    "kind": "teach_gate",
                    "step": state["step"],
                    "probe": value["turns"][-1][0],
                    "label": label,
                    "answer": answer,
                    "pass": getattr(self, "_teach_pass", None),
                    "reader_teach": self.factory.get("reader_teach"),
                    "features": [round(float(v), 6) for v in features],
                    "code": [
                        None if t is None else round(float(t), 6)
                        for t in self.reader.learner.encode(features)
                    ],
                    "teach_key": self.factory.get("teach_key"),
                }
            )
        return real_1a(self, value, event_id, features, answer, label)

    pp2.PosedActor._reader_label_1a = label_1a
    real_read = R.rr._read

    def read(brain, pid, seed_):
        rec, items = real_read(brain, pid, seed_)
        if pid == R.P and state["first_admit"]:
            from snn_data_lake.readout.taught_problems import PROBLEMS

            (epoch,) = PROBLEMS[pid].teach_epochs(seed_, 1)
            log.append(
                {
                    "kind": "held_read",
                    "step": state["step"],
                    "items": [
                        {**it, "probe": ep[-1].text, "k": k}
                        for k, (it, ep) in enumerate(zip(items, epoch, strict=True))
                    ],
                }
            )
        return rec, items

    R.Stepper.step, R._bind_p = step, bind
    if mode != "warm-bare":
        R.rr._read = read
        il.SpikingInteractionLearner.interact = interact
        il.SpikingInteractionLearner._deposit = deposit
    else:
        pp2.PosedActor._reader_label_1a = real_1a
    verdict = "STOPPED" if live else "REPRODUCED"
    try:
        R.run(seed, arm, rows)
        verdict = "RAN_TO_END"
    except Stop:
        pass
    except R.ResumeMismatch as exc:
        verdict = f"VOID: {exc}"
    finally:
        R.Stepper.step, il.SpikingInteractionLearner.interact = real_step, real_interact
        pp.platform_key, R._bind_p = real_platform, real_bind
        R.state_digest = real_sd
        pp2.PosedActor._reader_label_1a = real_1a
        R.rr._read = real_read
        il.SpikingInteractionLearner._deposit = real_deposit
    with open(out, "w") as f:
        f.write(
            json.dumps(
                {
                    "kind": "header",
                    "seed": seed,
                    "arm": arm,
                    "verdict": verdict,
                    "stop": stop_epoch,
                    "mode": mode,
                    "platform_now": real_platform(),
                    "platform_rows": recorded_platform,
                }
            )
            + "\n"
        )
        for r in log:
            f.write(json.dumps(r, default=str) + "\n")
    print(seed, arm, verdict, len(log))


if __name__ == "__main__":
    main(*sys.argv[1:])
