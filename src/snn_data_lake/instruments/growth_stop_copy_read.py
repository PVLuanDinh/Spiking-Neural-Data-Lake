# ruff: noqa: E501
"""Growth-stop COPY READ (growth-stop-eps-design-1205.md section 10.2; pre-data plan
growth-stop-copy-read-PLAN-DRAFT-1205.md r1). A twin replay, read-only, on a COPY of a home:

    python -m snn_data_lake.instruments.growth_stop_copy_read PATH/TO/COPY/OF/brain_lake.bin OUT_DIR \
        [--seed S] [--refit-every N] [--buffer-cap N] [--eps-tol X] [--T N] [--max-learner-bytes N]

The construction values default to the live Brain's (a Brain built with refit_every=20 builds NeurogenesisSelfImprove(
buffer_cap=1000, eps_tol=0.28, T=15, l_max=None); the seed is the Brain's seed and MUST be given for the
home being read). They are written in the first output line with the copy's byte size and sha256, before any fit.

What it does, and nothing else:
1. Walks the copy once, "rb", with the GAP4 step 11 tool's bounded walk (no BinLog, no repair), and folds the
   percept events with the engine's own reader (`hydrate_transitions`, every admitted pair in lake order). The
   fold's refusals are the engine's and are reported. The live home is never opened.
2. Feeds the pairs, in lake order, into ONE fresh NeurogenesisSelfImprove (CPU, no Brain, no ledger, no lake, no
   sinks, no growth gate, no online readout): each pair is buffered exactly as `observe` buffers it (same cap,
   same eviction) and followed by one sleep tick, so a refit runs every `refit_every` pairs (the live sleep
   schedule is not journaled; disclosed).
3. At each refit the engine's own fit call is TWINNED: a copy of the model, with an identical generator state,
   identical inputs and incumbent, fits under a3' (option value stop_rule="a3"; design note
   section 14); the engine continues on its own ("absolute") fit
   and its own prune. Per refit: index, ticks, m, n_tr, units before, units after under each rule, whether each
   fit ended on the eps stop, and each fit's held-out accuracy on the engine's held-out slice (report only).
4. BLOCK = the "absolute" fit ended on the eps stop with k units and the a3' fit ended with more than k. An a3'
   fit ending with FEWER units than "absolute" fails the whole read, at every m (plan 3.6; a3' never stops where
   "absolute" does not). Non-eps ends (l_max, saturation, patience) are not distinguished.
5. The judged run uses the nominal cadence (one refit per refit_every pairs); ONE sensitivity run at cadence 40
   follows it, report only. Percept events carry no time, and the only time-like learner rows ("sleep") are
   written for learner-affecting sleep ticks only, not for every grower tick, so they cannot place refits.

Output (OUT_DIR, outside the home): copy-read.jsonl, one JSON line per refit, then a summary line. Units added
are per refit only, never a cumulative total. Report as "on the real stream, twin trajectory". A crash is a
crashed row and the read is unread, never re-run with other settings."""

import argparse
import copy
import hashlib
import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

LIVE = {"refit_every": 20, "buffer_cap": 1000, "eps_tol": 0.28, "T": 15}
SENSITIVITY_CADENCE = 40


def _step11_walk():
    # the step 11 count was promoted to instruments/gap4_refusal_count (2026-12-10, P4c)
    from snn_data_lake.instruments import gap4_refusal_count as mod

    return mod.walk, mod.MAX_LEARNER_BYTES


def pairs_from_copy(path, cap):
    """(pairs, fold report, census) from a copy of a lake: every admitted pair in lake order."""
    from snn_data_lake.substrate import home, learner_events

    walk, _ = _step11_walk()
    census, kept, next_session = walk(path, cap)
    if kept is None:
        raise SystemExit(f"learner-event payloads pass {cap} bytes; rerun with a larger cap")
    real = home.load_episodes
    home.load_episodes = lambda **_kw: kept
    try:
        events, scan_refusals, _ = learner_events.scan_learner_events(
            tuple(learner_events.KIND_SPECS), path=path
        )
    finally:
        home.load_episodes = real
    return pairs_from_events(events, next_session) + (
        {"census": census, "scan_refusals": scan_refusals},
    )


def pairs_from_events(events, next_session):
    """The engine's own fold, run as the booting process would (it proves the last session's
    prototypes), plus the strict fold's refusals for the report."""
    from snn_data_lake.growth.neurogenesis_engine import hydrate_transitions

    lenient = hydrate_transitions(
        events, width=None, n_units=10**9, buffer_cap=10**12, current_session=next_session
    )
    strict = hydrate_transitions(events, width=None, n_units=None, buffer_cap=10**12)
    fold = {
        "pairs": len(lenient["x"]),
        "refusals": lenient["refusals"],
        "strict_refusals": strict["refusals"],
        "strict_pairs": len(strict["x"]),
        "percept_events": sum(e.get("kind") == "percept" for e in events),
    }
    return list(zip(lenient["x"], lenient["y"], strict=True)), fold


