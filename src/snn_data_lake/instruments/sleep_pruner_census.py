r"""G6 / T114 part (a): the live sleep pruners -- a census that is generated, never hand-kept, and the
per-pruner neuter-A/B that decides whether each one earns its place.

Pre-registration: specs/022-unified-brain-arc/evidence/g6-sleep-durable-memory.md, frozen at P0 (df19f61e),
sections 2.3 (part (a)), 2.8 (null dispositions), 2.11 (checks C1-C6), and 2.16's governing amendments A1
(the keep rule), A2 (one fixed margin per pruner), A9 (degenerate contrasts), A11 (E, executed work).

TWO HALVES
  1. CENSUS. `census_static` walks the Brain's two sleep hosts (`_sleep_tick`, every asleep tick;
     `_enter_sleep`, once per night) through attribute calls, transitively, and collects every callee
     whose name is in the prune vocabulary. Receivers are typed by three static rules (`self.X =
     Cls(...)` anywhere in the class, function-local imports included, or `self.X = self.f(...)` where
     f returns a constructed `Cls`, or `self.X = x` where x is a parameter annotated `Cls`, a
     conditional `Cls(...) if c else None` counting as `Cls(...)`; a local `v = Cls(...)`; a direct
     `Cls(...).m()`), a `self.a.b` chain typed hop by hop (G3 T1's `Brain.grower` ->
     `Grower.percept` -> `PerceptProblem.engine`), plus, when a scratch brain is handed in, the RUNTIME
     type of each `self.a.b` chain the hosts use. A receiver no rule types is COUNTED as unresolved,
     never chased. `census_runtime` wraps every found
     site on a scratch brain and counts calls and removals per tick.
  2. A/B. `run_arm` drives one throwaway brain per (seed, arm) for 900 ticks, the four
     tests/test_sleep_capabilities.py TEACH pairs injected at every wake onset, under one surgical
     neuter / sabotage / control; `decide_pruner` reads 2.3's R0-R4 and A11's E in order.

Learning is never touched by a read here: every outcome is read off counters the live brain already
computes (`_consolidation_acc`, the grower's held-out refit score, the lifelong learner's test
accuracy). Every Brain this module builds is under a throwaway NORD_HOME that is checked not to
resolve to the live home; it never constructs, and is never constructed by, a live brain.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.sleep_pruner_census        (self-check)
  ... --census [--ticks N] [--seed S]       runtime census on one scratch brain
  ... --arm SEED ARM [--schedule F] [--out F] [--ticks N]   one A/B arm, JSON out
"""

import ast
import contextlib
import copy
import hashlib
import json
import os
import random
import re
import sys
from collections import Counter
from dataclasses import asdict, dataclass, field

from snn_data_lake.infra.paired_statistic import T_BAR, contrast

_PKG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # .../src/snn_data_lake

HOSTS = ("_sleep_tick", "_enter_sleep")
BRAIN = ("engine.brain", "Brain")

# 2.3's prune vocabulary {prune*, *_prune*, downscale*, rewire, evict*, consolidate}.
PRUNE_VOCAB = re.compile(r"^(_?prune\w*|\w+_prune\w*|downscale\w*|rewire|evict\w*|consolidate)$")

# The census CLASSIFIES what it finds; it never supplies a site. (class, method) -> pruner id.
PRUNERS = {
    ("StructuralRewiring", "rewire"): "P-SR",
    ("AttractorNet", "downscale_prune"): "P-DP",
    ("NGSNN", "prune_unearned"): "P-EY",
    ("LifelongConsolidator", "_prune_to_budget"): "P-LL",
    ("LakeConsolidation", "consolidate"): "P-LAKE",
    ("KnowledgeLog", "consolidate"): "P-LAKE",
}
# Vocabulary hits that are not prune operations, each with the reason (section 1 item 1's kept-out list).
NOT_PRUNERS = {
    (
        "?",
        "heldout_prune",
    ): "the shared one-pass selection rule beneath P-EY (growth/candidate_lifecycle.heldout_prune, G3 P2): it returns the drop decision to NGSNN.prune_unearned, which applies it and is classified as P-EY at its own site -- not a second pruner",
    (
        "RecallTrace",
        "prune_to",
    ): "P-LAKE's own bookkeeping: drops trace entries of records P-LAKE already "
    "removed; removes nothing of its own",
    (
        "SchemaInducer",
        "consolidate",
    ): "schema induction DERIVES prototype triples from the durable ones; its "
    "docstring: 'Does NOT mutate any KnowledgeLog' -- an insert, never a removal",
    (
        "LakeMemory",
        "consolidate",
    ): "substrate/proximity_replay.LakeMemory.consolidate persists a batch of exemplars and marks the "
    "proximity index stale -- an insert, never a removal (reached from SkillRegistry.register)",
    (
        "_BennaFusiConsolidation",
        "consolidate",
    ): "the plasticity stack's per-step Benna-Fusi deposit + one diffusion step (T058) -- moves weight "
    "into deep beakers, removes no synapse or unit",
}
# Vocabulary hits whose receiver no rule types, classified by (module, method) after reading the site.
NOT_PRUNERS_AT = {
    (
        "growth.ng_snn",
        "heldout_prune",
    ): "the shared one-pass selection rule beneath P-EY (growth/candidate_lifecycle.heldout_prune, G3 P2): it returns the drop decision to NGSNN.prune_unearned, which applies it and is classified as P-EY at its own site -- not a second pruner",
    (
        "faculties.skill_builder",
        "consolidate",
    ): "SkillRegistry.register -> `self.lake.consolidate(sig_exemplars, payloads=...)`, the lake a "
    "substrate/proximity_replay.LakeMemory (sleep/nightly_skills.py:536) -- an insert, never a removal",
}
# Vocabulary hits whose receiver no rule types but which ARE a registered pruner, classified by
# (module, method) after reading the site (the NOT_PRUNERS_AT twin; never a wider match).
PRUNERS_AT = {
    # full-history answer ladder (167ca4a11): `cand = self._candidate(model)` is a shallow
    # copy.copy of the fitted NGSNN, so `cand.prune_unearned(...)` is NGSNN.prune_unearned -- P-EY
    # run on one ladder rung's trial copy (the class-level P-EY wrappers count it too)
    ("growth.neurogenesis_engine", "prune_unearned"): "P-EY",
}
EXPECTED = ("P-SR", "P-DP", "P-EY", "P-LL", "P-LAKE")  # section 1 item 1's table
AB_SCOPE = (
    "P-DP",
    "P-EY",
    "P-LL",
)  # 2.3 + A1: G6 reads three; P-SR is R3's; P-LAKE is out of (a)'s scope

TICKS = 900  # 2.3: the 2026-08-05 length
N_SEEDS = 8  # S = 8 paired seeds: T_BAR is the 7 d.f. bar, so any other count is refused (all G6 decisions)
# A2 + the dated pre-data amendment 2026-10-04 (ruling 24): night k = the k-th `_enter_wake` reading, from 1
NIGHTS = range(
    2, 37
)  # the P-DP window k = 2..36; a run needs >= 36 readings and stored patterns at k = 2
DP_TRIALS = 36  # 3 patterns x TEST_TRIALS = 12 per `_consolidation_acc` reading
DELTA = {
    "P-DP": 1.0 / (DP_TRIALS * len(NIGHTS)),  # 1/1260
    "P-LL": 1.0 / 120.0,  # 3 tasks x 40 test items
    "P-EY": 1.0
    / 1111.0,  # 1/T_ref; T_ref = 1111, the largest dev pooled total (12006), amendment 2026-10-04
}
# P-DP benefit half (pre-data line (b), 2026-12-05): the least number of seeds with OFF below the
# ceiling for R3 to be read, and the paired one-sided t bar (alpha 0.05) at n - 1 d.f., each rounded
# UP at the third place as T_BAR is (2.1318, 2.0150, 1.9432, 1.8946)
DP_BENEFIT_MIN = 5
T_BAR_BY_N = {5: 2.132, 6: 2.016, 7: 1.944, 8: T_BAR}
FLOOR_DP = 1.0 / 3.0  # the harness-alive control's pin (C4)

ARMS = (
    "live",
    "dp_neuter",
    "dp_sabotage",
    "dp_floor",
    "ey_neuter",
    "ey_sabotage",
    "ll_neuter",
    "ll_random",
    "ll_sabotage",
)
TEACH = (  # tests/test_sleep_capabilities.py's four pairs, verbatim
    ("what is your goal today", "GOAL"),
    ("do you remember the bench", "MEMORY"),
    ("hello there brain", "GREET"),
    ("are you aware of yourself", "CONSCIOUS"),
)


# ================================================================================================
# 1. CENSUS -- static half
# ================================================================================================
@dataclass(frozen=True)
class Site:
    pruner: str  # registered id, "not-a-pruner", or "UNCLASSIFIED"
    host: str
    chain: tuple
    cls: str
    method: str
    module: str
    line: int


@dataclass
class Census:
    sites: list
    unresolved: int  # attribute calls whose receiver no rule typed (counted, never chased)
    unresolved_vocab: list  # the subset whose METHOD is in the prune vocabulary (each one listed)

    def found(self):
        return sorted({s.pruner for s in self.sites if s.pruner in EXPECTED})

    def missing(self):
        return [p for p in EXPECTED if p not in self.found()]

    def unclassified(self):
        return [s for s in self.sites if s.pruner == "UNCLASSIFIED"] + list(self.unresolved_vocab)

    def table(self):
        rows = {}
        for s in self.sites:
            rows.setdefault(s.pruner, []).append(
                f"{s.cls}.{s.method} ({s.module}:{s.line}) via {s.host}"
            )
        return {k: sorted(set(v)) for k, v in sorted(rows.items())}


