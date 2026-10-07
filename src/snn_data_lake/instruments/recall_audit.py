"""specs/022 T102 (R1) -- the bounded-recall AUDIT: what the incumbent three-tier episode recall
actually returns, per tier and per cue class, through its one live consumer.

Pre-registration: specs/022-unified-brain-arc/evidence/r1-bounded-recall.md (frozen f9f7c998,
amended 4d4f7918). This module is section 2.11's P1 instrument and nothing else: it measures the
incumbent chain `Brain.recall_episode_durable` (working attractor -> window LakeRecall -> deep
whole-lake scan) and changes none of it.

THE CONTROL IS NOT THE METHOD (2.3). Every answer is scored against the workload GENERATOR's own
truth table -- the distinct episodes it wrote, matched presence-checked (`k in ep and str(ep[k]) ==
str(v)`) -- built here from the generator's record list. It imports no retrieval or storage reader
(`binlog`, `lake_recall`, `brain`, home's readers); its one dependency on `home` is the
recallable-set predicate, a SCOPE definition, which `Oracle.assert_scope` checks against the
generator's own per-record label instead of restating it.

ISOLATION. Every brain runs in a CHILD process over its own copy of the frozen workload lake, so no
patch, BinLog cache or close-time write leaks between arms, and a restart is a real new process.
Parent and child both call the shared live-home guard (`home.require_isolated_home`, lead ruling
16) before anything binds a lake; without the guard the run refuses (`GuardMissing`).

Outcomes (2.14, Codex b3 #1): VERIFIED / FALSE / MISS / REFUSED / ERROR. On an intact workload L
counts every present cue answered MISS, REFUSED or ERROR; a refusal is the permitted alternative
only inside B4's explicitly faulted arms (`tally(..., faulted=True)`).

Bare invocation = the brain-free constructed reds (no brain, no lake). `--r1-audit` runs the
incumbent audit on throwaway homes; it is the only brain-touching path.
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
import tracemalloc
from dataclasses import dataclass, field
from pathlib import Path

from snn_data_lake.substrate import home as H

# ---- the frozen workload shape (2.2) ------------------------------------------------------------
P_SELF = 0.9  # 2.2: who = self with p .9, else owner / arm uniformly (cp4 #14: 9-of-11 was p .818)
OTHER_WHO = ["owner", "arm"]
ACTIONS = ["rest", "reach", "grasp", "look", "wave", "push", "pull", "speak"]
PLACES = [f"cell{i}" for i in range(10)]
AFFECT = ["calm", "joy", "fear", "surprise", "anger"]
SLOTS = ("who", "what", "where", "affect")
FILLER_TAG = b"\x7e"  # a tag no tenant reads (1.4 (e)'s foreign filler)

#: cue counts per class at W_c (2.2); C9 (faulted index) belongs to the successor arms, C10 is the
#: restart arm (every cue re-asked in a new process), so neither is a generated class here.
DEFAULT_COUNTS = {
    "C1": 100,
    "C2": 100,
    "C3": 200,
    "C4": 200,
    "C5": 200,
    "C6_novel": 100,
    "C6_none": 50,
    "C6_ghost": 25,
    "C6_extra": 25,
    "C7": 50,
    "C8": 40,
}
TINY_COUNTS = {k: max(2, v // 25) for k, v in DEFAULT_COUNTS.items()}
SIZES = {
    "W_c": dict(
        n_auto=4000, boots=3, n_filler=2000, filler_bytes=4096, capacity=64, counts=DEFAULT_COUNTS
    ),
    # 1.4 (e): 121,000 foreign 4,200 B records + 50,000 live-shaped episodes = ~513 MB; the cost arms
    # ask 40 cues per class over four classes (C3, C4, C6 = novel + None-trap, C7)
    "W_real": dict(
        n_auto=50000,
        boots=3,
        n_filler=121000,
        filler_bytes=4200,
        capacity=64,
        counts={
            "C1": 0,
            "C2": 0,
            "C3": 40,
            "C4": 40,
            "C5": 0,
            "C6_novel": 20,
            "C6_none": 20,
            "C6_ghost": 0,
            "C6_extra": 0,
            "C7": 40,
            "C8": 0,
        },
    ),
    # the harness's own smoke at fixture scale (NOT a measurement of anything): same shape, ~15 MB
    "W_cost_smoke": dict(
        n_auto=3000,
        boots=3,
        n_filler=1500,
        filler_bytes=4200,
        capacity=64,
        counts={
            "C1": 0,
            "C2": 0,
            "C3": 40,
            "C4": 40,
            "C5": 0,
            "C6_novel": 20,
            "C6_none": 20,
            "C6_ghost": 0,
            "C6_extra": 0,
            "C7": 40,
            "C8": 0,
        },
    ),
}
N_NONE_TRAP_EPISODES = 20
N_TEACH = 10
N_CROSS_BOOT_DUPS = 50
ABSENT_CLASSES = frozenset({"C6", "C8"})
SOURCES = frozenset({"working", "lake", "miss", "none", "refused", "error"})
ARMS = (
    "incumbent",
    "scan_only",
    "neuter_working",
    "neuter_window",
    "neuter_deep",
    "successor",
    "successor_deep",
)
LOAD_TOLERANCE = 0.5  # B7: a witness drift beyond 50 % VOIDS the seed's cost reading
B5W_TICKS = 100  # the 1.4 (d) schedule


class GuardMissing(RuntimeError):
    """The shared live-home guard (lead ruling 16) is not in `home` yet: refuse to run brains."""


class LiveHomeWritten(RuntimeError):
    """The live home's stamp (size, mtime per file) changed during a run (I7, cp4 #8)."""


class CostInvalid(RuntimeError):
    """S11: the cost reading is not a qualified one -- the successor did not answer every cue
    correctly (or the child reported no answers) -- so no B6 bar is evaluated on it."""


def reading_faults(rows):
    """Cues a cost arm answered wrongly, by class:outcome. A present cue must be VERIFIED and an
    absent one (C6, C8) MISS; a fast refusal is not a fast answer."""
    bad = {}
    for r in rows:
        base = _base_class(r.cue.cls)
        ok = r.outcome == ("MISS" if base in ABSENT_CLASSES else "VERIFIED")
        if not ok:
            key = f"{base}:{r.outcome}"
            bad[key] = bad.get(key, 0) + 1
    return bad


class CostVoid(RuntimeError):
    """B7: the cost reading's load witness was VOID twice on one seed -- the run halts and reports; it
    never scores the sample and never swaps in a reserve seed for load."""


class ControlFailed(RuntimeError):
    """A registered instrument control (I1 / I2 / I6) failed: no incumbent finding may be published
    (2.6: a finding is a claim about the incumbent only after I1 and I2 passed)."""


class SeedOutOfBlock(ValueError):
    """A seed outside R1's registered block (2.8): the run refuses before any generation, write or Brain."""


class ScopeMismatch(AssertionError):
    """The generator's recallability label disagrees with home's predicate (2.3)."""


class PredicateMissing(RuntimeError):
    """home has no recallable-set predicate yet (R2's P1): the audit refuses rather than restate it."""


def require_isolation():
    """Call the ONE shared guard (home.require_isolated_home). Never a second guard here (P2)."""
    guard = getattr(H, "require_isolated_home", None)
    if guard is None:
        raise GuardMissing(
            "home.require_isolated_home is absent -- the shared guard (ruling 16) "
            "must land before any brain-touching arm runs"
        )
    return guard()


