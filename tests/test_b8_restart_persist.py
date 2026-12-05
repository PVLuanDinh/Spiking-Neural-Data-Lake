"""B8: what a restart reads back, and the reds that keep it from writing over what it did not read.

Throwaway NORD_HOMEs only. Child A (the daemon's environment, NORD_TIME_CELLS_RESTORE=1) drives a
persisted brain and lists every _T_STATE name it left in the lake, with a digest of each name's
last blob. Each child B, on its own COPY of that home, builds a brain in one restart arm, logs
every state read and every state write in order through its first whole subjective night (the
nightly skills restore at sleep entry), and lists which of A's records it replaced. Arms: default
environment, restore on, restore off (=0), another seed (a refused lineage), and an unreadable
record. Record: specs/022-unified-brain-arc/evidence/b8-restart-persist-1205.md.

    PYTHONUTF8=1 PYTHONPATH=src python tests/test_b8_restart_persist.py --ticks 1000

The standing red: in every arm, no record the lake held is written before it is read, and none is
replaced unread (the default arm runs nine nights, through the every-eighth-night consolidation
that reads the recall trace; the one-night arms exempt that one record).
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

SRC = str(Path(__file__).resolve().parents[1] / "src")

LAKE_SCAN = """
import hashlib
def _scan(home):
    log = home._log(None)
    tags, names = {{}}, {{}}
    for p in log.replay():
        tags["%02x" % p[0]] = tags.get("%02x" % p[0], 0) + 1
        if p[:1] == home._T_STATE:
            got = home._unpack_state(p)
            if got is not None:
                n = got[0].decode("ascii", "replace")
                names[n] = hashlib.sha256(got[2]).hexdigest()[:16]
    return tags, names
"""

CHILD_A = (
    LAKE_SCAN
    + """
import json
from snn_data_lake.engine.brain import make_brain
from snn_data_lake.substrate import home
b = make_brain(seed={seed}, persist=True, device="cpu", day_period={day})
for _ in range({ticks}):
    b.tick()
st = b.state()
tags, names = _scan(home)
out = {{"nights": int(b._nights), "tags": tags, "state_last_digest": names,
        "time_cells_width": st.get("time_cells_width"),
        "time_cells_grown": st.get("time_cells_grown")}}
print("@@A@@" + json.dumps(out, sort_keys=True, default=str))
"""
)

CHILD_B = (
    LAKE_SCAN
    + """
import ast, json
from snn_data_lake.substrate import home
events = []  # ("r" | "w", name) in order: the standing red is "read before the first write"
_orig_load, _orig_save = home.load_named_state, home.save_named_state
def _load(name, path=None):
    events.append(("r", str(name)))
    return _orig_load(name, path)
def _save(name, blob, path=None):
    wrote = _orig_save(name, blob, path)
    if wrote:
        events.append(("w", str(name)))
    return wrote
{prelude}
home.load_named_state, home.save_named_state = _load, _save
_, before = _scan(home)
def _proto():  # unlogged read: the probe's own reads must not count as the brain's
    blob = _orig_load("growing_learners.json")
    return json.loads(blob.decode("ascii")) if blob else {{}}
proto_before = _proto()
from snn_data_lake.engine.brain import make_brain
b = make_brain(seed={seed}, persist=True, device="cpu", day_period={day})
st = b.state()
notes = {{k: v for k, v in st.items() if "restore" in k or "writes_held" in k}}
notes["time_cells_width"] = st.get("time_cells_width")
notes["episodes_restored"] = getattr(b, "_episodes_restored", None)
at_boot = sorted({{n for k, n in events if k == "r"}})
n0 = int(b._nights)
# Through {nights} WHOLE nights: a restored clock can boot mid-sleep, and that partial night never
# enters sleep, so the nightly skills (built at sleep entry) would not run until the next one; nine
# reach the lake consolidation (`_nights % 8 == 0`), which reads and then writes the recall trace.
for _ in range({day} * ({nights} + 2)):
    b.tick()
    if int(b._nights) > n0 + {nights}:
        break
_, after = _scan(home)
st = b.state()
# Every sub-store of the daemon's growing_learners.json the restart REFUSED must survive: still in
# the record (carried), or kept byte-identical under the refused prefix (_keep_refused, R2-M1).
proto_after = _proto()
kept = [json.loads(v.decode("ascii")) for _n, v in home.named_states("growing_learners.refused.")]
_note = notes.get("prototypes_restore") or ""
refused = ast.literal_eval(_note[len("refused: "):_note.index("]") + 1]) if _note.startswith(
    "refused: ") else []  # adopted sub-stores learn on, so only REFUSED ones must survive as saved
proto_lost = sorted(k for k in refused
                    if proto_before.get(k) and proto_after.get(k) != proto_before[k]
                    and proto_before[k] not in kept)