def _feed(engine, x, y):
    """`NeurogenesisSelfImprove.observe`'s buffering lines for one admitted pair (same cap, same
    eviction, same counters); the live instrument and the sink are not part of a refit's input."""
    engine._awake = True  # observe's wake mark: the next tick begins a new sleep (T5 commits)
    engine._buf_x.append([float(v) for v in x])
    engine._buf_y.append(int(y))
    engine.transitions_buffered += 1
    engine._appended += 1
    if len(engine._buf_x) > engine.buffer_cap:
        engine._buf_x.pop(0)
        engine._buf_y.pop(0)
    engine._categories.add(int(y))
    engine.observed += 1


class _Twin:
    """Twins every NGSNN.fit the engine makes during a tick (class-level wrapper, restored on exit)."""

    def __init__(self, engine):
        self.engine, self.rows, self.active = engine, [], False

    def __enter__(self):
        from snn_data_lake.growth.ng_snn import NGSNN

        self.cls, self.orig = NGSNN, NGSNN.fit
        twin = self

        def fit(model, X, y, **kw):
            if not twin.active or getattr(model, "_copy_read_twin", False):
                return twin.orig(model, X, y, **kw)
            model.stop_rule = "absolute"  # the read follows the old rule's own path
            other = twin.clone(model)
            fits = {}
            for name, m in (("a3", other), ("absolute", model)):
                hit = twin.watch(m)
                twin.orig(m, X, y, **kw)
                fits[name] = (m, hit[0])
            twin.record(X, y, kw, fits)
            return model

        NGSNN.fit = fit
        return self

    def __exit__(self, *exc):
        self.cls.fit = self.orig

    @staticmethod
    def clone(model):
        import torch

        other = copy.copy(model)
        other.g = torch.Generator(device="cpu")
        other.g.set_state(model.g.get_state())
        other.signs = None if model.signs is None else list(model.signs)
        other.stop_rule = "a3"
        other._copy_read_twin = True
        return other

    @staticmethod
    def watch(model):
        """Record whether the fit's eps stop fired (the instance's own `_stop_reached`)."""
        hit, real = [False], type(model)._stop_reached

        def stop(E, yc_norm):
            out = real(model, E, yc_norm)
            hit[0] = hit[0] or out
            return out

        model._stop_reached = stop
        return hit

    def record(self, X, y, kw, fits):
        import torch

        from snn_data_lake.growth.ng_snn import marginal_holdout, refit_holdout

        eng = self.engine
        n = len(eng._buf_x)
        _, va = marginal_holdout(eng._buf_y, refit_holdout(n))
        x_te = torch.tensor([eng._buf_x[i] for i in va], dtype=torch.float32)
        y_te = torch.tensor([eng._buf_y[i] for i in va], dtype=torch.long)
        init = kw.get("init_W")
        row = {
            "refit": len(self.rows),
            "ticks": eng.ticks,
            "m": int(fits["absolute"][0].m),
            "n_tr": int(X.shape[0]),
            "units_before": 0 if init is None else int(init.shape[0]),
        }
        for name, (m, eps) in fits.items():
            del m._stop_reached
            row[f"units_{name}"] = int(m.W.shape[0])
            row[f"eps_stop_{name}"] = bool(eps)
            pred = m.decide(m._rates(x_te, m.W, m.b))
            row[f"heldout_acc_{name}"] = (
                float((pred.cpu() == y_te).float().mean()) if len(va) else None
            )
        row["block"] = row["eps_stop_absolute"] and row["units_a3"] > row["units_absolute"]
        row["units_added"] = row["units_a3"] - row["units_absolute"] if row["block"] else 0
        row["a3_fewer"] = row["units_a3"] < row["units_absolute"]
        self.rows.append(row)


def twin_replay(pairs, *, seed, refit_every, buffer_cap, eps_tol, T, twin=True):
    """(engine, per-refit rows). twin=False runs the same loop with no wrapper (the identity red)."""
    from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove

    engine = NeurogenesisSelfImprove(
        refit_every=refit_every,
        buffer_cap=buffer_cap,
        eps_tol=eps_tol,
        T=T,
        seed=seed,
        device="cpu",
    )
    if not twin:
        for x, y in pairs:
            _feed(engine, x, y)
            engine.tick()
        return engine, []
    with _Twin(engine) as tw:
        for x, y in pairs:
            _feed(engine, x, y)
            tw.active = True
            try:
                engine.tick()
            finally:
                tw.active = False
    return engine, tw.rows


def _code():
    """The commit this driver runs from, and whether the tree differs from it."""
    root = Path(__file__).resolve().parent

    def git(*args):
        return subprocess.run(
            ["git", *args], cwd=root, capture_output=True, text=True, check=True
        ).stdout.strip()

    return {"code_sha": git("rev-parse", "HEAD"), "code_dirty": bool(git("status", "--porcelain"))}