class _Index:
    """Lazily parsed package modules; `sources` overrides a module's text (the C1 reds plant into it)."""

    def __init__(self, sources=None):
        self._src = dict(sources or {})
        self._trees = {}

    def tree(self, mod):
        if mod not in self._trees:
            text = self._src.get(mod)
            if text is None:
                path = os.path.join(_PKG_DIR, *mod.split(".")) + ".py"
                if not os.path.isfile(path):
                    self._trees[mod] = None
                    return None
                with open(path, encoding="utf-8") as fh:
                    text = fh.read()
            self._trees[mod] = ast.parse(text)
        return self._trees[mod]

    @staticmethod
    def _imports(nodes):
        out = {}
        for n in nodes:
            if isinstance(n, ast.ImportFrom) and n.module and n.module.startswith("snn_data_lake."):
                for a in n.names:
                    out[a.asname or a.name] = (n.module[len("snn_data_lake.") :], a.name)
        return out

    def module_imports(self, mod):
        t = self.tree(mod)
        if t is None:
            return {}
        # top-level imports plus those in a top-level `if TYPE_CHECKING:` block (annotation-only imports)
        guarded = [
            n
            for s in t.body
            if isinstance(s, ast.If)
            and ast.unparse(s.test) in ("TYPE_CHECKING", "typing.TYPE_CHECKING")
            for n in s.body
        ]
        return self._imports(list(t.body) + guarded)

    def local_imports(self, fn):
        return self._imports([n for n in ast.walk(fn) if isinstance(n, ast.ImportFrom)])

    def classdef(self, mod, cls):
        t = self.tree(mod)
        if t is None:
            return None
        for n in t.body:
            if isinstance(n, ast.ClassDef) and n.name == cls:
                return n
        return None

    def method(self, mod, cls, name):
        cd = self.classdef(mod, cls)
        if cd is None:
            return None
        for n in cd.body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name:
                return n
        return None

    def resolve_class(self, mod, fn, name):
        """A bare Name -> (module, class) when it names a package class (same module or imported)."""
        if self.classdef(mod, name) is not None:
            return (mod, name)
        imp = dict(self.module_imports(mod))
        if fn is not None:
            imp.update(self.local_imports(fn))
        hit = imp.get(name)
        if hit and self.classdef(hit[0], hit[1]) is not None:
            return hit
        return None

    def _ctor(self, mod, fn, node):
        if isinstance(node, ast.IfExp):  # `Cls(...) if c else None` types as Cls
            return self._ctor(mod, fn, node.body) or self._ctor(mod, fn, node.orelse)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            return self.resolve_class(mod, fn, node.func.id)
        return None

    def _param_class(self, mod, fn, name):
        """`def f(self, x: Cls)` then `self.X = x` -> Cls (the annotation as a Name or a string)."""
        for a in fn.args.args + fn.args.kwonlyargs:
            if a.arg != name or a.annotation is None:
                continue
            ann = a.annotation
            if isinstance(ann, ast.Constant) and isinstance(ann.value, str):
                return self.resolve_class(mod, fn, ann.value)
            return self.resolve_class(mod, fn, ann.id) if isinstance(ann, ast.Name) else None
        return None

    def returned_class(self, mod, cls, fname):
        """`self.f(...)` -> the class f constructs and returns (`return Cls(...)` or `v = Cls(...); return v`)."""
        fn = self.method(mod, cls, fname)
        if fn is None:
            return None
        local = self.local_types(mod, fn)
        for n in ast.walk(fn):
            if isinstance(n, ast.Return) and n.value is not None:
                got = self._ctor(mod, fn, n.value)
                if got is None and isinstance(n.value, ast.Name):
                    got = local.get(n.value.id)
                if got:
                    return got
        return None

    def local_types(self, mod, fn):
        out = {}
        for n in ast.walk(fn):
            if (
                isinstance(n, ast.Assign)
                and len(n.targets) == 1
                and isinstance(n.targets[0], ast.Name)
            ):
                got = self._ctor(mod, fn, n.value)
                if got:
                    out[n.targets[0].id] = got
        return out

    def attr_types(self, mod, cls):
        """self.X -> class, from every `self.X = Cls(...)` / `self.X = self.f(...)` in the class."""
        cd = self.classdef(mod, cls)
        out = {}
        if cd is None:
            return out
        for fn in cd.body:
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for n in ast.walk(fn):
                if not (isinstance(n, ast.Assign) and len(n.targets) == 1):
                    continue
                t = n.targets[0]
                if not (
                    isinstance(t, ast.Attribute)
                    and isinstance(t.value, ast.Name)
                    and t.value.id == "self"
                ):
                    continue
                got = self._ctor(mod, fn, n.value)
                v = n.value
                if (
                    got is None
                    and isinstance(v, ast.Call)
                    and isinstance(v.func, ast.Attribute)
                    and isinstance(v.func.value, ast.Name)
                    and v.func.value.id == "self"
                ):
                    got = self.returned_class(mod, cls, v.func.attr)
                if got is None and isinstance(v, ast.Name):
                    got = self._param_class(mod, fn, v.id)
                if got and t.attr not in out:
                    out[t.attr] = got
        return out


def _self_chain(node):
    """`self.a.b` -> "a.b"; anything not rooted at `self` -> None."""
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name) and node.id == "self" and parts:
        return ".".join(reversed(parts))
    return None


def _classify(cls, method):
    if (cls, method) in PRUNERS:
        return PRUNERS[(cls, method)]
    if (cls, method) in NOT_PRUNERS:
        return "not-a-pruner"
    return "UNCLASSIFIED"


def census_static(runtime_types=None, sources=None, max_depth=6):
    """The census from the two hosts. `runtime_types` maps a host's `self.a.b` chain -> (module, class)."""
    idx = _Index(sources)
    runtime_types = dict(runtime_types or {})
    sites, unresolved_vocab = [], []
    unresolved = [0]
    seen = set()

    def receiver(mod, cls, fn, local, recv, at_brain):
        if isinstance(recv, ast.Name):
            if recv.id == "self":
                return (mod, cls)
            return local.get(recv.id)
        if isinstance(recv, ast.Call):
            return idx._ctor(mod, fn, recv)
        chain = _self_chain(recv)
        if chain is None:
            return None
        if at_brain and chain in runtime_types:
            return runtime_types[chain]
        cur = (mod, cls)
        for part in chain.split("."):  # typed hop by hop; one untyped hop leaves it unresolved
            cur = idx.attr_types(*cur).get(part)
            if cur is None:
                return None
        return cur

    def walk(mod, cls, fname, host, chain, depth):
        key = (mod, cls, fname)
        if key in seen or depth > max_depth:
            return
        seen.add(key)
        fn = idx.method(mod, cls, fname)
        if fn is None:
            return
        local = idx.local_types(mod, fn)
        at_brain = (mod, cls) == BRAIN
        for node in ast.walk(fn):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)):
                continue
            m = node.func.attr
            tgt = receiver(mod, cls, fn, local, node.func.value, at_brain)
            if tgt is None:
                unresolved[0] += 1
                if PRUNE_VOCAB.match(m):
                    site = Site(
                        "UNCLASSIFIED", host, tuple(chain) + (f"?.{m}",), "?", m, mod, node.lineno
                    )
                    if (mod, m) in NOT_PRUNERS_AT:
                        sites.append(site.__class__(**{**asdict(site), "pruner": "not-a-pruner"}))
                    elif (mod, m) in PRUNERS_AT:
                        sites.append(
                            site.__class__(**{**asdict(site), "pruner": PRUNERS_AT[(mod, m)]})
                        )
                    else:
                        unresolved_vocab.append(site)
                continue
            step = f"{tgt[1]}.{m}"
            if PRUNE_VOCAB.match(m):
                sites.append(
                    Site(
                        _classify(tgt[1], m),
                        host,
                        tuple(chain) + (step,),
                        tgt[1],
                        m,
                        mod,
                        node.lineno,
                    )
                )
            walk(tgt[0], tgt[1], m, host, list(chain) + [step], depth + 1)

    for host in HOSTS:
        walk(BRAIN[0], BRAIN[1], host, host, [f"Brain.{host}"], 0)
    return Census(sites=sites, unresolved=unresolved[0], unresolved_vocab=unresolved_vocab)


def runtime_types_of(brain):
    """The runtime class of every `self.a.b` receiver chain the two hosts use, read off a scratch brain."""
    idx = _Index()
    chains = set()
    for host in HOSTS:
        fn = idx.method(BRAIN[0], BRAIN[1], host)
        for n in ast.walk(fn):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute):
                c = _self_chain(n.func.value)
                if c:
                    chains.add(c)
    out = {}
    for c in sorted(chains):
        obj = brain
        try:
            for part in c.split("."):
                obj = getattr(obj, part)
        except AttributeError:
            continue
        t = type(obj)
        if t.__module__.startswith("snn_data_lake."):
            out[c] = (t.__module__[len("snn_data_lake.") :], t.__qualname__)
    return out


# ================================================================================================
# 1b. CENSUS -- runtime half (and the removal extractors C2 checks)
# ================================================================================================
def _removed_dict(ret, _before, _after):
    return int(ret["pruned"]) if isinstance(ret, dict) else 0


def _removed_int(ret, _before, _after):
    return int(ret or 0)


def _removed_units(_ret, before, after):
    return max(0, int(before) - int(after))


def _removed_lake(ret, before, _after):
    if isinstance(ret, tuple) and len(ret) == 2:  # KnowledgeLog.consolidate -> (kept, pruned)
        return int(ret[1])
    return max(0, int(before) - len(ret)) if ret is not None else 0


# (module, class, method) -> (pruner id, removal extractor, size-before reader)
SITES = {
    ("sleep.sleep_replay", "AttractorNet", "downscale_prune"): ("P-DP", _removed_dict, None),
    ("sleep.structural_rewiring", "StructuralRewiring", "rewire"): ("P-SR", _removed_dict, None),
    ("growth.ng_snn", "NGSNN", "prune_unearned"): ("P-EY", _removed_int, None),
    ("sleep.lifelong_consolidation", "LifelongConsolidator", "_prune_to_budget"): (
        "P-LL",
        _removed_units,
        lambda self, a, k: self.n_units,
    ),
    ("sleep.lake_consolidation", "LakeConsolidation", "consolidate"): (
        "P-LAKE",
        _removed_lake,
        lambda self, a, k: len(a[0]) if a else len(k.get("records", [])),
    ),
    ("substrate.home", "KnowledgeLog", "consolidate"): ("P-LAKE", _removed_lake, None),
}


class Recorder:
    """Per-pruner (tick, removed) rows; `tick` is advanced by the driver."""

    def __init__(self):
        self.tick = 0
        self.refit_tick = 0  # the grower tick of the refit now running (the P-EY twin's key)
        self.few_units = False  # the P-EY twin had fewer units it may cut than it was asked for
        self.rows = {}

    def add(self, pid, n):
        self.rows.setdefault(pid, []).append((self.tick, int(n)))

    def calls(self, pid):
        return len(self.rows.get(pid, []))

    def removals(self, pid):
        return sum(n for _, n in self.rows.get(pid, []))


def _import(mod):
    import importlib

    return importlib.import_module("snn_data_lake." + mod)


@contextlib.contextmanager
def _patched(patches):
    """[(owner, name, new)] applied, then restored exactly (class or instance attributes)."""
    saved = []
    try:
        for owner, name, new in patches:
            had = name in vars(owner)
            saved.append((owner, name, had, vars(owner).get(name)))
            setattr(owner, name, new)
        yield
    finally:
        for owner, name, had, old in reversed(saved):
            if had:
                setattr(owner, name, old)
            else:
                delattr(owner, name)


def counting_patches(rec, sites=SITES):
    """Class-level wrappers that COUNT each site's removals; behaviour unchanged."""
    out = []
    for (mod, cls, meth), (pid, extract, size) in sites.items():
        owner = getattr(_import(mod), cls)
        orig = getattr(owner, meth)

        def wrap(self, *a, _orig=orig, _pid=pid, _ex=extract, _size=size, **k):
            before = _size(self, a, k) if _size else None
            ret = _orig(self, *a, **k)
            after = _size(self, (), {}) if (_size and _pid == "P-LL") else None
            rec.add(_pid, _ex(ret, before, after))
            return ret

        out.append((owner, meth, wrap))
    return out


# distinct-from: engine/brain.py::_force -- it FORCES the clock phase before each tick for its self-check;
#   this drives the natural clock and only counts the registered sites. distinct-from:
#   gates/perf_baseline.py::_measure_ticks -- it TIMES ticks and classifies phase; nothing here is timed.
#   distinct-from: gates/gradient_claim_gate.py, instruments/everyday_battery.py, engine/autonomous_loop.py --
#   a def enumerator, a scrambled-key control and a perception classifier; phrase overlap only. Sites read.
def census_runtime(brain, ticks, rec=None, teach=True):
    """Count every registered site's removals while `brain` runs `ticks` ticks; returns the Recorder."""
    rec = rec or Recorder()
    with _patched(counting_patches(rec)):
        _drive(brain, ticks, rec, teach)
    return rec


