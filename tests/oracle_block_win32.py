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


CALLS = []  # (rows, all-tie fired rows) per NGSNN.decide call in this worker


def _spy(col0):
    """Count all-tie fired rows from the scores on EITHER side without changing a decision
    (col0=False). With col0=True, a tied row is answered by the bare argmax (column 0 of the tie),
    main's pre-e50b20b9f behaviour: the report-only "ties scored alike" arm."""
    import torch

    from snn_data_lake.growth.ng_snn import NGSNN

    orig = getattr(NGSNN.decide, "_orig", NGSNN.decide)

    def decide(self, S, beta=None):
        b = self.beta if beta is None else beta
        scores = S @ b
        silent = S.abs().sum(dim=1) == 0
        tied = ~silent & (scores == scores[:, :1]).all(dim=1)
        pred = orig(self, S, beta)
        n_tied = int(tied.sum().item())
        CALLS.append((int(S.shape[0]), n_tied))
        if col0 and n_tied:
            pred = torch.where(tied, scores.argmax(dim=1), pred)
        return pred

    decide._orig = orig
    NGSNN.decide = decide


def _last_tied(heldout_n):
    rows = [t for n, t in CALLS if n == heldout_n]
    return rows[-1] if rows else None


def _cell(job):
    checkout, seed = job
    _setup(checkout)
    import test_real_percept_stream as T

    from snn_data_lake.instruments import memory_diagnostic as md

    row = {"seed": seed}
    any_tie = False
    for arm in ("ORACLE_PREVCAT", "CAP1"):
        _spy(col0=False)
        CALLS.clear()
        r = T._l_cell((seed, arm))
        row[arm] = {
            k: r.get(k)
            for k in ("unified", "acc", "pers", "units", "abstentions", "heldout_n", "tied")
        }
        row[arm]["tied_scores_last"] = _last_tied(r.get("heldout_n"))
        row[arm]["tied_scores_any"] = sum(t for _, t in CALLS)
        any_tie |= arm == "ORACLE_PREVCAT" and row[arm]["tied_scores_any"] > 0
    if any_tie:  # ties scored alike (column 0) on this side: report-only
        _spy(col0=True)
        r = T._l_cell((seed, "ORACLE_PREVCAT"))
        row["ORACLE_col0"] = {"acc": r.get("acc"), "pers": r.get("pers")}
    else:  # no tie anywhere in the run: the column-0 arm is the same run
        row["ORACLE_col0"] = {k: row["ORACLE_PREVCAT"][k] for k in ("acc", "pers")}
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
    sign_p = (  # ONE-SIDED, in the direction of landing worse (A)
        stats.binomtest(neg, neg + pos, 0.5, alternative="greater").pvalue if neg + pos else 1.0
    )
    print(f"n {n} paired diff (landing - main) of oracle (acc - pers): mean {m:+.5f} sd {sd:.5f}")
    print(
        f"one-sided 95% lower bound {lb:+.5f} vs margin -{MARGIN} (CHOSEN): "
        f"{'CLEARS' if lb > -MARGIN else 'DOES NOT CLEAR'}"
    )
    print(
        f"split: landing worse {neg}, better {pos}, tied {n - neg - pos}; one-sided sign test "
        f"(landing worse) p {sign_p:.4f}"
    )
    if lb <= -MARGIN:
        print(
            "OUTCOME (C): bound <= -0.03 -> LANDING WAITS for a fix row, or for reverting "
            "c2418a746 and its successors on the percept path (the result note names which, A+B)"
        )
    elif sign_p < 0.05:
        print(
            "OUTCOME (B): bound > -0.03 but the split says landing is worse -> LAND WITH THE COST "
            "DISCLOSED; live percept readouts stay FENCED until a fix row lands"
        )
    else:
        print("OUTCOME (A): bound > -0.03 and no negative split -> reshuffle holds, LAND")
    print("scope: landing vs main AS SHIPPED; this block cannot attribute the loss to c2418a746")
    c0 = lambda r: r["ORACLE_col0"]["acc"] - r["ORACLE_col0"]["pers"]  # noqa: E731
    d0 = [c0(b[s]) - o(a[s]) for s in seeds]
    m0 = sum(d0) / n
    tl = [b[s]["ORACLE_PREVCAT"]["tied_scores_any"] for s in seeds]
    tm = [a[s]["ORACLE_PREVCAT"]["tied_scores_any"] for s in seeds]
    print(
        f"ties (all-tie fired rows, oracle arm, all decides): main {sum(tm)} on "
        f"{sum(1 for x in tm if x)} seeds, landing {sum(tl)} on {sum(1 for x in tl if x)} seeds"
    )
    print(
        f"REPORT-ONLY ties scored alike (column 0 on landing): mean d0 {m0:+.5f}; "
        f"ties carry {m - m0:+.5f} of the mean d"
    )
    for side, rows in (("main", a), ("landing", b)):
        dead = [s for s in seeds if _dead(rows[s]["CAP1"])]
        mg = [rows[s]["rb6"]["margin"] for s in seeds]
        print(
            f"{side}: CAP1 DEAD {len(dead)}/{n} {dead}; rb6 history margin mean {sum(mg) / n:+.5f} "
            f"(negative on {sum(1 for x in mg if x < 0)}/{n})"
        )
    for s, x in zip(seeds, d, strict=True):
        print(
            f"seed {s} main {o(a[s]):+.4f} landing {o(b[s]):+.4f} diff {x:+.4f} "
            f"d0 {c0(b[s]) - o(a[s]):+.4f} ties main/landing "
            f"{a[s]['ORACLE_PREVCAT']['tied_scores_last']}/{b[s]['ORACLE_PREVCAT']['tied_scores_last']}"
        )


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
