"""Report only (reviewer B's line b, written before any result was read): each arm's mean memory as a share of the
most it can reach (rank1 5, multi 20)."""
import collections, json, pathlib, sys
v = collections.defaultdict(list)
for p in sorted(pathlib.Path(sys.argv[1]).glob("d3-*.jsonl")):
    for r in map(json.loads, p.read_text().splitlines()[1:]):
        k = (r["stream"], f"gain {r['gain']}") if r["part"] == "c4" else ("amp multi", f"spread {r['level']}")
        v[k, r["arm"]].append(r["mc"] / (5 if r.get("stream") == "rank1" else 20))
for k in dict.fromkeys(k for k, _ in v):
    print(*k, *(f"{a} {sum(x) / len(x):.3f}" for (q, a), x in v.items() if q == k))
