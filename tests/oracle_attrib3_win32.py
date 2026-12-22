"""Oracle fresh block 1214, "If C again" step (1), ADDENDUM (2026-12-15, reviewer lens B): a
separate, dated driver beside tests/oracle_attrib2_win32.py (6b4d8860a, unchanged). DIAGNOSIS ONLY,
read-only, win32, real packs, T4 forced off, the same fresh dev seeds 54100-54115 (board claim
owed). Knockouts reproduce the pre-T5 / main seed only in `_l_cell`'s configuration (persist=False,
full_history=False), not a general pre-T5 tree; oldseed restores the seed only (lens B folds). It
reuses attrib2's _setup / spy / _cell shape and adds:

  1. point 3f3bacb35 (T5: gate read once, commit skipped while closed) against its first parent
     f83b6e397 (both carry `_l_cell` and `memory_diagnostic.rb6_stream`);
  2. two knockouts on the landing head f0ea04b74, applied by monkeypatch in _setup (as the T4
     force-off), selected by --knockout; rows are labelled e.g. "f0ea04b74+t5off":
       t5off   -- the T5 commit/prune path behaves as on a tree without T5: grower.commit_percept
                  is replaced by a stub that returns None (the original never runs), and grower's
                  admit_percept / restore_percept are wrapped to leave engine._pending empty, so
                  `protect` in _refit_once is [] and NGSNN.prune_unearned runs with eligible=None
                  (the pre-T5 prune). No module constant gates T5 on this tree: methods are patched.
       oldseed -- neurogenesis_engine.refit_seed returns the engine seed for every refit, which
                  is what main 697c0961b passes (`NGSNN(..., seed=self.seed)`, pre c2418a746);
       oldtie  -- (amendment 2026-12-16, before seed 1) candidate_lifecycle.select_block AND
                  draw_and_score are main 697c0961b's verbatim (float32 Eq. 6 score + passes *
                  1e12, torch.topk order; pre bf9ca4581, whose diff is exactly these two): the
                  seed-change thread's cause, the tie order with the fixed stop. Not the same as
                  that thread's drv.py oldtie (score.float() over the float64 score);
       fix_a3  -- REPORT ONLY, never a cause and never read by the decision: NGSNN.stop_rule =
                  "a3", the seed-change thread's candidate fix (PR 113), on the same seeds;
       oldtie_t5off, oldtie_oldseed -- REPORT ONLY, both parts at once, read against MAIN (seeds
                  equal to main, units gap): whether two knockouts together close the gap;
       oldtie_oldseed_t5off -- REPORT ONLY (2026-12-16 ~02:10Z): all three at once, read against
                  MAIN; the cloud bisect found it equal to main on 48/48, so a win32 row that is
                  not equal to main on every seed says a fourth difference exists;
  3. per-refit mechanism logging (spy only, nothing changes): units before / after the T5 commit,
     the commit's pruned / judged counts, the refit prune's count, the refusal cause, whether the
     model was replaced, and per-seed totals; and (2026-12-16, report only, never read by --read's
     decision) per T5 commit group: n_post, the window size and categories, and per eligible unit
     cost - base, hp_dropped (heldout_prune's drop, before retention / rescue), its top-responding
     category on the slice, top_margin, top_rows_train / top_rows_val and top_in_val.

Usage (Windows, from the landing lane; X is a worktree at the named sha, see the run list):

    set SNDL_LIVE_HOME_GUARD=1
    python -P tests\\oracle_attrib3_win32.py --checkout <wt at X> [--knockout t5off|oldseed]
        --out attrib3.jsonl

    runs:  X = 3f3bacb35                           (point)
           X = f83b6e397                           (its parent)
           X = f0ea04b74                           (landing anchor, --knockout none)
           X = f0ea04b74  --knockout t5off
           X = f0ea04b74  --knockout oldseed
           X = f0ea04b74  --knockout oldtie
           X = f0ea04b74  --knockout fix_a3           (report only)
           X = f0ea04b74  --knockout oldtie_t5off     (report only, read against main)
           X = f0ea04b74  --knockout oldtie_oldseed   (report only, read against main)
           X = f0ea04b74  --knockout oldtie_oldseed_t5off (report only, read against main)
           X = 697c0961b                           (main anchor)

    python -P tests\\oracle_attrib3_win32.py --read attrib3.jsonl [attrib2.jsonl]

Read prints attrib2's per-point table for every point present (attrib2's four and 3f3bacb35), the
knockouts against landing "none" on the same seeds, the main / landing anchors, and the decision
rule written before data in ORACLE-FRESH-BLOCK-PREDATA-1214.md (dated line 2026-12-15 ~21:30Z).
Rows append to --out (resumable per (head label, seed))."""