def confine(root):
    """cp4 #1: the output root passes the shared guard AND sits inside the active throwaway home, so
    nothing is created outside it (NORD_HOME alone says nothing about where `root` writes)."""
    home = require_isolation()
    r = H.assert_not_live_home(root)
    a, b = os.path.normcase(r), os.path.normcase(home)
    try:
        inside = os.path.commonpath([a, b]) == b
    except ValueError:  # different drives
        inside = False
    if not inside:
        raise H.LiveHomeRefused(f"output root refused (outside the active home): {r} not in {home}")
    return r


SEED_BLOCK = (14000, 14999)  # 2.8 / SEEDS.md: R1's block; nothing outside it is ever run


def check_seed(seed):
    if type(seed) is not int or not SEED_BLOCK[0] <= seed <= SEED_BLOCK[1]:
        raise SeedOutOfBlock(f"seed {seed!r} is outside R1's block {SEED_BLOCK[0]}-{SEED_BLOCK[1]}")
    return seed


def seed_range(text):
    """`--seeds` as 'a' or 'a-b' (inclusive); every seed must lie in the block."""
    lo, _, hi = str(text).partition("-")
    first, last = int(lo), int(hi or lo)
    if last < first:
        raise SeedOutOfBlock(f"--seeds {text!r}: empty range")
    return range(check_seed(first), check_seed(last) + 1)


def report_path(path):
    """S1 (Codex safety lens): every report destination -- the CLI's --out and each child spec's
    `out` -- passes the shared guard BEFORE it is opened for write: the resolved directory and file
    are not the live home or inside it, the name ends .json, and an existing target is a plain
    single-link file (a hardlink or symlink of a lake file would write THROUGH to it). Returns the
    resolved path."""
    if not path:
        raise H.LiveHomeRefused("report path refused: empty")
    p = os.path.abspath(path)
    real = os.path.realpath(p)
    if not real.lower().endswith(".json"):
        raise H.LiveHomeRefused(f"report path refused (not a .json file): {path}")
    H.assert_not_live_home(os.path.dirname(real))  # the directory is not the live home or inside it
    if os.path.lexists(p):
        H.assert_not_live_home(real)  # an existing target is not the live home's file either
        if os.path.islink(p) or not os.path.isfile(p) or os.stat(p).st_nlink > 1:
            raise H.LiveHomeRefused(f"report path refused (an alias or not a plain file): {path}")
    return real


def make_guarded_dir(path):
    """S2: create `path` (and missing parents) only after its nearest EXISTING ancestor passes the
    shared guard -- a directory that would lie inside the live home is refused before anything is
    created there (throwaway_home checked its parent only after the CLI had already made it)."""
    probe = os.path.realpath(os.path.abspath(path))
    while not os.path.exists(probe):
        up = os.path.dirname(probe)
        if up == probe:
            break
        probe = up
    H.assert_not_live_home(probe)
    os.makedirs(path, exist_ok=True)


def _write_report(path, text):
    with open(report_path(path), "w", encoding="utf-8") as f:
        f.write(text)


def _predicate():
    fn = getattr(H, "is_autobiographical_episode", None)
    if fn is None:
        raise PredicateMissing(
            "home.is_autobiographical_episode is absent (R2's P1 has not landed)"
        )
    return fn


def episode_key(episode):
    """The record identity pack_episode gives an episode: its sorted, stringified slots."""
    return tuple(sorted((str(k), str(v)) for k, v in dict(episode).items()))


# ---- records and the workload --------------------------------------------------------------------
@dataclass(frozen=True)
class Record:
    """One record the generator writes: an episode (with the generator's OWN recallability label:
    'auto' = autobiographical, 'teach' / 'learner' = not) or a foreign filler blob."""

    episode: dict | None
    label: str | None
    blob: bytes | None = None

    @staticmethod
    def auto(episode):
        return Record(dict(episode), "auto")


@dataclass(frozen=True)
class Cue:
    cls: str
    cue: dict


@dataclass
class Workload:
    seed: int
    capacity: int
    records: list
    cues: list
    learner_kinds: tuple = ()
    meta: dict = field(default_factory=dict)


class Oracle:
    """The generator-side truth table (2.3). Distinct episodes in first-occurrence order -- the
    order a deduping append-only lake keeps them in -- each with the generator's label."""

    def __init__(self, records):
        seen, self.distinct = set(), []
        for r in records:
            if r.episode is None:
                continue
            k = episode_key(r.episode)
            if k not in seen:
                seen.add(k)
                self.distinct.append(
                    Record({str(a): str(b) for a, b in r.episode.items()}, r.label)
                )
        self.written = sum(1 for r in records if r.episode is not None)

    def recallable(self):
        return [r for r in self.distinct if r.label == "auto"]

    def match(self, cue):
        """Indices (into `distinct`) of RECALLABLE episodes matching `cue`, presence-checked."""
        return [
            i
            for i, r in enumerate(self.distinct)
            if r.label == "auto"
            and all(k in r.episode and r.episode[k] == str(v) for k, v in cue.items())
        ]

    def expected_window(self, capacity):
        """What the boot restore should hold: the newest `capacity` recallable lake episodes."""
        return [r.episode for r in self.recallable()][-capacity:]

    def assert_scope(self, predicate):
        """2.3: the generator's label must equal home's predicate on every written episode."""
        bad = [
            r.episode for r in self.distinct if bool(predicate(r.episode)) != (r.label == "auto")
        ]
        if bad:
            raise ScopeMismatch(f"{len(bad)} records disagree with the predicate, e.g. {bad[0]}")

    def score(self, cue, result):
        """Every result shape has an outcome; an unknown source or a malformed episode is ERROR
        (cp4 #6), never VERIFIED and never an exception."""
        if not isinstance(result, dict) or result.get("source") not in SOURCES:
            return "ERROR"
        src = result["source"]
        if src == "error":
            return "ERROR"
        if src == "refused":
            return "REFUSED"
        ep = result.get("episode")
        if ep is None:
            ep = {}
        if not isinstance(ep, dict):
            return "ERROR"
        if src in ("miss", "none") or not ep:
            return "MISS"
        try:
            got = episode_key(ep)
        except Exception:  # noqa: BLE001 - an unreadable episode is a malformed answer
            return "ERROR"
        hits = {episode_key(self.distinct[i].episode) for i in self.match(cue)}
        return "VERIFIED" if got in hits else "FALSE"


def _base_class(cls):
    return cls.split("_")[0]


def _episode(rng, when):
    return {
        "who": "self" if rng.random() < P_SELF else rng.choice(OTHER_WHO),
        "what": rng.choice(ACTIONS),
        "where": rng.choice(PLACES),
        "when": str(when),
        "affect": rng.choice(AFFECT),
    }


def _collision_pairs(n):
    """`n` pairs of distinct `when` values whose tokens share a LakeRecall code cell (the
    collision-ghost construction of lake_recall._find_cell_collision, extended to n pairs)."""
    from snn_data_lake.substrate.lake_recall import _token_cell

    seen, pairs, i = {}, [], 0
    while len(pairs) < n:
        v = f"t{i}"
        cell = _token_cell("when", v)
        if cell in seen:
            pairs.append((seen.pop(cell), v))
        else:
            seen[cell] = v
        i += 1
    return pairs