out = {{"read_at_boot": at_boot, "events": events, "nights_run": int(b._nights) - n0,
        "notes": notes, "replaced": sorted(n for n in before if after.get(n) != before[n]),
        "writes_held": [st.get("time_cells_writes_held"), st.get("coverage_writes_held")],
        "after": after,
        "proto_lost": proto_lost,
        "time_cells_width_after_night": st.get("time_cells_width")}}
print("@@B@@" + json.dumps(out, sort_keys=True, default=str))
"""
)

# Writes a record that is THERE but unreadable under each guarded name (a corrupt-record arm).
CORRUPT = """
home.save_named_state("time_cells.json", b"not json")
home.save_named_state("coverage_cells", b"[1, 2")
"""


def _run(src, home, mark, extra_env=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith("NORD_")}
    env.update({"NORD_HOME": home, "PYTHONPATH": SRC, "PYTHONUTF8": "1"})
    env.update(extra_env or {})
    out = subprocess.run(  # noqa: S603 - our own interpreter, our own literal source
        [sys.executable, "-c", src], capture_output=True, text=True, env=env
    )
    if out.returncode != 0:
        raise RuntimeError(f"child rc={out.returncode}: {out.stderr[-2000:]}")
    line = [x for x in out.stdout.splitlines() if x.startswith(mark)][-1]
    return json.loads(line[len(mark) :])


def _verdict(wrote, boot):
    names = set(wrote["state_last_digest"])
    first = {}
    for kind, name in boot["events"]:
        first.setdefault((kind, name), len(first))
    read = {n for k, n in boot["events"] if k == "r"}
    boot_read = set(boot["read_at_boot"])
    return {
        "carried_at_boot": sorted(names & boot_read),
        "carried_later": sorted(names & (read - boot_read)),
        "not_read": sorted(names - read),
        # THE STANDING RED: a record the lake held that this brain wrote before (or without) reading
        # it. Written over unread = forgotten.
        "written_before_read": sorted(
            n
            for n in names
            if ("w", n) in first and first[("w", n)] < first.get(("r", n), float("inf"))
        ),
        # Replaced by any path, never read: catches a writer that bypasses save_named_state.
        "overwritten_unread": sorted((names - read) & set(boot["replaced"])),
    }


# Restart arms: (name, environment, seed offset, prelude run before the brain is built, nights).
ARMS = (
    ("default", {}, 0, "", 9),
    ("restore_on", {"NORD_TIME_CELLS_RESTORE": "1"}, 0, "", 1),
    ("restore_off", {"NORD_TIME_CELLS_RESTORE": "0"}, 0, "", 1),
    ("other_seed", {"NORD_TIME_CELLS_RESTORE": "1"}, 1, "", 1),
    ("corrupt", {"NORD_TIME_CELLS_RESTORE": "1"}, 0, CORRUPT, 1),
)


def probe(ticks, day_period, seed=0, arms=ARMS):
    fmt = {"seed": seed, "day": day_period, "ticks": ticks}
    with tempfile.TemporaryDirectory() as td:
        a_home = os.path.join(td, "a")
        os.mkdir(a_home)
        wrote = _run(CHILD_A.format(**fmt), a_home, "@@A@@", {"NORD_TIME_CELLS_RESTORE": "1"})
        out = {}
        for arm, env, dseed, prelude, nights in arms:
            b_home = os.path.join(td, arm)
            shutil.copytree(a_home, b_home)
            src = CHILD_B.format(seed=seed + dseed, day=day_period, prelude=prelude, nights=nights)
            boot = _run(src, b_home, "@@B@@", env)
            out[arm] = {"boot": boot, "verdict": _verdict(wrote, boot)}
    return {"args": fmt, "wrote": wrote, "arms": out}


# Read at the every-8th-night lake consolidation (RecallTrace, then saved). Only the default arm
# runs nine nights, so it carries no exemption; the one-night arms do.
EXEMPT = {"recall_trace.json"}
GUARDED = {"time_cells.json", "coverage_cells"}

# Records a restart on ANOTHER SEED may replace, each with its reason (reviewer B, 2026-12-05: a
# read is not an adoption, so "read before the first write" alone lets a refused record be saved
# over).
OTHER_SEED_MAY_REPLACE = {
    "coverage_cells": "adopted: its lineage is the body (cell size, reach), not the seed",
    "interaction_learner.json": "adopted: no seed in its lineage",
    "reasoning_curriculum.json": "adopted: no seed in its lineage",
    "nightly_skills.json": "adopted at the first sleep: no seed in its lineage",
}
OTHER_SEED_MAY_REPLACE_PREFIX = (
    "skills/",
)  # per-domain readouts, adopted with nightly_skills.json
# REFUSED on another seed, then written over at the first night -- but KEPT first: each restore
# that refuses carries the record and `Brain._keep_refused` (R2-M1) writes it under its own
# refused-prefix name before the first flush replaces it. The test proves the kept copy holds the
# daemon's exact bytes (reviewers A and B asked whether these were lost: they are not).
OTHER_SEED_KEPT = {
    "circadian_clock.json": "refused: fresh day (bound to another seed); kept, refused prefix",
    "growing_learners.json": "refused sub-stores carried in the record or kept, refused prefix",
    "reservoir_pool.json": "refused: fresh pool (seed-bound); kept, refused prefix",
}
# Same seed, unreadable guarded records: every other record is adopted, so it may be written.
CORRUPT_MAY_REPLACE = {
    "circadian_clock.json",
    "growing_learners.json",
    "interaction_learner.json",
    "nightly_skills.json",
    "reasoning_curriculum.json",
    "reservoir_pool.json",
}


@pytest.fixture(scope="module")
def b8():
    return probe(ticks=60, day_period=20)


@pytest.mark.slow
@pytest.mark.pool
def test_no_restart_writes_a_record_it_did_not_read(b8):
    """THE STANDING RED (B8 table): in every arm, every state record the lake held is read before
    the restarted brain's first write of it, and none is replaced unread."""
    assert b8["wrote"]["time_cells_width"] > 64, "the driven brain grew no time cell"
    assert GUARDED <= set(b8["wrote"]["state_last_digest"]), b8["wrote"]["state_last_digest"]
    assert b8["arms"]["default"]["boot"]["nights_run"] >= 9, (
        "the default arm did not reach the every-eighth-night consolidation (recall trace)"
    )
    for arm, got in b8["arms"].items():
        assert got["verdict"]["written_before_read"] == [], (arm, got["verdict"])
        assert got["verdict"]["overwritten_unread"] == [], (arm, got["verdict"])


