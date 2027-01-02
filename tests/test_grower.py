"""specs/022 G3-T1: `Grower` + `PerceptProblem` wrap the percept engine (B1) byte-identically.

Step 1 of a merge, not a rewrite (lane brief T1-BRIEF.md, amended by G3-BUILD.BRIEF.md): the
Grower is on the live path and nothing is deleted. Each test is a red the wrapper can fail:
R1 value drift, R3 admission path severed, R4 a captured bound method, R5 the `Brain.neuro`
alias, R6 a dormant Grower. R2 (the T0 five-arm comparison) waits for g3-t0's baseline.
The pins are imported from tests/test_candidate_lifecycle.py, never re-measured. CPU, 1 thread.
"""

import json
import types
import zlib
from pathlib import Path

import pytest

torch = pytest.importorskip("torch")

from test_candidate_lifecycle import ONLINE, STREAM, _stream, current  # noqa: E402

from snn_data_lake.growth import candidate_lifecycle  # noqa: E402
from snn_data_lake.growth.grower import Grower, PerceptProblem  # noqa: E402
from snn_data_lake.growth.neurogenesis_engine import (  # noqa: E402
    NeurogenesisSelfImprove,
    SyntheticPerceptStream,
    growth_fingerprint,
)
from snn_data_lake.substrate.home import throwaway_home  # noqa: E402


def _traj(engine):
    return zlib.crc32(json.dumps(engine.trajectory, default=str).encode())


def _grower(seed, **kw):
    torch.set_num_threads(1)
    return Grower(PerceptProblem(NeurogenesisSelfImprove(seed=seed, device="cpu", **kw)))


def _drive(seed, ticks):
    g = _grower(seed)
    SyntheticPerceptStream(seed=seed).drive(g, ticks)
    return g


# DATED 2026-12-06 (pin rule; coordinator relay 09:21Z): the identity claim is RELATIVE -- the
# grower's engine equals the bare engine on this machine, byte for byte (no pin). The platform-keyed
# current pins (test_candidate_lifecycle.PINS, Windows recorded at d07ff07b) are the tripwire.


def _seen(eng, *, online=False):
    if online:
        return (growth_fingerprint(eng), _traj(eng), int(eng.grown_units))
    return (growth_fingerprint(eng), int(eng.grown_units), _traj(eng))


@pytest.mark.parametrize("seed,ticks", sorted(STREAM))
def test_percept_via_grower_is_byte_identical(seed, ticks):
    eng = _drive(seed, ticks).percept.engine
    assert _seen(eng) == _seen(_stream(seed, ticks))  # relative: grower == bare engine
    assert (growth_fingerprint(eng), int(eng.grown_units)) == current("STREAM", (seed, ticks))
    assert _traj(eng) == current("TRAJ", (seed, ticks))


@pytest.mark.parametrize("seed,name", sorted(ONLINE))
def test_online_engines_via_grower_are_byte_identical(seed, name):
    from snn_data_lake.readout.online_readout import (
        ClosingGate,
        OnlineReadout,
        _chain,
        _feed,
        _run,
    )

    torch.set_num_threads(1)
    readout = None if name == "batch" else OnlineReadout("delta")
    gate = None if name == "delta_open" else ClosingGate(3)
    g = Grower(
        PerceptProblem(
            NeurogenesisSelfImprove(
                seed=seed, device="cpu", refit_every=1, online_readout=readout, growth_gate=gate
            )
        )
    )
    _feed(g, _chain(seed, 600, flip_every=100))
    eng = g.percept.engine
    bare = _run(seed, readout and OnlineReadout("delta"), gate and ClosingGate(3))
    assert _seen(eng, online=True) == _seen(bare, online=True)  # relative: grower == bare engine
    assert _seen(eng, online=True) == current("ONLINE", (seed, name))