def make_workload(seed, *, n_auto, boots, n_filler, filler_bytes, capacity, counts):
    """The frozen generator (2.2). Pure: returns the record stream and the cue list; writing the
    lake is `write_lake`. Deterministic in `seed` (I6)."""
    rng = random.Random(seed)
    per_boot = n_auto // boots
    stream = []
    boot0 = []
    for b in range(boots):
        for i in range(per_boot):
            ep = _episode(rng, 5 * (i + 1))  # `when` restarts at each simulated boot (1.4 (d))
            if b == 0:
                boot0.append(ep)
            stream.append(Record.auto(ep))
    # cross-boot byte-identical re-formations (the 1.4 (d) collapse), spread over boots 1..B-1
    dup_idx = rng.sample(range(per_boot), N_CROSS_BOOT_DUPS)
    dups = []
    for j, i in enumerate(dup_idx):
        b = 1 + j % max(1, boots - 1)
        stream[b * per_boot + i] = Record.auto(boot0[i])
        dups.append(boot0[i])
    # planted classes, inserted at seeded positions
    lacking = [
        {"who": "self", "what": rng.choice(ACTIONS), "where": rng.choice(PLACES), "when": f"u{j}"}
        for j in range(N_NONE_TRAP_EPISODES)
    ]
    pairs = _collision_pairs(2)
    collided = [_episode(rng, a) for a, _b in pairs]
    teach = [
        {
            "kind": "teach",
            "event_id": f"1-{q}",
            "stream": "chat",
            "session": "1",
            "seq": str(q),
            "source": f"key{q}",
            "target": f"intent{q}",
            "provenance": "authoritative",
            "encoder": "text_features n_in=52",
            "schema": "g0c.v1",
            "valid": "1",
        }
        for q in range(1, N_TEACH + 1)
    ]
    learner_kinds = tuple(sorted(set(getattr(H, "LEARNER_EVENT_KINDS", ())) - {"teach"}))
    learner = [
        {"kind": k, "event_id": f"1-{100 + q}", "session": "1", "seq": str(100 + q)}
        for q, k in enumerate(learner_kinds)
    ]
    planted = (
        [Record.auto(e) for e in lacking + collided]
        + [Record(e, "teach") for e in teach]
        + [Record(e, "learner") for e in learner]
    )
    for r in planted:
        stream.insert(rng.randrange(len(stream) + 1), r)
    filler = [
        Record(None, None, FILLER_TAG + rng.randbytes(filler_bytes - 1)) for _ in range(n_filler)
    ]
    for r in filler:
        stream.insert(rng.randrange(len(stream) + 1), r)
    oracle = Oracle(stream)
    cues = _make_cues(
        rng, oracle, capacity, counts, lacking, pairs, collided, dups, teach + learner
    )
    return Workload(
        seed,
        capacity,
        stream,
        cues,
        learner_kinds,
        meta={"pairs": pairs, "per_boot": per_boot, "boots": boots},
    )


def _subcue(rng, ep, with_when, k):
    keys = rng.sample([s for s in SLOTS if s in ep], k)
    cue = {s: ep[s] for s in keys}
    if with_when:
        cue["when"] = ep["when"]
    return cue


def _make_cues(rng, oracle, capacity, counts, lacking, pairs, collided, dups, non_auto):
    rec = [r.episode for r in oracle.recallable()]
    resident, older = rec[-capacity:], rec[:-capacity]
    cues = []
    add = lambda cls, cue: cues.append(Cue(cls, dict(cue)))  # noqa: E731

    for _ in range(counts["C1"]):
        add("C1", rng.choice(resident))
    for _ in range(counts["C2"]):
        add("C2", _subcue(rng, rng.choice(resident), True, rng.randint(1, 2)))
    for _ in range(counts["C3"]):
        add("C3", rng.choice(older))
    for _ in range(counts["C4"]):
        add("C4", _subcue(rng, rng.choice(older), True, rng.randint(1, 2)))
    n = 0
    while n < counts["C5"]:
        c = _subcue(rng, rng.choice(rec), False, rng.randint(2, 3))
        if len(oracle.match(c)) >= 2:
            add("C5", c)
            n += 1
    for i in range(counts["C6_novel"]):
        add("C6", {"when": rng.choice(rec)["when"], "what": f"novel{i}"})
    for i in range(counts["C6_none"]):
        add("C6", {"when": lacking[i % len(lacking)]["when"], "affect": "None"})
    for i in range(counts["C6_ghost"]):
        (_a, ghost), ep = pairs[i % len(pairs)], collided[i % len(collided)]
        add("C6", dict(ep, when=ghost))
    for _ in range(counts["C6_extra"]):
        add("C6", dict(rng.choice(rec), mood="x"))
    for i in range(counts["C7"]):
        add("C7", dups[i % len(dups)])
    for i in range(counts["C8"]):
        add("C8", non_auto[i % len(non_auto)])
    for c in cues:  # the generator proves its own classes before anything is run
        n = len(oracle.match(c.cue))
        if (_base_class(c.cls) in ABSENT_CLASSES) != (n == 0):
            raise AssertionError(f"cue class {c.cls} has {n} matches: {c.cue}")
    return cues


def workload_digest(wl):
    h = hashlib.sha256()
    for r in wl.records:
        h.update(repr((sorted(r.episode.items()) if r.episode else None, r.label, r.blob)).encode())
    for c in wl.cues:
        h.update(repr((c.cls, sorted(c.cue.items()))).encode())
    return h.hexdigest()