import argparse
import concurrent.futures as cf
import json
import math
import os
import statistics as st
import subprocess
import sys
import zlib

SEEDS = tuple(range(54100, 54116))  # fresh dev seeds, diagnosis only (pre-data "If C again")
WHY = (54100, 54101, 54102, 54103)  # refit seed logs kept for the first four
POINTS = {  # commit -> first parent; attrib2's four, then this addendum's
    "c2418a746": "0c99e9c8a",
    "e0478c561": "2969b1c7f",
    "39d750a9a": "07cd03379",
    "a271c38f4": "38717e7f5",
    "3f3bacb35": "f83b6e397",
}
LANDING, MAIN = "f0ea04b74", "697c0961b"
KNOCKOUTS = (
    "none",
    "t5off",
    "oldseed",
    "oldtie",
    "fix_a3",
    "oldtie_t5off",
    "oldtie_oldseed",
    "oldtie_oldseed_t5off",
)
DECIDING = ("t5off", "oldseed", "oldtie")  # the rest are report only, never read by the decision
# report only, read against main (lens A F5)
COMBINED = ("oldtie_t5off", "oldtie_oldseed", "oldtie_oldseed_t5off")
TIE = 1e-6  # test_real_percept_stream.TIE_TOL: a float32 residue is a tie
LOG = []  # (NGSNN seed, units after fit, crc32 of W) per fit, as attrib2
MECH = []  # one dict per refit (the mechanism log)
STATE = {
    "knockout": "none",
    "cur": None,
    "commit_runs": 0,
    "commit_stubbed": 0,
    "in_commit": False,
    "hp": None,
    "groups": [],
}


def _units(eng):
    m = getattr(eng, "_model", None)
    W = None if m is None else getattr(m, "W", None)
    return None if W is None else int(W.shape[0])


def _knockout(knockout, ne, gr):
    """Apply the knockout once per process (the patched names are looked up at call time)."""
    parts = set(knockout.split("_")) if knockout in COMBINED else {knockout}
    if "oldseed" in parts:
        ne.refit_seed = lambda seed, batch, tick: seed  # main 697c0961b: NGSNN(..., seed=self.seed)
    if "oldtie" in parts:  # main 697c0961b's select_block, verbatim (pre bf9ca4581 tie order)
        import torch

        from snn_data_lake.growth import candidate_lifecycle as lc

        def old_select(pool, delta, room, n_units, reverse=False):
            rank = pool.score + pool.passes.float() * 1e12
            k = min(delta, room)
            if reverse:
                n = int(rank.shape[0])
                top = [n - 1 - int(j) for j in torch.topk(rank.flip(0), k).indices.tolist()]
            else:
                top = torch.topk(rank, k).indices.tolist()
            keep = [
                int(j) for j in top if pool.score[j].item() > 0.0 or bool(pool.passes[j].item())
            ]
            if n_units == 0 and keep:
                zk = [j for j in keep if bool(pool.zero[j].item())]
                if zk:
                    keep = [j for j in keep if not bool(pool.zero[j].item())] + zk[:1]
            return keep

        def old_draw(model, d, Xsel, Esel, enorm, thresh, n_units):
            # main's draw_and_score verbatim (lens B fold F1): without it the landing's float64
            # ranking score reaches old_select and passing candidates never collapse to one rank
            poolW, poolb, poolscore, poolpass, poolzero = [], [], [], [], []
            for Lam in model.lambdas:
                P = model.t_cand
                Wp = ((torch.rand(P, d, generator=model.g) * 2 - 1) * Lam).to(model.device)
                bp = ((torch.rand(P, generator=model.g) * 2 - 1) * Lam).to(model.device)
                Sp = model._rates(Xsel, Wp, bp)
                C, score, spn = lc.eq6(Sp, Esel, enorm, model.reg_eps)
                passes = (C >= thresh).all(dim=1)
                dead = spn == 0.0
                zero_var = (Sp == Sp[0]).all(dim=0) & ~dead
                passes = passes & ~dead
                score = score.masked_fill(dead, 0.0)
                if n_units > 0:
                    passes = passes & ~zero_var
                    score = score.masked_fill(zero_var, 0.0)
                poolW.append(Wp)
                poolb.append(bp)
                poolscore.append(score)
                poolpass.append(passes)
                poolzero.append(zero_var)
            cat = torch.cat
            return lc.Pool(cat(poolW), cat(poolb), cat(poolscore), cat(poolpass), cat(poolzero))

        lc.select_block, lc.draw_and_score = old_select, old_draw
    if knockout == "fix_a3":  # REPORT ONLY: the seed-change thread's candidate fix (PR 113)
        from snn_data_lake.growth.ng_snn import NGSNN

        init = NGSNN.__init__

        def a3_init(self, *a, **k):
            init(self, *a, **k)
            self.stop_rule = "a3"

        NGSNN.__init__ = a3_init
    if "t5off" not in parts:
        return
    admit, restore = gr.admit_percept, gr.restore_percept

    def admit_t5off(engine, *a, **k):
        out = admit(engine, *a, **k)
        engine._pending.clear()  # pre-T5: an admitted unit is never a candidate
        return out

    def restore_t5off(engine, *a, **k):
        out = restore(engine, *a, **k)
        engine._pending.clear()
        return out

    gr.admit_percept, gr.restore_percept = admit_t5off, restore_t5off


