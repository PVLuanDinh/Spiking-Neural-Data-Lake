"""Row (b) confirmatory reader (WG-WIDE-PREDATA-1205.md s5-s7 and its cap line): reads
wg_wide_block/<seed>.jsonl in the board's order. Per (w, stream), w in W1 0.8125 / W2 1.5:
C1 = MC(w) - MC(TUNED), C2 = MC(w) - MC(RATE_w), with part M's rule (wg_mem_read.read_stream:
looks, boundaries, futility, labels, UNMATCHED cut) at alpha 0.00625 and this row's cap line.
Then the frozen stability lines (wg_wide_dev.stability) on the read prefix: a CLAIM on an
UNUSABLE arm is reported as "more memory, not a usable pool".

usage: python wg_wide_read.py [wg_wide_block/]
       python wg_wide_read.py --selfcheck
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wg_mem_read as rule  # noqa: E402
import wg_wide_dev as dev  # noqa: E402

ORDER = tuple(range(49395, 49502))  # board SEEDS.md L105 (sha 86e38bd99c62), CONFIRMATORY
ARMS = (("w1", 0.8125), ("w2", 1.5))
STREAMS = ("rank1", "multi")
ALPHA, SIGMA_PLAN, CAP = 0.025 / 4, 0.268, 107  # cap line (dated in the pre-data text)
PINNED = {  # runner hashes at the ORDER commit (recurrent_pool = PR 17's, merged at 5eb786c5)
    "recurrent_pool": "7442cd7fec39", "d2_sweep": "245dab3010e8", "e1_run": "5ef8c05c1b73",
    "wg_measure": "71c6e8000749", "wg_curve": "fbedea125684", "wg_wide": "d7f4109b9305",
}
#: C+D 00:48Z: the four pre-reboot block files, checked unchanged at read
ORIGINALS = {
    49395: "bf45ce7ec969a0fe5ce4db19151bef690535a2c3aeb99c30f0a533e806119182",
    49396: "91c10a1e1f38390bb54980f54ffa292b18e70389b0c7a8edf86599c802259711",
    49397: "abb8ae3a7297cb48cd5cf7642a4944445738e32ed18f2a0f5bb5a1eafadf7111",
    49398: "9b2c2ce36ffe08a66a614b07020d3acbae41835b70eb538e821f7581bb808fd6",
}
MULTI_NOTE = "multi read on a pool with ~0.32 of units saturated and ~0.47 silent at TUNED"


def read(rows, seq):
    rule.ALPHA, rule.SIGMA_PLAN, rule.CAP = ALPHA, SIGMA_PLAN, CAP
    by = {(r["seed"], r["stream"]): r for r in rows}
    seeds = []
    for s in ORDER:  # looks read the first n_k seeds IN ORDER: stop at the first incomplete one
        if not all((s, k) in by for k in STREAMS + ("stability",)):
            break
        seeds.append(s)
    st = [r for r in rows if r["stream"] == "stability" and r["seed"] in seeds]
    unusable = dev.stability(st, tuple(seeds)) if seeds else {}
    out = {}
    for name in STREAMS:
        for tag, w in ARMS:
            prefix = [{"crit": by[(s, name)][tag], "tuned": by[(s, name)]["tuned"],
                       "rate_matched": by[(s, name)][f"rate_{tag}"]} for s in seeds]
            lines, outcome = rule.read_stream(prefix, seq)
            if outcome == "CLAIM" and unusable.get(tag):
                outcome = "MORE MEMORY, NOT A USABLE POOL (stability line)"
            print(f"== {name} w {w}: in-order prefix {len(prefix)}")
            print("\n".join(lines))
            note = f"; {MULTI_NOTE}" if name == "multi" else ""
            print(f"{name} w {w} OUTCOME: {outcome} (N 2048, n_in 64, k_in 64, k 8{note})")
            out[(name, tag)] = outcome
    return out


def load(d):
    crashed = sorted(p.name for p in d.glob("*.part"))
    if crashed:
        raise SystemExit(f"REFUSED: crashed attempts present: {crashed}")
    import hashlib

    for seed, sha in ORIGINALS.items():
        if hashlib.sha256((d / f"{seed}.jsonl").read_bytes()).hexdigest() != sha:
            raise SystemExit(f"REFUSED: pre-reboot file {seed}.jsonl changed")
    rows = [json.loads(x) for f in sorted(d.glob("*.jsonl")) for x in f.read_text().splitlines()]
    keys = [(r["seed"], r["stream"], r.get("arm")) for r in rows]
    if len(keys) != len(set(keys)):
        raise SystemExit("REFUSED: duplicate rows")
    if not PINNED or any(r["hashes"] != PINNED for r in rows):
        raise SystemExit(f"REFUSED: a row's hashes differ from the pinned runner {PINNED}")
    if any(r["seed"] not in ORDER for r in rows):
        raise SystemExit("REFUSED: a seed outside the board's block")
    return rows


def selfcheck():
    """Dev rows replayed as a block -> CLAIM on W1, W2 unusable; a planted C1 of about -0.3 on W1
    -> HARM."""
    global ORDER
    seq = rule.load_seq()
    dev_rows = [json.loads(x) for f in sorted((HERE / "wg_wide_confirm").glob("*.jsonl"))
                for x in f.read_text().splitlines()]
    rows = []
    for k in range(CAP // len(dev.SEEDS) + 1):
        for r in dev_rows:
            rows.append({**json.loads(json.dumps(r)), "seed": r["seed"] * 1000 + k})
    ORDER = tuple(sorted({r["seed"] for r in rows}))
    good = read(rows, seq)
    if good[("rank1", "w1")] != "CLAIM" or not good[("rank1", "w2")].startswith(
            "MORE MEMORY, NOT A USABLE POOL"):
        raise RuntimeError(f"SELFCHECK FAIL (replay): {good}")
    for r in rows:
        if r["stream"] in STREAMS:
            r["w1"]["mc"] -= 1.8 if r["stream"] == "rank1" else 1.57  # C1 mean about -0.3
    bad = read(rows, seq)
    if not bad[("rank1", "w1")].startswith("HARM"):
        raise RuntimeError(f"SELFCHECK FAIL (plant): {bad}")
    print("SELFCHECK PASS")


def main(argv):
    if argv[:1] == ["--selfcheck"]:
        selfcheck()
        return 0
    read(load(Path(argv[0]) if argv else HERE / "wg_wide_block"), rule.load_seq())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