_ROOT = Path(__file__).resolve().parents[1]
_T0_JSON = _ROOT / "specs/022-unified-brain-arc/evidence/g3-t0-baseline.json"
_CENSUS = ("total", "reachable", "exempt", "dormant")
# View keys added after T0's capture -> (the commit that added them, their idle value). Each is
# admitted only when T0's view lacks it and the new value is the idle one, so a
# fault counter that FIRES, or a boot line that reports, still reds.
_ADDED = {
    "episode_write_faults": ("e7353fd0", 0),
    "sleep_faults": ("34e87b75", 0),
    "reservoir_faulted": ("a43f47bb1", False),
    "reservoir_flush_refused_faulted": ("a43f47bb1", 0),
    "reservoir_last_refusal": ("7b3c24c85", None),
    "proto_recruit_refused": ("066ec9498", 0),
    "r2_proto_rebuild": ("066ec9498", None),
    "r2_fault": ("8f7ce0220", None),
    "reservoir_checkpoint_deferrals": ("dba469884", 0),
    "prototypes_flushes_held": ("23ebedfd7", 0),
    "learner_saved_bytes": ("6ccba6b43", 0),
}
# View keys whose T0 value a dated decision changed -> (the commit, T0's value, the value now).
# lifelong_units: owner, 2026-12-26 "Switch it off" (the lifelong learner's sleep prune,
# docs/handoff/G6-AMENDMENTS-1205.md section N). Only that exact step is admitted.
_CHANGED = {"lifelong_units": ("18cbccfe2", 6, 12)}
# View keys gone since T0's capture -> (the commit, T0's value). legacy_units: the one-time growth
# migration and its counter left the code (A+B, 2027-01-02). Admitted only when T0 has this value
# and the view has no such key.
_GONE = {"neurogenesis.admission.legacy_units": ("31e97ccd1", 0)}
_VIEWS = ("state.", "snap.cognition.")
_CHANGED_KEYS = {f"{view}{k}": v for k, v in _CHANGED.items() for view in _VIEWS}
_ADDED_KEYS = {f"{view}{k}": v for k, v in _ADDED.items() for view in _VIEWS}
_GONE_KEYS = {f"{view}{k}": v for k, v in _GONE.items() for view in _VIEWS}
# Brain modules retired since T0's capture -> the census keys each counted in AT T0 (P2):
# gates.native_ratchet (owner, 2026-12-02 "Retire the check"; e16e6fbe) was a dormancy-EXEMPT gate.
# instruments.g10_selection_s0/_s1 (A+B, 2026-12-31, with the output limit): dormancy-EXEMPT.
# instruments.retention_fresh_block (A+B, 2027-01-01; its plan withdrawn): dormancy-EXEMPT.
_RETIRED = {
    "snn_data_lake.gates.native_ratchet": ("total", "exempt"),
    "snn_data_lake.instruments.g10_selection_s0": ("total", "exempt"),
    "snn_data_lake.instruments.g10_selection_s1": ("total", "exempt"),
    "snn_data_lake.instruments.retention_fresh_block": ("total", "exempt"),
}
_KEY = "snap.derived.coverage_{}"


def _admitted(k, old_view, new_view):
    if k in _CHANGED_KEYS:
        return (old_view.get(k), new_view.get(k)) == _CHANGED_KEYS[k][1:]
    if k in _GONE_KEYS:
        return k not in new_view and old_view.get(k) == _GONE_KEYS[k][1]
    if k not in _ADDED_KEYS or k in old_view or k not in new_view:
        return False
    new, idle = new_view[k], _ADDED_KEYS[k][1]
    return isinstance(new, bool) is isinstance(idle, bool) and new == idle  # snapshot floats an int


def _without_gone(arm):
    """T0's arm with the _GONE fields taken out of its `engine_state`, each only at its T0 value."""
    state = json.loads(json.dumps(arm["engine_state"]))
    for key, (_, was) in _GONE.items():
        _, part, field = key.split(".")
        if (state.get(part) or {}).get(field) == was:  # None: an arm without growth
            del state[part][field]
    return {**arm, "engine_state": state}


def test_added_view_key_admitted_only_absent_from_t0_and_zero():
    k = "state.sleep_faults"
    assert _admitted(k, {}, {k: 0})
    assert not _admitted(k, {}, {k: 1})  # a fault that fired
    assert not _admitted(k, {k: 0}, {k: 0})  # T0 already had it: plain drift rules
    assert not _admitted("state.undeclared", {}, {"state.undeclared": 0})
    assert not _admitted(k, {}, {})  # T0 lacks it and so does the live view: nothing to admit
    line, flag = "state.r2_proto_rebuild", "state.reservoir_faulted"
    assert _admitted(line, {}, {line: None}) and not _admitted(line, {}, {line: 0})
    assert _admitted(flag, {}, {flag: False}) and not _admitted(flag, {}, {flag: True})