# distinct-from: faculties/access_consciousness.py -- `_first_denied` searches a peer load; no call census.
# distinct-from: gates/move_gate.py -- `legacy_pkgs` lists legacy package keys; no call census.
# distinct-from: gates/gradient_claim_gate.py -- a census of learning RULES owing a gradient cosine.
@contextlib.contextmanager
def discovering(seen):
    """The static walk's independent net: a profile hook on this thread records every package function in
    the prune vocabulary that runs while a sleep host is on the stack -- including classes imported lazily
    DURING the run, which a wrap-what-is-imported net misses (measured: the first version did)."""
    depth = [0]
    host_mod = "snn_data_lake." + BRAIN[0]

    def prof(frame, event, _arg):
        code = frame.f_code
        mod = frame.f_globals.get("__name__", "")
        if code.co_name in HOSTS and mod == host_mod:
            if event == "call":
                depth[0] += 1
            elif event == "return":
                depth[0] -= 1
            return
        if event == "call" and depth[0] > 0 and mod.startswith("snn_data_lake."):
            if PRUNE_VOCAB.match(code.co_name):
                qual = getattr(code, "co_qualname", code.co_name)
                seen.add((qual.rsplit(".", 1)[0] if "." in qual else "?", code.co_name))

    old = sys.getprofile()
    sys.setprofile(prof)
    try:
        yield seen
    finally:
        sys.setprofile(old)


def census_misses(static, seen):
    """Methods sleep called (runtime discovery) that the static census neither reached nor classified as
    not-a-pruner; a registered pruner the static walk missed is a miss too."""
    known = {(s.cls, s.method) for s in static.sites} | set(NOT_PRUNERS)
    return sorted(k for k in seen if k not in known)


# ================================================================================================
# 2. A/B -- arms, outcomes, executed-work counters
# ================================================================================================
def _teach(brain):
    # 2026-10-13 R2 composition: the existing journaled teaching boundary owns the deposit.
    for text, intent in TEACH:
        brain.brain.teach(text, intent)


def _drive(brain, ticks, rec, teach=True):
    """The frozen workload: TEACH once before the first tick and at every wake onset."""
    if teach:
        _teach(brain)
    prev = "asleep"
    for t in range(ticks):
        rec.tick = t
        mode = brain.tick()
        if teach and mode == "awake" and prev == "asleep":
            _teach(brain)
        prev = mode


@dataclass
class ArmRun:
    seed: int
    arm: str
    ticks: int
    nights: list = field(default_factory=list)  # [k (1-based reading), stored, correct of 36]
    night_ticks: list = field(default_factory=list)  # the brain tick of each `nights` reading
    refits: list = field(default_factory=list)  # [grower tick, n_heldout, correct]
    # one row per `refits` row: [brain tick, grower tick, units the ADOPTED prune cut] (amendment M)
    ey_cuts: list = field(default_factory=list)
    # G6-PEY-MEASURE (2027-01-02): next-category answers on the wake rows, all arms:
    # [rows, right, right by "same again", right by "commonest so far"]
    wake: list = field(default_factory=lambda: [0, 0, 0, 0])
    # one row per cut when copies are on: [grower tick, units cut, wake rows, right answers of live,
    # SAME, OFF and TWIN, SAME equals live (after the refit and after its last wake row)]
    ey_copies: list = field(default_factory=list)
    ey_short: list = field(default_factory=list)  # the twin's [grower tick, cuts missing, reason]
    expected_refits: int = 0
    ll: list = field(
        default_factory=list
    )  # [task, correct, total] at the run's end, learned tasks only
    ll_learned: int = 0
    ll_level: float | None = (
        None  # amendment G's pinned held-out noise; None = the benchmark's own set
    )
    removals: dict = field(default_factory=dict)  # pid -> [[tick, n], ...]
    work: dict = field(default_factory=dict)  # pid -> executed operations (A11)
    sabotage_shortfall: int = (
        0  # a sabotage call that could not remove its scheduled count (disclosed)
    )
    floor_calls: int = 0  # dp_floor: calls that reached its decoy attractor.store (C4 liveness)
    # pruners whose OWN site this arm replaces, so the recorder saw no call: their removals here are
    # NOT RECORDED (absent from `removals`), never a measured zero (pre-data line (c), 2026-12-05)
    removals_not_recorded: list = field(default_factory=list)
    # non-zero off-diagonal attractor pairs at the run's end. Reported beside the P-DP work meter as the
    # POTENTIAL saving under a sparse recurrent step; NOT realised (the step is dense: every (i, k) pair
    # is visited) and read by no decision (pre-data line (a), 2026-12-05)
    dp_nonzero_pairs: int = 0
    # sha of the end state at full precision (attractor.W, the lifelong learner, the grower's model): the
    # counts above can match after a drift. Read by no decision (reviewer A, 2026-12-24)
    end_state: str = ""
    digest: str = ""

    def finish(self):
        body = {k: v for k, v in asdict(self).items() if k != "digest"}
        self.digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
        return self


# ---- the executed-work counters (A11): each the loop bound of the component's own forward step ----
def _work_patches(run):
    from snn_data_lake.growth.ng_snn import NGSNN
    from snn_data_lake.sleep import sleep_replay as sr
    from snn_data_lake.sleep.lifelong_consolidation import LifelongConsolidator

    run.work = {"P-DP": 0, "P-EY": 0, "P-LL": 0}
    n2 = sr.N * sr.N
    steps = sr.T_CUE + sr.T_FREE
    o_step, o_batch = sr.AttractorNet._recurrent_step, sr.AttractorNet._batch_states
    o_rates, o_cls = NGSNN._rates, LifelongConsolidator.classify

    def step(self, *a, **k):  # the scalar loop visits every (i, k) pair: N*N, zeros included
        run.work["P-DP"] += n2
        return o_step(self, *a, **k)

    def batch(self, trials, *a, **k):  # the fused loop: (T_CUE+T_FREE) steps x B trials x N*N
        run.work["P-DP"] += steps * len(trials) * n2
        return o_batch(self, trials, *a, **k)

    def rates(self, X, W, b, *a, **k):  # current W f (N*L*d) + T LIF updates per unit (N*L*T)
        n, (L, d) = int(X.shape[0]), (int(W.shape[0]), int(W.shape[1]))
        t = self.T if X.ndim == 2 else int(X.shape[1])
        run.work["P-EY"] += n * L * d + n * L * t
        return o_rates(self, X, W, b, *a, **k)

    def classify(self, x, *a, **k):  # nearest prototype: n_units x dim
        run.work["P-LL"] += self.n_units * self.dim
        return o_cls(self, x, *a, **k)

    return [
        (sr.AttractorNet, "_recurrent_step", step),
        (sr.AttractorNet, "_batch_states", batch),
        (NGSNN, "_rates", rates),
        (LifelongConsolidator, "classify", classify),
    ]


# ---- neuters, sabotage twins and the floor control (2.3; each surgical, each disclosed) ----
def _dp_decoy(brain, seed):
    """A seeded assembly of the stored patterns' size that is none of the brain's recalled patterns."""
    from snn_data_lake.sleep import sleep_replay as sr

    rng = random.Random(f"g6.dp_decoy:{seed}")
    while True:
        decoy = frozenset(rng.sample(range(sr.N), sr.K))
        if all(decoy != frozenset(p) for p in brain._patterns):
            return decoy


def _scheduled(run, schedule, i):
    """The live arm's removal count for call i. A call the schedule never had (a truncated or missing
    schedule) is a MISMATCH counted in `sabotage_shortfall`, never a silent zero-removal twin."""
    if i < len(schedule):
        return schedule[i]
    run.sabotage_shortfall += 1
    return 0


def _dp_sabotage(run, schedule):
    """Remove the SAME count per call as the live arm, chosen adversarially: the STRONGEST synapses."""
    from snn_data_lake.sleep import sleep_replay as sr

    calls = [0]

    def sab(self, eps=1e-3):
        i = calls[0]
        calls[0] += 1
        k = _scheduled(run, schedule, i)
        cand = sorted(
            (
                (self.W[r][c], r, c)
                for r in range(sr.N)
                for c in range(sr.N)
                if r != c and self.W[r][c] > 0.0
            ),
            reverse=True,
        )
        if k > len(cand):
            run.sabotage_shortfall += k - len(cand)
        removed = 0.0
        for w, r, c in cand[:k]:
            self.W[r][c] = 0.0
            removed += w
        self._normalize()
        total = sr.N * (sr.N - 1)
        n = min(k, len(cand))
        return {"pruned": n, "total": total, "weight_removed": removed, "frac_pruned": n / total}

    return sab


def _ey_neuter(self, X, y, tol=0.0, protect=()):
    """OFF: `NGSNN.prune_unearned`'s own nothing-to-drop exit, without the scoring it would have paid."""
    self.last_keep = None
    self.pruned = True  # admission's guard 1 reads that the prune ran
    return 0


def _ey_sabotage(schedule, rec):
    """Remove the count the live arm's ADOPTED prune cut at the same refit: the units whose removal costs
    the most TRAINING-row RMSE (A8 -- never the held-out rows that are the outcome), sparing the
    protected ones and at least one unit. Only the choice is replaced: the real `prune_unearned` keeps
    its own bookkeeping (guard, survivor mask, signs, re-solve). `run_arm` counts any mismatch."""
    from snn_data_lake.growth import candidate_lifecycle as lc
    from snn_data_lake.growth.ng_snn import NGSNN, marginal_holdout

    counts = {int(t): int(n) for t, n in schedule}
    real = NGSNN.prune_unearned

    def costliest(S, Y, y_list, solve_beta, tol=0.0, eligible=None, signs=None):
        import torch

        L = int(S.shape[1])
        tr_list, _ = marginal_holdout(y_list, max(8, int(0.2 * int(S.shape[0]))))
        tr = torch.tensor(tr_list, device=S.device)
        may = list(range(L)) if eligible is None else sorted(eligible)
        n = min(counts.get(rec.refit_tick, 0), len(may), L - 1)
        rec.few_units = n < counts.get(rec.refit_tick, 0)
        if n <= 0:
            return lc.PruneResult(None, 0, tr)

        def tr_rmse(cols):
            kw = {} if signs is None else {"signs": [signs[c] for c in cols]}
            beta = solve_beta(S[tr][:, cols], Y[tr], **kw)
            return (Y[tr] - S[tr][:, cols] @ beta).pow(2).mean().sqrt().item()

        cost = {j: tr_rmse([c for c in range(L) if c != j]) for j in may}
        drop = set(sorted(may, key=lambda j: (-cost[j], j))[:n])
        return lc.PruneResult([c for c in range(L) if c not in drop], n, tr)

    def sab(self, *a, **k):
        with _patched([(lc, "heldout_prune", costliest)]):
            return real(self, *a, **k)

    return sab


def _ll_top_utility(self):
    """Sabotage: drop units above the budget by the HIGHEST utility (the module's ranking, reversed)."""
    n = self.n_units
    if not self.prune_on or n <= self.budget:
        return
    utility = self.utility
    ranked = sorted(range(n), key=lambda i: (-utility[i], i))
    victims = set(ranked[: n - self.budget])
    keep = [i for i in range(n) if i not in victims]
    self.learner.prototypes = [self.learner.prototypes[i] for i in keep]
    self.labels = [self.labels[i] for i in keep]
    self._utility.reindex(keep)


