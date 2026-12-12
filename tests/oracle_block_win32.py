"""Paired oracle block driver (read-only; win32, real packs, T4 forced OFF). Frozen by
ORACLE-BLOCK-PREDATA-1212.md; its sha256 is pinned there. One run per side:

    set SNDL_LIVE_HOME_GUARD=1
    python -P tests\\oracle_block_win32.py --checkout <main wt> --seeds 51000-51047 --out main.jsonl
    python -P tests\\oracle_block_win32.py --checkout <land wt> --seeds 51000-51047 --out land.jsonl
    python -P tests\\oracle_block_win32.py --read main.jsonl land.jsonl

Per seed and side it runs the checkout's own tests/test_real_percept_stream._l_cell for the arms
ORACLE_PREVCAT and CAP1 (throwaway home, persist=False) and the rb6 grower history margin on
memory_diagnostic.rb6_stream(seed) (e1 - e1-0 unseen-order accuracy, report-only). Rows append to
--out as JSON lines; a seed already in --out is skipped (resume). A seed off the real packs is
written with unified false and READ refuses the block. T4 off: neurogenesis_engine.T4_SIGN_LIVE =
False where it exists and every engine's _signed forced False after construction."""

import argparse
import concurrent.futures as cf
import json
import math
import os
import subprocess
import sys

MARGIN = 0.03  # non-inferiority margin, CHOSEN (not derived), pre-data note section 3
BLOCK = (51000, 51047)  # the claimed board block (pre-data note section 2); READ needs all 48


def _setup(checkout):
    os.environ.setdefault("SNDL_LIVE_HOME_GUARD", "1")
    for sub in ("tests", "src"):
        p = os.path.join(checkout, sub)
        if p not in sys.path:
            sys.path.insert(0, p)
    from snn_data_lake.growth import neurogenesis_engine as ne

    if hasattr(ne, "T4_SIGN_LIVE"):
        ne.T4_SIGN_LIVE = False
    init = ne.NeurogenesisSelfImprove.__init__
    if getattr(init, "_t4_forced_off", False):
        return

    def patched(self, *a, **k):
        init(self, *a, **k)
        if hasattr(self, "_signed"):
            self._signed = False

    patched._t4_forced_off = True
    ne.NeurogenesisSelfImprove.__init__ = patched


def _cell(job):
    checkout, seed = job
    _setup(checkout)
    import test_real_percept_stream as T

    from snn_data_lake.instruments import memory_diagnostic as md

    row = {"seed": seed}
    for arm in ("ORACLE_PREVCAT", "CAP1"):
        r = T._l_cell((seed, arm))
        row[arm] = {
            k: r.get(k)
            for k in ("unified", "acc", "pers", "units", "abstentions", "heldout_n", "tied")
        }
    stream = md.rb6_stream(seed)
    acc = {}
    for arm in ("e1", "e1-0"):
        run = md.replay(stream, arm)
        sc = md.score(stream, run["predictions"], run["fallbacks"], floors=False)
        acc[arm] = sc["unseen-order"]["accuracy"]
    row["rb6"] = {"e1": acc["e1"], "e1-0": acc["e1-0"], "margin": acc["e1"] - acc["e1-0"]}
    return row


def run(checkout, seeds, out):
    checkout = os.path.abspath(checkout)
    head = subprocess.run(
        ["git", "-C", checkout, "rev-parse", "HEAD"], capture_output=True, text=True
    ).stdout.strip()
    dirty = bool(
        subprocess.run(
            ["git", "-C", checkout, "status", "--porcelain", "--untracked-files=no"],
            capture_output=True,
            text=True,
        ).stdout.strip()
    )
    done = set()
    if os.path.exists(out):
        with open(out) as f:
            done = {json.loads(line)["seed"] for line in f if line.strip()}
    todo = [s for s in seeds if s not in done]
    print(
        f"checkout {checkout} head {head} dirty {dirty} platform {sys.platform}; {len(todo)} to run"
    )
    with cf.ProcessPoolExecutor(max_workers=4) as ex, open(out, "a") as f:
        for row in ex.map(_cell, [(checkout, s) for s in todo]):
            row.update(head=head, dirty=dirty, platform=sys.platform)
            f.write(json.dumps(row) + "\n")
            f.flush()
            print("seed", row["seed"], "done", flush=True)