def test_changed_view_key_admitted_only_from_its_t0_value_to_the_declared_one():
    for k in ("state.lifelong_units", "snap.cognition.lifelong_units"):
        assert _admitted(k, {k: 6}, {k: 12})
        assert not _admitted(k, {k: 6}, {k: 11}) and not _admitted(k, {k: 7}, {k: 12})
        assert not _admitted(k, {}, {k: 12}) and not _admitted(k, {k: 6}, {})
    k = "state.lifelong_retention"
    assert not _admitted(k, {k: 6}, {k: 12})


def test_gone_view_key_admitted_only_from_its_t0_value_to_absent():
    for k in _GONE_KEYS:
        assert _admitted(k, {k: 0}, {})
        assert not _admitted(k, {k: 0}, {k: 0}) and not _admitted(k, {k: 1}, {})
        assert not _admitted(k, {}, {})
    for was, left in ((0, {}), (1, {"legacy_units": 1})):  # another value stays, and so reds
        arm = {"engine_state": {"admission": {"legacy_units": was}, "units": 3}}
        assert _without_gone(arm)["engine_state"] == {"admission": left, "units": 3}
        assert arm["engine_state"]["admission"] == {"legacy_units": was}
    off = {"engine_state": {"admission": None}}
    assert _without_gone(off) == off


_needs_t0 = pytest.mark.skipif(
    not _T0_JSON.exists(),
    reason="R2 needs g3-t0's committed g3-t0-baseline.json (thread G3-T0B); absent in this tree",
)


def _git(root, *args):
    import subprocess

    out = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True)
    return out.stdout.strip()


def _t0_base(root=_ROOT, rel=None):
    """The LAST commit touching T0's capture in HEAD's history (an in-place re-capture moves it;
    closing review A-2). The capture's `base_commit` names the lane commit it ran on, which a
    restack leaves off every pushed ref (re-panel A-M1: 78af459c is in no clone); this one is in
    any full clone's lineage, and its src tree equals the captured one (T0 adds no src module;
    git diff 78af459c 4bc2a726 -- src is empty). A shallow clone refuses: its boundary commit
    reads as touching every file (closing review A-1).

    D-190 cause B2: that premise broke at the D-140 re-capture. It ran on 95a1dd87 and was
    committed as 816244a8 over c1cdec16, so the last-touch commit's src has two modules
    (representational_drift, ophys_ingest) the capture never saw, and the derived delta missed
    them. The capture's own `base_commit` IS the captured src tree, so it wins whenever this
    repo has that commit. A clone without it (95a1dd87 is on lane refs only) uses the
    in-lineage commit _SRC_TWIN names for it, whose src tree is byte-identical; the last-touch
    commit is the fallback only for a base this table does not know."""
    import subprocess

    rel = rel or _T0_JSON.relative_to(_ROOT).as_posix()
    assert _git(root, "rev-parse", "--is-shallow-repository") == "false", (
        "R2's census anchor needs full history (shallow clone)"
    )
    sha = _git(root, "log", "--format=%H", "-1", "--", rel)
    assert sha, f"no commit touches {rel} in HEAD's history"
    cap = json.loads((Path(root) / rel).read_text(encoding="utf-8"))
    base = cap.get("base_commit") if isinstance(cap, dict) else None
    if base:
        found = subprocess.run(
            ["git", "cat-file", "-e", f"{base}^{{commit}}"], cwd=root, capture_output=True
        )
        if found.returncode == 0:
            return _git(root, "rev-parse", base)
        if base in _SRC_TWIN:
            return _SRC_TWIN[base]
    return sha


# capture base_commit (a lane commit no pushed ref holds) -> an int3 ancestor with the SAME src
# tree. 95a1dd87's parent 45957549 has src tree cf01aaec, as 95a1dd87 does; their only diff is
# tests/test_recurrent_pool.py (Duo B, D-190 B2 review). Checked live wherever both resolve.
_SRC_TWIN = {
    "95a1dd87fe0853c6acbe737274e6db74c275eeaa": "4595754926c3a643ffc7f0cad890166fa2fcc23d",
}