def sha256_file(path, chunk=1 << 20):
    """S6: the digest in bounded chunks -- a 3.32 GB lake is never held in memory to be hashed."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(chunk):
            h.update(block)
    return h.hexdigest()


def write_lake(wl, lake_path):
    """Write the record stream through the incumbent record framing (`_T_EPISODE + pack_episode`, the bytes
    `save_episode` appends; foreign filler as raw blobs) into the shared BinLog. The workload exists before
    the write, so it goes in bulk chunks with ONE fsync each (`BinLog.extend`: safe for a bulk import, the
    durability paragraph of its docstring). Returns the lake file's sha256 -- the watermark's identity."""
    from snn_data_lake.substrate.binlog import pack_episode

    os.makedirs(os.path.dirname(lake_path), exist_ok=True)
    log, chunk = H._log(lake_path), []
    for r in wl.records:
        chunk.append(H._T_EPISODE + pack_episode(r.episode) if r.episode is not None else r.blob)
        if len(chunk) >= 5000:
            log.extend(chunk)
            chunk = []
    if chunk:
        log.extend(chunk)
    return sha256_file(lake_path)


# ---- scoring -------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Row:
    cue: Cue
    outcome: str
    tier: str | None
    seconds: float = 0.0
    episode: tuple | None = None  # the returned episode's canonical identity (2.4 B5)


def identity(result):
    """The canonical identity of the episode a result returned (None when it returned none)."""
    ep = result.get("episode") if isinstance(result, dict) else None
    return episode_key(ep) if isinstance(ep, dict) and ep else None


def restart_identical(a, b):
    """B5 (2.4, cp4 #3): every cue re-asked in a new process gives the same outcome, tier AND
    returned episode. A different cardinality is never identical."""
    return len(a) == len(b) and all(
        (x.outcome, x.tier, x.episode) == (y.outcome, y.tier, y.episode) for x, y in zip(a, b)
    )


def score_rows(oracle, cues, responses):
    """One Row per CUE (cp4 #6): a missing or non-dict response is an ERROR row, so a truncated child
    report raises L instead of silently dropping the cues it did not answer."""
    rows = []
    for i, c in enumerate(cues):
        r = responses[i] if i < len(responses) and isinstance(responses[i], dict) else {}
        res = r.get("result")
        rows.append(
            Row(c, oracle.score(c.cue, res), r.get("tier"), r.get("seconds") or 0.0, identity(res))
        )
    return rows


def tally(oracle, rows, faulted=False):
    """Per base class: n, L (present cues lost), F (trusted false), A (absent cues abstained / absent),
    and the tier counts. `faulted` admits REFUSED as the permitted outcome (B4's arms only)."""
    lost = {"MISS", "ERROR"} if faulted else {"MISS", "REFUSED", "ERROR"}
    out = {}
    for r in rows:
        cls = _base_class(r.cue.cls)
        t = out.setdefault(
            cls, {"n": 0, "L": 0, "F": 0, "absent": 0, "abstained": 0, "tiers": {}, "by_tier": {}}
        )
        t["n"] += 1
        present = cls not in ABSENT_CLASSES
        if present and r.outcome in lost:
            t["L"] += 1
        if r.outcome == "FALSE":
            t["F"] += 1
        if not present:
            t["absent"] += 1
            t["abstained"] += r.outcome == "MISS"
        t["tiers"][str(r.tier)] = t["tiers"].get(str(r.tier), 0) + 1
        bt = t["by_tier"].setdefault(
            str(r.tier), {}
        )  # cp4 #10: outcome x tier, for D-a's attribution
        bt[r.outcome] = bt.get(r.outcome, 0) + 1
    for t in out.values():
        t["A"] = (t["abstained"] / t["absent"]) if t["absent"] else None
    return out


def tier_of(result, deep_calls):
    """I2: which tier answered. A 'lake' answer that read the whole lake is the deep tier."""
    if not isinstance(result, dict) or not result.get("episode"):
        return None
    if result.get("source") == "working":
        return "working"
    if result.get("source") == "lake":
        return "deep" if deep_calls else "window"
    return None


def _norm(ep):
    return {str(k): str(v) for k, v in dict(ep).items()}


def expected_wake_window(lake_episodes, capacity):
    """B5w (D-c, cp4 #2): the window must equal the newest `capacity` recallable episodes of the
    PERSISTED lake, as a new process read them -- never the writer's own return values."""
    return [_norm(ep) for ep in lake_episodes][-capacity:]


def wake_boot_row(boot, res, lake):
    """One boot's B5w row: `res` is the wake child's report, `lake` the episodes a NEW process read
    from the lake bytes after that boot closed. `formed` / `written` are the writer's claims
    (diagnostic only); `persisted` is the lake's count."""
    want = expected_wake_window(lake, res["capacity"])
    return {
        "boot": boot,
        "formed": len(res["saves"]),
        "written": sum(w for _e, w in res["saves"]),
        "persisted": len(lake),
        "window": len(res["window"]),
        "expected": len(want),
        "window_equals_lake": [_norm(e) for e in res["window"]] == want,
    }


# ---- cost probes (I3-I5) -------------------------------------------------------------------------
def time_call(fn):
    t0 = time.perf_counter()
    out = fn()
    return out, time.perf_counter() - t0


def latency_probe_ok(planted, measured):
    """I3's floor: a planted delay must be visible in the measurement (a span timed outside the
    call reads ~0 and fails here)."""
    return measured >= planted


def traced_peak(fn):
    tracemalloc.start()
    try:
        tracemalloc.reset_peak()
        out = fn()
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return out, peak


def spin_witness(n=2_000_000):
    """A fixed CPU spin, timed: the load witness read before and after each cost arm."""
    t0 = time.perf_counter()
    x = 0
    for i in range(n):
        x += i & 7
    return time.perf_counter() - t0


def load_verdict(before, after, tol=LOAD_TOLERANCE):
    return "VOID" if abs(after - before) > tol * before else "OK"


# ---- instrument controls I1 / I2 / I6 (2.7; required before any finding is published) ------------
TRAP_FREE = ("C1", "C2", "C3", "C4", "C7")  # classes whose every present cue the oracle can answer


def i1_check(oracle_rows):
    """I1: on the trap-free classes the scan-only chain and the generator-side oracle AGREE -- every
    present cue is VERIFIED. (The planted-wrong-FALSE red lives in `selfcheck` / the tests.)"""
    rows = [r for r in oracle_rows if _base_class(r.cue.cls) in TRAP_FREE]
    return bool(rows) and all(r.outcome == "VERIFIED" for r in rows)


def i2_check(home_dir, deep_attr="load_episodes"):
    """I2 through the REAL wrappers (`_instrumented`) and the real chain (`Brain.recall_episode_durable`
    on a stub that carries only the attributes it reads): a resident exact cue attributes `working`, a
    window-partial one `window`, a nonresident exact cue `deep`. Pointing the wrapper at the wrong
    attribute (`deep_attr`) must make the deep cue read `window` -- the red."""
    from types import SimpleNamespace

    from snn_data_lake.engine.brain import Brain

    require_isolation()
    eps = [
        {"who": "self", "what": a, "where": f"cell{i}", "when": str(5 * (i + 1)), "affect": "calm"}
        for i, a in enumerate(ACTIONS[:4])
    ]
    prev = os.environ.get("NORD_HOME")
    os.makedirs(home_dir, exist_ok=True)
    os.environ["NORD_HOME"] = home_dir
    try:
        H.assert_not_live_home(home_dir)
        H.save_episode(eps[3])  # on the lake only
        got = {}
        for want, window, held in (
            ("working", [], eps[0]),
            ("window", eps[:3], None),
            ("deep", [], None),
        ):
            cons = SimpleNamespace(
                recall_episode=lambda cue, min_conf=0.5, h=held: (
                    {"episode": h, "confidence": 1.0} if h else {}
                )
            )
            stub = SimpleNamespace(
                _episode_consolidator=cons, _episode_window=list(window), _lake_recall=None, _seed=0
            )
            cue = dict(eps[0] if want != "deep" else eps[3])
            with _instrumented(stub, "incumbent", deep_attr) as calls:
                res = Brain.recall_episode_durable(stub, cue, min_conf=0.5)
            got[want] = tier_of(res, calls["deep"])
    finally:
        if prev is None:
            os.environ.pop("NORD_HOME", None)
        else:
            os.environ["NORD_HOME"] = prev
    return got == {"working": "working", "window": "window", "deep": "deep"}


def i6_check(root, make=None):
    """I6 on SERIALIZED lake bytes: the same seed writes a byte-identical lake file (and cue list),
    another seed does not."""
    make = make or make_workload
    tiny = dict(n_auto=240, boots=3, n_filler=8, filler_bytes=64, capacity=16, counts=TINY_COUNTS)
    wls = {k: make(14200 + (k == "other"), **tiny) for k in ("a", "b", "other")}
    sha = {
        k: write_lake(wl, os.path.join(root, f"i6_{k}", "brain_lake.bin")) for k, wl in wls.items()
    }
    cues = {k: [(c.cls, sorted(c.cue.items())) for c in wl.cues] for k, wl in wls.items()}
    return sha["a"] == sha["b"] and cues["a"] == cues["b"] and sha["a"] != sha["other"]


# ---- the child: one arm, one brain, one process --------------------------------------------------
@contextlib.contextmanager
def _instrumented(brain, arm, deep_attr="load_episodes"):
    """Install the arm's neuter and the attribution counters AFTER construction (the boot restore
    reads `load_episodes` too and must not be neutered or counted). Restored on exit."""
    from snn_data_lake.substrate import lake_recall as LR

    calls = {"deep": 0, "window": 0}
    orig_load, orig_recall = getattr(H, deep_attr), LR.LakeRecall.recall

    def load(*a, **k):
        calls["deep"] += 1
        return [] if arm in ("neuter_deep", "successor", "successor_deep") else orig_load(*a, **k)

    def recall(self, cue, k=3):
        calls["window"] += 1
        return orig_recall(self, cue, k=k)

    setattr(H, deep_attr, load)
    LR.LakeRecall.recall = recall
    if arm in ("neuter_working", "scan_only", "successor_deep"):
        brain._episode_consolidator.recall_episode = lambda cue, min_conf=0.5: {}
    if arm in ("neuter_window", "scan_only", "successor_deep"):
        brain._episode_window = []
    try:
        yield calls
    finally:
        setattr(H, deep_attr, orig_load)
        LR.LakeRecall.recall = orig_recall


def _chain(brain, spec, ix=None):
    """`ask(cue, calls) -> (result, tier)` (`calls` = the instrument's counters). Without `ix` it is the incumbent chain through its one
    live consumer. With `ix` the incumbent's deep tier is neutered by the arm and a miss is asked of the
    successor deep tier; its answers attribute `deep`."""

    def ask(cue, calls):
        before = calls["deep"]
        res = brain.recall_episode_durable(cue, min_conf=spec["min_conf"])
        if ix is not None and isinstance(res, dict) and res.get("source") == "miss":
            res = ix.recall(cue)
            return res, ("deep" if res.get("episode") else None)
        return res, tier_of(res, calls["deep"] - before)

    return ask


def _child(spec):
    check_seed(spec["seed"])
    require_isolation()
    from snn_data_lake.engine.brain import make_brain

    with open(spec["cues"], encoding="utf-8") as f:
        cues = json.load(f)
    brain = make_brain(seed=spec["seed"], persist=True)
    cons = brain._episode_consolidator
    out = {
        "arm": spec["arm"],
        "capacity": cons.capacity if cons else None,
        "restored": brain._episodes_restored,
        "window": list(brain._episode_window),
        "attractor": [e for e in (cons.episodes if cons else []) if e is not None],
        "rows": [],
    }
    ask, ix = _chain(brain, spec), None
    if spec["arm"] in (
        "successor",
        "successor_deep",
    ):  # S = working + window (the incumbent's) + the successor deep tier
        from snn_data_lake.substrate.episode_index import EpisodeIndex

        db = os.path.join(H.home(), "lake_index.db")
        ix = EpisodeIndex(H._log(), db)
        _, out["index_build_s"] = time_call(ix.sync)  # a warm restart folds nothing
        out["index_bytes"] = os.path.getsize(db)
        ask = _chain(brain, spec, ix)
    with _instrumented(brain, spec["arm"]) as calls:
        for cue in cues:
            try:
                (res, tier), dt = time_call(lambda c=cue: ask(c["cue"], calls))
            except Exception as exc:  # noqa: BLE001 - an escaping exception IS the ERROR outcome
                (res, tier), dt = ({"source": "error", "error": repr(exc)}, None), 0.0
            out["rows"].append({"result": res, "tier": tier, "seconds": dt})
        peaks = {}
        for cue in cues[:: max(1, len(cues) // spec.get("memory_sample", 60))]:
            _, peak = traced_peak(lambda c=cue: ask(c["cue"], calls))
            peaks.setdefault(cue["cls"].split("_")[0], []).append(peak)
        out["peak_bytes"] = {k: max(v) for k, v in peaks.items()}
    _write_report(spec["out"], json.dumps(out, default=str))


def _wake_child(spec):
    """B5w: one boot on the shared wake home -- N wake ticks, then the window and the save log."""
    check_seed(spec["seed"])
    require_isolation()
    from snn_data_lake.engine.brain import make_brain

    saves = []
    orig = H.save_episode

    def logged(episode, path=None):
        wrote = orig(episode, path=path)
        saves.append((dict(episode), bool(wrote)))
        return wrote

    H.save_episode = logged
    try:
        brain = make_brain(seed=spec["seed"], persist=True)
        for _ in range(spec["ticks"]):
            brain.tick()
        window = list(brain._episode_window)
        cap = brain._episode_consolidator.capacity
        brain.close()
    finally:
        H.save_episode = orig
    _write_report(spec["out"], json.dumps({"saves": saves, "window": window, "capacity": cap}))


def _lake_child(spec):
    """B5w's reader: a NEW process reads the persisted recallable episodes of the home's lake."""
    require_isolation()
    _write_report(spec["out"], json.dumps({"lake": H.load_episodes()}))


COST_ROUNDS = 2
COST_MIN_FREE_BYTES = (
    15 << 30
)  # 2.10: the preflight refuses to start below 15 GB free on the target drive


def _pcts(xs):
    xs = sorted(xs)
    return {
        "n": len(xs),
        "p50": xs[len(xs) // 2],
        "p95": xs[min(len(xs) - 1, int(0.95 * len(xs)))],
        "max": xs[-1],
    }


def bypass_recall(log, cue):
    """The S8 red arm: the successor's answer with the index IGNORED -- a whole-lake scan per query,
    newest first, decoding every frame it passes. Same result shape as EpisodeIndex.recall."""
    from snn_data_lake.substrate import episode_index as E
    from snn_data_lake.substrate.lake_recall import is_subcue

    for _off, payload in reversed(list(log.replay_located())):
        ep = E.decode(payload)
        if ep is not None and is_subcue(cue, ep):
            return {"episode": ep, "confidence": 1.0, "source": "lake"}
    return {"episode": {}, "confidence": 0.0, "source": "miss"}


def _cost_child(spec):
    """B6 at scale, ONE process, ABAB interleaved (2.4): the incumbent deep path (working and window
    neutered, so every call is the whole-lake scan) and the successor deep path ask the SAME cues in
    alternating order; plus boot cost, standing RAM, per-call traced peak and an A == B check."""
    check_seed(spec["seed"])
    require_isolation()
    import psutil

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate.episode_index import EpisodeIndex

    with open(spec["cues"], encoding="utf-8") as f:
        cues = json.load(f)
    proc = psutil.Process()
    w0 = spin_witness()
    brain, boot_s = time_call(lambda: make_brain(seed=spec["seed"], persist=True))
    db = os.path.join(H.home(), "lake_index.db")
    rss_a = proc.memory_info().rss
    ix = EpisodeIndex(H._log(), db)
    _, cold_s = time_call(ix.sync)
    ix.close()
    ix = EpisodeIndex(H._log(), db)
    _, warm_s = time_call(ix.sync)  # a restart over the persisted index: the fold finds nothing
    rss_b = proc.memory_info().rss
    index_bytes = sum(
        os.path.getsize(os.path.join(H.home(), n))
        for n in os.listdir(H.home())
        if n.startswith("lake_index.db")
    )
    out = {
        "boot_s": boot_s,
        "index_cold_build_s": cold_s,
        "index_warm_open_s": warm_s,
        "index_bytes": index_bytes,
        "rss_delta_index_bytes": rss_b - rss_a,
        "scan": {},
        "succ": {},
        "answers": {"scan": [], "succ": []},  # round 0, per cue: the parent scores them (S11)
        "mismatch": 0,
        "rounds": COST_ROUNDS,
    }
    with _instrumented(brain, "scan_only"):
        for rep in range(COST_ROUNDS):
            for i, c in enumerate(cues):
                ask = {
                    "scan": lambda c=c: brain.recall_episode_durable(c["cue"], min_conf=1.0),
                    "succ": lambda c=c: ix.recall(c["cue"]),
                }
                names = ("scan", "succ") if (i + rep) % 2 == 0 else ("succ", "scan")
                got = {}
                for name in names:
                    got[name], dt = time_call(ask[name])
                    out[name].setdefault(_base_class(c["cls"]), []).append(dt * 1e3)
                if rep == 0:
                    for name in ("scan", "succ"):
                        out["answers"][name].append(got[name])
                if identity(got["scan"]) != identity(got["succ"]):
                    out["mismatch"] += 1
        sample = cues[:: max(1, len(cues) // 40)]
        peaks = [traced_peak(lambda c=c: ix.recall(c["cue"]))[1] for c in sample]
    out["succ_peak_bytes"] = max(peaks)
    out["bypass"] = [  # S8: the same sample with the index ignored; its cost must FAIL the bar
        time_call(lambda c=c: bypass_recall(H._log(), c["cue"]))[1] * 1e3 for c in sample
    ]
    out["load"] = load_verdict(w0, spin_witness())
    ix.close()
    _write_report(spec["out"], json.dumps(out, default=str))


def cost_run(seed, parent, *, size="W_real", timeout=3600):
    """The design measurement of 2.11 P3 for one seed: write a W_real lake under `parent`'s throwaway
    home, run the ABAB cost child once, report the B6 bars it can read. HEAVY (a ~500 MB lake, one
    process, minutes): the lead releases the host first. Refuses below 15 GB free; the live home's
    stamp is compared before and after."""
    return _stamped(lambda: _cost_run(seed, parent, size, timeout))


def _drop_scratch(base, root):
    """Delete one seed's scratch directory: only a path STRICTLY inside the confined output root (the
    root itself, a sibling or a path that escapes it is refused), so a cost run can reach nothing else."""
    r = os.path.normcase(os.path.realpath(confine(root)))
    b = os.path.normcase(os.path.realpath(base))
    try:
        inside = b != r and os.path.commonpath([b, r]) == r
    except ValueError:  # different drives
        inside = False
    if not inside:
        raise H.LiveHomeRefused(f"scratch deletion refused (not strictly inside the root): {base}")
    _release_logs(b)
    shutil.rmtree(base, ignore_errors=True)


def _release_logs(base):
    """S5: the shared `home._log` cache keeps one BinLog per path for the life of the process, and each
    holds its dedup payload set (~0.5 GB for a W_real lake). Drop the entries of a lake that is about
    to be deleted, so consecutive seeds do not accumulate."""
    with H._LOG_LOCK:
        for key in list(H._LOG_CACHE):
            path = os.path.normcase(os.path.realpath(key[0]))
            if path == base or path.startswith(base + os.sep):
                del H._LOG_CACHE[key]


COST_DRIVE = (
    "D:"  # 2.10: a cost run's throwaway home lives on D: (the owner's rule; C: stays quiet)
)


class WrongDrive(RuntimeError):
    """The cost run's resolved home is not on the registered drive."""


def _cost_run(seed, parent, size, timeout):
    check_seed(seed)
    root = confine(parent)
    drive = os.path.splitdrive(os.path.realpath(root))[0].upper()
    if COST_DRIVE and drive != COST_DRIVE:  # the RESOLVED path: a D: junction to C: is C:
        raise WrongDrive(f"the cost run needs a home on {COST_DRIVE}; {root} resolves to {drive}")
    free = shutil.disk_usage(root).free
    if free < COST_MIN_FREE_BYTES:
        raise RuntimeError(f"preflight: {free >> 30} GB free on {root}; the cost run needs 15 GB")
    wl = make_workload(seed, **SIZES[size])
    oracle = Oracle(wl.records)
    # S3: a directory this call OWNS (never a reused cost{seed}); removed in finally -- a timeout,
    # a VOID halt and a crash included -- as ~0.5 GB per seed (2.10)
    base = tempfile.mkdtemp(prefix=f"cost{seed}-", dir=root)
    try:
        return _cost_seed(seed, size, timeout, wl, oracle, base)
    finally:
        _drop_scratch(base, root)


def _cost_seed(seed, size, timeout, wl, oracle, base):
    home = os.path.join(base, "run")
    os.makedirs(home, exist_ok=True)
    t0 = time.perf_counter()
    lake_sha = write_lake(wl, os.path.join(home, "brain_lake.bin"))
    write_s = time.perf_counter() - t0
    cues_path = os.path.join(base, "cues.json")
    with open(cues_path, "w", encoding="utf-8") as f:
        json.dump([{"cls": c.cls, "cue": c.cue} for c in wl.cues], f)
    spec = {"seed": seed, "cues": cues_path, "out": os.path.join(home, "cost.json")}
    res = _spawn("--cost-child", spec, home, timeout)
    if res.get("load") != "OK":  # B7: VOID (or no witness at all) re-runs once; a second halts
        res = _spawn("--cost-child", spec, home, timeout)
        if res.get("load") != "OK":
            raise CostVoid(f"seed {seed}: the load witness was VOID twice (lake {lake_sha})")
    answers = res.get("answers") or {}
    faults = {}
    for name in ("scan", "succ"):
        got = [{"result": r} for r in answers.get(name, [])]
        faults[name] = reading_faults(score_rows(oracle, wl.cues, got))
    if faults["succ"] or "succ" not in answers:
        raise CostInvalid(f"seed {seed}: the successor's answers are not correct: {faults}")
    n_ep = len(oracle.recallable())
    scan_all = [x for v in res["scan"].values() for x in v]
    succ_all = [x for v in res["succ"].values() for x in v]
    report = {
        "seed": seed,
        "size": size,
        "lake_sha256": lake_sha,
        "write_s": write_s,
        "lake_bytes": os.path.getsize(os.path.join(home, "brain_lake.bin")),
        "episodes": n_ep,
        "scan_ms": _pcts(scan_all),
        "succ_ms": _pcts(succ_all),
        "scan_ms_by_class": {k: _pcts(v) for k, v in res["scan"].items()},
        "succ_ms_by_class": {k: _pcts(v) for k, v in res["succ"].items()},
        "answers_differ": res["mismatch"],
        "scan_faults": faults["scan"],  # an incumbent finding (2.14 D-a), not a successor null
        "load": res["load"],
        "boot_s": res["boot_s"],
        "index": {
            "cold_build_s": res["index_cold_build_s"],
            "warm_open_s": res["index_warm_open_s"],
            "bytes": res["index_bytes"],
            "rss_delta_bytes": res["rss_delta_index_bytes"],
        },
    }
    report["b6"] = b6_bars(
        report["succ_ms"]["p95"],
        report["scan_ms"]["p50"],
        peak_bytes=res["succ_peak_bytes"],
        ram_per_episode=res["rss_delta_index_bytes"] / max(1, n_ep),
        boot_delta_s=res["index_warm_open_s"],
    )
    report["bypass_ms"] = _pcts(res["bypass"])
    # S8's measured red: an index bypass must fail the latency bar the index meets
    report["b6"]["s8_bypass_fails"] = (
        b6_bars(report["bypass_ms"]["p95"], report["scan_ms"]["p50"])["latency"] is False
    )
    return report


def _spawn(mode, spec, home_dir, timeout):
    spec_path = os.path.join(home_dir, f"{mode}.spec.json")
    with open(spec_path, "w", encoding="utf-8") as f:
        json.dump(spec, f)
    env = dict(os.environ, NORD_HOME=home_dir)
    src = str(Path(__file__).resolve().parents[2])  # the child imports THIS tree's code
    env["PYTHONPATH"] = src + os.pathsep + env.get("PYTHONPATH", "")
    r = subprocess.run(
        [sys.executable, "-m", "snn_data_lake.instruments.recall_audit", mode, spec_path],
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if r.returncode != 0:
        raise RuntimeError(f"{mode} child failed ({r.returncode}): {r.stderr[-2000:]}")
    with open(spec["out"], encoding="utf-8") as f:
        return json.load(f)


# ---- the parent: one seed ------------------------------------------------------------------------
def _stamped(fn):
    """Run `fn()` under I7's live-home stamp (the gate's own `_live_home_stamp`, not a second one):
    compared before and after, on the exception path too."""
    from snn_data_lake.gates.move_gate import _live_home_stamp

    before = _live_home_stamp()
    try:
        out = fn()
    except BaseException as exc:
        if _live_home_stamp() != before:
            raise LiveHomeWritten("the live home changed during a run that then raised") from exc
        raise
    if _live_home_stamp() != before:
        raise LiveHomeWritten("the live home changed during the run")
    return out


def run_seed(seed, root, **kw):
    """`_run_seed` under the live-home stamp."""
    return _stamped(lambda: _run_seed(seed, root, **kw))


def _run_seed(seed, root, *, size="W_c", min_conf=1.0, arms=ARMS, timeout=900, wake=True):
    """The incumbent audit on one seed (2.4's table for the incumbent, scan-only and each neuter;
    B5's restart pair; B5w's two-boot wake arm; the restore census). Paired: every arm reads the
    same lake bytes and the same cue list."""
    check_seed(seed)
    root = confine(root)
    controls = {
        "I2": i2_check(os.path.join(root, "i2_home")),
        "I6": i6_check(os.path.join(root, "i6")),
    }
    if not all(controls.values()):
        raise ControlFailed(f"instrument controls failed before any arm ran: {controls}")
    wl = make_workload(seed, **SIZES[size])
    oracle = Oracle(wl.records)
    oracle.assert_scope(_predicate())
    base = os.path.join(root, f"seed{seed}")
    lake = os.path.join(base, "pristine", "brain_lake.bin")
    lake_sha = write_lake(wl, lake)
    cues_path = os.path.join(base, "cues.json")
    with open(cues_path, "w", encoding="utf-8") as f:
        json.dump([{"cls": c.cls, "cue": c.cue} for c in wl.cues], f)
    report = {
        "seed": seed,
        "size": size,
        "min_conf": min_conf,
        "lake_sha256": lake_sha,
        "workload_digest": workload_digest(wl),
        "learner_kinds": list(wl.learner_kinds),
        "written": oracle.written,
        "distinct": len(oracle.distinct),
        "cross_boot_collapsed": oracle.written - len(oracle.distinct),
        "arms": {},
    }
    expected = oracle.expected_window(wl.capacity)
    runs = {}
    restarts = ["incumbent_restart"] + (["successor_restart"] if "successor" in arms else [])
    for arm in list(arms) + restarts:
        # a successor restart is a NEW process over the SAME home: the persisted index, nothing recopied
        home = os.path.join(base, "successor" if arm == "successor_restart" else arm)
        os.makedirs(home, exist_ok=True)
        if arm != "successor_restart":
            shutil.copyfile(lake, os.path.join(home, "brain_lake.bin"))
        w0 = spin_witness()
        res = _spawn(
            "--child",
            {
                "arm": arm.replace("_restart", ""),
                "seed": seed,
                "min_conf": min_conf,
                "cues": cues_path,
                "out": os.path.join(home, f"out_{arm}.json"),
            },
            home,
            timeout,
        )
        w1 = spin_witness()
        if res["capacity"] != wl.capacity:
            raise AssertionError(
                f"brain capacity {res['capacity']} != the workload's {wl.capacity}"
            )
        rows = score_rows(oracle, wl.cues, res["rows"])
        runs[arm] = rows
        report["arms"][arm] = {
            "table": tally(oracle, rows),
            "load": load_verdict(w0, w1),
            "latency_ms": _latency(rows),
            "peak_bytes": res["peak_bytes"],
            "restore": {
                "restored": res["restored"],
                "expected": len(expected),
                "window_equals_oracle": res["window"] == expected,
                "attractor_equals_oracle": res["attractor"] == expected,
            },
        }
        if "index_build_s" in res:
            report["arms"][arm]["index"] = {
                "build_s": res["index_build_s"],
                "bytes": res["index_bytes"],
            }
    controls["I1"] = i1_check(runs["scan_only"]) if "scan_only" in runs else None
    report["controls"] = controls
    if controls["I1"] is False:
        raise ControlFailed(
            f"I1 failed: the scan-only chain and the oracle disagree on trap-free cues: {report}"
        )
    a, b = runs["incumbent"], runs["incumbent_restart"]
    report["B5_restart_identical"] = restart_identical(a, b)
    if "successor" in runs and "successor_deep" in runs and "scan_only" in runs:
        report["bars"] = bars(
            report["arms"]["successor"]["table"],
            runs["successor_deep"],
            runs["scan_only"],
            restart_identical(runs["successor"], runs["successor_restart"]),
        )
    if wake:
        report["B5w"] = _wake_arm(seed, base, timeout)
    return report


_PRESERVED_TIERS = ("working", "window")  # 2.14 D-a: not the successor's, so not read as its null
_LOST = ("MISS", "REFUSED", "ERROR")  # an intact workload: a refusal is a lost record too


def _b1_deep(table):
    """B1 (2.4) on the successor's own answers (2.14 D-a): over C1-C8, every cell NOT attributed to the
    preserved working/window tiers -- the deep-attributed answers and the cues those tiers left
    unanswered -- must hold L = F = 0 (a present cue answered MISS / REFUSED / ERROR is lost, a FALSE is
    a trusted false) and every absent cue must be abstained (MISS). A FALSE a preserved tier gave is an
    incumbent finding (Q5) that shows in the chain-level table, never a successor null."""
    for cls, cell in table.items():
        absent = cls in ABSENT_CLASSES
        for tier, outcomes in cell["by_tier"].items():
            if tier in _PRESERVED_TIERS:
                continue
            for outcome, n in outcomes.items():
                if n and (
                    outcome == "FALSE" or (outcome in _LOST if not absent else outcome != "MISS")
                ):
                    return False
    return True


def bars(table, succ_rows, scan_rows, restart_ok):
    """The correctness bars of 2.4 for the successor chain S on ONE seed (a conjunction over seeds is
    the caller's): B1 L = F = 0 over C1-C8 and A = 1 on C6/C8; B2 on C3-C6 S returns EXACTLY the fixed
    scan's episode (identity, not merely a member of the match set); B5 a restart in a new process over
    the same lake and persisted index returns identical (outcome, tier, episode) answers."""
    b1 = _b1_deep(table)
    pairs = [
        (s, f)
        for s, f in zip(succ_rows, scan_rows)
        if _base_class(s.cue.cls) in ("C3", "C4", "C5", "C6")
    ]
    b2 = (
        len(succ_rows) == len(scan_rows)
        and bool(pairs)
        and all(s.episode == f.episode for s, f in pairs)
    )
    return {"B1": b1, "B2": b2, "B5": bool(restart_ok)}


def b6_bars(
    succ_p95_ms,
    scan_p50_ms,
    peak_bytes=None,
    ram_per_episode=None,
    boot_delta_s=None,
    scale_ratio=None,
):
    """B6 (2.4), the cost bars at W_real on a warm cache; each is True / False, or None when that
    measurement is not in hand (never silently True): deep-path p95 <= 25 ms AND <= the incumbent deep
    p50 / 10; per-call traced peak <= 1 MB; standing RAM <= 1 KB per episode; make_brain delta <= +1.0 s;
    p95(W_live) / p95(W_real) <= 2 for a lake 6.5x larger. A VOID load witness (B7) never reaches here."""
    ok = lambda v, bound: None if v is None else v <= bound  # noqa: E731
    return {
        "latency": succ_p95_ms <= 25.0 and succ_p95_ms <= scan_p50_ms / 10.0,
        "peak": ok(peak_bytes, 1 << 20),
        "ram": ok(ram_per_episode, 1024),
        "boot": ok(boot_delta_s, 1.0),
        "scale": ok(scale_ratio, 2.0),
    }


def audit_seed(seed, root, *, size="W_c"):
    """The delivered report for one seed (2.4, cp4 #15): the primary reading at the live caller's
    `min_conf=1.0` and, beside it and separately labelled, the 0.5 reading (incumbent arm) over the
    SAME lake bytes and cue list -- refused if the two readings did not see the same workload."""
    primary = run_seed(seed, root, size=size, min_conf=1.0)
    half = os.path.join(root, "at_0.5")
    os.makedirs(half, exist_ok=True)  # the guard resolves strictly: the root must exist
    beside = run_seed(seed, half, size=size, min_conf=0.5, arms=("incumbent",), wake=False)
    for k in ("lake_sha256", "workload_digest"):
        if primary[k] != beside[k]:
            raise AssertionError(f"the 0.5 reading saw a different workload ({k})")
    return {"min_conf_1.0": primary, "min_conf_0.5": beside}


def _latency(rows):
    by = {}
    for r in rows:
        by.setdefault(f"{_base_class(r.cue.cls)}/{r.tier}", []).append(r.seconds * 1e3)
    out = {}
    for k, xs in by.items():
        xs.sort()
        out[k] = {
            "n": len(xs),
            "p50": xs[len(xs) // 2],
            "p95": xs[min(len(xs) - 1, int(0.95 * len(xs)))],
            "max": xs[-1],
        }
    return out


def _wake_arm(seed, base, timeout):
    """B5w on the 1.4 (d) schedule: two boots, the same N wake ticks each, one fresh home."""
    home = os.path.join(base, "wake")
    os.makedirs(home, exist_ok=True)
    boots = []
    for boot in (1, 2):
        res = _spawn(
            "--wake-child",
            {"seed": seed, "ticks": B5W_TICKS, "out": os.path.join(home, f"boot{boot}.json")},
            home,
            timeout,
        )
        lake = _spawn(
            "--lake-child", {"out": os.path.join(home, f"lake{boot}.json")}, home, timeout
        )
        boots.append(wake_boot_row(boot, res, lake["lake"]))
    return boots


# ---- self-check (bare invocation: brain-free reds only) ------------------------------------------
def selfcheck():
    tiny = dict(n_auto=240, boots=3, n_filler=40, filler_bytes=64, capacity=16, counts=TINY_COUNTS)
    a, b = make_workload(14200, **tiny), make_workload(14201, **tiny)
    assert workload_digest(a) == workload_digest(make_workload(14200, **tiny)), (
        "I6: not deterministic"
    )
    assert workload_digest(a) != workload_digest(b), "I6: seed-blind"
    o = Oracle(a.records)
    cue = next(c for c in a.cues if c.cls == "C3").cue
    right = o.distinct[o.match(cue)[0]].episode
    wrong = next(r.episode for r in o.distinct if r.episode != right and r.label == "auto")
    assert o.score(cue, {"source": "lake", "episode": wrong}) == "FALSE", (
        "I1: planted wrong not FALSE"
    )
    assert o.score(cue, {"source": "refused"}) == "REFUSED"
    _, dt = time_call(lambda: time.sleep(0.05))
    assert latency_probe_ok(0.05, dt) and not latency_probe_ok(0.05, 0.0001), "I3"
    _, peak = traced_peak(lambda: bytearray(10 * 1024 * 1024))
    assert abs(peak - 10 * 1024 * 1024) <= 1024 * 1024, "I4"
    assert load_verdict(1.0, 1.6) == "VOID" and load_verdict(1.0, 1.2) == "OK", "I5"
    print(
        f"recall_audit self-check: OK (I1 I3 I4 I5 I6 reds; {len(a.cues)} tiny cues, "
        f"{len(o.distinct)} distinct episodes)"
    )


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--child", metavar="SPEC")
    p.add_argument("--wake-child", metavar="SPEC")
    p.add_argument("--lake-child", metavar="SPEC")
    p.add_argument("--cost-child", metavar="SPEC")
    p.add_argument("--r1-cost", action="store_true", help="the W_real cost measurement (HEAVY)")
    p.add_argument(
        "--parent", default=None, help="directory for the cost run's throwaway home (D:)"
    )
    p.add_argument(
        "--r1-audit", action="store_true", help="run the incumbent audit (brains, throwaway homes)"
    )
    p.add_argument("--seeds", default="14000-14003")
    p.add_argument(
        "--size", default=None, choices=sorted(SIZES), help="audit default W_c; cost default W_real"
    )
    p.add_argument("--out", default=None, help="report JSON path")
    args = p.parse_args(argv)
    kids = {
        "child": _child,
        "wake_child": _wake_child,
        "lake_child": _lake_child,
        "cost_child": _cost_child,
    }
    for name, fn in kids.items():
        if getattr(args, name):
            with open(getattr(args, name), encoding="utf-8") as f:
                fn(json.load(f))
            return 0
    if args.r1_cost:
        if not args.parent:
            raise SystemExit("--r1-cost needs --parent (a directory on D:, never C:)")
        seeds = seed_range(args.seeds)  # before anything is created, written or built
        if args.out:
            report_path(args.out)  # refuse a bad destination before the heavy run, not after it
        make_guarded_dir(args.parent)

        def run():
            with H.throwaway_home(parent=args.parent) as root:
                reports = [cost_run(sd, root, size=args.size or "W_real") for sd in seeds]
            text = json.dumps(reports, indent=1, default=str)
            if args.out:
                _write_report(args.out, text)
            return text

        print(_stamped(run))
        return 0
    if not args.r1_audit:
        selfcheck()
        return 0
    seeds = seed_range(args.seeds)
    if args.out:
        report_path(args.out)

    def run():
        with H.throwaway_home() as root:
            reports = [audit_seed(s, root, size=args.size or "W_c") for s in seeds]
        text = json.dumps(reports, indent=1, default=str)
        if args.out:
            _write_report(args.out, text)
        return text

    print(_stamped(run))
    return 0


if __name__ == "__main__":
    sys.exit(main())
