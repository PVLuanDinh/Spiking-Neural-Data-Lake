"""obscura vs scrapling fetch, the tier it would sit in front of.

Pre-registered rule (written before any run):
  ADD obscura to the auto ladder between get and fetch  iff
    (a) marker hits(obscura) >= hits(fetch)  across all pages, AND
    (b) median wall time(obscura) <= 0.5 * median(fetch).
  Otherwise keep it opt-in. A page whose marker NEITHER engine finds is an
  instrument failure (bad marker), reported and excluded, never scored.
Runs: 3 per (engine, page), engine order alternated per round.
"""
import statistics, sys, time
sys.path.insert(0, r"~\.claude\skills\webgrab\scripts")
import webgrab as wg

PAGES = [  # (url, marker that only a correctly loaded page contains, js_needed)
    ("https://quotes.toscrape.com/", "Albert Einstein", False),
    ("https://quotes.toscrape.com/js/", "Albert Einstein", True),
    ("https://quotes.toscrape.com/js-delayed/", "Albert Einstein", True),
    ("https://quotes.toscrape.com/scroll", "Albert Einstein", True),
    ("https://books.toscrape.com/", "A Light in the Attic", False),
    ("https://news.ycombinator.com/", "points", False),
    ("https://en.wikipedia.org/wiki/Web_scraping", "screen scraping", False),
    ("https://docs.python.org/3/library/json.html", "json.dumps", False),
    ("https://github.com/h4ckf0r0day/obscura", "headless browser", False),
    ("https://vuejs.org/", "Progressive", True),
    ("https://react.dev/", "user interfaces", True),
]
ENGINES = {
    "obscura": lambda u: wg._obscura(u, timeout=60),
    "fetch": lambda u: wg._scrapling("fetch", u, timeout=180, extra=("--block-ads",)),
}
ROUNDS = 3
rows = []
for rnd in range(ROUNDS):
    order = list(ENGINES) if rnd % 2 == 0 else list(ENGINES)[::-1]
    for url, marker, js in PAGES:
        for eng in order:
            t = time.perf_counter()
            text = ENGINES[eng](url) or ""
            dt = time.perf_counter() - t
            hit = marker.lower() in text.lower()
            rows.append((eng, url, rnd, dt, len(text), hit))
            print(f"{eng:8} r{rnd} {dt:6.2f}s {len(text):7d}c hit={hit} {url}", flush=True)

print("\n=== per page (hits/3, median s, median chars)")
bad = []
for url, marker, js in PAGES:
    line = [url + (" [JS]" if js else "")]
    hits = {}
    for eng in ENGINES:
        r = [x for x in rows if x[0] == eng and x[1] == url]
        hits[eng] = sum(x[5] for x in r)
        line.append(f"{eng}: {hits[eng]}/{len(r)} {statistics.median(x[3] for x in r):.2f}s "
                    f"{int(statistics.median(x[4] for x in r))}c")
    if not any(hits.values()):
        bad.append(url)
        line.append("<- INSTRUMENT FAIL (marker found by neither), excluded")
    print("  " + " | ".join(line))

print("\n=== totals (excluding instrument failures)")
tot = {}
for eng in ENGINES:
    r = [x for x in rows if x[0] == eng and x[1] not in bad]
    tot[eng] = (sum(x[5] for x in r), len(r), statistics.median(x[3] for x in r))
    print(f"  {eng:8} hits {tot[eng][0]}/{tot[eng][1]}  median {tot[eng][2]:.2f}s")
a = tot["obscura"][0] >= tot["fetch"][0]
b = tot["obscura"][2] <= 0.5 * tot["fetch"][2]
print(f"\nrule (a) hits obscura>=fetch: {a}   rule (b) median <= 0.5x fetch: {b}")
print("VERDICT:", "ADD to auto ladder" if a and b else "KEEP opt-in")