# ---- P-LL's harder held-out set (G6-AMENDMENTS-1205.md F; the rule was written before any read) ----
LL_SIGMA_GRID = (0.06, 0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40, 0.50)  # easiest first
LL_TWIN_PIN = 108  # of 120: the sabotage twin must fall to this or lower on EVERY dev seed
# The choosing read (dev seeds 12001-12008, 2026-12-05, G6-DEV-CALIBRATION-1205.md "P-LL harder set"):
# no grid value met the pin (at 0.50 the twin reads 96-110; three seeds stay above 108). By F's rule
# P-LL is REFUSED as blind and no further value is tried. None = no pinned sigma.
# Amendment G's attempt may pin one: the campaign then reads it from the attempt's record (`ll_level`).
LL_SIGMA = None


def ll_heldout(seed, sigma, per_mode=None):
    """[task: [(x, class)]]: the benchmark's own prototypes and modes, 10 items per mode per class (40
    per task), drawn with sample noise `sigma` on the instrument's own stream. Training is untouched.
    `per_mode` (amendment G) replaces the even 10/10 split per class and draws on its own stream."""
    from snn_data_lake.sleep import lifelong_consolidation as lc

    tag = "" if per_mode is None else f":{tuple(per_mode)}"
    per_mode = lc.TEST_PER_MODE if per_mode is None else per_mode
    rng = random.Random(f"g6.ll_heldout:{seed}:{sigma}{tag}")
    tasks = []
    for t in range(lc.T):
        test = []
        for g in (t * lc.KPT + k for k in range(lc.KPT)):
            for mode in range(lc.MODES):
                p = lc._proto(g, mode)
                for _ in range(per_mode[mode]):
                    test.append(
                        ([lc._clip01(p[i] + rng.gauss(0.0, sigma)) for i in range(lc.D)], g)
                    )
        tasks.append(test)
    return tasks


def ll_twin_sweep(seeds, grid=LL_SIGMA_GRID, *, per_mode=None, twin=True):
    """F's choosing read: ONLY the highest-utility-first twin, on a standalone consolidator trained as
    the brain trains it (three tasks in order, the brain's seed). -> {sigma: {seed: correct of 120}}.
    `twin=False` reads the unpatched (live) pruner instead: amendment G's gate, after the level is fixed."""
    from snn_data_lake.sleep import lifelong_consolidation as lc

    out = {sigma: {} for sigma in grid}
    for seed in seeds:
        con = lc.LifelongConsolidator(dim=lc.D, budget=lc.BUDGET, seed=seed)
        if twin:
            con._prune_to_budget = _ll_top_utility.__get__(con)
        for t, task in enumerate(lc._make_tasks(seed=seed)):
            con.learn_task(t, task["train"])
        for sigma in grid:
            held = ll_heldout(seed, sigma, per_mode)
            out[sigma][seed] = sum(1 for test in held for x, y in test if con.classify(x) == y)
    return out


def choose_ll_sigma(sweep, pin=LL_TWIN_PIN):
    """The easiest sigma at which the twin is at or under the pin on every seed, else None (blind)."""
    for sigma in sorted(sweep):
        if sweep[sigma] and all(c <= pin for c in sweep[sigma].values()):
            return sigma
    return None


# ---- P-LL's one reopening (G6-AMENDMENTS-1205.md G, confirmed by reviewers A and B before any read) ----
LL_G_PER_MODE = (15, 5)  # held-out items per class at the TRAINING mode mixture (12:4), 120 in all
# F's ladder, extended by its last step, three levels
LL_G_GRID = LL_SIGMA_GRID + (0.60, 0.70, 0.80)
LL_G_LIVE_FLOOR = 72  # of 120: the live arm must be at or above this on EVERY dev seed (the gate)
# fresh dev seeds, board claim SEEDS.md line 68 (2026-12-05)
LL_G_SEEDS = tuple(range(12041, 12049))


# ---- amendment I: the landing-head pin for G6's dev runs (2026-12-17, reviewers A and B) ----
#: main after the held engine batch (PR 89) landed; every brain-side file of a dev-run tree equals it
LANDING_PIN = "0a63fdfd5842987ea8d85689590f226b77c50ea2"
#: main when G6-PEY-MEASURE-PREREG-DRAFT-0102.md was built: the pin of reads under that text only
EY_PIN = "f9fccb6def5c6d96a2c9f9c0322f4f8bf478c8d8"
#: the G6 instrument allowlist: the ONLY files that may float from the pin; frozen by the freeze file
PIN_EXEMPT = (
    "src/snn_data_lake/instruments/sleep_pruner_census.py",
    "src/snn_data_lake/instruments/g6_*.py",
    "src/snn_data_lake/instruments/sleep_mask_apply.py",
    "src/snn_data_lake/instruments/joint_mask_search.py",
    "src/snn_data_lake/instruments/sleep_plasticity_ab.py",
)
#: files that may differ from the pin, each only at its reviewed git blob (amendment I). Empty since the
#: 2026-12-24 re-point: every PR 116 edit is inside the pin
PIN_BLOBS = {}
#: the pinned paths: the package, the determinism baseline a run refuses to boot without, and the
#: native kernel's source and toolchain (the built extension is checked against its sidecar)
PIN_PATHS = (
    "src",
    "tools/determinism_baseline.json",
    "native/sndl-core",
    "native/sndl-python",
    "native/Cargo.toml",
    "native/Cargo.lock",
    "rust-toolchain.toml",
)
#: what the freeze file holds; a pinned read under any other value refuses (HEAD is recorded only)
FREEZE_KEYS = ("pin", "instrument_digest", "build_fp", "pyd_sha256")
#: amendment G's one-attempt record, at its committed path (never a caller's relative path)
LL_G_RECORD = "docs/handoff/g6-dev-calibration-1205/ll_reopening.json"


def ll_level(record=None):
    """The noise level amendment G's one attempt pinned, or None: no attempt yet, it refused, or its
    record does not carry this pin (amendment I: such a record is void)."""
    path = _repo_root() / LL_G_RECORD if record is None else record
    if not os.path.exists(path):
        return LL_SIGMA
    with open(path, encoding="utf-8") as fh:
        rec = json.load(fh)
    pinned = (rec.get("landing_pin") or {}).get("pin") == LANDING_PIN
    return rec["level"] if pinned and rec["outcome"] == "LEVEL PINNED" else LL_SIGMA


class PinRefused(RuntimeError):
    """A G6 dev run refused before any seed is read: its tree is not amendment I's pin."""


def _git(repo, *args):
    import subprocess

    try:
        return subprocess.run(
            ["git", "-C", str(repo), *args], capture_output=True, text=True, check=False
        )
    except OSError as exc:
        raise PinRefused(f"amendment I: git is not runnable here ({exc})") from exc


def _repo_root():
    from pathlib import Path

    return Path(__file__).resolve().parents[3]


def landing_pin(
    repo=None, pin=LANDING_PIN, exempt=PIN_EXEMPT, paths=PIN_PATHS, blobs=None, loaded=None
):
    """Amendment I's check, run before any seed: the working tree (staged, unstaged, untracked and
    ignored source files included) equals `pin` in every pinned path, except the instrument allowlist
    (`exempt`, which floats and is digested) and the `blobs` files, which must hold exactly their
    reviewed blob. The built native extension must match its sidecar, be the only one in the
    package, and be the file this interpreter imports (`loaded`, found by import machinery when
    None). Refuses by name otherwise. Returns the record every pinned result carries. Out of scope,
    stated in the amendment: bytecode caches and interpreter-wide hooks (sitecustomize, .pth)."""
    import platform
    from pathlib import Path

    repo = Path(repo) if repo else _repo_root()
    blobs = PIN_BLOBS if blobs is None else blobs
    if _git(repo, "cat-file", "-e", f"{pin}^{{commit}}").returncode:
        raise PinRefused(f"amendment I: pin {pin} is not a commit of {repo} (fetch it)")
    skip = [*(f":(exclude,glob){e}" for e in exempt), *(f":(exclude){f}" for f in blobs)]
    spec = [*paths, *skip]
    diff = _git(repo, "diff", "-z", "--name-only", pin, "--", *spec)
    if diff.returncode:
        raise PinRefused(f"amendment I: git diff failed: {diff.stderr.strip()}")
    # untracked files, ignored ones included, except build products the pin cannot hold (the native
    # extension is checked against its sidecar below; __pycache__ and cargo target are not source)
    extra = [
        f
        for f in _git(repo, "ls-files", "-z", "--others", "--", *spec).stdout.split("\0")
        if f
        and "__pycache__" not in f
        and not f.startswith("native/target/")
        and not (
            f.startswith("src/snn_data_lake/_native.") and f.endswith((".so", ".pyd", ".json"))
        )
        and not f.endswith(".egg-info")
        and ".egg-info/" not in f
    ]
    hidden = [
        line[2:]
        for line in _git(repo, "ls-files", "-z", "-v", "--", *paths).stdout.split("\0")
        if line[:1].islower() or line[:1] == "S"
    ]
    if hidden:
        raise PinRefused(f"amendment I: assume-unchanged/skip-worktree hides {sorted(hidden)}")
    moved = sorted({*filter(None, diff.stdout.split("\0")), *extra})
    if moved:
        raise PinRefused(f"amendment I: the tree differs from pin {pin[:9]} in {moved}")
    for rel, want in sorted(blobs.items()):
        got = _git(repo, "hash-object", "--", rel).stdout.strip()
        if got != want:
            raise PinRefused(f"amendment I: {rel} is not its reviewed blob {want[:9]} ({got[:9]})")
    h = hashlib.sha256()
    for e in exempt:  # on disk, tracked or not, so an untracked instrument file is digested too
        for f in sorted(repo.glob(e)):
            body = f.read_bytes().replace(b"\r\n", b"\n")  # same digest on a CRLF checkout
            h.update(f.relative_to(repo).as_posix().encode() + b"\0" + body + b"\0")
    side = repo / "src/snn_data_lake/_native.build.json"
    if not side.exists():
        raise PinRefused("amendment I: no native build sidecar (_native.build.json)")
    native = json.loads(side.read_text())
    pyd = repo / "src/snn_data_lake" / native.get("pyd", "")
    if not pyd.is_file() or hashlib.sha256(pyd.read_bytes()).hexdigest() != native.get(
        "pyd_sha256"
    ):
        raise PinRefused("amendment I: the native extension does not match its sidecar")
    exts = [
        f
        for f in (repo / "src/snn_data_lake").glob("_native*")
        if f.is_file() and f.suffix in (".so", ".pyd")
    ]
    if len(exts) != 1:
        raise PinRefused(f"amendment I: {len(exts)} native extensions in the package, not one")
    if loaded is None:
        import importlib.util

        spec_ = importlib.util.find_spec("snn_data_lake._native")
        loaded = spec_.origin if spec_ else None
    if not loaded or Path(loaded).resolve() != pyd.resolve():
        raise PinRefused(f"amendment I: this interpreter imports {loaded}, not the sidecar's pyd")
    try:
        import torch

        torch_v = torch.__version__
    except ImportError:
        torch_v = None
    return {
        "pin": pin,
        "head": _git(repo, "rev-parse", "HEAD").stdout.strip(),
        "instrument_digest": h.hexdigest(),
        "build_fp": native.get("build_fp"),
        "pyd_sha256": native.get("pyd_sha256"),
        "python": sys.version,
        "torch": torch_v,
        "machine": platform.platform(),
    }