def test_src_twin_has_the_capture_base_src_tree_and_is_in_heads_lineage():
    """Each _SRC_TWIN row: the twin is an ancestor of HEAD (so it ships with any push), and
    where this repo also has the lane commit, every census input is equal: the delta diffs
    src/snn_data_lake, and the captured counts came from dormancy_gate, which reads src, root
    scripts and integrations/ but never tests/ (dormancy_gate._external_roots). So the two
    commits may differ under tests/ only."""
    import subprocess

    for base, twin in _SRC_TWIN.items():
        assert _git(_ROOT, "merge-base", "--is-ancestor", twin, "HEAD") == ""
        has = subprocess.run(["git", "cat-file", "-e", f"{base}^{{commit}}"], cwd=_ROOT)
        if has.returncode == 0:
            assert _git(_ROOT, "rev-parse", f"{base}:src") == _git(
                _ROOT, "rev-parse", f"{twin}:src"
            )
            moved = _git(_ROOT, "diff", "--name-only", twin, base).split()
            assert all(p.startswith("tests/") for p in moved), moved


def test_t0_anchor_is_the_last_capture_commit_and_refuses_a_shallow_clone(tmp_path):
    """_t0_base on a scratch repo: a re-capture moves the anchor; a shallow clone refuses."""
    repo, rel = tmp_path / "r", "cap.json"
    repo.mkdir()
    _git(repo, "init", "-q")
    for body in ("1", "2"):
        (repo / rel).write_text(body, encoding="utf-8")
        _git(repo, "add", rel)
        _git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", body)
    assert _t0_base(repo, rel) == _git(repo, "rev-parse", "HEAD")
    # a capture naming its base_commit anchors there (D-190 B2); an unknown one falls back
    first = _git(repo, "rev-parse", "HEAD~1")
    for base, want in ((first, first), ("0" * 40, None)):
        (repo / rel).write_text(json.dumps({"base_commit": base}), encoding="utf-8")
        _git(repo, "add", rel)
        _git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", base[:7])
        assert _t0_base(repo, rel) == (want or _git(repo, "rev-parse", "HEAD"))
    shallow = tmp_path / "s"
    _git(tmp_path, "clone", "-q", "--depth", "1", repo.as_uri(), str(shallow))
    with pytest.raises(AssertionError, match="shallow"):
        _t0_base(shallow, rel)


# Declared reclassifications of OLD modules (a module present at T0 whose disposition a later
# commit changed on purpose). Each row is {module basename: reason}; the delta below applies it only
# while the live classification still shows the declared state, so a stale row derives nothing.
_RECLASSIFIED_REACHABLE_TO_EXEMPT_BEFORE_1206 = {
    "paired_contrast": (
        "GAP7 commit 2 (2026-11-19): the seed-paired statistic moved to infra.paired_statistic, "
        "which the live faculties import; instruments.paired_contrast keeps only the Monte-Carlo "
        "FPR mode and the g9 constructed-record fixture logic, has no live importer, and carries a "
        "permanent EXEMPT row (it was reachable at T0 only by holding the statistic)"
    ),
    "report_order_probe": (
        "GAP7 commit 3 (2026-11-19): `_t081_top_margin` moved to engine.report_channel, which "
        "Brain.state imports; the probe (reachable at T0 only through that one Brain.state "
        "import) has no live importer left and takes a permanent EXEMPT row again (its "
        "pre-2026-09-16 state)"
    ),
    "hodgkin_huxley": (
        "Phase B zoo retirement 9afeab67 (2026-12-05, C+D confirmed): the zoo HH cell and 'hh' "
        "kind are retired, so neuron_zoo no longer imports growth.hodgkin_huxley; the module "
        "stays as the D4 section 3 equation owner under a permanent EXEMPT row (declared here "
        "2026-12-06, G3 thread, after Luan's Windows run at d07ff07b read the same drift as "
        "the cloud). "
        "PROCESS MISS (dated 2026-12-06, B): 9afeab67 moved the module to exempt without "
        "declaring it here, so the T0 census went red on every platform for a day; a change "
        "that adds or retires an EXEMPT row for an old module declares it in this table"
    ),
}


# Declared reclassifications the other way: an OLD module EXEMPT at T0 that a later commit wired
# into the live path on purpose, retiring its EXEMPT row under that row's own retire condition.
_RECLASSIFIED_EXEMPT_TO_REACHABLE_BEFORE_1206 = {
    "sleep_mask_apply": (
        "one-grower T5 (2026-12-05): growth/grower.commit_percept writes the A12 prepared and "
        "commit rows from the percept refit, so the mask rows reach the live sleep path (the "
        "EXEMPT row's retire condition)"
    ),
    "column_batch": (
        "one-grower T6b (2026-12-05): growth/grower.unit_batch is the one read of "
        "column_batch.batch_size, so the module is reachable and the dormancy gate's Policy 3 "
        "refuses its stale EXEMPT row (no live caller poses a taught problem yet: dated item in "
        "one-grower-t6-fold-1205.md section 8, expiry 2026-12-31)"
    ),
}