def _setup(checkout, knockout="none"):
    os.environ.setdefault("SNDL_LIVE_HOME_GUARD", "1")
    for sub in ("tests", "src"):
        p = os.path.join(checkout, sub)
        if p not in sys.path:
            sys.path.insert(0, p)
    from snn_data_lake.growth import grower as gr
    from snn_data_lake.growth import neurogenesis_engine as ne
    from snn_data_lake.growth.ng_snn import NGSNN

    if hasattr(ne, "T4_SIGN_LIVE"):
        ne.T4_SIGN_LIVE = False
    if getattr(NGSNN.fit, "_spied", False):
        if STATE["knockout"] != knockout:
            raise RuntimeError(f"process set up for {STATE['knockout']!r}, asked {knockout!r}")
        return
    if knockout != "none" and not hasattr(ne, "refit_seed"):
        raise RuntimeError("knockouts are defined on the landing head only")
    STATE["knockout"] = knockout
    _knockout(knockout, ne, gr)
    init, fit = NGSNN.__init__, NGSNN.fit
    E = ne.NeurogenesisSelfImprove
    einit, refit = E.__init__, E._refit

    def e_patched(self, *a, **k):
        einit(self, *a, **k)
        if hasattr(self, "_signed"):
            self._signed = False

    def i_patched(self, *a, **k):
        init(self, *a, **k)
        self._spy_seed = k.get("seed")

    def f_patched(self, *a, **k):
        out = fit(self, *a, **k)
        W = getattr(self, "W", None)
        crc = None if W is None else zlib.crc32(W.detach().cpu().contiguous().numpy().tobytes())
        LOG.append((getattr(self, "_spy_seed", None), None if W is None else int(W.shape[0]), crc))
        return out

    def r_patched(self, *a, **k):  # the mechanism log: reads before and after, writes nothing
        m0, recs = self._model, getattr(self, "refit_records", None)
        n_rec = None if recs is None else len(recs)
        cur = {
            "tick": int(self.ticks),
            "units_before": _units(self),
            "commit": None,
        }
        STATE["cur"] = cur
        try:
            return refit(self, *a, **k)
        finally:
            STATE["cur"] = None
            rec = recs[-1] if recs is not None and len(recs) > n_rec else None
            cur["units_after"] = _units(self)
            cur["replaced"] = self._model is not m0
            cur["prune_pruned"] = (
                getattr(self, "_pruned", None) if cur["replaced"] else 0
            )  # the refit prune's count, when its model was adopted
            cur["cause"] = None if rec is None else rec.get("cause")
            cur["slot_cause"] = getattr(self, "slot_cause", None)
            cur["record"] = rec is not None
            cur["pending_after"] = len(getattr(self, "_pending", ()))
            MECH.append(cur)

    E._refit = r_patched
    if hasattr(gr, "commit_percept"):
        commit = gr.commit_percept

        from snn_data_lake.growth import candidate_lifecycle as lc
        from snn_data_lake.growth.ng_snn import marginal_holdout

        hp, su = lc.heldout_prune, lc.select_unearned

        def su_spy(base, costs, tol=0.0):  # REPORT ONLY: reads base / costs, returns su's answer
            out = su(base, costs, tol)
            if STATE["hp"] is not None:
                STATE["hp"].update(base=float(base), costs=[float(c) for c in costs], drop=out[0])
            return out

        def hp_spy(S, Y, y_list, solve_beta, tol=0.0, eligible=None, signs=None):
            # REPORT ONLY (2026-12-16, data-mining thread's ask; lens A+B folds): per commit group
            # that reaches heldout_prune, the slice, the window and, per eligible unit, cost - base,
            # hp_dropped (heldout_prune's own drop, BEFORE the commit's retention / rescue), its
            # top-responding category (mean rate over the WHOLE slice, train + window rows), the
            # margin to the second category and that category's rows in train / window. Groups the
            # commit skips first (n_post < MIN_VERDICT_SLICE, an unseen category) never reach here.
            # Nothing is written back; a reporting error is logged, never raised
            if not STATE["in_commit"]:
                return hp(S, Y, y_list, solve_beta, tol, eligible=eligible, signs=signs)
            STATE["hp"] = {}
            try:
                res = hp(S, Y, y_list, solve_beta, tol, eligible=eligible, signs=signs)
            finally:
                rec, STATE["hp"] = STATE["hp"], None
            try:
                STATE["groups"].append(_group(S, y_list, eligible, rec, res.tr_idx is not None))
            except Exception as e:  # noqa: BLE001 -- report only: the commit must not change
                STATE["groups"].append({"spy_error": repr(e)})
            return res

        def _fin(x):
            return x if x is not None and math.isfinite(x) else None

        def _group(S, y_list, eligible, rec, judged):
            ys = [int(v) for v in y_list]
            n = len(ys)
            _, va = marginal_holdout(ys, max(8, int(0.2 * n)))  # heldout_prune's own window
            va_set = set(va)
            va_cats = {ys[i] for i in va}
            cats = sorted(set(ys))
            Sd = S.detach().cpu().double()
            units = []
            for j in eligible or ():
                means = {c: float(Sd[[i for i in range(n) if ys[i] == c], j].mean()) for c in cats}
                order = sorted(cats, key=lambda c: (-means[c], c))
                top = order[0] if order else None
                cost = rec["costs"][j] if judged and "costs" in rec else None
                rows = [i for i in range(n) if ys[i] == top]
                units.append(
                    {
                        "col": j,
                        "cost_minus_base": _fin(None if cost is None else cost - rec["base"]),
                        "hp_dropped": (j in set(rec.get("drop", ()))) if judged else None,
                        "top_cat": top,
                        "top_margin": means[order[0]] - means[order[1]] if len(order) > 1 else None,
                        "top_rows_train": sum(1 for i in rows if i not in va_set),
                        "top_rows_val": sum(1 for i in rows if i in va_set),
                        "top_in_val": top in va_cats,
                    }
                )
            return {
                "n_post": n,
                "n_val": len(va),
                "val_cats": sorted(va_cats),
                "slice_cats": cats,
                "judged": judged,
                "units": units,
            }

        lc.heldout_prune, lc.select_unearned = hp_spy, su_spy

        def c_patched(engine):
            cur = STATE["cur"] if STATE["cur"] is not None else {}
            n0 = _units(engine)
            if "t5off" in STATE["knockout"].split("_"):
                STATE["commit_stubbed"] += 1
                cur["commit"] = {"ran": False}
                return None
            STATE["commit_runs"] += 1
            STATE["groups"], STATE["in_commit"] = [], True
            try:
                rep = commit(engine)
            finally:
                STATE["in_commit"] = False
            cur["commit"] = {
                "ran": True,
                "units_before": n0,
                "units_after": _units(engine),
                "judged": 0 if rep is None else int(rep["judged"]),
                "pruned": 0 if rep is None else int(rep["pruned"]),
                "pending_due": len(getattr(engine, "_pending", ())),
                "groups": STATE["groups"],  # report only (hp_spy)
                # report-only cross-check: eligible units, judged groups == the pre-rescue judged
                "groups_judged_units": sum(
                    len(g.get("units", ())) for g in STATE["groups"] if g.get("judged")
                ),
            }
            return rep

        gr.commit_percept = c_patched
    f_patched._spied = True
    ne.NeurogenesisSelfImprove.__init__ = e_patched
    NGSNN.__init__ = i_patched
    NGSNN.fit = f_patched


