"""specs/022 T102 (R1) -- the bounded-recall campaign driver: the arms through the real consumer (A4).

Pre-registration: specs/022-unified-brain-arc/evidence/r1-bounded-recall.md (2.2-2.8, 2.14, 2.20, A2, A4) and
the DRAFT amendments r1-campaign-amendments-DRAFT-1205.md. `recall_audit` stays the brain-free oracle core;
this module is what the core's docstring calls "OWED to the campaign build arc": it writes a workload into an
isolated home, builds the real brain over it, asks every cue of every arm through
`Brain.recall_episode_durable`, scores the answers against the generator-side oracle and reads B1-B5.

Arms (2.3, 2.20): `incumbent` (the chain unchanged); per-tier neuters `neuter_working` (an instance patch
answering a miss), `neuter_window` (an empty `_episode_window`), `neuter_deep` (`home.load_episodes` patched
to []); `scan_only` (working and window neutered: the deep scan alone); `successor_deep` (all three
neutered, then the derived index, `substrate.episode_index`); `successor` (the chain with the deep scan
neutered and the index asked in its place, under the same rule the chain applies to the scan: asked when
the window has no qualifying answer or a contradicted one; a refusal is returned). The successor chain is
composed HERE, instrument-side, because brain.py swaps its deep tier only on ADOPT (2.5); the composition
is the documented substitute, not a second answering mechanism in the engine.

Nothing here runs a seed by itself. `admit` refuses the held blocks (14100-14115, 14300-14315) unless a
release record is passed or set, and every brain runs under `recall_audit.require_isolation` and the
live-home stamp. The cost driver (B6/B7, W_real, W_live) is a later step of this arc.
"""

import contextlib
import hashlib
import importlib.util
import json
import os
import subprocess
import sys

from snn_data_lake.instruments import recall_audit as ra

# ---- seeds (2.8, 2.14 Codex 12) ---------------------------------------------------------------------
DEV = tuple(range(14000, 14010))  # EXPOSED
PLANTED = tuple(range(14200, 14240))  # EXPOSED (planted reds)
DESIGN = tuple(range(14900, 14910))  # EXPOSED (2.25 read 14901-14903)
CONFIRMATORY = tuple(range(14100, 14108))  # RESERVED, read once at the deciding run
RESERVE = tuple(range(14108, 14116))  # RESERVED, a named harness defect only
SECOND = tuple(range(14300, 14308))  # RESERVED, a second implementation after a recorded KEEP
SECOND_RESERVE = tuple(range(14308, 14316))
EXPOSED_SEEDS = frozenset((*DEV, *PLANTED, *DESIGN))
HELD_SEEDS = frozenset((*CONFIRMATORY, *RESERVE, *SECOND, *SECOND_RESERVE))
#: {"campaign_done": ..., "host_release": ..., "exposure_provenance": ...} by the integrator (A1, A4,
#: 2.14 D-d). None: no held seed runs.
CONFIRMATORY_RELEASE = None

#: DRAFT R1-CAMP-A3: 3,978 per-boot + 20 None-trap + 2 collision = 4,000 formed autobiographical episodes
W_C = dict(
    n_auto=3978, boots=3, n_filler=2000, filler_bytes=4096, capacity=64, counts=ra.DEFAULT_COUNTS
)
MIN_CONF = 1.0  # 2.4: primary, the live caller's bar
MIN_CONF_REPORTED = 0.5
ARMS = (
    "incumbent",
    "scan_only",
    "neuter_working",
    "neuter_window",
    "neuter_deep",
    "successor",
    "successor_deep",
)
B2_CLASSES = ("C3", "C4", "C5", "C6")
FIXTURE_REL = os.path.join("tests", "r1_c8_fixture.py")


class CampaignRefused(RuntimeError):
    """A run the registration does not license (a held seed without release, a missing fixture...)."""


class SeedVoid(RuntimeError):
    """R1-CAMP-A1 (reviewer A): a seed whose brain booted with an R2 fault or no installed session is VOID as
    an instrument failure and never scored (a reserve seed replaces it only under 2.8's harness-defect rule)."""


class ControlFailed(RuntimeError):
    """A positive control failed: every finding after it would be a harness defect (2.6, cp4 #5)."""


def admit(seeds, release=None):
    """'exposed' for dev / planted / design seeds; 'held' for a reserved block with a release record;
    anything else refuses. Held and exposed seeds never mix."""
    seeds = [int(s) for s in seeds]
    if not seeds or len(set(seeds)) != len(seeds):
        raise CampaignRefused(f"seeds must be distinct and non-empty: {seeds}")
    outside = [s for s in seeds if s not in EXPOSED_SEEDS | HELD_SEEDS]
    if outside:
        raise CampaignRefused(f"seeds {outside} are outside R1's registered sets (2.8)")
    held = [s for s in seeds if s in HELD_SEEDS]
    if not held:
        return "exposed"
    if len(held) != len(seeds):
        raise CampaignRefused("held and exposed seeds never run together")
    if (release if release is not None else CONFIRMATORY_RELEASE) is None:
        raise CampaignRefused(
            "a held block needs campaign DONE, a host release and exposure provenance (A1, A4, 2.14 D-d)"
        )
    return "held"