# Declared DELETIONS of OLD reachable modules (present and reachable at T0, merged into another
# module and deleted since). {dotted name: reason}; applied only while the name is really gone from
# the live brain-module set, so a stale row derives nothing and a resurrected file reds.
_DELETED_REACHABLE_BEFORE_1206 = {
    "snn_data_lake.instruments.neuronal_avalanches": (
        "GAP7 commit 10 (2026-11-19): merged into reservoir.criticality_regulator (Branching"
        "Network and its statistics), its only live importer; the file and its REGIONS row are gone"
    ),
}


# DATED 2026-12-06 (G3 thread): ABSORBED by the in-place Windows T0 re-capture at d7448c3a (A+B
# option 1, g3-t0-baseline.md "FOURTH RE-CAPTURE"). The rows above were declared against the
# replaced capture; the new capture already holds their effect (its census equals the live one,
# 359 / 271 reachable / 88 exempt), so counting them again reds the census. They stay above as the
# record; the active declarations start empty from the new capture.
_RECLASSIFIED_REACHABLE_TO_EXEMPT: dict[str, str] = {
    # commit 8 (2026-12-31, PR 331, A+B): the engine took its reader parts from two of these
    # instruments, which reach the other three; the parts are in readout.part_d now and no live path
    # reaches any of them
    "g5_part_d_cells": "commit 8 (PR 331): reader parts moved to readout.part_d; EXEMPT row",
    "g5_readout_cells": "commit 8 (PR 331): reader parts moved to readout.part_d; EXEMPT row",
    "g5_part_d_adaptors": "commit 8 (PR 331): reader parts moved to readout.part_d; EXEMPT row",
    "delayed_cue": "commit 8 (PR 331): reader parts moved to readout.part_d; EXEMPT row",
    "taught_campaign": "commit 8 (PR 331): reader parts moved to readout.part_d; EXEMPT row",
}
_RECLASSIFIED_EXEMPT_TO_REACHABLE: dict[str, str] = {
    # combined engine landing 2026-12-21: PR 116's 5bc770d5e retired the EXEMPT row (the G6 sleep
    # bout now reaches it from a live path)
    "sleep_plasticity_ab": "G6 (PR 116 5bc770d5e): reached by the sleep bout; EXEMPT row retired",
    # landing batch 2, 2026-12-22: PR 122 retired the EXEMPT row (posed_problem imports it)
    "block_rank": "R2 live widening (PR 122): reached by the posed reader; EXEMPT row retired",
    # landing batch 5, 2026-12-22: PR 123: growth_loop reads the wiring record via wiring_prior,
    # which imports CONN_PROB from cortical_microcircuit
    "wiring_prior": "G4 (PR 123): reached by growth_loop's wiring record; EXEMPT row retired",
    "cortical_microcircuit": "G4 (PR 123): wiring_prior reads its CONN_PROB; EXEMPT row retired",
}
_DELETED_REACHABLE: dict[str, str] = {}