def _summary(log):
    seeds = [s for s, _, _ in log]
    by_seed = {}
    for s, _, c in log:
        by_seed.setdefault(s, set()).add(c)
    return {
        "refits": len(log),
        "distinct_seeds": len(set(seeds)),
        "repeated_seed_refits": len(seeds) - len(set(seeds)),
        "repeat_runs": sum(1 for x, y in zip(seeds, seeds[1:], strict=False) if x == y),
        "distinct_W": len({c for _, _, c in log}),
        "seeds_with_one_W_over_repeats": sum(
            1 for s, cs in by_seed.items() if seeds.count(s) > 1 and len(cs) == 1
        ),
    }


def _mech_summary(mech):
    """Per-seed totals of the mechanism log."""
    causes = {}
    for r in mech:
        causes[str(r["cause"])] = causes.get(str(r["cause"]), 0) + 1
    commits = [r["commit"] for r in mech if r["commit"] is not None]
    ran = [c for c in commits if c.get("ran")]
    return {
        "refits": len(mech),
        "replaced": sum(1 for r in mech if r["replaced"]),
        "commit_calls": len(commits),
        "commit_runs": len(ran),
        "commit_judged": sum(c["judged"] for c in ran),
        "commit_pruned": sum(c["pruned"] for c in ran),
        "commit_then_kept": sum(  # the commit truncated the model and this refit adopted no new one
            1 for r in mech if r["commit"] and r["commit"].get("pruned") and not r["replaced"]
        ),
        "prune_pruned": sum(r["prune_pruned"] or 0 for r in mech),
        "causes": causes,
        "pending_end": mech[-1]["pending_after"] if mech else 0,
        "units_end": mech[-1]["units_after"] if mech else None,
    }