def _build_fp_now():
    """Amendment I: the build fingerprint recomputed from this machine's toolchain at freeze time."""
    import shutil
    import subprocess
    from pathlib import Path

    maturin = shutil.which("maturin") or shutil.which(
        "maturin", path=str(Path(sys.executable).parent)
    )
    if not maturin:
        raise PinRefused("amendment I: maturin not found; the freeze cannot recompute build_fp")
    # run as the build tool it is (a separate process), so no brain-reachable module imports it
    code = "import sys; from snn_data_lake.infra.native_build import build_fp as f; print(f(*sys.argv[1:]))"
    got = subprocess.run(
        [sys.executable, "-c", code, sys.executable, maturin], capture_output=True, text=True
    )
    if got.returncode:
        raise PinRefused(
            f"amendment I: build_fp could not be recomputed: {got.stderr.strip()[-300:]}"
        )
    return got.stdout.strip()


def _fetched(repo):
    """Amendment G's guard sees other machines' attempts only after a fetch; a failed fetch refuses."""
    got = _git(repo, "fetch", "--quiet", "origin")
    if got.returncode:
        raise PinRefused(
            f"amendment G: git fetch failed, so a pushed attempt could be missed: {got.stderr.strip()}"
        )


def check_freeze(record, freeze):
    """A pinned read runs only under the freeze file's values (amendment I); HEAD is not compared."""
    bad = [k for k in FREEZE_KEYS if record.get(k) != freeze.get(k)]
    if bad:
        raise PinRefused(f"amendment I: the run differs from the freeze in {bad}")
    return record


def _ll_record_unused(repo, record):
    """Amendment G is ONE attempt: refuse if its record exists on disk or in any commit of the repo."""
    if (repo / record).exists() or _git(repo, "log", "--all", "--format=%H", "--", record).stdout:
        raise PinRefused(f"amendment G allows ONE attempt and {record} already records one")


def ll_reopening(record, seeds=LL_G_SEEDS, *, sweep=ll_twin_sweep, pin=None):
    """Amendment G, in its order: the choosing read uses the sabotage twin ALONE (easiest level where
    it is at or under LL_TWIN_PIN on every seed); only then is the live arm read, once, at that level,
    as a gate (at or above LL_G_LIVE_FLOOR on every seed). ONE attempt: the result is written to
    `record` (a path) and an existing record refuses a second run before anything is read. A pass shows only that the instrument can see
    a prune that keeps the rarer prototype; it is not a capability result. `pin` (the CLI's checked
    `landing_pin`) goes into the marker and the result: a record without it is void."""
    if os.path.exists(record):
        raise RuntimeError(f"amendment G allows ONE attempt and {record} already records it")
    # the attempt is spent before the first read: a crash mid-sweep leaves this marker, never a retry
    with open(record, "x", encoding="utf-8") as fh:
        marker = {"started": True, "seeds": list(seeds), "outcome": None, "landing_pin": pin}
        json.dump(marker, fh, sort_keys=True)
    twin = sweep(seeds, LL_G_GRID, per_mode=LL_G_PER_MODE)
    level = choose_ll_sigma(twin)
    out = {"seeds": list(seeds), "twin": twin, "level": level, "live": None, "landing_pin": pin}
    if level is None:
        out["outcome"] = "REFUSED: no level puts the twin at or under the cut on every seed"
    else:
        out["live"] = sweep(seeds, (level,), per_mode=LL_G_PER_MODE, twin=False)[level]
        ok = all(c >= LL_G_LIVE_FLOOR for c in out["live"].values())
        out["outcome"] = (
            "LEVEL PINNED" if ok else "REFUSED: the live arm is under the floor at the level"
        )
    with open(record, "w", encoding="utf-8") as fh:
        json.dump(out, fh, sort_keys=True, indent=1)
    return out


def _arm_patches(brain, arm, run, schedule, rec=None):
    from snn_data_lake.growth.ng_snn import NGSNN

    if arm in ("live", "dp_floor"):
        if arm == "dp_floor":
            # C4, re-specified 2026-12-05 (reviewers C and D, pre-data; G6-AMENDMENTS-1205.md C): the
            # sensitive control acts on the LIVE write, `attractor.store` at wake. Every store call
            # writes a seeded DECOY assembly instead (same size K, none of the brain's three recalled
            # patterns), so `_stored_any` stays true and recall reads a network that never learned
            # them. Calls are counted: a control whose target is never called is not a control.
            real, decoy = brain.attractor.store, _dp_decoy(brain, run.seed)

            def store(pattern, reps):
                run.floor_calls += 1
                return real(decoy, reps)

            return [(brain.attractor, "store", store)]
        return []
    if arm == "dp_neuter":
        return [
            (
                brain.attractor,
                "downscale_prune",
                lambda eps=1e-3: {
                    "pruned": 0,
                    "total": 0,
                    "weight_removed": 0.0,
                    "frac_pruned": 0.0,
                },
            )
        ]
    if arm == "dp_sabotage":
        return [
            (
                brain.attractor,
                "downscale_prune",
                _dp_sabotage(run, schedule).__get__(brain.attractor),
            )
        ]
    if (
        arm == "ey_neuter"
    ):  # CLASS level: the model is built inside `_refit`, no instance exists to patch
        return [(NGSNN, "prune_unearned", _ey_neuter)]
    if arm == "ey_sabotage":
        return [(NGSNN, "prune_unearned", _ey_sabotage(schedule, rec))]
    if arm == "ll_neuter":
        brain._ll.prune_on = False
        return []
    if arm == "ll_random":  # the module's own control
        brain._ll.prune_mode = "random"
        return []
    if arm == "ll_sabotage":
        return [(brain._ll, "_prune_to_budget", _ll_top_utility.__get__(brain._ll))]
    raise ValueError(f"unknown arm {arm!r}; arms are {ARMS}")


# what a copy must not share with the live engine; its growth gate is set to live's own answer
_EY_SEVERED = ("unit_ledger", "transition_sink", "archive_reader", "abort_check", "_growth_gate")


def _ey_copy(engine):
    """A copy of the grower's whole state that can write nothing outside itself. The ids a ledger would
    hand out next are carried over, because they enter the candidate seed (`_batch_cursor`)."""
    if engine.full_history or engine.admission is not None:
        raise RuntimeError("P-EY copies: full_history or an admission slot is on: refused")
    new, memo = object.__new__(type(engine)), {}
    for k, v in vars(engine).items():
        if k not in ("observe", "break_chain"):  # the instrument's own wrappers
            setattr(new, k, None if k in _EY_SEVERED else copy.deepcopy(v, memo))
    new._next_batch, new._next_uid = engine._batch_cursor(), engine._next_unit_id()
    return new


def _ey_state(engine):
    """One sha of what a refit and the wake learning leave in the grower, at full precision."""
    m = engine._model
    parts = [None if t is None else t.tolist() for t in (m.W, m.b, m.beta, engine._batch_beta)]
    parts += [m.signs, engine._unit_ids, engine.trajectory, engine._buf_y, engine._readout_charge]
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()


class EyCopies:
    """Reading 1 of G6-PEY-MEASURE: at each refit whose adopted prune cut units, three copies of the state
    just before it refit again with live's gate answer (SAME, OFF, TWIN) and then hear live's wake
    percepts until the next refit. `before`/`after` bracket live's refit; `hear` repeats a live call."""

    def __init__(self, run, rec):
        from snn_data_lake.growth.ng_snn import NGSNN

        self.run, self.rec, self.real = run, rec, NGSNN.prune_unearned
        self.pre, self.open, self.fault = None, None, None

    def before(self, engine):
        self.close(engine)
        self.pre = _ey_copy(engine)

    def after(self, engine, refit, verdicts, cut):
        from snn_data_lake.growth.ng_snn import NGSNN

        pre, self.pre = self.pre, None
        if not cut:
            return
        tick, work = int(engine.ticks), dict(self.run.work)
        with _patched([(NGSNN, "prune_unearned", self.real)]):
            twin = _ey_sabotage([[tick, cut]], self.rec)
        copies = {}
        for name, prune, want in (
            ("SAME", self.real, cut),
            ("OFF", _ey_neuter, 0),
            ("TWIN", twin, cut),
        ):
            c = copies[name] = _ey_copy(pre)
            asked = iter(verdicts)
            c._growth_gate = lambda _t, asked=asked: next(asked)  # a second question raises
            held = c._model
            with _patched([(NGSNN, "prune_unearned", prune)]):
                refit(c)
            got = int(c._pruned) if c._model is not held else None
            if got != want:
                raise RuntimeError(f"P-EY copies: {name} cut {got}, not {want}, at tick {tick}")
        self.run.work.update(work)  # a copy's forward steps are not the brain's work
        same = _ey_state(copies["SAME"]) == _ey_state(engine)
        self.open = (tick, cut, int(engine.live_n), int(engine.live_correct), same, copies)

    def hear(self, name, *a, **k):
        if self.open is None or self.fault:
            return
        work = dict(self.run.work)
        try:
            for c in self.open[-1].values():
                getattr(c, name)(*a, **k)
        except Exception as exc:  # the brain's feed swallows exceptions: `run_arm` raises this one
            self.fault = exc
        self.run.work.update(work)

    def close(self, engine):
        if self.open is None:
            return
        tick, cut, n0, right0, same, copies = self.open
        self.open, rows = None, int(engine.live_n) - n0
        if any(c.live_n - n0 != rows for c in copies.values()):
            raise RuntimeError(f"P-EY copies: a copy of tick {tick} did not hear live's wake rows")
        right = [int(e.live_correct) - right0 for e in (engine, *copies.values())]
        same = same and _ey_state(copies["SAME"]) == _ey_state(engine)
        self.run.ey_copies.append([tick, cut, rows, *right, same])


def _wake_patches(brain, run, copies=None):
    """Score the grower's own next-category answers on every wake row (`observe` scores, then learns),
    beside two simple guesses on the same rows, and let open copies hear the same calls."""
    eng = brain.neuro
    if eng is None:
        return []
    o_observe, o_break, seen = eng.observe, eng.break_chain, Counter()

    def observe(features, category, *a, **k):
        n, right, same = eng.live_n, eng.live_correct, eng.live_persist
        out = o_observe(features, category, *a, **k)
        if eng.live_n > n:
            guess = seen.most_common(1)[0][0]  # a tie goes to the category seen first
            new = (1, eng.live_correct - right, eng.live_persist - same, int(guess == out))
            run.wake = [x + y for x, y in zip(run.wake, new, strict=True)]
        seen[out] += 1
        if copies is not None:
            copies.hear("observe", features, category, *a, **k)
        return out

    def break_chain():
        o_break()
        if copies is not None:
            copies.hear("break_chain")

    return [(eng, "observe", observe), (eng, "break_chain", break_chain)]