def _census_delta(base):
    """How far the module census ("structural census of modules on disk") must move from T0's
    capture: each brain module ADDED since `base` (git), classified as live_coverage() classifies
    it, plus each DECLARED reclassification above. Derived, never a literal. A deleted module or an
    undeclared reclassified old one is not derived, so it reds the comparison."""
    import subprocess

    from snn_data_lake.gates import dormancy_gate as dg

    out = subprocess.run(
        ["git", "diff", "--name-only", "--diff-filter=A", base, "--", "src/snn_data_lake"],
        cwd=_ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    added = {dg._mpath(str(_ROOT / p)) for p in out} & dg.BRAIN_MODULES
    reach = dg.reachable()
    exempt = {dg._CANON[m] for m in dg.EXEMPT if m in dg._CANON}
    flipped = {
        dg._CANON[m]
        for m in _RECLASSIFIED_REACHABLE_TO_EXEMPT
        if m in dg._CANON and dg._CANON[m] in exempt and dg._CANON[m] not in reach
    } - added
    wired = {
        dg._CANON[m]
        for m in _RECLASSIFIED_EXEMPT_TO_REACHABLE
        if m in dg._CANON and dg._CANON[m] in reach and dg._CANON[m] not in exempt
    } - added
    gone = {m for m in _DELETED_REACHABLE if m not in dg.BRAIN_MODULES}
    deleted = {
        p[len("src/") : -len(".py")].replace("/", ".")
        for p in subprocess.run(
            ["git", "diff", "--name-only", "--diff-filter=D", base, "--", "src/snn_data_lake"],
            cwd=_ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.split()
        if p.endswith(".py")
    } - set(_DELETED_REACHABLE)  # a declared merge-and-delete is counted once, above
    # A module deleted since `base` is not on disk to classify, so its class AT BASE is named here;
    # an undeclared deletion still reds (the assert), never silently moves the census.
    assert deleted <= set(_RETIRED), (
        f"brain module deleted since T0 with no _RETIRED row: {deleted - set(_RETIRED)}"
    )
    retired = {k: sum(k in _RETIRED[m] for m in deleted) for k in _CENSUS}
    return {
        "total": len(added) - len(gone) - retired["total"],
        "reachable": len(added & reach)
        - len(flipped)
        + len(wired)
        - len(gone)
        - retired["reachable"],
        "exempt": len(added & exempt) + len(flipped) - len(wired) - retired["exempt"],
        "dormant": len(added - reach - exempt) - retired["dormant"],
    }


def _census_of(view):
    return {k: view[_KEY.format(k)] for k in _CENSUS}


def _census_drift(t0, new, delta):
    """{key: (T0, derived delta, new)} for each census key `new` does not reach from `t0`."""
    return {k: (t0[k], delta[k], new[k]) for k in _CENSUS if new[k] != t0[k] + delta[k]}


def _t0():
    return json.loads(_T0_JSON.read_text(encoding="utf-8"))


def _live_drift():
    from snn_data_lake.infra.region_wiring import live_coverage

    old = _t0()
    return _census_drift(
        _census_of(old["arms"][0]["view"]), live_coverage(), _census_delta(_t0_base())
    )


@_needs_t0
def test_live_census_moves_from_t0_by_the_derived_delta():
    assert not _live_drift()


@_needs_t0
def test_registered_module_outside_the_derivation_reds_the_census(monkeypatch):
    from snn_data_lake.gates import dormancy_gate as dg

    monkeypatch.setattr(dg, "BRAIN_MODULES", dg.BRAIN_MODULES | {"snn_data_lake.planted_module"})
    assert set(_live_drift()) == {"total", "dormant"}


@_needs_t0
def test_coverage_drift_without_a_registry_change_reds_the_census(monkeypatch):
    from snn_data_lake.gates import dormancy_gate as dg

    real = dg.reachable
    monkeypatch.setattr(dg, "reachable", lambda: real() - {"snn_data_lake.engine.brain"})
    assert set(_live_drift()) == {"reachable", "dormant"}


@_needs_t0
def test_every_view_key_added_since_t0_is_declared():
    """The five-arm test below needs the real perception tier; this one reads keys only, on any
    tier: one tick of T0's own live arm, every key T0 lacks declared in _ADDED at its idle value."""
    from snn_data_lake.engine.brain import make_brain
    from tests import test_g3_t0_baseline as t0

    old = _t0()["arms"][0]["view"]
    with throwaway_home():
        brain = make_brain(seed=0, persist=False)
        try:
            brain.tick()
            new = t0._view(brain)
        finally:
            brain.close()

    def field(k):  # the state field a flat key belongs to: an empty or a filled value is one field
        return tuple(k.split(".")[: 3 if k.startswith("snap.") else 2])

    known = {field(k) for k in old}
    undeclared = {k: v for k, v in new.items() if field(k) not in known}
    undeclared = {k: v for k, v in undeclared.items() if not _admitted(k, old, new)}
    assert not undeclared, undeclared


@pytest.mark.slow
@_needs_t0
def test_brain_five_arm_matches_t0(tmp_path):
    """Re-run T0's driver on the wrapped tree; every arm equals the committed capture, with only
    T0's own wall-clock key (snap.t) and wall_s excluded. The red arms must still MOVE the same
    keys as in T0 (equal diff lists, not merely non-empty)."""
    from tests import test_g3_t0_baseline as t0

    old = _t0()
    new = t0.capture(tmp_path / "t1.json")
    assert [a["perception_tier"] for a in new["arms"]] == [
        a["perception_tier"] for a in old["arms"]
    ]
    census = tuple(_KEY.format(k) for k in _CENSUS)
    delta = _census_delta(_t0_base())
    bad = {}
    for o, n in zip(old["arms"], new["arms"], strict=True):
        assert (o["seed"], o["arm"]) == (n["seed"], n["arm"])
        assert not _census_drift(_census_of(o["view"]), _census_of(n["view"]), delta)
        drift = [
            k
            for k in t0._diff(n["view"], o["view"], t0.WALL_CLOCK)
            if k not in census and not _admitted(k, o["view"], n["view"])
        ]
        o = _without_gone(o)
        rest = {k: (o[k], n[k]) for k in o if k not in ("view", "wall_s") and o[k] != n[k]}
        if drift or rest:
            bad[(o["seed"], o["arm"])] = (drift, rest)
    assert not bad, bad
    v_old, v_new = t0.verdicts(old), t0.verdicts(new)
    assert v_old == v_new


def test_reversed_admission_tie_break_changes_grower_fingerprint(monkeypatch):
    original = candidate_lifecycle.select_block

    def reversed_order(*args, **kwargs):
        kwargs["reverse"] = True
        return original(*args, **kwargs)

    monkeypatch.setattr(candidate_lifecycle, "select_block", reversed_order)
    changed = [
        s
        for s in (9000, 9001, 9002, 9003)
        if growth_fingerprint(_drive(s, 200).percept.engine) != current("STREAM", (s, 200))[0]
    ]
    assert changed, "the Grower's fingerprint did not move: admission is severed from the wrapper"


def test_grower_tick_honours_instance_patch():
    g = _grower(9000)
    stream = SyntheticPerceptStream(seed=9000)
    for _ in range(40):
        g.observe(*stream.next())
    g.percept.engine.tick = lambda: None  # the growth_off arm, patched AFTER construction
    for _ in range(50):
        g.tick()
    assert g.percept.engine.ticks == 0 and g.percept.engine.grown_units == 0


def test_grower_observe_honours_instance_patch():
    g = _grower(9000)
    seen = []
    g.percept.engine.observe = lambda f, c: seen.append(c)
    g.observe([0.0], 3)
    assert seen == [3]


def _brain():
    from snn_data_lake.engine.brain import make_brain

    b = make_brain(seed=0, persist=False)
    if b.neuro is None:
        pytest.skip("neurogenesis tier absent (torch)")
    return b


def test_brain_neuro_is_the_grower_engine():
    torch.set_num_threads(1)
    with throwaway_home():
        b = _brain()
        try:
            assert b.neuro is b.grower.percept.engine
            b.neuro.seed = 1
            assert b.grower.percept.engine.seed == 1
        finally:
            b.close()


def test_brain_without_torch_has_no_grower(monkeypatch):
    from snn_data_lake.engine.brain import Brain, make_brain

    monkeypatch.setattr(Brain, "_make_neuro", lambda self, seed, device: None)
    with throwaway_home():
        b = make_brain(seed=0, persist=False)
        try:
            assert b.neuro is None and b.grower is None
            b.tick()
        finally:
            b.close()


def test_neuro_property_is_none_before_grower_is_bound():
    from snn_data_lake.engine.brain import Brain

    assert Brain.neuro.fget(types.SimpleNamespace()) is None


@pytest.mark.slow
def test_brain_tick_drives_the_grower(monkeypatch):
    torch.set_num_threads(1)
    calls = {"observe": 0, "tick": 0}
    real_o, real_t = Grower.observe, Grower.tick

    def observe(self, *a, **k):
        calls["observe"] += 1
        return real_o(self, *a, **k)

    def tick(self, *a, **k):
        calls["tick"] += 1
        return real_t(self, *a, **k)

    monkeypatch.setattr(Grower, "observe", observe)
    monkeypatch.setattr(Grower, "tick", tick)
    with throwaway_home():
        b = _brain()
        try:
            for _ in range(300):
                b.tick()
            assert calls["observe"] > 0 and calls["tick"] > 0
            grew = b.state()["grown_units"]
        finally:
            b.close()
    # the growth_off control, expressed on the Grower: a neutered Grower.tick grows nothing
    monkeypatch.setattr(Grower, "tick", lambda self, *a, **k: None)
    with throwaway_home():
        b = _brain()
        try:
            for _ in range(300):
                b.tick()
            assert grew > 0 and b.state()["grown_units"] == 0
        finally:
            b.close()