@pytest.mark.slow
@pytest.mark.pool
def test_a_refused_restart_leaves_the_saved_records_byte_identical(b8):
    """Another seed's lineage (restored() refuses), an unreadable record (load_state answers None,
    which is NOT "nothing saved") and the off-switch all hold every write of the two records."""
    # The coverage ledger's lineage is the body (cell size, reach), not the seed: another seed
    # adopts it, reads it first, and may write it. The ladder's lineage includes the seed.
    held = {"other_seed": {"time_cells.json"}, "corrupt": GUARDED, "restore_off": GUARDED}
    for arm, names in held.items():
        got = b8["arms"][arm]["boot"]
        assert not names & set(got["replaced"]), (arm, got["replaced"])
        assert got["writes_held"][0] + ("coverage_cells" in names) * got["writes_held"][1] >= 1, (
            arm,
            got["writes_held"],
        )


@pytest.mark.slow
@pytest.mark.pool
def test_a_default_persisted_restart_boots_at_the_saved_width(b8):
    """B8 default flip: no switch needed. Every record the lake held is read (exemption: the recall
    trace), and the clock comes back at the width the daemon saved."""
    for arm, exempt in (("default", set()), ("restore_on", EXEMPT)):
        got = b8["arms"][arm]
        assert got["boot"]["notes"]["time_cells_width"] == b8["wrote"]["time_cells_width"], arm
        assert set(got["verdict"]["not_read"]) <= exempt, (arm, got["verdict"])


@pytest.mark.slow
@pytest.mark.pool
def test_a_refusing_restart_replaces_only_what_it_adopted(b8):
    """A read is not an adoption: in the other-seed and unreadable arms every replaced record is on
    a written list with its reason, and a refused record that was replaced survives byte-identical
    under its kept name."""
    other = set(b8["arms"]["other_seed"]["boot"]["replaced"])
    unknown = {
        n
        for n in other
        if n not in OTHER_SEED_MAY_REPLACE
        and n not in OTHER_SEED_KEPT
        and not n.startswith(OTHER_SEED_MAY_REPLACE_PREFIX)
    }
    assert not unknown, f"another seed replaced records on no list: {sorted(unknown)}"
    boot = b8["arms"]["other_seed"]["boot"]
    saved = b8["wrote"]["state_last_digest"]
    assert boot["proto_lost"] == [], boot["proto_lost"]  # learners: kept per sub-store
    for name in set(OTHER_SEED_KEPT) - {"growing_learners.json"}:
        if name in other:  # replaced: the daemon's bytes must survive under another name
            kept = [n for n, d in boot["after"].items() if d == saved[name] and n != name]
            assert kept, f"{name}: refused, replaced, and its saved bytes kept nowhere"
    corrupt = set(b8["arms"]["corrupt"]["boot"]["replaced"])
    unknown = {n for n in corrupt if n not in CORRUPT_MAY_REPLACE and not n.startswith("skills/")}
    assert not unknown, f"the unreadable arm replaced records on no list: {sorted(unknown)}"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--ticks", type=int, default=1000)
    ap.add_argument("--day-period", type=int, default=200)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args(argv)
    print(json.dumps(probe(a.ticks, a.day_period, a.seed), indent=1, sort_keys=True, default=str))


if __name__ == "__main__":
    main()