def _outcome_patches(brain, run, rec, copies=None, schedule=()):
    """Read the three outcomes off the counters the brain already computes (no extra read of learning)."""
    from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove

    o_wake = brain._enter_wake
    o_refit = NeurogenesisSelfImprove._refit
    want = {int(t): int(n) for t, n in schedule} if run.arm == "ey_sabotage" else {}

    def wake(*a, **k):
        acc = float(brain._consolidation_acc)
        run.night_ticks.append(rec.tick)
        run.nights.append(
            [len(run.nights) + 1, bool(brain._stored_any), int(round(acc * DP_TRIALS))]
        )
        return o_wake(*a, **k)

    def refit(self, *a, **k):
        n0, before = len(self.trajectory), self._model
        rec.refit_tick, rec.few_units = int(self.ticks), False
        if copies is not None:
            copies.before(self)
        gate, verdicts = self._growth_gate, []
        if gate is not None:  # the gate is asked as ever; its answer is only noted
            self._growth_gate = lambda t: verdicts.append(gate(t)) or verdicts[-1]
        try:
            out = o_refit(self, *a, **k)
        finally:
            self._growth_gate = gate
        cut = int(self._pruned) if self._model is not before else 0
        if copies is not None:
            copies.after(self, o_refit, verdicts, cut)
        missing = want.get(rec.refit_tick, 0) - cut
        if missing:
            shut = verdicts and not verdicts[-1]
            why = "gate shut" if shut else "too few units" if rec.few_units else "other"
            run.ey_short.append([rec.refit_tick, missing, why])
        if len(self.trajectory) > n0:
            # a kept model (gate closed, slot refused, no ladder rung) adopted no cut
            run.ey_cuts.append([rec.tick, int(self.ticks), cut])
            n = int(self._heldout_n)
            run.refits.append([int(self.ticks), n, int(round(float(self._acc) * n))])
        return out

    return [(brain, "_enter_wake", wake), (NeurogenesisSelfImprove, "_refit", refit)]


# the pruner whose own site an arm replaces (its removals in that arm are not recorded)
ARM_PRUNER = {
    "dp_neuter": "P-DP",
    "dp_sabotage": "P-DP",
    "ey_neuter": "P-EY",
    "ey_sabotage": "P-EY",
    "ll_neuter": "P-LL",
    "ll_sabotage": "P-LL",
}

G6_SEEDS = range(12001, 13000)  # G6's registered block (SEEDS.md); 12000 and 12345 are excluded


def admit_seed(seed):
    """Refuse any seed outside G6's registered block: 300-330, 6000, 7000-7007 and the other protected sets
    are unreachable by construction (a whitelist, not a blacklist that must be kept current)."""
    if int(seed) not in G6_SEEDS or int(seed) == 12345:
        raise ValueError(
            f"seed {seed} is outside G6's registered block 12001-12999 (12345 excluded)"
        )
    return int(seed)