def _cell(job):
    checkout, seed, knockout = job
    _setup(checkout, knockout)
    import test_real_percept_stream as T

    from snn_data_lake.instruments import memory_diagnostic as md

    LOG.clear()
    MECH.clear()
    r = T._l_cell((seed, "ORACLE_PREVCAT"))
    row = {
        "seed": seed,
        "knockout": knockout,
        "unified": r.get("unified"),
        "oracle": r["acc"] - r["pers"],
        "acc": r["acc"],
        "units": r.get("units"),
        "refit_log": list(LOG) if seed in WHY else None,
        "refit_summary": _summary(LOG),
        "mech": list(MECH),
        "mech_summary": _mech_summary(MECH),
    }
    LOG.clear()
    MECH.clear()
    stream = md.rb6_stream(seed)
    acc = {}
    for arm in ("e1", "e1-0"):
        run = md.replay(stream, arm)
        acc[arm] = md.score(stream, run["predictions"], run["fallbacks"], floors=False)[
            "unseen-order"
        ]["accuracy"]
    row["rb6_margin"] = acc["e1"] - acc["e1-0"]
    row["rb6_refit_summary"] = _summary(LOG)
    row["rb6_mech_summary"] = _mech_summary(MECH)
    MECH.clear()
    return row


def run(checkout, out, knockout):
    checkout = os.path.abspath(checkout)
    head = subprocess.run(
        ["git", "-C", checkout, "rev-parse", "--short=9", "HEAD"], capture_output=True, text=True
    ).stdout.strip()
    if knockout != "none" and head != LANDING:
        sys.exit(f"--knockout {knockout} is defined on {LANDING} only (checkout is at {head})")
    label = head if knockout == "none" else f"{head}+{knockout}"
    done = set()
    if os.path.exists(out):
        with open(out) as f:
            done = {(r["head"], r["seed"]) for r in map(json.loads, filter(str.strip, f))}
    todo = [s for s in SEEDS if (label, s) not in done]
    print(f"checkout {checkout} head {label} platform {sys.platform}; {len(todo)} to run")
    with cf.ProcessPoolExecutor(max_workers=4) as ex, open(out, "a") as f:
        for row in ex.map(_cell, [(checkout, s, knockout) for s in todo]):
            row.update(head=label, platform=sys.platform)
            f.write(json.dumps(row) + "\n")
            f.flush()
            print("seed", row["seed"], "done", flush=True)


def _pruned(r):
    m = r.get("mech_summary")
    return None if m is None else m["commit_pruned"] + m["prune_pruned"]


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return st.fmean(xs) if xs else float("nan")