def summary(rows):
    """The read's summary line. Any a3-fewer row fails the read (plan 3.6)."""
    return {
        "summary": True,
        "refits": len(rows),
        "blocked_stops": sum(r["block"] for r in rows),
        "blocks": [[r["refit"], r["units_added"]] for r in rows if r["block"]],
        "refits_by_m": dict(sorted(Counter(r["m"] for r in rows).items())),
        "a3_fewer": [r["refit"] for r in rows if r["a3_fewer"]],
        "read": "FAILED: a3 ended with fewer units than absolute"
        if any(r["a3_fewer"] for r in rows)
        else "READ",
        "label": "on the real stream, twin trajectory",
    }


def main(argv):
    p = argparse.ArgumentParser()
    p.add_argument("copy")
    p.add_argument("out_dir")
    p.add_argument("--seed", type=int, required=True)
    # A+B 23:02Z: where the seed came from, written into every row ("read-only from the live home's
    # configuration: ..." or "assumed: ..."); the block list is conditional on it
    p.add_argument("--seed-source", required=True)
    p.add_argument("--refit-every", type=int, default=LIVE["refit_every"])
    p.add_argument("--buffer-cap", type=int, default=LIVE["buffer_cap"])
    p.add_argument("--eps-tol", type=float, default=LIVE["eps_tol"])
    p.add_argument("--T", type=int, default=LIVE["T"])
    p.add_argument("--max-learner-bytes", type=int, default=None)
    a = p.parse_args(argv)
    from snn_data_lake.substrate import home

    copy_path = Path(a.copy).resolve()
    out = Path(a.out_dir).resolve()
    try:
        live = Path(home.knowledge_path()).resolve().parent
    except Exception:
        live = None
    if live is not None and (copy_path.is_relative_to(live) or out.is_relative_to(live)):
        raise SystemExit("refused: the copy and the output must both be outside the live home")
    out.mkdir(parents=True, exist_ok=False)
    digest = hashlib.sha256()
    with open(copy_path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            digest.update(block)
    config = {
        "seed": a.seed,
        "refit_every": a.refit_every,
        "buffer_cap": a.buffer_cap,
        "eps_tol": a.eps_tol,
        "T": a.T,
    }
    code = _code()
    lines = out / "copy-read.jsonl"
    with open(lines, "w") as f:
        f.write(
            json.dumps(
                {
                    "copy_bytes": os.path.getsize(copy_path),
                    "copy_sha256": digest.hexdigest(),
                    **config,
                    **code,
                },
                sort_keys=True,
            )
            + "\n"
        )
        f.flush()
        try:
            _, cap = _step11_walk()
            pairs, fold, scan = pairs_from_copy(str(copy_path), a.max_learner_bytes or cap)
            f.write(json.dumps({"fold": fold, **scan, **code}, sort_keys=True) + "\n")
            if not pairs:
                f.write(
                    json.dumps({"summary": True, "read": "NOT EXERCISED: no admitted pair", **code})
                    + "\n"
                )
                return
            # A (23:07Z): every row carries the code sha, so a row is tied to its stop rule
            tag = {"seed": a.seed, "seed_source": a.seed_source, **code}
            # the judged run at the nominal cadence, then ONE sensitivity run at cadence 40 (A+B
            # 23:02Z: report only, judges nothing; the live sleep schedule is not journaled)
            for cadence, role in ((a.refit_every, "judged"), (SENSITIVITY_CADENCE, "report only")):
                _, rows = twin_replay(pairs, **{**config, "refit_every": cadence})
                for r in rows:
                    f.write(json.dumps({**r, **tag, "cadence": cadence}, sort_keys=True) + "\n")
                s = {**summary(rows), **tag, "cadence": cadence, "role": role}
                s["label"] += f", conditional on seed {a.seed} ({a.seed_source})"
                f.write(json.dumps(s, sort_keys=True) + "\n")
        except Exception as exc:
            f.write(
                json.dumps({"crashed": f"{type(exc).__name__}: {exc}", "read": "UNREAD", **code})
                + "\n"
            )
            raise


def _selfcheck():
    """Bare invocation (promoted 2026-12-10, P4c): a planted stream through the twin replay. The
    absolute path equals the untwinned loop byte for byte, and the read names no a3-fewer refit."""
    import random

    r = random.Random(0)
    percepts = []
    for _ in range(81):
        c = r.randrange(3)
        percepts.append(([float(c == k) + 0.5 * r.random() for k in range(6)], c))
    pairs = [(percepts[i - 1][0], percepts[i][1]) for i in range(1, len(percepts))]
    cfg = {"seed": 3, "refit_every": 20, "buffer_cap": 200, "eps_tol": 0.28, "T": 15}
    twinned, rows = twin_replay(pairs, **cfg)
    plain, _ = twin_replay(pairs, twin=False, **cfg)
    assert rows and twinned.trajectory == plain.trajectory, "the twin moved the engine's own fit"
    assert summary(rows)["read"] == "READ", summary(rows)
    print(f"growth_stop_copy_read self-check OK: {len(rows)} twinned refits")


if __name__ == "__main__":
    main(sys.argv[1:]) if sys.argv[1:] else _selfcheck()