def run_arm(seed, arm, *, ticks=TICKS, schedule=None, teach=True, copies=False):
    """One (seed, arm) on a fresh throwaway brain. `schedule` = the live arm's per-call removals for the
    sabotage twins. The caller owns NORD_HOME (a throwaway); this refuses the live home.
    `copies` (the live arm only) adds G6-PEY-MEASURE's reading 1."""
    if arm not in ARMS:
        raise ValueError(f"unknown arm {arm!r}; arms are {ARMS}")
    if copies and arm != "live":
        raise ValueError("copies are made beside the live arm only")
    from snn_data_lake.substrate.home import require_isolated_home

    admit_seed(seed)
    require_isolated_home()
    from snn_data_lake.engine.brain import make_brain

    brain = make_brain(seed=seed)
    run = ArmRun(seed=seed, arm=arm, ticks=ticks)
    rec = Recorder()
    beside = EyCopies(run, rec) if copies else None
    patches = (
        counting_patches(rec)
        + _work_patches(run)
        + _outcome_patches(brain, run, rec, beside, schedule or ())
        + _wake_patches(brain, run, beside)
        + _arm_patches(brain, arm, run, list(schedule or []), rec)
    )
    with _patched(patches):
        _drive(brain, ticks, rec, teach)
        if beside is not None:
            beside.close(brain.neuro)
    if beside is not None and beside.fault is not None:
        raise RuntimeError(f"seed {seed}: a P-EY copy failed on a wake row") from beside.fault
    faults = {site: n for site, n in brain._sleep_faults.items() if n}
    if faults:  # the sleep tick swallows exceptions: a broken arm would otherwise read as a result
        raise RuntimeError(
            f"amendment M: seed {seed} arm {arm} is void, swallowed sleep faults {faults}, "
            f"last {brain._sleep_fault_last}"
        )
    neuro = brain.neuro
    run.expected_refits = (neuro.ticks // neuro.refit_every) if neuro is not None else 0
    run.ll_learned = int(brain._ll_i)
    run.ll_level = ll_level()
    hard = None if run.ll_level is None else ll_heldout(seed, run.ll_level, LL_G_PER_MODE)
    for t in range(run.ll_learned):
        test = brain._ll_tasks[t]["test"] if hard is None else hard[t]
        run.ll.append([t, sum(1 for x, y in test if brain._ll.classify(x) == y), len(test)])
    run.removals = {pid: [list(r) for r in rows] for pid, rows in sorted(rec.rows.items())}
    if "P-EY" in run.removals:  # adopted cuts only, never the answer ladder's trial copies
        run.removals["P-EY"] = [[t, n] for t, _, n in run.ey_cuts]
    if arm == "ey_sabotage":
        got, want = {t: n for _, t, n in run.ey_cuts}, {int(t): int(n) for t, n in schedule or []}
        run.sabotage_shortfall = sum(abs(got.get(t, 0) - want.get(t, 0)) for t in {*got, *want})
    run.removals_not_recorded = [p for p in (ARM_PRUNER.get(arm),) if p and p not in rec.rows]
    W = brain.attractor.W
    run.dp_nonzero_pairs = sum(
        1 for i in range(len(W)) for k in range(len(W)) if i != k and W[i][k] != 0.0
    )
    run.end_state = end_state_digest(brain)
    return run.finish()


def end_state_digest(brain):
    """One sha of the three judged populations' state at full precision (no rounding)."""
    from snn_data_lake.instruments.sleep_plasticity_ab import canonical_digest

    W = [[float(w) for w in row] for row in brain.attractor.W]
    model = getattr(brain.neuro, "_model", None)  # None until the first refit
    grower = None if model is None else [getattr(model, k).tolist() for k in ("W", "b", "beta")]
    return canonical_digest([W, brain._ll.state_dict(), grower])


def schedule_of(live, pid):
    """What one pruner's sabotage twin must match: the live arm's per-call removal counts, or for P-EY
    [grower tick, adopted cut] per refit (its calls include the answer ladder's trial copies)."""
    if pid == "P-EY":
        return [[t, n] for _, t, n in live.ey_cuts]
    return [n for _, n in live.removals.get(pid, [])]


# ---- outcomes as pooled correct/total over A2's fixed windows; a short window REFUSES ----
def outcome(run, pid):
    """-> (correct, total, None) or (None, None, refusal reason)."""
    if pid == "P-DP":
        by_k = {k: (stored, c) for k, stored, c in run.nights}
        if any(k not in by_k for k in NIGHTS):
            return None, None, f"P-DP: the run ends before night {NIGHTS[-1]}"
        if not by_k[NIGHTS[0]][0]:
            return (
                None,
                None,
                f"P-DP: no stored pattern at night {NIGHTS[0]}, the first window night",
            )
        return sum(by_k[k][1] for k in NIGHTS), DP_TRIALS * len(NIGHTS), None
    if pid == "P-EY":
        if len(run.refits) != run.expected_refits or not run.refits:
            return (
                None,
                None,
                f"P-EY: {len(run.refits)} refits measured, {run.expected_refits} scheduled",
            )
        return sum(r[2] for r in run.refits), sum(r[1] for r in run.refits), None
    if pid == "P-LL":
        if run.ll_learned < 3:
            return None, None, f"P-LL: {run.ll_learned} of 3 tasks learned"
        return sum(r[1] for r in run.ll), sum(r[2] for r in run.ll), None
    raise ValueError(pid)


EY_MIN_REFITS = 18  # amendment M (reviewers A and B): the least common refits for a P-EY score


def ey_common(runs):
    """Amendment M: ([accuracy per run], None) over the refits all of `runs` measured, or (None, reason).
    A refit no run measured is allowed (the grower had too few rows or categories to score); one that only
    some measured, or whose held-out count differs between runs, refuses."""
    rows = [{t: (n, c) for t, n, c in run.refits} for run in runs]
    ticks = set().union(*rows)
    for t in sorted(ticks):
        if any(t not in r for r in rows) or len({r[t][0] for r in rows}) != 1:
            return None, f"P-EY: the arms do not share one scored refit at grower tick {t}"
    if len(ticks) < EY_MIN_REFITS:
        return None, f"P-EY: {len(ticks)} common refits, {EY_MIN_REFITS} needed"
    return [sum(c for _, c in r.values()) / sum(n for n, _ in r.values()) for r in rows], None


def _acc(run, pid):
    c, t, why = outcome(run, pid)
    return (c / t if t else None), why


# ================================================================================================
# 3. DECISION (2.3 R0-R4 + A1 + A9 + A11), first failing reading decides
# ================================================================================================
@dataclass
class Verdict:
    pruner: str
    disposition: str  # KEEP | RETIRE-OR-EXEMPT | INCONCLUSIVE (P-DP benefit half) | INERT | REFUSED
    words: str
    readings: dict


def superiority(name, diffs, bar=T_BAR):
    """A9 / ruling 9: a degenerate superiority contrast reads NOT MET (stricter than `contrast`)."""
    c = contrast(name, diffs, bar)
    return c._replace(met=False) if c.degenerate else c


def non_inferiority(name, diffs, delta):
    """A9 / ruling 9a: R4 is read by `contrast` on (live - neutered + delta); degenerate -> its common value."""
    return contrast(name, [d + delta for d in diffs])


def decide_pruner(pid, seeds, *, delta="registered", repeat_ok):
    """`seeds`: per-seed dicts {"live", "neuter", "sabotage", "floor"(P-DP), "random"(P-LL)} of
    accuracy (or None with "refused": [reasons]), {"removals_live": int}, {"work_live", "work_neuter"}.
    `repeat_ok` is R0 (the live arm byte-identical twice on the dev seeds)."""
    delta = DELTA[pid] if delta == "registered" else delta
    r = {"seeds": len(seeds)}
    if len(seeds) != N_SEEDS:
        return Verdict(
            pid, "REFUSED", f"{len(seeds)} seeds read; the bar is the S = {N_SEEDS} one", r
        )
    refusals = [why for s in seeds for why in s.get("refused", [])]
    if refusals:
        return Verdict(pid, "REFUSED", "per-seed precondition failed", {**r, "refused": refusals})
    if delta is None:
        return Verdict(pid, "REFUSED", "no registered margin (T_ref not frozen)", r)
    if not repeat_ok:
        return Verdict(pid, "REFUSED", "R0: nondeterministic instrument", r)
    r["inert_seeds"] = [s["seed"] for s in seeds if s["removals_live"] <= 0]
    if len(r["inert_seeds"]) == len(seeds):  # amendment M: one quiet seed is not an inert pruner
        return Verdict(pid, "INERT", "R1: no removal over the run on any seed", r)
    r2 = superiority(f"{pid} R2 live > sabotage", [s["live"] - s["sabotage"] for s in seeds])
    r["R2"] = r2
    if not r2.met:
        return Verdict(pid, "REFUSED", "R2: blind outcome (the sabotage twin did not lose)", r)
    if pid == "P-DP":
        # C4 as re-specified 2026-12-05: live recall off chance (1/3) on EVERY seed, and live beats
        # the decoy-store control at the plan's bar; else the P-DP read is blind.
        off = all(abs(s["live"] - FLOOR_DP) >= 1e-12 for s in seeds)
        c4 = superiority(
            f"{pid} C4 live > decoy-store control", [s["live"] - s["floor"] for s in seeds]
        )
        r["C4_live_off_floor"], r["C4"] = off, c4
        if not (off and c4.met):
            return Verdict(
                pid, "REFUSED", "C4: blind read (live at chance or not above the control)", r
            )
    if pid == "P-LL":  # ruling 31: BOTH twins (highest-utility-first above, random here) must lose
        if not all("random" in s for s in seeds):
            return Verdict(pid, "REFUSED", "R2: the P-LL random twin is missing on some seed", r)
        r2b = superiority(f"{pid} R2 live > random", [s["live"] - s["random"] for s in seeds])
        r["R2_random"] = r2b
        if not r2b.met:
            return Verdict(pid, "REFUSED", "R2: blind outcome (the random twin did not lose)", r)
    d = [s["live"] - s["neuter"] for s in seeds]
    r3 = superiority(f"{pid} R3 benefit", d)
    benefit_read, benefit_why = True, ""
    if pid == "P-DP":
        # amendment H (b) as merged by reviewers A and B, 2026-12-05, narrowed by amendment L: a seed
        # is READABLE for the benefit half if EITHER arm is below the ceiling (symmetric: selecting on
        # OFF alone would favour live) at a reading after the live arm's first removal. Primary read = the readable subset at the bar of ITS degrees of freedom; the
        # all-eight read at T_BAR is reported beside it. Fewer than DP_BENEFIT_MIN readable seeds, or
        # the two reads disagreeing, leaves the benefit half INCONCLUSIVE (P8 item 4: not a null).
        # R2, C4, R4 and E are read on all eight seeds as before.
        sub = [s for s in seeds if s["readable"]]
        r["R3_readable_seeds"], r["R3_all_seeds"] = [s["seed"] for s in sub], r3
        if len(sub) < DP_BENEFIT_MIN:
            benefit_read = False
            benefit_why = f"{len(sub)} readable seeds, {DP_BENEFIT_MIN} needed"
        else:
            primary = superiority(
                f"{pid} R3 benefit (readable seeds, n = {len(sub)})",
                [s["live"] - s["neuter"] for s in sub],
                T_BAR_BY_N[len(sub)],
            )
            if primary.met != r3.met:
                benefit_read = False
                benefit_why = "the readable-subset read and the all-eight read disagree"
            r3 = primary
        if not benefit_read:
            r3 = r3._replace(met=False)
    r4 = non_inferiority(f"{pid} R4 non-inferiority (delta {delta:.6g})", d, delta)
    e = superiority(
        f"{pid} E executed work saved", [s["work_neuter"] - s["work_live"] for s in seeds]
    )
    r.update(R3=r3, R4=r4, E=e, union_bound=2 * 0.05)
    if r4.met and (r3.met or e.met):
        words = " + ".join(w for w, ok in (("beneficial", r3.met), ("efficient", e.met)) if ok)
        return Verdict(pid, "KEEP", f"KEEP ({words})", r)
    if r4.met and not benefit_read:
        return Verdict(
            pid,
            "INCONCLUSIVE",
            f"R4 met (no harm shown) and no measured saving; the benefit half is INCONCLUSIVE "
            f"({benefit_why}). Not a null (P8 item 4); counts toward nothing; a dated owed row follows",
            r,
        )
    why = (
        "R4 not met"
        if not r4.met
        else "R4 met but neither R3 nor E (no benefit, no measured saving)"
    )
    return Verdict(
        pid,
        "RETIRE-OR-EXEMPT",
        f"{why}: retire (P3 disposition 2) or an owner-visible dated exemption",
        r,
    )


def dp_readable(live, off):
    """Amendment L: True if either arm misses (below DP_TRIALS) at a window reading taken AFTER the live
    arm's first P-DP removal. An earlier miss cannot show the pruner's effect. No removal: not readable."""
    first = next((t for t, n in live.removals.get("P-DP", []) if n > 0), None)
    return first is not None and any(
        k in NIGHTS and tick > first and correct < DP_TRIALS
        for run in (live, off)
        for (k, _, correct), tick in zip(run.nights, run.night_ticks, strict=True)
    )


def seed_readings(pid, runs):
    """Fold one seed's arms ({arm: ArmRun}) into `decide_pruner`'s per-seed dict."""
    arm = {"P-DP": "dp", "P-EY": "ey", "P-LL": "ll"}[pid]
    s = {"seed": runs["live"].seed, "refused": []}
    names = {"live": "live", "neuter": f"{arm}_neuter", "sabotage": f"{arm}_sabotage"}
    if pid == "P-EY":
        accs, why = ey_common([runs[name] for name in names.values()])
        s.update(zip(names, accs or [None] * 3, strict=True))
        if why:
            s["refused"].append(why)
    else:
        for key, name in names.items():
            s[key], why = _acc(runs[name], pid)
            if why:
                s["refused"].append(f"{name}: {why}")
    if pid == "P-DP":
        s["floor"] = _acc(runs["dp_floor"], pid)[0]
        s["readable"] = dp_readable(runs["live"], runs["dp_neuter"])
    if pid == "P-LL" and "ll_random" in runs:
        s["random"] = _acc(runs["ll_random"], pid)[0]
    s["removals_live"] = sum(n for _, n in runs["live"].removals.get(pid, []))
    s["work_live"] = runs["live"].work[pid]
    s["work_neuter"] = runs[f"{arm}_neuter"].work[pid]
    if runs[f"{arm}_sabotage"].sabotage_shortfall:
        s["refused"].append(
            f"{arm}_sabotage could not match the live count ({runs[f'{arm}_sabotage'].sabotage_shortfall} short)"
        )
    return s


def surgical_ok(live, neutered, pid):
    """C5: neutering `pid` leaves every OTHER pruner's activity series byte-identical up to the first tick
    `pid` removed something in the live arm (or over the whole run if it never did)."""
    first = next((t for t, n in live.removals.get(pid, []) if n > 0), None)
    for other in set(live.removals) | set(neutered.removals):
        if other == pid:
            continue
        a = [r for r in live.removals.get(other, []) if first is None or r[0] < first]
        b = [r for r in neutered.removals.get(other, []) if first is None or r[0] < first]
        if a != b:
            return False, other
    return True, None


# ================================================================================================
# campaign_a: the deciding integration's order (2026-10-15 amendment A4 (a)): constructed controls
# first, R0 on the dev seeds, every arm with the live arm's exact sabotage schedule, C5 and the floor's
# liveness per seed, then one `decide_pruner` per pruner in AB_SCOPE
# ================================================================================================
SABOTAGE_OF = {"dp_sabotage": "P-DP", "ey_sabotage": "P-EY", "ll_sabotage": "P-LL"}
NEUTER_OF = {"P-DP": "dp_neuter", "P-EY": "ey_neuter", "P-LL": "ll_neuter"}


def controls_a():
    """C1/C2/C3-decision branches/A9/C25 on their constructed inputs (the brain-free self-check)."""
    try:
        main()
    except AssertionError as exc:
        return False, str(exc)
    return True, ""


def campaign_a(seeds, dev_seeds, *, runner=run_arm, ticks=TICKS, controls=controls_a):
    """-> ({pid: Verdict}, {seed: {arm: ArmRun}}). A failed control halts before any seed runs (A5);
    R0 runs the live arm twice on each dev seed; each seed runs the live arm FIRST so every sabotage
    twin receives its exact per-call schedule (A4 (a)); a C5 cross-pruner change or a dp_floor whose
    neutered target was never called (A2: the automatic AttractorNet.sleep is retired, so the stock
    floor no longer establishes its contrast) REFUSES that pruner rather than reading it."""
    ok, why = controls()
    if not ok:
        return {
            p: Verdict(p, "REFUSED", f"constructed controls failed: {why}", {}) for p in AB_SCOPE
        }, {}
    repeat_ok = len(dev_seeds) >= 2 and all(  # 2.13: R0 on two dev seeds
        runner(d, "live", ticks=ticks).digest == runner(d, "live", ticks=ticks).digest
        for d in dev_seeds
    )
    runs = {}
    for seed in seeds:
        live = runner(seed, "live", ticks=ticks)
        by_arm = {"live": live}
        for arm in ARMS[1:]:
            sched = schedule_of(live, SABOTAGE_OF[arm]) if arm in SABOTAGE_OF else None
            by_arm[arm] = runner(seed, arm, ticks=ticks, schedule=sched)
        runs[seed] = by_arm
    verdicts = {}
    for pid in AB_SCOPE:
        rows = []
        for seed, by_arm in runs.items():
            row = seed_readings(pid, by_arm)
            clean, other = surgical_ok(by_arm["live"], by_arm[NEUTER_OF[pid]], pid)
            if not clean:
                row["refused"].append(f"C5: neutering {pid} changed {other} on seed {seed}")
            if pid == "P-LL" and any(r.ll_level is None for r in by_arm.values()):
                row["refused"].append(
                    "F and G: no harder held-out level is pinned (the sabotage twin was not separated on "
                    "the dev seeds, or the one reopening has not pinned one); P-LL is blind"
                )
            if pid == "P-DP" and by_arm["dp_floor"].floor_calls == 0:
                row["refused"].append(
                    f"C4: dp_floor's decoy attractor.store was never called on seed {seed}: "
                    "the control did not act"
                )
            rows.append(row)
        verdicts[pid] = decide_pruner(pid, rows, repeat_ok=repeat_ok)
    return verdicts, runs


def dev_calibration(live, *, floor=None, repeats=None):
    """A2 (2026-10-15): "validate [the old dev calibration] on permitted dev data without quietly moving a
    fixed margin/window". Reads live-arm runs on the dev seeds ({seed: ArmRun}) and reports, never moves:
    each pruner's window completeness, P-EY's pooled held-out totals against the FROZEN T_ref (DELTA's
    1/1111: the largest dev total must equal it, else the margin no longer matches the workload and a
    further pre-data amendment is owed), R0 digest equality on `repeats` ({seed: second live ArmRun}) and
    dp_floor liveness ({seed: ArmRun}: calls reaching the decoy attractor.store) and the live arm's
    pooled P-DP recall per seed (a seed at exactly 1/3 is a blind read)."""
    t_ref = round(1.0 / DELTA["P-EY"])
    out = {"seeds": sorted(live), "windows": {}, "p_ey_totals": {}, "removals": {}}
    for seed, run in sorted(live.items()):
        out["windows"][seed] = {pid: outcome(run, pid)[2] for pid in AB_SCOPE}
        c, t, _ = outcome(run, "P-EY")
        out["p_ey_totals"][seed] = t
        out["removals"][seed] = {p_: sum(n for _, n in rows) for p_, rows in run.removals.items()}
    totals = [t for t in out["p_ey_totals"].values() if t is not None]
    out["t_ref_frozen"] = t_ref
    out["t_ref_measured"] = max(totals) if totals else None
    out["t_ref_holds"] = out["t_ref_measured"] == t_ref
    out["complete"] = all(why is None for w in out["windows"].values() for why in w.values())
    out["r0"] = {s_: live[s_].digest == r.digest for s_, r in (repeats or {}).items()}
    out["floor_calls"] = {s_: r.floor_calls for s_, r in (floor or {}).items()}
    out["p_dp_live"] = {s_: list(outcome(r, "P-DP")[:2]) for s_, r in sorted(live.items())}
    out["p_dp_blind_seeds"] = [
        s_ for s_, (c, t) in out["p_dp_live"].items() if c is not None and 3 * c == t
    ]
    return out


# ================================================================================================
# self-check (brain-free): the census finds the registered table and its two C1 reds fire; the removal
# extractors read planted counts (C2); the decision reads every branch on constructed readings; the
# executed-work counter discriminates (C25).
# ================================================================================================
def _brain_source():
    with open(os.path.join(_PKG_DIR, "engine", "brain.py"), encoding="utf-8") as fh:
        return fh.read()


_DP_LINE = "self._shy = self.attractor.downscale_prune()"


def planted_sources(kind):
    """C1's two reds: 'add' plants a vocabulary call into _sleep_tick; 'delete' removes downscale_prune."""
    text = _brain_source()
    assert text.count(_DP_LINE) == 1, "the P-DP call site moved; C1's anchor must be re-read"
    if kind == "add":
        text = text.replace(_DP_LINE, _DP_LINE + "\n            self.attractor.evict_weakest()")
    elif kind == "delete":
        text = text.replace(_DP_LINE, "self._shy = None")
    else:
        raise ValueError(kind)
    return {"engine.brain": text}


def _constructed(
    pid, live, neuter, sabotage, *, floor=None, removals=5, w_live=10, w_neuter=10, random=-1
):
    out = []
    for i in range(8):
        jitter = (i % 3) * 1e-3
        s = {
            "seed": i,
            "live": live + jitter,
            "neuter": neuter + jitter * (1 if i % 2 else -1),
            "sabotage": sabotage,
            "removals_live": removals,
            "work_live": w_live,
            "work_neuter": w_neuter
            + ((i % 2) - 0.5),  # symmetric jitter: no saving unless w_neuter > w_live
        }
        if floor is not None:
            s["floor"] = floor
            s["readable"] = True
        if (
            pid == "P-LL" and random is not None
        ):  # -1: the default twin loses as the sabotage twin does
            s["random"] = sabotage if random == -1 else random
        out.append(s)
    return out


def _decide(pid, seeds, **kw):
    return decide_pruner(pid, seeds, repeat_ok=True, **kw)


def main():
    cen = census_static()
    assert cen.missing() == [], f"static census misses registered pruners: {cen.missing()}"
    assert not cen.unclassified(), f"unclassified prune-vocabulary sites: {cen.unclassified()}"
    add = census_static(sources=planted_sources("add"))
    assert any(s.method == "evict_weakest" and s.pruner == "UNCLASSIFIED" for s in add.sites), (
        "C1 add: unseen"
    )
    gone = census_static(sources=planted_sources("delete"))
    assert gone.missing() == ["P-DP"], (
        f"C1 delete: the census must red on a removed site ({gone.missing()})"
    )

    # C2: each extractor reads a planted count exactly
    assert _removed_dict({"pruned": 7}, None, None) == 7 and _removed_int(4, None, None) == 4
    assert _removed_units(None, 9, 6) == 3 and _removed_lake((10, 2), None, None) == 2
    assert _removed_lake([1, 2], 5, None) == 3

    # the decision's branches (A1, A9, A11), constructed
    keep = _decide("P-LL", _constructed("P-LL", 0.9, 0.8, 0.5))
    assert keep.disposition == "KEEP" and "beneficial" in keep.words, keep
    eff = _decide("P-LL", _constructed("P-LL", 0.9, 0.9, 0.5, w_live=5, w_neuter=10))
    assert eff.disposition == "KEEP" and eff.words == "KEEP (efficient)", eff
    inert = _decide("P-LL", _constructed("P-LL", 0.9, 0.9, 0.5, removals=0))
    assert inert.disposition == "INERT", inert
    blind = _decide("P-LL", _constructed("P-LL", 0.9, 0.9, 0.95))
    rand_blind = _decide("P-LL", _constructed("P-LL", 0.9, 0.8, 0.5, random=0.95))  # ruling 31
    assert rand_blind.disposition == "REFUSED" and "random" in rand_blind.words, rand_blind
    rand_gone = _decide("P-LL", _constructed("P-LL", 0.9, 0.8, 0.5, random=None))
    assert rand_gone.disposition == "REFUSED" and "missing" in rand_gone.words, rand_gone
    assert blind.disposition == "REFUSED" and "R2" in blind.words, blind
    idle = _decide("P-LL", _constructed("P-LL", 0.9, 0.9, 0.5))  # harmless, no benefit, no saving
    assert idle.disposition == "RETIRE-OR-EXEMPT", idle
    worse = _decide("P-LL", _constructed("P-LL", 0.7, 0.9, 0.5, w_live=5, w_neuter=10))
    assert worse.disposition == "RETIRE-OR-EXEMPT" and not worse.readings["R4"].met, worse
    # C4 (re-specified 2026-12-05): an IDENTITY patch (control == live on every seed) must not
    # separate; a seed whose live recall sits at chance is a blind read; a real decoy control passes C4.
    identity = _constructed("P-DP", 0.5, 0.4, 0.3, floor=0.0)
    for s in identity:
        s["floor"] = s["live"]
    dead = _decide("P-DP", identity)
    assert dead.disposition == "REFUSED" and "C4" in dead.words, dead
    chance = _constructed("P-DP", 0.5, 0.4, 0.3, floor=FLOOR_DP)
    chance[3]["live"] = FLOOR_DP
    at_chance = _decide("P-DP", chance)
    assert at_chance.disposition == "REFUSED" and "C4" in at_chance.words, at_chance
    alive = _decide("P-DP", _constructed("P-DP", 0.5, 0.4, 0.3, floor=FLOOR_DP))
    assert "C4" not in alive.words and alive.readings["C4"].met, alive
    nomargin = _decide("P-EY", _constructed("P-EY", 0.9, 0.8, 0.5), delta=None)
    assert nomargin.disposition == "REFUSED" and "T_ref" in nomargin.words, nomargin
    # A9: a degenerate superiority contrast is NOT MET; a degenerate R4 reads by its common value
    assert not superiority("deg", [0.1] * 8).met and non_inferiority("deg", [0.0] * 8, 0.01).met
    assert not non_inferiority("deg", [-0.02] * 8, 0.01).met

    # C25: the INSTRUMENT's executed-work counter (_work_patches, not a local stand-in) discriminates a
    # network with one more unit from one without it: P-LL's classify counts n_units * dim.
    from snn_data_lake.sleep.lifelong_consolidation import LifelongConsolidator

    def ll_work(units):
        run = ArmRun(seed=0, arm="c25", ticks=0)
        con = LifelongConsolidator(4, 8)
        for k in range(units):
            con.learner.observe([1.0 if i == k else 0.0 for i in range(4)])
        con.labels = list(range(units))
        assert con.n_units == units, "C25 fixture: orthogonal patterns each grow a unit"
        with _patched(_work_patches(run)):
            con.classify([1.0, 0.0, 0.0, 0.0])
        return run.work["P-LL"]

    assert ll_work(3) - ll_work(2) == 4, "C25: one pruned unit saves exactly dim operations"

    print(
        f"sleep_pruner_census self-check OK: census {cen.found()} via {len(cen.sites)} sites "
        f"({cen.unresolved} unresolved receivers counted, 0 in the prune vocabulary); C1 add+delete red; "
        f"C2 extractors exact; decision KEEP(beneficial)/KEEP(efficient)/INERT/REFUSED(R2)/REFUSED(C4)/"
        f"REFUSED(no T_ref)/RETIRE x2; A9 degenerate rules; C25 the instrument counter; bar {T_BAR}"
    )


def _guard_out(path, live_home=None):
    """The RESOLVED output file for `--out`, refused if it is, or sits inside, the live home (a symlink,
    junction or dangling link included: resolve first, then guard the file, or its directory if new)."""
    from snn_data_lake.substrate.home import assert_not_live_home

    real = os.path.realpath(os.path.abspath(path))
    assert_not_live_home(
        real if os.path.exists(real) else os.path.dirname(real), live_home=live_home
    )
    return real


def _cli(argv):
    import argparse

    from snn_data_lake.substrate.home import require_isolated_home, throwaway_home

    p = argparse.ArgumentParser(prog="sleep_pruner_census")
    p.add_argument("--census", action="store_true")
    p.add_argument("--arm", nargs=2, metavar=("SEED", "ARM"))
    p.add_argument("--schedule")
    p.add_argument("--out")
    p.add_argument("--ticks", type=int, default=TICKS)
    p.add_argument("--seed", type=int, default=12001)
    p.add_argument("--pinned", metavar="FREEZE", help="amendment I: run only on the pin + freeze")
    p.add_argument("--write-freeze", metavar="FREEZE", help="amendment I: write the freeze file")
    p.add_argument("--unpinned-dev", action="store_true", help="a read amendment I voids")
    p.add_argument("--ll-reopening", metavar="FREEZE", help="amendment G's one attempt (pinned)")
    a = p.parse_args(argv)
    if a.write_freeze:
        rec = landing_pin()
        if _build_fp_now() != rec["build_fp"]:
            raise PinRefused("amendment I: the sidecar's build_fp is not this toolchain's; rebuild")
        with open(a.write_freeze, "x", encoding="utf-8") as fh:
            json.dump({**{k: rec[k] for k in FREEZE_KEYS}, "head": rec["head"]}, fh, indent=1)
        return 0
    frozen = a.pinned or a.ll_reopening
    pin = None
    if frozen:  # before any seed is admitted
        with open(frozen, encoding="utf-8") as fh:
            pin = check_freeze(landing_pin(), json.load(fh))
    if a.ll_reopening:
        repo = _repo_root()
        _fetched(repo)
        _ll_record_unused(repo, LL_G_RECORD)
        out = ll_reopening(str(repo / LL_G_RECORD), pin=pin)
        print(json.dumps(out, sort_keys=True))
        return 0
    admit_seed(a.arm[0] if a.arm else a.seed)
    if (a.arm or a.census) and pin is None and not a.unpinned_dev:
        raise PinRefused(
            "amendment I: a G6-block seed runs only --pinned FREEZE (or --unpinned-dev, voided)"
        )
    if pin is None:
        pin = "UNPINNED"
    if a.census:
        with throwaway_home():
            require_isolated_home()
            from snn_data_lake.engine.brain import make_brain

            b = make_brain(seed=a.seed)
            cen = census_static(runtime_types=runtime_types_of(b))
            seen = set()
            with discovering(seen):
                rec = census_runtime(b, a.ticks)
        print(
            json.dumps(
                {
                    "table": cen.table(),
                    "missing": cen.missing(),
                    "unresolved": cen.unresolved,
                    "misses": census_misses(cen, seen),
                    "discovered": sorted(seen),
                    "runtime": {p_: [rec.calls(p_), rec.removals(p_)] for p_ in sorted(rec.rows)},
                },
                indent=1,
            )
        )
        return 0
    if a.arm:
        out = _guard_out(a.out) if a.out else None  # before any brain runs
        sched = json.load(open(a.schedule)) if a.schedule else None
        with throwaway_home():
            run = run_arm(int(a.arm[0]), a.arm[1], ticks=a.ticks, schedule=sched)
        rec = asdict(run)
        rec["landing_pin"] = pin  # beside the run's fields; the run digest is unchanged
        text = json.dumps(rec, sort_keys=True)
        if out:
            with open(out, "w", encoding="utf-8") as fh:
                fh.write(text)
        else:
            print(text)
        return 0
    main()
    return 0


if __name__ == "__main__":
    sys.exit(_cli(sys.argv[1:]))