def _compare(at, base, other):
    """other - base on the seeds both hold: mean d, worse/better/tied, units and prunes."""
    pairs = [(at[(base, s)], at[(other, s)]) for s in SEEDS if (base, s) in at and (other, s) in at]
    d = [b["oracle"] - a["oracle"] for a, b in pairs]
    worse = sum(1 for x in d if x < -TIE)
    better = sum(1 for x in d if x > TIE)
    moved = worse + better
    du = [
        None if a["units"] is None or b["units"] is None else b["units"] - a["units"]
        for a, b in pairs
    ]
    return {
        "n": len(pairs),
        "mean_d": _mean(d),
        "worse": worse,
        "better": better,
        "tied": len(d) - moved,
        "worse_share": worse / moved if moved else float("nan"),
        "better_share": better / moved if moved else float("nan"),
        "units_change": _mean(du),
        "units_base": _mean([a["units"] for a, _ in pairs]),
        "units_other": _mean([b["units"] for _, b in pairs]),
        "pruned_base": _mean([_pruned(a) for a, _ in pairs]),
        "pruned_other": _mean([_pruned(b) for _, b in pairs]),
    }


MIN_MOVED = 8  # lens A fold F1: a carry/recovery needs >= 8 of the 16 seeds to move


def _counts(c):
    """Lens A folds F1+F2: a verdict reads only on all 16 seeds paired, with >= MIN_MOVED moved."""
    return c["n"] == len(SEEDS) and c["worse"] + c["better"] >= MIN_MOVED


def _line(c):
    return (
        f"n {c['n']}: mean d {c['mean_d']:+.4f}; worse/better/tied {c['worse']}/{c['better']}/"
        f"{c['tied']}; units {c['units_base']:.2f} -> {c['units_other']:.2f} "
        f"(change {c['units_change']:+.2f}); pruned/seed {c['pruned_base']:.2f} -> "
        f"{c['pruned_other']:.2f}"
    )


