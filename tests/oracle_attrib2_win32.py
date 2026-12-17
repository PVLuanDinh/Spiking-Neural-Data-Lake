"""Oracle fresh block 1214, "If C again" step (1) (ORACLE-FRESH-BLOCK-PREDATA-1214.md): a copy
of tests/oracle_attrib_win32.py (FIX ROW steps 1+2, A+B 2026-12-12 08:42Z) with only SEEDS/WHY
(fresh dev seeds 54100-54115, claimed as diagnosis only), POINTS (+ a271c38f4, the step 3 refit_seed
key, against its parent) and these usage lines changed. Attribution and why-look, DIAGNOSIS ONLY.
Read-only, win32, real packs, T4 forced off. One run per checkout:

    set SNDL_LIVE_HOME_GUARD=1
    python -P tests\\oracle_attrib2_win32.py --checkout <wt at X> --out attrib2.jsonl
    (for X in c2418a746 0c99e9c8a e0478c561 2969b1c7f 39d750a9a 07cd03379
     a271c38f4 38717e7f5)
    python -P tests\\oracle_attrib2_win32.py --read attrib2.jsonl

Per (checkout, seed) it runs the checkout's own `_l_cell(seed, "ORACLE_PREVCAT")` and the rb6 grower
margin on memory_diagnostic.rb6_stream(seed), and logs EVERY refit's NGSNN seed, unit count and a
crc32 of W after fit (a spy on NGSNN.__init__ / fit; nothing changes). Why-look: does a refit seed
repeat, and do repeated seeds hand out the same units? Rows append to --out (resumable per
(head, seed))."""

import argparse
import concurrent.futures as cf
import json
import os
import subprocess
import sys
import zlib

SEEDS = tuple(range(54100, 54116))  # fresh dev seeds, diagnosis only (pre-data "If C again")
WHY = (54100, 54101, 54102, 54103)  # refit logs kept for the first four
POINTS = {  # commit -> parent
    "c2418a746": "0c99e9c8a",
    "e0478c561": "2969b1c7f",
    "39d750a9a": "07cd03379",
    "a271c38f4": "38717e7f5",
}
LOG = []


def _setup(checkout):
    os.environ.setdefault("SNDL_LIVE_HOME_GUARD", "1")
    for sub in ("tests", "src"):
        p = os.path.join(checkout, sub)
        if p not in sys.path:
            sys.path.insert(0, p)
    from snn_data_lake.growth import neurogenesis_engine as ne
    from snn_data_lake.growth.ng_snn import NGSNN

    if hasattr(ne, "T4_SIGN_LIVE"):
        ne.T4_SIGN_LIVE = False
    if getattr(NGSNN.fit, "_spied", False):
        return
    init, fit = NGSNN.__init__, NGSNN.fit
    einit = ne.NeurogenesisSelfImprove.__init__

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


def _cell(job):
    checkout, seed = job
    _setup(checkout)
    import test_real_percept_stream as T

    from snn_data_lake.instruments import memory_diagnostic as md

    LOG.clear()
    r = T._l_cell((seed, "ORACLE_PREVCAT"))
    row = {
        "seed": seed,
        "unified": r.get("unified"),
        "oracle": r["acc"] - r["pers"],
        "acc": r["acc"],
        "units": r.get("units"),
        "refit_log": list(LOG) if seed in WHY else None,
        "refit_summary": _summary(LOG),
    }
    LOG.clear()
    stream = md.rb6_stream(seed)
    acc = {}
    for arm in ("e1", "e1-0"):
        run = md.replay(stream, arm)
        acc[arm] = md.score(stream, run["predictions"], run["fallbacks"], floors=False)[
            "unseen-order"
        ]["accuracy"]
    row["rb6_margin"] = acc["e1"] - acc["e1-0"]
    row["rb6_refit_summary"] = _summary(LOG)
    return row


def run(checkout, out):
    checkout = os.path.abspath(checkout)
    head = subprocess.run(
        ["git", "-C", checkout, "rev-parse", "--short=9", "HEAD"], capture_output=True, text=True
    ).stdout.strip()
    done = set()
    if os.path.exists(out):
        with open(out) as f:
            done = {(r["head"], r["seed"]) for r in map(json.loads, filter(str.strip, f))}
    todo = [s for s in SEEDS if (head, s) not in done]
    print(f"checkout {checkout} head {head} platform {sys.platform}; {len(todo)} to run")
    with cf.ProcessPoolExecutor(max_workers=4) as ex, open(out, "a") as f:
        for row in ex.map(_cell, [(checkout, s) for s in todo]):
            row.update(head=head, platform=sys.platform)
            f.write(json.dumps(row) + "\n")
            f.flush()
            print("seed", row["seed"], "done", flush=True)


def read(path):
    with open(path) as f:
        rows = list(map(json.loads, filter(str.strip, f)))
    if any(not r["unified"] for r in rows):
        print(
            "WARNING: rows off the real packs:",
            sorted({(r["head"], r["seed"]) for r in rows if not r["unified"]}),
        )
    at = {(r["head"][:9], r["seed"]): r for r in rows}
    for c, p in POINTS.items():
        print(f"== {c} (parent {p}): oracle and rb6 margin per seed, parent -> commit")
        for s in SEEDS:
            a, b = at.get((p, s)), at.get((c, s))
            if a is None or b is None:
                print(f"  seed {s}: missing")
                continue
            print(
                f"  seed {s}: oracle {a['oracle']:+.4f} -> {b['oracle']:+.4f} "
                f"({b['oracle'] - a['oracle']:+.4f}); rb6 {a['rb6_margin']:+.4f} -> "
                f"{b['rb6_margin']:+.4f}; refits {a['refit_summary']} -> {b['refit_summary']}"
            )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkout")
    ap.add_argument("--out")
    ap.add_argument("--read")
    args = ap.parse_args()
    if args.read:
        return read(args.read)
    run(args.checkout, args.out)


if __name__ == "__main__":
    main()