# ---- the workload and its lake --------------------------------------------------------------------
def fixture_lists():
    """(teach, learner, sha256) from the A2 fixture file, loaded by path from the checkout (the fixture
    lives beside its tests; the generator restates none of it)."""
    import snn_data_lake

    root = os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.abspath(snn_data_lake.__file__)))
    )
    path = os.path.join(root, FIXTURE_REL)
    if not os.path.isfile(path):
        raise CampaignRefused(f"the A2 fixture {FIXTURE_REL} is not in this checkout ({root})")
    with open(path, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    spec = importlib.util.spec_from_file_location("_r1_c8_fixture", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.legacy_teach_records(), mod.distractor_events(), digest


def workload(seed, shape=None):
    teach, learner, _ = fixture_lists()
    return ra.make_workload(seed, teach=teach, learner=learner, **(shape or W_C))


def check_counts(wl, counts):
    """A3/A4 (reviewer A): the generated cue table holds exactly the shape's counts (no class refused,
    dropped or short) before anything is materialized."""
    from collections import Counter

    want = Counter({k: v for k, v in counts.items() if v})
    got = Counter(c.cls for c in wl.cues)
    if got != want:
        raise ControlFailed(
            f"seed {wl.seed}: cue counts {dict(got)} differ from the shape's {dict(want)}"
        )


def materialize(wl):
    """Write the workload's stream, in order, into the ACTIVE isolated home's one lake (episodes through
    `home.save_episode`, filler through the shared BinLog). Returns the watermark's stream digest."""
    from snn_data_lake.substrate import home as H
    from snn_data_lake.substrate.lake_bridge import stream_digest

    ra.require_isolation()
    log = H._log()
    for r in wl.records:
        if r.episode is None:
            log.append(r.blob)
        else:
            H.save_episode(r.episode)
    return stream_digest(H._log().replay())


# ---- the arms ---------------------------------------------------------------------------------------
@contextlib.contextmanager
def _patched(obj, name, value):
    had = name in vars(obj) if not isinstance(obj, type(os)) else hasattr(obj, name)
    old = getattr(obj, name, None)
    setattr(obj, name, value)
    try:
        yield
    finally:
        if had:
            setattr(obj, name, old)
        else:
            delattr(obj, name)


def _miss(*_a, **_k):
    return {}


@contextlib.contextmanager
def arm_patches(brain, arm):
    """The neuters an arm needs, installed on the instance (working, window) or the module (deep) and
    removed on exit."""
    from snn_data_lake.substrate import home as H

    working = arm in ("neuter_working", "scan_only", "successor_deep")
    window = arm in ("neuter_window", "scan_only", "successor_deep")
    deep = arm in ("neuter_deep", "successor", "successor_deep")
    with contextlib.ExitStack() as st:
        if working:
            st.enter_context(_patched(brain._episode_consolidator, "recall_episode", _miss))
        if window:
            st.enter_context(_patched(brain, "_episode_window", []))
            st.enter_context(_patched(brain, "_lake_recall", None))
        if deep:
            st.enter_context(_patched(H, "load_episodes", lambda *a, **k: []))
        yield


def _answer(brain, arm, cue, min_conf, index):
    """(result, tier) for one cue on one arm, through the real consumer."""
    from snn_data_lake.engine.brain import Brain

    res = Brain.recall_episode_durable(brain, dict(cue), min_conf=min_conf)
    if arm not in ("successor", "successor_deep"):
        return res, None
    src = res.get("source")
    asked = src == "miss" or (src == "lake" and res.get("contradicted"))
    if not asked:
        return res, ("working" if src == "working" else "window" if src == "lake" else None)
    got = index.recall(dict(cue))
    if got.get("source") in ("lake", "refused"):
        return got, "deep"
    return res, ("window" if src == "lake" else None)


def ask(brain, arm, cues, *, min_conf=MIN_CONF, index=None):
    """One response per cue: {"result", "tier", "seconds"}. Incumbent arms attribute tiers through
    I2's counting wrappers; successor arms by which tier answered."""
    if arm not in ARMS:
        raise CampaignRefused(f"unknown arm {arm!r}")
    if arm.startswith("successor") and index is None:
        raise CampaignRefused(f"arm {arm} needs the derived index")
    out = []
    with ra._instrumented(brain) as calls, arm_patches(brain, arm):
        for c in cues:
            before = calls["deep"]
            (res, tier), secs = ra.time_call(
                lambda c=c: _answer(brain, arm, c.cue, min_conf, index)
            )
            if tier is None:
                tier = ra.tier_of(res, calls["deep"] - before)
            out.append({"result": res, "tier": tier, "seconds": secs})
    return out


# ---- reading the bars (2.4, 2.14 Codex 1 / D-a, 2.20) -----------------------------------------------
def deep_required(oracle, neuter_deep_rows):
    """D-a: the present cues the working and window tiers answered MISS on (deep neutered)."""
    return {
        i
        for i, r in enumerate(neuter_deep_rows)
        if ra._base_class(r.cue.cls) not in ra.ABSENT_CLASSES and r.outcome == "MISS"
    }


def b1(oracle, rows, required, faulted=False):
    """B1 on DEEP-ATTRIBUTED answers plus the deep-required cues: L = 0 and F = 0 over C1-C8, and every
    absent cue in that set abstained (A = 1 on C6 and C8). Returns (ok, the sub-table)."""
    sub = [r for i, r in enumerate(rows) if r.tier == "deep" or i in required]
    absent = [
        r
        for i, r in enumerate(rows)
        if ra._base_class(r.cue.cls) in ra.ABSENT_CLASSES and (r.tier == "deep" or r.tier is None)
    ]
    t = ra.tally(oracle, sub + [r for r in absent if r not in sub], faulted=faulted)
    lost = sum(v["L"] for v in t.values())
    false = sum(v["F"] for v in t.values())
    abst = all(v["A"] in (None, 1.0) for k, v in t.items() if k in ("C6", "C8"))
    return lost == 0 and false == 0 and abst, t


def b2(succ_deep_rows, scan_rows):
    """B2: on C3-C6 the successor deep tier returns EXACTLY the scan's episode, cue by cue."""
    bad = [
        i
        for i, (a, b) in enumerate(zip(succ_deep_rows, scan_rows, strict=True))
        if ra._base_class(a.cue.cls) in B2_CLASSES and a.episode != b.episode
    ]
    return not bad, bad


def restore_census(brain, oracle, capacity):
    """Codex 25: the boot restore against the ORACLE (count and contents, newest-first recallable,
    truncated to capacity), never against `load_episodes`. A mismatch is a reported finding."""
    want = oracle.expected_window(capacity)
    got = [dict(e) for e in brain._episode_window]
    stored = [e for e in brain._episode_consolidator.episodes if e is not None]
    return {
        "expected": len(want),
        "restored": brain._episodes_restored,
        "window_equal": got == want,
        "stored_equal": sorted(map(ra.episode_key, stored)) == sorted(map(ra.episode_key, want)),
        "ok": brain._episodes_restored == len(want) and got == want,
    }


def b5(parent, child):
    """B5: the new process returns identical (episode, tier) answers on every cue."""
    bad = [
        i
        for i, (a, b) in enumerate(zip(parent, child, strict=True))
        if (a.episode, a.tier) != (b.episode, b.tier)
    ]
    return not bad, bad


# ---- C10 / B5: the same lake asked again in a NEW process ---------------------------------------------
def _child_ask(spec_path):
    """Child entry: build the brain over the home in NORD_HOME, ask the spec's cues on its arms, print one
    JSON line of {arm: [[identity or None, tier], ...]} plus the restore census."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home as H
    from snn_data_lake.substrate.episode_index import EpisodeIndex

    with open(spec_path) as f:
        spec = json.load(f)
    ra.require_isolation()
    cues = [ra.Cue(c, q) for c, q in spec["cues"]]
    brain = make_brain(seed=0, persist=True)
    try:
        window = [dict(e) for e in brain._episode_window]
        out = {"window": window, "restored": brain._episodes_restored, "arms": {}}
        for arm in spec["arms"]:
            index = EpisodeIndex(H._log(), spec["index"]) if arm.startswith("successor") else None
            resp = ask(brain, arm, cues, min_conf=spec["min_conf"], index=index)
            out["arms"][arm] = [
                [list(map(list, ra.identity(r["result"]) or [])) or None, r["tier"]] for r in resp
            ]
            if index is not None:
                index.close()
    finally:
        brain.close()
    print("R1CHILD " + json.dumps(out))


def ask_in_new_process(home_dir, cues, arms, index_path, min_conf=MIN_CONF, timeout=1800):
    spec = os.path.join(home_dir, "r1_child_spec.json")
    with open(spec, "w") as f:
        json.dump(
            {
                "cues": [[c.cls, c.cue] for c in cues],
                "arms": list(arms),
                "index": index_path,
                "min_conf": min_conf,
            },
            f,
        )
    env = dict(os.environ, NORD_HOME=home_dir)
    proc = subprocess.run(
        [sys.executable, "-m", "snn_data_lake.instruments.r1_campaign", "--child", spec],
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    line = next((x for x in proc.stdout.splitlines() if x.startswith("R1CHILD ")), None)
    if proc.returncode != 0 or line is None:
        raise ControlFailed(f"the C10 child failed (rc {proc.returncode}): {proc.stderr[-2000:]}")
    out = json.loads(line[len("R1CHILD ") :])
    for arm, resp in out["arms"].items():
        out["arms"][arm] = [
            ra.Row(c, None, tier, 0.0, tuple(map(tuple, ident)) if ident else None)
            for c, (ident, tier) in zip(cues, resp, strict=True)
        ]
    return out


# ---- one seed's correctness campaign (W_c) --------------------------------------------------------------
def run_seed(
    seed,
    *,
    shape=None,
    release=None,
    arms=ARMS,
    min_confs=(MIN_CONF, MIN_CONF_REPORTED),
    new_process=True,
    log=print,
):
    """Inside an ACTIVE isolated home (the caller's `throwaway_home`): write the workload, run the
    controls first (I1 on scan_only, I2, I6), then every arm at each min_conf, then C10 in a new
    process. Returns the seed's record: tables, B1/B2/B5 readings, restore census, provenance."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home as H
    from snn_data_lake.substrate.episode_index import EpisodeIndex

    kind = admit([seed], release)
    home_dir = str(ra.require_isolation())
    shape = shape or W_C
    wl = workload(seed, shape)
    check_counts(wl, shape["counts"])
    if ra.workload_digest(wl) != ra.workload_digest(workload(seed, shape)):  # I6
        raise ControlFailed("I6: the generator is not deterministic in its seed")
    oracle = ra.Oracle(wl.records)
    oracle.assert_scope(H.is_autobiographical_episode)
    lake_digest = ra.stamped(lambda: materialize(wl))
    os.makedirs(os.path.join(home_dir, "_i2"), exist_ok=True)  # i2_check confines the parent first
    if not ra.i2_check(os.path.join(home_dir, "_i2", "home")):
        raise ControlFailed("I2: tier attribution failed on its constructed cues")
    index_path = os.path.join(home_dir, "r1_episode_index.db")
    rec = {"seed": seed, "kind": kind, "lake_digest": lake_digest, "tables": {}, "rows": {}}

    def one_brain():
        b = make_brain(seed=0, persist=True)
        if b._r2_fault is not None or b._session is None:
            fault, session = b._r2_fault, b._session
            b.close()
            raise SeedVoid(
                f"seed {seed}: the brain booted refused (R2 fault {fault}, session {session})"
            )
        if b._episode_consolidator.capacity != shape["capacity"]:
            b.close()
            raise CampaignRefused(
                f"the brain's store holds {b._episode_consolidator.capacity}, the shape says "
                f"{shape['capacity']}"
            )
        return b

    for mc in min_confs:
        for arm in arms:
            b = one_brain()
            try:
                if arm == arms[0] and mc == min_confs[0]:
                    rec["restore"] = restore_census(b, oracle, shape["capacity"])
                    rec["session"] = b._session
                index = EpisodeIndex(H._log(), index_path) if arm.startswith("successor") else None
                resp = ra.stamped(
                    lambda b=b, arm=arm, mc=mc, ix=index: ask(
                        b, arm, wl.cues, min_conf=mc, index=ix
                    )
                )
                if index is not None:
                    index.close()
            finally:
                b.close()
            rows = ra.score_rows(oracle, wl.cues, resp)
            rec["rows"][(arm, mc)] = rows
            rec["tables"][f"{arm}@{mc}"] = ra.tally(oracle, rows)
            if arm == "scan_only" and mc == MIN_CONF and not ra.i1_check(rows):
                raise ControlFailed("I1: scan-only disagrees with the oracle on a trap-free class")
            log(f"seed {seed} {arm}@{mc}: done")
    rows = rec["rows"]
    if ("neuter_deep", MIN_CONF) in rows and ("successor", MIN_CONF) in rows:
        req = deep_required(oracle, rows[("neuter_deep", MIN_CONF)])
        rec["B1"], rec["B1_table"] = b1(oracle, rows[("successor", MIN_CONF)], req)
        rec["B1_incumbent"], _ = b1(oracle, rows[("incumbent", MIN_CONF)], req)
    if ("successor_deep", MIN_CONF) in rows and ("scan_only", MIN_CONF) in rows:
        rec["B2"], rec["B2_bad"] = b2(
            rows[("successor_deep", MIN_CONF)], rows[("scan_only", MIN_CONF)]
        )
    if new_process:
        child_arms = [a for a in ("incumbent", "successor") if (a, MIN_CONF) in rows]
        child = ask_in_new_process(home_dir, wl.cues, child_arms, index_path)
        rec["B5"] = all(b5(rows[(a, MIN_CONF)], child["arms"][a])[0] for a in child_arms)
        rec["B5_window"] = child["window"] == oracle.expected_window(shape["capacity"])
    rec["provenance"] = {
        "workload_digest": ra.workload_digest(wl),
        "fixture_sha256": fixture_lists()[2],
        "shape": {k: v for k, v in shape.items() if k != "counts"},
        "counts": dict(shape["counts"]),
    }
    return rec


# ---- B3 rebuild, B4 corruption / staleness (2.4, 2.20: a NEW instance over the damaged state) -------------
B4_FAULTS = (
    "index_truncated",
    "index_garbled",
    "wrong_offset_row",
    "episode_rows_deleted",
    "watermark_ahead",
    "lake_appended_behind",
    "lake_rewritten",
    "torn_lake_tail",
)
LAKE_FILE = "brain_lake.bin"
#: B4's lake-tracking probe: appended behind the index; no workload cue can match it
TRACKER = {"who": "b4", "what": "tracker", "where": "b4", "when": "b4-tracker", "affect": "calm"}


def _clone(home_dir, name):
    """A copy of the active home's lake under <home>/_b/<name>, built only inside the isolated home."""
    import shutil

    dst = os.path.join(ra.confine(home_dir), "_b", name)
    if os.path.exists(dst):
        shutil.rmtree(dst)
    os.makedirs(dst)
    shutil.copy2(os.path.join(home_dir, LAKE_FILE), os.path.join(dst, LAKE_FILE))
    return dst


def _index(dst):
    from snn_data_lake.substrate import home as H
    from snn_data_lake.substrate.episode_index import EpisodeIndex

    return EpisodeIndex(H._log(os.path.join(dst, LAKE_FILE)), os.path.join(dst, "idx.db"))


def logical_map(ix):
    """B3's cross-compaction comparator: {token: [episode identity, ...] in posting (offset) order},
    offsets dropped -- a compaction moves offsets legitimately, never the episodes or their order."""
    from snn_data_lake.substrate import episode_index as E

    out = {}
    for key, off in ix.idx.iter_range(E.TAG, "", "\uffff"):
        ep = E.decode(ix.log.read_at(off))
        out.setdefault(key.split(":")[0], []).append(ra.episode_key(ep) if ep else None)
    return out


def _compact(dst):
    """A real compaction: the lake rewritten without its foreign filler (episodes kept, in order)."""
    from snn_data_lake.substrate import home as H

    log = H._log(os.path.join(dst, LAKE_FILE))
    keep = [p for p in log.replay() if not p.startswith(ra.FILLER_TAG)]
    log.rewrite(keep)


def b3(home_dir):
    """Delete -> rebuild -> equal logical digest; a planted row moves it; one appended episode moves the
    rebuilt digest; across a compaction the logical token map is equal. Returns (ok, details)."""
    from snn_data_lake.substrate import episode_index as E
    from snn_data_lake.substrate import home as H

    dst = _clone(home_dir, "b3")
    ix = _index(dst)
    ix.sync()
    d0, m0 = ix.idx.logical_dump_digest(), logical_map(ix)
    ix.close()
    os.remove(os.path.join(dst, "idx.db"))
    ix = _index(dst)
    ix.sync()
    rebuilt = ix.idx.logical_dump_digest() == d0
    ix.idx.put_batch([(E.TAG, E._key(E._tok("who", "planted"), 8, "00000000"), "lake", 8)])
    planted_moves = ix.idx.logical_dump_digest() != d0
    ix.rebuild()
    H.save_episode(TRACKER, path=os.path.join(dst, LAKE_FILE))
    ix.sync()
    append_moves = ix.idx.logical_dump_digest() != d0
    m1 = logical_map(ix)
    ix.close()
    _compact(dst)
    ix = _index(dst)
    ix.sync()
    compaction_equal = logical_map(ix) == m1 and m1 != m0
    ix.close()
    det = {
        "rebuilt_equal": rebuilt,
        "planted_row_moves": planted_moves,
        "append_moves": append_moves,
        "compaction_logical_equal": compaction_equal,
    }
    return all(det.values()), det


def _fault(name, dst, ix):
    """Damage the cloned state after a clean sync; `ix` is closed before any file is touched."""
    from snn_data_lake.substrate import episode_index as E
    from snn_data_lake.substrate import home as H

    lake, idx = os.path.join(dst, LAKE_FILE), os.path.join(dst, "idx.db")
    if name in ("wrong_offset_row", "episode_rows_deleted", "watermark_ahead"):
        offs = [o for o, _p in ix.log.replay_located() if E.decode(ix.log.read_at(o))]
        a, b = offs[0], offs[len(offs) // 2]
        if name == "wrong_offset_row":  # A's `when` token now also points at B's genuine frame
            tok = E._tok("when", E.decode(ix.log.read_at(a))["when"])
            ix.idx.put_batch([(E.TAG, E._key(tok, b, E._chk(ix.log.read_at(b))), "lake", b)])
        elif name == "episode_rows_deleted":
            with ix.idx._db:
                ix.idx._db.execute("DELETE FROM records WHERE tag = ? AND seq = ?", (E.TAG, b))
        else:
            ix.idx.put_batch([], meta={"ep_watermark": str(os.path.getsize(lake) + 4096)})
    ix.close()
    if name == "index_truncated":
        with open(idx, "r+b") as f:
            f.truncate(os.path.getsize(idx) // 2)
    elif name == "index_garbled":
        import random

        with open(idx, "r+b") as f:
            f.seek(os.path.getsize(idx) // 2)
            f.write(random.Random(len(idx)).randbytes(4096))
    elif name == "lake_appended_behind":
        H.save_episode(TRACKER, path=lake)
    elif name == "lake_rewritten":
        _compact(dst)
    elif name == "torn_lake_tail":
        import struct

        with open(lake, "ab") as f:
            f.write(struct.pack("<I", 100) + b"\x04torn")


def b4(home_dir, wl, oracle, faults=B4_FAULTS):
    """Under each fault, a NEW index instance answers every present cue VERIFIED or refuses visibly --
    never MISS, never FALSE (the faulted tally). The appended-behind arm also asks the tracker, which
    must be VERIFIED (lake tracking). Returns (ok, {fault: tally})."""
    present = [c for c in wl.cues if ra._base_class(c.cls) not in ra.ABSENT_CLASSES]
    out, ok = {}, True
    for name in faults:
        dst = _clone(home_dir, f"b4_{name}")
        ix = _index(dst)
        ix.sync()
        _fault(name, dst, ix)
        fresh = _index(dst)
        try:
            resp = [{"result": fresh.recall(dict(c.cue)), "tier": "deep"} for c in present]
            tracked = None
            if name == "lake_appended_behind":
                tracked = fresh.recall({"when": TRACKER["when"]}).get("episode") == TRACKER
        finally:
            fresh.close()
        t = ra.tally(oracle, ra.score_rows(oracle, present, resp), faulted=True)
        good = all(v["L"] == 0 and v["F"] == 0 for v in t.values()) and tracked is not False
        out[name] = {"ok": good, "table": t, "tracked": tracked}
        ok = ok and good
    return ok, out


# ---- B5w: two boots, the same 100 wake ticks, the window graded on lake bytes in a NEW process ----------
def _read_lake_window(path, capacity):
    """Child entry: frame the lake file INDEPENDENTLY (magic, u32 length, payload; stop at a torn frame),
    decode episode payloads with its own parser, keep home's recallable ones (the one predicate),
    first-occurrence distinct, newest `capacity`. No BinLog, no lake_recall, no load_episodes."""
    import struct

    from snn_data_lake.substrate.home import is_autobiographical_episode

    with open(path, "rb") as f:
        buf = f.read()
    i, eps, seen = 8, [], set()
    while i + 4 <= len(buf):
        (n,) = struct.unpack_from("<I", buf, i)
        if i + 4 + n > len(buf):
            break
        p = buf[i + 4 : i + 4 + n]
        i += 4 + n
        if p[:1] != b"\x04":
            continue
        j, ep = 2, {}
        for _ in range(p[1]):
            parts = []
            for _side in (0, 1):
                (m,) = struct.unpack_from("<I", p, j)
                parts.append(p[j + 4 : j + 4 + m].decode("utf-8"))
                j += 4 + m
            ep[parts[0]] = parts[1]
        k = ra.episode_key(ep)
        if k not in seen and is_autobiographical_episode(ep):
            seen.add(k)
            eps.append(ep)
    return eps[-capacity:] if capacity > 0 else []


def lake_window_in_new_process(path, capacity, timeout=600):
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "snn_data_lake.instruments.r1_campaign",
            "--lake-window",
            path,
            str(capacity),
        ],
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    line = next((x for x in proc.stdout.splitlines() if x.startswith("R1WINDOW ")), None)
    if proc.returncode != 0 or line is None:
        raise ControlFailed(f"the B5w reader failed (rc {proc.returncode}): {proc.stderr[-2000:]}")
    return json.loads(line[len("R1WINDOW ") :])


def b5w(n_ticks=100, boots=2):
    """In the ACTIVE isolated home (empty: the 1.4 (d) schedule): each boot builds the brain, runs the
    same `n_ticks` wake/sleep ticks, snapshots `_episode_window`, closes (persists); then a NEW process
    reads the lake bytes. Each boot's window must equal the newest-capacity recallable lake episodes.
    Returns (ok, [{boot, window, lake, equal}])."""
    from snn_data_lake.engine.brain import make_brain

    home_dir = str(ra.require_isolation())
    lake = os.path.join(home_dir, LAKE_FILE)
    rows, ok = [], True
    for k in range(boots):
        b = make_brain(seed=0, persist=True)
        try:
            if b._r2_fault is not None or b._session is None:
                raise SeedVoid(f"B5w boot {k + 1} refused (R2 fault {b._r2_fault})")
            for _ in range(n_ticks):
                b.tick()
            window = [dict(e) for e in b._episode_window]
            cap = b._episode_consolidator.capacity
        finally:
            b.close()
        want = lake_window_in_new_process(lake, cap)
        eq = window == want
        rows.append({"boot": k + 1, "window": len(window), "lake": len(want), "equal": eq})
        ok = ok and eq
    return ok, rows


# ---- B6 / B7: the cost driver (2.4, 2.10, 2.14 D-d / L3, 2.20) ---------------------------------------
#: DRAFT R1-CAMP-A4: W_real's "50,000 episodes" at B = 3 boots: 49,977 per-boot + 20 + 2 = 49,999 formed
#: (the nearest the generator's divisibility allows without exceeding 50,000)
COST_COUNTS = {k: 0 for k in ra.DEFAULT_COUNTS} | {
    "C3": 40,
    "C4": 40,
    "C7": 40,
    "C6_novel": 20,
    "C6_none": 20,
}  # 2.20: 40 per class over C3, C4, C7 and C6 (20 novel + 20 None-trap)
W_REAL = dict(
    n_auto=49977, boots=3, n_filler=121000, filler_bytes=4200, capacity=64, counts=COST_COUNTS
)
COST_ROUNDS = 2
PEAK_SAMPLE = 40
B6_P95_S = 0.025  # successor deep-path p95 <= 25 ms
B6_RATIO = 10.0  # ... and <= the incumbent deep-path p50 / 10
B6_PEAK = 1 << 20  # per-call traced peak <= 1 MiB
B6_RAM_PER_EP = 1024  # standing index RAM <= 1 KiB per recallable episode
B6_WARM_OPEN_S = 1.0  # make_brain delta, read as the warm re-open of the persisted index
B6_SCALE = 2.0  # p95(W_live) / p95(W_real) <= 2 on two seeds
MIN_FREE = 15 << 30  # L3 + Codex 11: >= 15 GiB free on the resolved home's drive
COST_DRIVE = "D:"


class CostInvalid(RuntimeError):
    """The successor answered a cost cue wrongly: no latency is scored over wrong answers (A4)."""


def preflight(home_dir, *, drive=COST_DRIVE, min_free=MIN_FREE, usage=None):
    """L3 + Codex 11: the ACTUAL created home (resolved), not an intended target, must sit on `drive` with
    >= `min_free` bytes free. `usage` is a test seam for shutil.disk_usage."""
    import shutil

    resolved = os.path.realpath(home_dir)
    got = os.path.splitdrive(resolved)[0].upper()
    if drive is not None and got != drive.upper():
        raise CampaignRefused(f"cost home {resolved} is on {got or 'no drive'}, not {drive} (L3)")
    free = (usage or shutil.disk_usage)(resolved).free
    if free < min_free:
        raise CampaignRefused(f"cost home has {free} B free, below {min_free} (L3)")
    return resolved


def materialize_bulk(wl, batch=5000):
    """2.20: the cost lake written in bulk through the shared BinLog (`extend`, one fsync per `batch`),
    byte-identical to `save_episode`'s framing. Returns the stream digest."""
    from snn_data_lake.substrate import home as H
    from snn_data_lake.substrate.binlog import pack_episode
    from snn_data_lake.substrate.lake_bridge import stream_digest

    ra.require_isolation()
    log, buf = H._log(), []
    for r in wl.records:
        buf.append(r.blob if r.episode is None else H._T_EPISODE + pack_episode(r.episode))
        if len(buf) >= batch:
            log.extend(buf)
            buf = []
    if buf:
        log.extend(buf)
    return stream_digest(H._log().replay())


def cost_cues(wl):
    return [c for c in wl.cues if ra._base_class(c.cls) in ("C3", "C4", "C6", "C7")]


def _pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))] if xs else None


def _cost_child(spec_path):
    """Child entry (ONE process, 2.20): the incumbent deep path (working and window neutered, through the
    real brain) and the successor, asked in alternating order (the pair order flips every cue and every
    round), `rounds` rounds; the traced-peak pass over a sample (successor only); the standing-RAM and
    warm/cold open readings. Prints one JSON line."""
    import time

    import psutil

    from snn_data_lake.engine.brain import Brain, make_brain
    from snn_data_lake.substrate import home as H
    from snn_data_lake.substrate.episode_index import EpisodeIndex

    with open(spec_path) as f:
        spec = json.load(f)
    ra.require_isolation()
    cues = [ra.Cue(c, q) for c, q in spec["cues"]]
    proc = psutil.Process()
    rss0 = proc.memory_info().rss
    t0 = time.perf_counter()
    ix = EpisodeIndex(H._log(), spec["index"])
    ix.sync()
    cold = time.perf_counter() - t0
    ix.close()
    t0 = time.perf_counter()
    ix = EpisodeIndex(H._log(), spec["index"])
    ix.sync()  # a fold of nothing: the warm re-open
    warm = time.perf_counter() - t0
    rss1 = proc.memory_info().rss
    brain = make_brain(seed=0, persist=True)
    inc, suc, answers = [], [], {"incumbent": [], "successor": []}
    try:
        with arm_patches(brain, "scan_only"):
            for rnd in range(spec["rounds"]):
                for k, c in enumerate(cues):
                    order = (
                        ("incumbent", "successor")
                        if (k + rnd) % 2 == 0
                        else (
                            "successor",
                            "incumbent",
                        )
                    )
                    for who in order:
                        if who == "incumbent":
                            res, dt = ra.time_call(
                                lambda c=c: Brain.recall_episode_durable(
                                    brain, dict(c.cue), min_conf=1.0
                                )
                            )
                            inc.append(dt)
                        else:
                            res, dt = ra.time_call(lambda c=c: ix.recall(dict(c.cue)))
                            suc.append(dt)
                        if rnd == 0:
                            answers[who].append(res)
            peaks = [
                ra.traced_peak(lambda c=c: ix.recall(dict(c.cue)))[1]
                for c in cues[: spec["sample"]]
            ]
    finally:
        brain.close()
        ix.close()
    out = {
        "incumbent_s": inc,
        "successor_s": suc,
        "peaks": peaks,
        "rss_delta": rss1 - rss0,
        "cold_open_s": cold,
        "warm_open_s": warm,
        "answers": {
            k: [[list(map(list, ra.identity(r) or [])) or None, r.get("source")] for r in v]
            for k, v in answers.items()
        },
    }
    print("R1COST " + json.dumps(out))


def cost_arm(
    home_dir, wl, oracle, *, rounds=COST_ROUNDS, sample=PEAK_SAMPLE, witness=None, timeout=7200
):
    """One seed's cost arm in ONE child, with the B7 load witness timed before and after; a VOID is retried
    once on the same seed and a second VOID halts (never a reserve swap). Returns the reading dict."""
    witness = witness or ra.spin_witness
    cues = cost_cues(wl)
    spec = os.path.join(home_dir, "r1_cost_spec.json")
    with open(spec, "w") as f:
        json.dump(
            {
                "cues": [[c.cls, c.cue] for c in cues],
                "index": os.path.join(home_dir, "r1_episode_index.db"),
                "rounds": rounds,
                "sample": sample,
            },
            f,
        )
    for attempt in (1, 2):
        before = witness()
        proc = subprocess.run(
            [sys.executable, "-m", "snn_data_lake.instruments.r1_campaign", "--cost", spec],
            env=dict(os.environ, NORD_HOME=home_dir),
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        after = witness()
        line = next((x for x in proc.stdout.splitlines() if x.startswith("R1COST ")), None)
        if proc.returncode != 0 or line is None:
            raise ControlFailed(
                f"the cost child failed (rc {proc.returncode}): {proc.stderr[-2000:]}"
            )
        verdict = ra.load_verdict(before, after)
        if verdict == "OK":
            break
        if attempt == 2:
            raise ControlFailed(
                f"B7: a second VOID on the same seed ({before:.3f} s -> {after:.3f} s)"
            )
    out = json.loads(line[len("R1COST ") :])
    rows = [
        ra.Row(
            c, oracle.score(c.cue, {"source": src, "episode": dict(ident) if ident else {}}), "deep"
        )
        for c, (ident, src) in zip(cues, out["answers"]["successor"], strict=True)
    ]
    want = {True: "MISS", False: "VERIFIED"}  # absent (C6) -> MISS; present -> VERIFIED
    wrong = [r for r in rows if r.outcome != want[ra._base_class(r.cue.cls) in ra.ABSENT_CLASSES]]
    if wrong:
        raise CostInvalid(f"{len(wrong)} successor cost answers are wrong, e.g. {wrong[0].cue.cue}")
    out["witness"] = {"before": before, "after": after, "verdict": verdict, "attempts": attempt}
    out["recallable"] = len(oracle.recallable())
    return out


def b6(reading, live=None):
    """B6 at W_real from one cost reading; `live` = the two W_live readings for the scale bar (None:
    the scale term is MISSING, never a pass). Returns (ok, details)."""
    inc_p50 = _pct(reading["incumbent_s"], 0.5)
    suc_p95 = _pct(reading["successor_s"], 0.95)
    det = {
        "successor_p95_s": suc_p95,
        "incumbent_p50_s": inc_p50,
        "p95_bar": suc_p95 is not None and suc_p95 <= B6_P95_S,
        "ratio_bar": suc_p95 is not None and inc_p50 is not None and suc_p95 <= inc_p50 / B6_RATIO,
        "peak_bar": bool(reading["peaks"]) and max(reading["peaks"]) <= B6_PEAK,
        "ram_bar": reading["rss_delta"] / max(1, reading["recallable"]) <= B6_RAM_PER_EP,
        "warm_open_bar": reading["warm_open_s"] <= B6_WARM_OPEN_S,
        "cold_open_s": reading["cold_open_s"],  # reported, never folded into the bar
    }
    if live is None:
        det["scale_bar"] = None
    else:
        ratios = [_pct(x["successor_s"], 0.95) / suc_p95 for x in live]
        det["scale_ratios"] = ratios
        det["scale_bar"] = len(ratios) == 2 and all(r <= B6_SCALE for r in ratios)
    ok = all(det[k] is True for k in det if k.endswith("_bar"))
    return ok, det


def w_live_shape(live_bytes, real_bytes, shape=W_REAL):
    """W_live: the live lake's byte size (by stat, measured on the owner's machine) at W_real's record mix
    and episode fraction. Scales both record counts; n_auto rounded down to a multiple of boots."""
    k = live_bytes / real_bytes
    n_auto = int(shape["n_auto"] * k) // shape["boots"] * shape["boots"]
    return dict(shape, n_auto=n_auto, n_filler=int(shape["n_filler"] * k))


# ---- the decision (2.5) --------------------------------------------------------------------------------
BARS = ("B1", "B2", "B3", "B4", "B5", "B5w", "B6")


def decide(records, *, reds_fired=False, panel_clear=False):
    """2.5 over the confirmatory records ({seed: {bar: True/False/None}}). ADOPT iff every bar holds on all
    eight seeds, every red fired and the panel left no blocker; a False bar is KEEP (naming the bar and
    seeds); a missing bar or seed is BLOCKED, never a measured null."""
    missing = sorted(set(CONFIRMATORY) - set(records))
    if missing:
        return {"decision": "BLOCKED", "why": f"seeds {missing} not read"}
    failed = {b: [s for s in sorted(records) if records[s].get(b) is False] for b in BARS}
    failed = {b: v for b, v in failed.items() if v}
    if failed:
        return {"decision": "KEEP", "failed": failed}
    absent = {b: [s for s in sorted(records) if records[s].get(b) is not True] for b in BARS}
    absent = {b: v for b, v in absent.items() if v}
    if absent:
        return {"decision": "BLOCKED", "why": f"bars not read: {absent}"}
    if not (reds_fired and panel_clear):
        return {"decision": "BLOCKED", "why": "reds not all fired or a panel blocker stands"}
    return {"decision": "ADOPT"}


# ---- whole seeds (the campaign CLI) ---------------------------------------------------------------------
def _summary(rec):
    """The JSON-safe part of run_seed's record (rows are dropped; tables, bars, census, provenance kept)."""
    return {k: v for k, v in rec.items() if k != "rows"}


def run_seeds(
    seeds,
    out_path,
    *,
    parent=None,
    cost=False,
    live_bytes=None,
    release=None,
    shape=None,
    log=print,
):
    """Each seed in its own throwaway homes under `parent` (2.14 L3: the owner's D: scratch root for cost
    arms): the W_c correctness campaign (arms, B1/B2/B5, census), B3, B4, then B5w on a fresh empty home,
    then, with `cost`, the W_real cost arm (and W_live when `live_bytes` is given) behind the L3 preflight.
    Writes one JSON report; returns {seed: {bar: True/False/None}} for `decide`."""
    from snn_data_lake.substrate import home as H

    admit(seeds, release)
    report, bars = {"seeds": {}}, {}
    for seed in seeds:
        with H.throwaway_home(parent=parent):
            rec = run_seed(seed, shape=shape, release=release, log=log)
            wl = workload(seed, shape)
            oracle = ra.Oracle(wl.records)
            home_dir = str(ra.require_isolation())
            rec["B3"], rec["B3_detail"] = b3(home_dir)
            rec["B4"], rec["B4_detail"] = b4(home_dir, wl, oracle)
        with H.throwaway_home(parent=parent):
            rec["B5w"], rec["B5w_detail"] = b5w()
        if cost:
            with H.throwaway_home(parent=parent):
                home_dir = preflight(str(ra.require_isolation()))
                wr = workload(seed, W_REAL)
                check_counts(wr, W_REAL["counts"])
                materialize_bulk(wr)
                real_bytes = os.path.getsize(os.path.join(home_dir, LAKE_FILE))
                rec["cost_real"] = cost_arm(home_dir, wr, ra.Oracle(wr.records))
            if live_bytes:
                with H.throwaway_home(parent=parent):
                    home_dir = preflight(str(ra.require_isolation()))
                    live_shape = w_live_shape(live_bytes, real_bytes)
                    wv = workload(seed, live_shape)
                    check_counts(wv, live_shape["counts"])
                    materialize_bulk(wv)
                    rec["cost_live"] = cost_arm(home_dir, wv, ra.Oracle(wv.records))
            rec["B6"], rec["B6_detail"] = b6(rec["cost_real"])  # scale stays MISSING per seed
        report["seeds"][str(seed)] = _summary(rec)
        bars[seed] = {b: rec.get(b) for b in BARS}
        with open(out_path, "w") as f:
            json.dump(report, f, indent=1, sort_keys=True, default=str)
        log(f"seed {seed}: {bars[seed]}")
    return bars


def self_check():
    """Brain-free: admission refuses held / mixed / outside blocks; B2 and B5 catch a planted difference."""
    for bad in ([14100], [14000, 14100], [13999], []):
        try:
            admit(bad)
        except CampaignRefused:
            continue
        raise AssertionError(f"admission let {bad} through")
    assert admit([14000]) == "exposed"
    a = ra.Row(ra.Cue("C4", {"when": "5"}), "VERIFIED", "deep", 0.0, (("when", "5"),))
    b = ra.Row(a.cue, "VERIFIED", "deep", 0.0, (("when", "6"),))
    assert b2([a], [a])[0] and not b2([a], [b])[0]
    assert b5([a], [a])[0] and not b5([a], [b])[0]
    good = {s: dict.fromkeys(BARS, True) for s in CONFIRMATORY}
    assert decide(good, reds_fired=True, panel_clear=True)["decision"] == "ADOPT"
    assert decide(good)["decision"] == "BLOCKED"
    bad = {**good, CONFIRMATORY[0]: dict(good[CONFIRMATORY[0]], B6=False)}
    assert decide(bad, reds_fired=True, panel_clear=True)["decision"] == "KEEP"
    return True


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["--child"]:
        _child_ask(argv[1])
        return 0
    if argv[:1] == ["--cost"]:
        _cost_child(argv[1])
        return 0
    if argv[:1] == ["--lake-window"]:
        print("R1WINDOW " + json.dumps(_read_lake_window(argv[1], int(argv[2]))))
        return 0
    self_check()
    print(
        "r1_campaign self-check OK: admission refuses held/mixed/outside seeds; B2/B5 reds fire; 2.5 decides"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