def read(paths):
    rows = []
    for path in paths:
        with open(path) as f:
            rows += list(map(json.loads, filter(str.strip, f)))
    if any(not r["unified"] for r in rows):
        print(
            "WARNING: rows off the real packs:",
            sorted({(r["head"], r["seed"]) for r in rows if not r["unified"]}),
        )
    at = {}
    for r in rows:
        h = r["head"]
        h = h if "+" in h else h[:9]
        at[(h, r["seed"])] = r  # a later file's row for the same (head, seed) wins
    for c, p in POINTS.items():
        if not any((c, s) in at or (p, s) in at for s in SEEDS):
            continue
        print(f"== {c} (parent {p}): oracle and rb6 margin per seed, parent -> commit")
        for s in SEEDS:
            a, b = at.get((p, s)), at.get((c, s))
            if a is None or b is None:
                print(f"  seed {s}: missing")
                continue
            print(
                f"  seed {s}: oracle {a['oracle']:+.4f} -> {b['oracle']:+.4f} "
                f"({b['oracle'] - a['oracle']:+.4f}); rb6 {a['rb6_margin']:+.4f} -> "
                f"{b['rb6_margin']:+.4f}; units {a['units']} -> {b['units']}; "
                f"refits {a['refit_summary']} -> {b['refit_summary']}"
            )
        cmp_ = _compare(at, p, c)
        carries = _counts(cmp_) and (cmp_["worse_share"] >= 0.75 or cmp_["mean_d"] <= -0.05)
        print(f"  summary {_line(cmp_)}; CARRIES THE LOSS: {'yes' if carries else 'no'}")
    print(f"== anchors on these dev seeds: main {MAIN} and landing {LANDING} (none)")
    for s in SEEDS:
        a, b = at.get((MAIN, s)), at.get((LANDING, s))
        if a is None or b is None:
            print(f"  seed {s}: missing")
            continue
        print(
            f"  seed {s}: oracle main {a['oracle']:+.4f} landing {b['oracle']:+.4f} "
            f"({b['oracle'] - a['oracle']:+.4f}); units {a['units']} -> {b['units']}"
        )
    anchor = _compare(at, MAIN, LANDING)
    print(f"  landing - main {_line(anchor)}")
    print(f"== knockouts on {LANDING}, each against landing 'none' on the same seeds")
    print("   (fix_a3 is a candidate fix, REPORT ONLY: it is never read by the decision)")
    rec = {}
    for ko in [k for k in KNOCKOUTS[1:] if k not in COMBINED]:
        lab = f"{LANDING}+{ko}"
        c = _compare(at, LANDING, lab)
        for s in SEEDS:
            a, b = at.get((LANDING, s)), at.get((lab, s))
            if a is None or b is None:
                continue
            ma, mb = a.get("mech_summary") or {}, b.get("mech_summary") or {}
            print(
                f"  {ko} seed {s}: oracle {a['oracle']:+.4f} -> {b['oracle']:+.4f} "
                f"({b['oracle'] - a['oracle']:+.4f}); units {a['units']} -> {b['units']}; "
                f"commit runs {ma.get('commit_runs')} -> {mb.get('commit_runs')}; "
                f"commit pruned {ma.get('commit_pruned')} -> {mb.get('commit_pruned')}; "
                f"prune pruned {ma.get('prune_pruned')} -> {mb.get('prune_pruned')}"
            )
        recovers = _counts(c) and (c["better_share"] >= 0.75 or c["mean_d"] >= 0.05)
        main_units = anchor["units_base"]
        toward = (
            c["n"] > 0
            and main_units == main_units  # not nan: the main anchor ran
            and abs(c["units_other"] - main_units) < abs(c["units_base"] - main_units)
        )
        rec[ko] = (recovers, toward)
        print(
            f"  {ko} summary {_line(c)}; recovers (carries the loss): "
            f"{'yes' if recovers else 'no'}; units toward main ({main_units:.2f}): "
            f"{'yes' if toward else 'no'}"
        )
    print(f"== combined knockouts on {LANDING} against MAIN {MAIN} (REPORT ONLY, lens A F5)")
    for ko in COMBINED:
        lab = f"{LANDING}+{ko}"
        c = _compare(at, MAIN, lab)
        if c["n"] == 0:
            print(f"  {ko}: no rows")
            continue
        print(
            f"  {ko} vs main {_line(c)}; seeds equal to main {c['tied']}/{c['n']}; units gap "
            f"{c['units_other'] - c['units_base']:+.2f}"
        )
    complete = anchor["n"] == len(SEEDS) and all(
        _compare(at, LANDING, f"{LANDING}+{ko}")["n"] == len(SEEDS) for ko in DECIDING
    )
    if not complete:  # lens A fold F2: no decision on partial data
        print(
            "== INCOMPLETE: anchors and the three deciding knockouts need all 16 seeds; NO DECISION"
        )
        return
    # amendment 2026-12-16 ~01:10Z, before seed 1: oldtie joins; t5off also needs units toward main
    carry = {
        "t5off": rec["t5off"][0] and rec["t5off"][1],
        "oldseed": rec["oldseed"][0],
        "oldtie": rec["oldtie"][0] and rec["oldtie"][1],  # lens A F2: units toward main too
    }
    hits = [k for k in DECIDING if carry[k]]
    if hits == ["t5off"]:
        verdict = "(2) the T5 commit/prune path carries the loss: dormant construction flag"
    elif hits == ["oldseed"]:
        verdict = "(3) the refit seed carries the loss: the revert route (A+B choose)"
    elif hits == ["oldtie"]:
        verdict = (
            "(4) the tie order with the fixed error stop carries the loss: a stop-rule fix row "
            "(A+B design, own red, fresh block); the tie-order fix itself stays"
        )
    elif hits:
        verdict = (
            f"more than one carries the loss ({', '.join(hits)}): both lenses read the per-seed "
            "mechanism and choose; each route then needs its own fresh block"
        )
    else:
        verdict = (
            "not attributable at this n: step (3) per the pre-data's 'else'; both lenses re-read "
            "before acting"
        )
    print(
        "== DECISION (rule fixed before data, pre-data dated lines 2026-12-15 ~21:30Z and "
        f"2026-12-16 ~01:10Z): {verdict}"
    )
    print(
        "   power: SE ~0.019, MDE ~0.05 at n=16; means cannot size a 0.02 effect -- read units,"
        " prunes and direction"
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkout")
    ap.add_argument("--out")
    ap.add_argument("--knockout", choices=KNOCKOUTS, default="none")
    ap.add_argument("--read", nargs="+")
    args = ap.parse_args()
    if args.read:
        return read(args.read)
    run(args.checkout, args.out, args.knockout)


if __name__ == "__main__":
    main()