def _dead(c):
    return bool(c["heldout_n"]) and (c["abstentions"] or 0) >= c["heldout_n"]


def read(main_path, land_path):
    def load(p):
        with open(p) as f:
            return {r["seed"]: r for r in map(json.loads, filter(str.strip, f))}

    a, b = load(main_path), load(land_path)
    if sorted(a) != sorted(b):
        sys.exit(f"REFUSED: the two sides hold different seeds ({len(a)} vs {len(b)})")
    seeds = sorted(a)
    if seeds != list(range(BLOCK[0], BLOCK[1] + 1)):
        sys.exit(
            f"REFUSED: the block is {BLOCK[0]}-{BLOCK[1]}; the rows hold {len(seeds)} other seeds"
        )
    bad = [
        s
        for s in seeds
        for r in (a[s], b[s])
        for arm in ("ORACLE_PREVCAT", "CAP1")
        if not r[arm]["unified"] or r["platform"] != "win32" or r["dirty"]
    ]
    if bad:
        sys.exit(
            f"REFUSED: off the packs, not win32, or dirty checkout on seeds {sorted(set(bad))}"
        )
    for side, rows in (("main", a), ("landing", b)):
        heads = {r["head"] for r in rows.values()}
        if len(heads) != 1:
            sys.exit(f"REFUSED: {side} rows come from more than one head {heads}")
        print(side, "head", heads.pop())
    o = lambda r: r["ORACLE_PREVCAT"]["acc"] - r["ORACLE_PREVCAT"]["pers"]  # noqa: E731
    d = [o(b[s]) - o(a[s]) for s in seeds]
    n = len(d)
    m = sum(d) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in d) / (n - 1))
    from scipy import stats

    lb = m - stats.t.ppf(0.95, n - 1) * sd / math.sqrt(n)
    neg = sum(1 for x in d if x < -1e-9)
    pos = sum(1 for x in d if x > 1e-9)
    sign_p = stats.binomtest(neg, neg + pos, 0.5).pvalue if neg + pos else 1.0
    print(f"n {n} paired diff (landing - main) of oracle (acc - pers): mean {m:+.5f} sd {sd:.5f}")
    print(
        f"one-sided 95% lower bound {lb:+.5f} vs margin -{MARGIN} (CHOSEN): "
        f"{'CLEARS' if lb > -MARGIN else 'DOES NOT CLEAR'}"
    )
    print(
        f"split: landing worse {neg}, better {pos}, tied {n - neg - pos}; sign test p {sign_p:.4f} "
        f"({'even' if sign_p >= 0.05 else 'NOT even'})"
    )
    holds = lb > -MARGIN and sign_p >= 0.05
    print(
        "VERDICT:",
        "RESHUFFLE HOLDS (non-inferior at the chosen margin, even split)"
        if holds
        else "DISCLOSED COST against c2418a746 and its successors (owed a fix)",
    )
    for side, rows in (("main", a), ("landing", b)):
        dead = [s for s in seeds if _dead(rows[s]["CAP1"])]
        mg = [rows[s]["rb6"]["margin"] for s in seeds]
        print(
            f"{side}: CAP1 DEAD {len(dead)}/{n} {dead}; rb6 history margin mean {sum(mg) / n:+.5f} "
            f"(negative on {sum(1 for x in mg if x < 0)}/{n})"
        )
    for s, x in zip(seeds, d, strict=True):
        print(f"seed {s} main {o(a[s]):+.4f} landing {o(b[s]):+.4f} diff {x:+.4f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkout")
    ap.add_argument("--seeds", help="first-last, inclusive")
    ap.add_argument("--out")
    ap.add_argument("--read", nargs=2, metavar=("MAIN_JSONL", "LANDING_JSONL"))
    args = ap.parse_args()
    if args.read:
        return read(*args.read)
    lo, hi = (int(x) for x in args.seeds.split("-"))
    run(args.checkout, list(range(lo, hi + 1)), args.out)


if __name__ == "__main__":
    main()
