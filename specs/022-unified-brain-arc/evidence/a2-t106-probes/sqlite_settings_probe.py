"""T106 enumeration probe 2: do the pointer index's sqlite settings move a deterministic stdlib-visible counter?

Same schema and key shape as substrate/lake_index.py + episode_index.py (tag 256, '<token>:<offset>' keys),
deterministic rows, no RNG. Counters: VDBE steps (set_progress_handler every 1 op) for writes and reads,
rows returned, answer digest, bytes on disk. Python's sqlite3 exposes no page-read/cache-hit status, so
VDBE steps are the only deterministic work counter stdlib can see. Asserts: steps, rows and answers are
identical across every setting. Prints disk bytes (moved only by page_size and checkpoint cadence).
Run: python <this file>
"""
import hashlib
import os
import sqlite3
import tempfile

ROWS = 60000


def run(cache, mmap, page, ckpt):
    td = tempfile.mkdtemp()
    db = sqlite3.connect(os.path.join(td, "i.db"))
    for pragma in (f"page_size={page}", "journal_mode=WAL", "synchronous=NORMAL", f"cache_size={cache}",
                   f"mmap_size={mmap}", f"wal_autocheckpoint={ckpt}"):
        db.execute(f"PRAGMA {pragma}")
    db.execute("CREATE TABLE records(tag INTEGER, key TEXT, container TEXT, seq INTEGER, "
               "PRIMARY KEY(tag, key)) WITHOUT ROWID")
    steps = [0]
    db.set_progress_handler(lambda: steps.__setitem__(0, steps[0] + 1) or 0, 1)
    tok = lambda t: hashlib.blake2b(str(t).encode(), digest_size=8).hexdigest()  # noqa: E731
    for b in range(0, ROWS, 5000):
        with db:
            db.executemany("INSERT INTO records VALUES (256, ?, 'lake', ?)",
                           [(f"{tok(i % 997)}:{i:016x}", i) for i in range(b, b + 5000)])
    w, steps[0] = steps[0], 0
    rows, h = 0, hashlib.sha256()
    for t in range(0, 997, 7):
        q = "SELECT key, seq FROM records WHERE tag=256 AND key>=? AND key<? ORDER BY key DESC"
        for r in db.execute(q, (tok(t) + ":", tok(t) + ";")):
            rows += 1
            h.update(repr(r).encode())
    size = sum(os.path.getsize(os.path.join(td, f)) for f in os.listdir(td))
    db.close()
    return (w, steps[0], rows, h.hexdigest()), size


ref = None
for cache in (-2000, 500):
    for mmap in (0, 1 << 26):
        for page in (1024, 4096, 16384):
            for ckpt in (100, 1000):
                det, size = run(cache, mmap, page, ckpt)
                ref = ref or det
                assert det == ref, "a sqlite setting moved a deterministic counter or an answer"
                print(f"cache={cache:>6} mmap={mmap:>9} page={page:>6} ckpt={ckpt:>5} "
                      f"write_steps={det[0]} read_steps={det[1]} rows={det[2]} disk_bytes={size}")
print("probe 2 OK: VDBE steps, rows and answers identical at every setting")
