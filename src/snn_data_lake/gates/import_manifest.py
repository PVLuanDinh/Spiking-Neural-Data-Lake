"""
import_manifest -- the CROSS-TIER canary. Policy 3, the half no other gate covers.

THE DEFECT THIS EXISTS FOR. The governed tiers (cortex/, thalamus/, substrate/, brainstem/, ...) reach
into the UNGOVERNED tiers (reasoning/, training/) through LAZY imports that sit inside bare
`except Exception:` swallows.

Those imports come in TWO SHAPES and until 2026-08-05 this gate could only see one. The in-package
shape is prefixed (`snn_data_lake.reasoning.schema_induction`; the example here was `rose_language`
until its 2026-08-12 promotion took it out of the manifest). The ROOT shape is a bare top-level name,
because the root tier is not inside the package at all. `UNGOVERNED_ROOT` below is that second shape.

**HISTORICAL, and the reason the ROOT shape exists at all.** It was added 2026-08-05 because
`engine/brain.py::Brain.__init__` built its perception tier from THREE bare-root imports --
`training.eprop_nmnist`, `training.surrogate_snn`, `training.eprop_shd` -- every one invisible to
the one gate built for exactly that failure. All three sat in the body of ONE `try` under a single
`except Exception` with no `as name`, and one shared handler is the worse arrangement, not the
milder one: breaking the vision import aborted the whole block and took the AUDIO tier with it, in
silence.

**NONE OF THAT IS STILL TRUE, and the tuple below is now empty.** `eprop_nmnist` went in-package at
the 2026-08-12 PROMOTE lane; `surrogate_snn` was RETIRED and `eprop_shd` PROMOTED at specs/013
(2026-08-13), which also SPLIT that one `try` so vision and audio now carry their own handlers and
fail independently. Read the paragraph above as the record of a defect that has been fixed, not as a
description of the tree. Deliberately no interior line cites: this very block once quoted a `try`
span (`:557-643`) that insertions above it had rotted, which is the failure the paragraph below
names -- and it rotted a SECOND time across specs/013, caught only by that lane's pre-push review.
Name the enclosing SYMBOL and let `ast` find it.

RE-COUNTED 2026-08-04, WITH THE DEFINITION STATED, because the figure here was unreproducible. This
said "`engine/brain.py` alone holds 67 such swallows" and a paragraph below said "nine swallows" --
two numbers for one quantity, neither saying what it counted. POLICIES.md records the same figure
being wrong and re-derived once already. Counted by `ast`: a handler is a SWALLOW when it is
`except Exception:` with no `as name`; it is IMPORT-WRAPPING when its `try` BODY contains an
`Import`/`ImportFrom` node. On this tree: `engine/brain.py` holds **116** swallows, **44** of them
import-wrapping; across the governed tier, **166** swallows and **58** import-wrapping.

The DENOMINATOR needs the same treatment the numerator just got, and did not get it: this said
"across the 223 governed-tier files" and 223 is not reproducible by any definition tried. Re-derived
2026-08-05, both readings stated because they differ: `dormancy_gate.BRAIN_MODULES` (REGIONS +
TORCH_TIER) is **205** modules, all 205 resolving to a file on disk; every `.py` in the directories
those modules live in, `__init__.py` included, is **220**. Both give the SAME 166 / 58, because the
15 `__init__` files hold no swallows -- which is why an unreproducible denominator survived beside
two exact numerators. Re-derive rather than inherit; the definition above is the whole instrument.

Delete or break one of those targets and:

  run_selfchecks    green -- the module is simply no longer in the list
  pytest            green -- pyproject omits */reasoning/* and */training/* from the coverage denominator
  ruff              green -- pyproject extend-excludes both directories
  dormancy_gate     green -- BRAIN_MODULES is built from REGIONS + TORCH_TIER, and neither contains them
  replication_guard green -- it only matches three exact class names

...while the brain silently loses the faculty. `Brain.__init__` sets the attribute to None, every tick
after that runs without it, and a static reader still credits the faculty as wired. Three of the
targets (`reasoning.godel_machine` and `reasoning.self_improve`, both from `infra/self_mod_harness`,
plus `reasoning.impact_analysis` from `infra/brain_native_selfbuild`) ARE Policy 0's
self-building-code avenue, so the whole avenue can be deleted with every gate green. (THREE were the
perception tier via `UNGOVERNED_ROOT` until specs/013 on 2026-08-13 promoted or retired all of them;
that tuple is empty now and the perception tier no longer appears in this manifest at all.)
(A fourth named here until 2026-08-12, `rose_language` the
language faculty, left the manifest when its promotion made the brain.py reach governed->governed.)
(This said "Two of the targets (`self_build_loop`, `self_mod_harness`)" until 2026-08-05 and named the
wrong side of the edge: both are governed IMPORTERS -- `self_build_loop` was promoted into
`basal_ganglia/` and is not a target at all, and `self_mod_harness` is the substrate module doing the
importing. Re-derived by reading this gate's own printed output rather than inherited.)

WHAT THIS ASSERTS. Every ungoverned module that a governed module imports must still be IMPORTABLE.
That is deliberately the weaker of the two claims available -- it proves the target exists and loads,
NOT that its output changes behaviour. Charge is Policy 3's second tier and is proven per faculty by
the runtime neuter-A/B (`tools/charge_probe.py`), not here. Import-ability is exactly the property
those swallows destroy silently, and it is the property a deletion breaks, so it is the one worth a
gate. ("the nine swallows" stood here against "67" four paragraphs up -- the second of the two
irreconcilable counts the re-derivation above replaces.)

The manifest is DERIVED by AST walk, never hand-maintained -- the lesson from
dormancy_gate._external_roots(): a hand-written list cannot see a wire nobody wrote down.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.gates.import_manifest
"""

import ast
import importlib
import os
import subprocess
import sys
import tempfile
import types
from pathlib import Path

from snn_data_lake.gates import ast_cache, rust_facts

# The tiers Policy 3 mechanizes (REGIONS keys + the top-level modules). A module here is covered by
# brain_atlas parity, the dormancy gate, ruff and the coverage denominator.
GOVERNED = (
    "substrate",
    "brainstem",
    "plasticity",
    "lakehouse",
    "gates",  # G8 S1a (evidence g8-reorganization.md 2.5 item 6, F15): the package it creates
    "instruments",  # G8 M2: the package created by the instrument move
    "sensorimotor",  # G8 M3: the package created by the sensorimotor move
    "infra",  # G8 M4: the package created by the infrastructure move
    "growth",  # G8 M5: the package created by the growth move
    "reservoir",  # G8 M6: the package created by the reservoir move
    "readout",  # G8 M7: the package created by the readout move
    "sleep",  # G8 M8: the package created by the sleep move
    "engine",  # G8 M10: the package created by the engine move
    "faculties",  # G8 M11a: the package created by the faculties move
)

# The tiers no gate covers. A governed -> ungoverned edge is what this module protects.
# IN-PACKAGE shape: matched as the prefix `snn_data_lake.<u>`.
UNGOVERNED = ("reasoning", "training")

# ROOT shape: tiers that live OUTSIDE the package, so a governed module names them by their BARE
# top-level name and the prefixed test above can never match. ADDED 2026-08-05 because
# `engine/brain.py` built its perception tier from three such imports -- `training.eprop_nmnist`,
# `training.surrogate_snn`, `training.eprop_shd` -- all invisible to the one gate built for exactly
# that failure. Widening the scan is what made them visible; it did NOT make brain.py's own import
# CWD-proof (see broken()).
#
# ALL THREE ARE NOW GONE, and the tuple is empty as of specs/013 C3 (2026-08-13): eprop_nmnist went
# in-package at the 2026-08-12 PROMOTE lane, surrogate_snn was RETIRED at C1, eprop_shd was promoted
# at C3. The shape is kept, with its zero case pre-authorised at the `unmatched` assert, because the
# NEXT bare-root import is the one it exists to catch -- add a name here the day one is measured.
#
# Line cites in this block are deliberately coarse: the 2026-08-12 review pass caught this very
# comment quoting a `try` span (:557-643) that insertions above it had rotted -- exactly the failure
# :18 names -- so it no longer pins interior line numbers it cannot keep current.
UNGOVERNED_ROOT = ()
# EMPTIED 2026-08-13 (specs/013 C3): `training.eprop_shd` was the LAST bare-root import from the
# governed tier, and it became in-package (`snn_data_lake.sensorimotor.eprop_shd`) at that commit. The
# empty tuple is the pre-authorised terminal state -- see the note at the `unmatched` assert below,
# which says in so many words that removing the name is the correct edit once `training/` is
# promoted INTO the package, and must not leave an assert that can never again be satisfied.
#
# HONEST LIMIT, because the name invites over-reading: this records "no AST-VISIBLE root-shape
# imports", NOT "no governed -> training/ edges". A surviving invisible one, measured at specs/013:
# `reasoning/eprop_lm_serve.py` does `sys.path.insert` on <root>/training and then
# `import eprop_lm as trainer` -- a bare-NAME import that `_targets()` cannot see by construction.

# The blind spots of reading `_native` users through native_refs (rust_facts.python_native_refs), ONE
# constant (P2): printed beside this gate's verdict and beside tools/p6_gate.py's (b4p P4).
NATIVE_REF_BLIND_SPOTS = (
    "dynamic getattr(_native, name)",
    "names re-exported through a non-governed module",
)

_PKG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# <repo>, the parent of `src/`. Pure path arithmetic evaluated at import -- no side effect (nothing is
# inserted on sys.path here; see broken(), which scopes and undoes that itself).
_ROOT_DIR = os.path.dirname(os.path.dirname(_PKG_DIR))

# THE GAP7 DIRECTION RULE (DESIGN-GAP7-IMPORT-DIRECTION.md section 8, plan commit 1 of eleven,
# the GATE ONLY commit). P4d: an instrument measures the engine, so engine code may never import
# its own measuring code -- `snn_data_lake.instruments` or any submodule, IMPORT STATEMENTS
# only, module top or function-local. The reverse direction (an instrument importing engine
# code) is legal and used today (instruments/report_order_probe imports engine/report_channel and
# reads Brain.state on a scratch brain; Brain.state no longer imports it, GAP7 commit 3). Section 8 names these six
# packages: the four that hold today's sites plus substrate/ and gates/, because the rule's
# scope is "engine side", not the packages that happen to hold the current findings.
ENGINE_SIDE = ("engine", "growth", "readout", "reservoir", "substrate", "gates")

# The allow-list is DERIVED (direction_sites() reads the tree; this constant pins what its
# findings must equal), never hand-maintained -- dormancy_gate._external_roots(): a hand-written
# list cannot see a wire nobody wrote down, and an exactness rule cannot rubber-stamp. Values
# are STATEMENT COUNTS per pair. Reconciled with the design's section-1 table at BIRTH (commit 1):
# 25 statements, 6 files, 14 pairs, 10 instruments modules. COMMIT 2 (2026-11-19) retired the
# growth.feed_readout -> instruments.paired_contrast pair; COMMIT 3 (2026-11-19) retired engine.brain ->
# instruments.report_order_probe; COMMIT 4 retired the two staged_sleep_bout pairs; COMMIT 10 retired reservoir.criticality_regulator -> neuronal_avalanches (inventory 20/3/9/6); COMMIT 5 (2026-11-23, D-632) retired growth.growth_loop (1) and readout.posed_problem (3) -> instruments.inseparable_mapping (inventory 16/3/7/5); COMMIT 6 (2026-11-24, D-654) retired engine.brain (1), growth.growth_loop (1 + 5) and readout.posed_problem (3) -> instruments.taught_problems / instruments.taught_campaign (inventory 6/2/3/3).
# FIX ROUND 1: the round-1 RUN still red (NEW + STALE + COUNT
# together) because the scanner read `from ...instruments import x` as the BARE package; it now
# resolves the imported NAME as the submodule, and this table holds UNCHANGED -- the defect was
# in the instrument, not in the inventory. It is exact BOTH ways: a NEW pair reds, a STALE
# entry reds, a COUNT drift reds -- the list may only SHRINK, one retirement per plan commit
# (2-10), and it is asserted empty green at commit 11 (section 3's reachability claim). No
# floor, by design: the empty allow-list is the plan's REACHED target, not a collapse.
ENGINE_INSTRUMENTS_ALLOWLIST = {
    # engine/ -- clean since commit 6 (engine/brain.py was the last site) UNTIL the 2026-12-03 landing:
    # D14 (origin/main, PR #11) added `from instruments.g5_readout_cells import PD_POOL_CONFIG` to
    # engine/brain.py (make_reservoir) on a tree where this gate did not exist. The landing merge
    # GROWS this list by that one pair, against "the list may only shrink": disclosed, not hidden.
    # It retires with commit 8 (g5_readout_cells -> readout), like the posed_problem pairs below.
    ("engine.brain", "instruments.g5_readout_cells"): 1,  # D14; commit 8: -> readout
    # growth/growth_loop.py -- 2 statements, all function-local
    ("growth.growth_loop", "instruments.joint_mask_search"): 2,  # commit 9: the retention cut
    # growth/grower.py -- 1 statement, function-local (one-grower T5, 2026-12-05, PR 23 e0478c56):
    # commit_percept journals its prune through G6's own transaction (prepare / write_prepared /
    # write_commit) instead of a second writer of those rows. The list GROWS by this pair, against
    # "the list may only shrink": disclosed 2026-12-05 (found by the stack owner on lineages carrying
    # PR 23; precedent: the D14 row above). It retires with commit 9, when the mask transaction's
    # write half and joint_mask_search.mask_digest move governed-side together.
    ("growth.grower", "instruments.sleep_mask_apply"): 1,  # commit 9: with the retention cut
    # growth/feed_readout.py -- 2 statements, both function-local, both `PD_POOL_CONFIG` (the pool
    # config constant D14 reads in engine/brain.py above). The list GROWS by this pair, against "the
    # list may only shrink": disclosed 2026-12-15, landing batch PR 89 (found by this gate on the
    # landing head 30725d8af; precedent: the D14, grower and posed_problem rows). Added on the PR 31
    # lineage, none on main: 147e2003f (pool_arm, rung 5a's BORN_LARGE arm) and 647ed3bb7
    # (posed_read_conditions, the posed read's T_in). Not moved here: growth/ code is pinned on this
    # head by an oracle measurement, so only this declaration changes. It retires with commit 8
    # (g5_readout_cells -> readout), like the D14 and posed_problem pairs; a count drift either way
    # reds (tests/test_import_manifest_posed_counts.py).
    ("growth.feed_readout", "instruments.g5_readout_cells"): 2,  # commit 8: -> readout
    # readout/posed_problem.py -- 8 statements (7 until 2026-12-17, +1, +1 and -1 below), all function-local.
    # The list GROWS by 3 (then +1 on 2026-12-17), against
    # "the list may only shrink": disclosed 2026-12-11 (found by `policy_manifest --certify` on PR 23
    # c54243ddb; precedent: the D14 and grower rows above). Added on the PR 18/23 lineage, none on
    # main: carrier binding item 2 (da17959f, _behaviour_digest: g5_part_d_cells + g5_readout_cells,
    # the probe twin) and unit-to-answer piece 1 (7a951ce3, PosedActor._effect_read_teach:
    # g5_readout_cells). All retire with commit 8 (g5_* -> readout). A+B confirmed 2026-12-11: counts
    # exact (3, 4), a drift either way reds (tests/test_import_manifest_posed_counts.py). Dated
    # fallback: if commit 8 has not landed by 2026-12-31, the owner below removes both entries (by
    # moving the imports) or renews them by a dated line with A+B. Owner: PR 23's owner (thread
    # "Build the G3 growth runners"). The date is this comment's, not enforced by code.
    # 2026-12-15, PR 93 (T131 posed E.S1 reader, UNCERTIFIED; lenses C+D read 15c889d60, disclosed
    # like the 3 above): +1, _reader_learner (the one learner factory for the incumbent and the event
    # codes). It cannot take `cells` from its callers: the pinned counted drivers (order-code-k4-1215
    # exp4) call it as (labels, seed, code). Retires with commit 8; the 2026-12-31 fallback above now
    # covers 4 imports of this pair, not 3.
    # 2026-12-17 (PR 102, G3 N37 reader-rate helpers reader_default_lr / bound_m_r): +1 statement,
    # 3 -> 4, through the one helper _pd_reader_learner (both helpers share it). Same retire (commit
    # 8) and the same 2026-12-31 fallback and owner as above. Lens A+B 2026-12-17: re-pin
    # confirmed (minimal change; the other two sites stay, line 364 is the pinned behaviour probe).
    # 2026-12-22 (landing batch 4, both lines above): 5 statements, measured on the merged tree.
    # 2026-12-23 (landing batch 6): _pd_reader_learner folded into _reader_learner (code None): 4.
    # RENEWED ONCE, 2026-12-23, to 2027-01-31 (reviewers A and B): the four rows that retire with commit 8
    # (engine.brain 1, growth.feed_readout 2, the two readout.posed_problem rows below 4 and 4). This replaces
    # the 2026-12-31 fallback above. Counts may only fall. No second renewal: after 2027-01-31
    # tests/test_import_manifest_posed_counts.py reds while any of the four remains.
    # Owner: the thread "Build the G3 growth runners". Closing step (commit 8): one PR of its own, on main after
    # landing batch 6, and not while G6's counted read or the growth run is under way
    # (if either is still running on 2027-01-24, the PR lands anyway: each reads its own pinned commit, never main).
    # It moves only the parts these rows use (PD_H, LABEL_ARMS, PD_MODES, _learner, _Drive without the branch that
    # imports presized_expansion, which stays in the g5 module, PD_OUTCOME, PD_POOL_MODES, PD_POOL_CONFIG,
    # BrainProducer, pool_features) into one readout/ module that imports nothing from instruments/. The g5_*
    # modules re-export the same objects, the new module joins posed_problem._source_receipt, and the
    # behaviour digest is equal before and after.
    ("readout.posed_problem", "instruments.g5_part_d_cells"): 4,  # commit 8: -> readout
    ("readout.posed_problem", "instruments.g5_readout_cells"): 4,  # commit 8: -> readout
    # substrate/learner_events.py -- 1 statement, function-local, inside the module __getattr__:
    # Ruling 33 / D21 re-exports G6's ONE `check_applied_mask` (never copied) and resolves it on first
    # use so this stdlib-only module does not import sleep_mask_apply's torch chain. The list GROWS by
    # this pair, against "the list may only shrink": disclosed 2026-12-17, combined engine landing
    # (PR 116 G6 harness, merge 297af00df; found by `policy_manifest --certify` on the PC battery
    # engine-combined-1217, e555de9be). It retires with commit 9, when the mask transaction moves
    # governed-side (as the growth.grower -> sleep_mask_apply row above).
    ("substrate.learner_events", "instruments.sleep_mask_apply"): 1,  # commit 9
}


def _targets(tree):
    """Every ungoverned module named by an import in one parsed file -- BOTH shapes: the in-package
    `snn_data_lake.<UNGOVERNED>...` prefix and a bare `<UNGOVERNED_ROOT>[.sub]` root name.
    Covers `import a.b`, `from a.b import c`, and the LAZY/GUARDED forms (an import nested inside a
    function or a try block is an ordinary ast.Import node -- ast.walk sees it either way, which is
    the entire point).

    The root test is `m == r or m.startswith(f"{r}.")`, deliberately NOT `m.startswith(r)`: the loose
    form would also claim a third-party `trainingkit`, which is a gate reporting on a module nobody
    in this tree imports."""
    for n in ast.walk(tree):
        names = []
        if isinstance(n, ast.ImportFrom) and n.module:
            names = [n.module]
        elif isinstance(n, ast.Import):
            names = [a.name for a in n.names]
        for m in names:
            if any(m.startswith(f"snn_data_lake.{u}") for u in UNGOVERNED) or any(
                m == r or m.startswith(f"{r}.") for r in UNGOVERNED_ROOT
            ):
                yield m, n.lineno


def manifest():
    """{ungoverned module -> sorted ['region/file.py:lineno', ...]} for every governed importer."""
    out = {}
    for region in GOVERNED:
        rdir = os.path.join(_PKG_DIR, region)
        if not os.path.isdir(rdir):
            continue  # a REGIONS key with no directory on disk (pons / olfactory) -- nothing to scan
        for dp, _dn, fn in os.walk(rdir):
            for f in fn:
                if not f.endswith(".py"):
                    continue
                p = os.path.join(dp, f)
                try:
                    tree = ast_cache.parse(open(p, encoding="utf-8").read())
                except (OSError, SyntaxError):
                    continue
                rel = os.path.relpath(p, _PKG_DIR).replace(os.sep, "/")
                for m, ln in _targets(tree):
                    out.setdefault(m, set()).add(f"{rel}:{ln}")
    return {m: sorted(s) for m, s in sorted(out.items())}


def _marked_imports(tree):
    """[(node, "function-local"|"module-top")] for every import in the tree, nested defs incl."""
    out = []

    def visit(node, in_fn):
        """Depth-first scan; any enclosing def (outer or nested) flips the mark to function-local."""
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            in_fn = True
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            out.append((node, "function-local" if in_fn else "module-top"))
        for child in ast.iter_child_nodes(node):
            visit(child, in_fn)

    visit(tree, False)
    return out


def _resolve_relative(module_parts, is_init, level, dotted):
    """Absolute dotted form of one relative-import statement; None when the level escapes root."""
    pkg_parts = module_parts if is_init else module_parts[:-1]
    if level - 1 >= len(pkg_parts):
        return None
    base = pkg_parts if level == 1 else pkg_parts[: len(pkg_parts) - (level - 1)]
    return ".".join(base + ([dotted] if dotted else []))


def _instruments_hit(candidate):
    """Short "instruments..." form when candidate reaches the package or a submodule, else None."""
    if not candidate:
        return None
    prefix = "snn_data_lake.instruments"
    if candidate == prefix or candidate.startswith(prefix + "."):
        return candidate[len("snn_data_lake.") :]
    return None


_INSTRUMENTS_PKG = "snn_data_lake.instruments"


def _direction_statements(module_parts, is_init, tree):
    """[(target, lineno, mark)] for one file's imports reaching snn_data_lake.instruments."""
    # EVERY spelling: `import snn_data_lake.instruments.x`, `from snn_data_lake.instruments.x
    # import y`, `from snn_data_lake.instruments import x`, `from snn_data_lake import
    # instruments`, `from ..instruments import x` (level 2 from a module inside a scanned
    # package, level 1 inside its __init__) and `from .. import instruments`, resolved the way
    # CPython resolves them.
    #
    # FIX ROUND 1 (2026-11-19): this used to end "a submodule candidate never needs its
    # imported names" -- wrong for the bare-package form. `from ...instruments import
    # taught_problems as tp` imports the SUBMODULE taught_problems; the imported NAME is the
    # module, the statement's module is only the package. The round-1 build collapsed all 13
    # such statements (5 in growth/growth_loop.py, 8 in readout/posed_problem.py) into two
    # phantom `-> instruments` pairs, while their true submodule entries went STALE and the
    # neighbours COUNT-red at the same time. The ONE representation, scanner and allow-list
    # and test alike: the pair's TARGET always names the imported module -- stated by the
    # statement (`from ...instruments.taught_problems import Problem`) or by its alias list
    # (`from ...instruments import taught_problems as tp`). The two package-naming forms
    # (`from snn_data_lake import instruments`, `import snn_data_lake.instruments`) keep the
    # package itself as the target: there the imported object IS the package.
    #
    # HONEST LIMIT, stated because the expansion is SYNTACTIC, never file-backed: a name the
    # instruments package re-exports from its __init__ (a plain function, not a submodule) is
    # still recorded as `instruments.<name>`. No such statement exists on this tree -- the
    # allow-list reconciles exactly -- and such an edge reds NEW either way; only its target
    # string names the re-export rather than a real module.
    out = []
    for node, mark in _marked_imports(tree):
        if isinstance(node, ast.Import):
            candidates = [a.name for a in node.names]
        elif not node.module:
            candidates = [
                _resolve_relative(module_parts, is_init, node.level, a.name) for a in node.names
            ]
        elif node.level == 0 and node.module == "snn_data_lake":
            candidates = ["snn_data_lake"] + [f"snn_data_lake.{a.name}" for a in node.names]
        else:
            if node.level == 0:
                base = node.module
            else:
                base = _resolve_relative(module_parts, is_init, node.level, node.module)
            if base == _INSTRUMENTS_PKG:
                candidates = [f"{_INSTRUMENTS_PKG}.{a.name}" for a in node.names]
            else:
                candidates = [base] if base else []
        for c in candidates:
            target = _instruments_hit(c)
            if target is not None:
                out.append((target, node.lineno, mark))
    return out


def _direction_files(root, region):
    """[(relpath, parsed tree)] for every readable .py in one engine-side region, walk sorted."""
    rdir = root / region
    out = []
    if not rdir.is_dir():
        return out
    for dp, dn, fn in os.walk(rdir):
        dn.sort()
        for f in sorted(fn):
            if not f.endswith(".py"):
                continue
            p = os.path.join(dp, f)
            try:
                tree = ast.parse(open(p, encoding="utf-8").read())
            except (OSError, SyntaxError):
                continue
            out.append((os.path.relpath(p, root).replace(os.sep, "/"), tree))
    return out


def direction_sites(pkg=None):
    """{(importer, target): [site strings]} for every ENGINE_SIDE import of instruments modules."""
    # An AST walk, NOT a module-top scan: the real sites' own shape -- brain.py's three reaches
    # are lazy function-local imports -- is exactly what a module-top-only scan misses. A site
    # string is "region/file.py:LINE(function-local|module-top)". `pkg` is the snn_data_lake
    # directory to scan (the tests plug a planted one); None scans the real tree. Strings,
    # comments and subprocess by-name mentions (posed_problem._source_receipt's keys) are NOT
    # imports and stay excluded by design -- section 8's own scope line; c2d owns them at move
    # time, because a wider "mentions" rule false-positives on prose.
    root = Path(_PKG_DIR) if pkg is None else Path(pkg)
    sites = {}
    for region in ENGINE_SIDE:
        for rel, tree in _direction_files(root, region):
            stem = rel[: -len(".py")]
            is_init = stem.endswith("/__init__")
            parts = ["snn_data_lake"] + (stem[: -len("/__init__")] if is_init else stem).split("/")
            importer = ".".join(parts[1:])
            for target, lineno, mark in _direction_statements(parts, is_init, tree):
                sites.setdefault((importer, target), []).append(f"{rel}:{lineno}({mark})")
    return {pair: sorted(stmts) for pair, stmts in sorted(sites.items())}


def direction_reds(sites, allow=None):
    """NEW/STALE/COUNT red strings; [] only when findings and allow-list agree exactly."""
    # The exactness the rule owes: a site with no entry is NEW (an undeclared edge appeared --
    # the direction violation, named with every statement backing it), an entry with no site
    # is STALE (a retirement must delete its entry), a count drift is COUNT in either
    # direction -- so the list may only SHRINK, never reseed or grow.
    allow = ENGINE_INSTRUMENTS_ALLOWLIST if allow is None else allow
    reds = []
    for pair in sorted(set(sites) - set(allow)):
        reds.append(f"NEW {pair[0]} -> {pair[1]} at " + ", ".join(sites[pair]))
    for pair in sorted(set(allow) - set(sites)):
        reds.append(f"STALE {pair[0]} -> {pair[1]}: allow-listed, but no statement on the tree")
    for pair in sorted(set(sites) & set(allow)):
        if len(sites[pair]) != allow[pair]:
            reds.append(
                f"COUNT {pair[0]} -> {pair[1]}: {len(sites[pair])} statement(s) on the tree, "
                f"the allow-list pins {allow[pair]}"
            )
    return reds


def native_refs(src=None):
    """{governed python module -> `_native` names it uses}: rust_facts' reader (every import spelling,
    `from snn_data_lake import _native` included) restricted to the GOVERNED tiers."""
    refs = rust_facts.python_native_refs(Path(_PKG_DIR).parent if src is None else Path(src))
    return {
        m: names
        for m, names in refs.items()
        if m.split(".")[0] == "snn_data_lake" and m.split(".")[1:2] and m.split(".")[1] in GOVERNED
    }


def native_findings(refs, root=rust_facts.ROOT, importer=importlib.import_module):
    """(native/ status, {key: message}) for the Rust half. E1 (static, no build): a referenced name
    that is not a `pyo3_exports` entry -> BROKEN-STATIC. E2 (runtime): the extension must import and
    carry every name E1 passed -> BROKEN; refs with native/ ABSENT -> BROKEN. A name E1 broke is not
    re-reported by E2. Unreadable Rust is a red (`native/`), never a skip. ONE function: `broken()`,
    `main()` and the tests all come here."""
    name = rust_facts.NATIVE_MODULE
    try:
        files = rust_facts.rust_files(root)
        nf = rust_facts.facts(
            files
        )  # rsfacts is built from the real tree; `root` only picks the .rs
        status = (
            f"native/ PRESENT ({len(files)} .rs files)" if files else "native/ ABSENT (0 .rs files)"
        )
    except rust_facts.RustFactsUnavailable as e:
        return "native/ UNREADABLE", {"native/": f"BROKEN: unparseable/unavailable Rust: {e}"}
    if not refs:
        return status, {}
    bad = {}
    users = {}
    for mod, names in sorted(refs.items()):
        for n in names:
            users.setdefault(n, []).append(mod)
    if not nf:
        return status, {name: f"BROKEN: {sorted(refs)} reference {name} but native/ is ABSENT"}
    exports = rust_facts.pyo3_exports(nf)
    checkable = {n for n in users if n not in ("<module>", "*")}
    for n in sorted(checkable - set(exports)):
        bad[f"{name}:{n}"] = f"BROKEN-STATIC: {n} is not a PyO3 export ({', '.join(users[n])})"
    if not set(users) - {n for n in checkable if n not in exports}:
        return status, bad
    try:
        ext = importer(name)
    except Exception as e:  # noqa: BLE001 -- REPORT it, callers don't
        bad[name] = f"BROKEN: {type(e).__name__}: {e}"
        return status, bad
    for n in sorted(checkable & set(exports)):
        if not hasattr(ext, n):
            bad[f"{name}:{n}"] = (
                f"BROKEN: built extension has no attribute {n} ({', '.join(users[n])})"
            )
    return status, bad


_RS_ADD = "#[pyfunction]\nfn add(a: i64) -> i64 { a }\n"
_RS_LIF = "#[pyfunction]\nfn lif_step(v: f64) -> f64 { v }\n"


def _native_reds():
    """CONSTRUCT AND RUN the Rust half's reds through `native_findings`: governed `from snn_data_lake._native
    import lif_step` against a crate exporting only `add` fires E1 exactly once; the twin that exports
    it is clean. Returns the list of reds that did not behave."""
    bad = []
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        for rel, text in {
            "src/snn_data_lake/__init__.py": "",
            "src/snn_data_lake/engine/__init__.py": "",
            "src/snn_data_lake/engine/brain.py": "from snn_data_lake._native import lif_step\n",
        }.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(text, encoding="utf-8")
        (root / "native/sndl-python/src").mkdir(parents=True)
        lib = root / "native/sndl-python/src/lib.rs"
        subprocess.run(["git", "-C", d, "init", "-q"], check=True)
        stub = lambda _n: types.SimpleNamespace(add=1, lif_step=1)  # noqa: E731
        for arm, fns, want in (("RED", _RS_ADD, 1), ("GREEN", _RS_ADD + _RS_LIF, 0)):
            exports = "".join(
                f"    #[pymodule_export]\n    use super::{n};\n"
                for n in ("add", "lif_step")
                if f"fn {n}(" in fns
            )
            lib.write_text(f"{fns}#[pymodule]\nmod _native {{\n{exports}}}\n", encoding="utf-8")
            _, found = native_findings(native_refs(root / "src"), root, importer=stub)
            if len(found) != want:
                bad.append(f"{arm} arm: expected {want} finding(s), got {sorted(found)}")
            if want:  # RED only: E1 breaks every name, so the default-refs path never imports
                implicit = sorted(broken({}, root=root))
                if implicit != ["snn_data_lake._native:lif_step"]:
                    bad.append(
                        f"default native=None arm: expected the lif_step red, got {implicit}"
                    )
    return bad


# The GAP7 planted reds (design section 7.1): the LAZY, function-local shape -- the real
# engine/brain.py and readout/interaction_learning.py spelling -- the MODULE-TOP shape and the
# RELATIVE shape, against their green controls (below).
_DIR_LAZY = (
    "def hydrate(event):\n"
    "    from snn_data_lake.instruments.phantom_probe import decode_bout\n"
    "    return decode_bout(event)\n"
)
_DIR_TOP = "from snn_data_lake.instruments.phantom_probe import decode_bout\n"
_DIR_RELATIVE = "from ..instruments.phantom_probe import decode_bout\n"
# FIX ROUND 1: the BARE-PACKAGE spelling. `from snn_data_lake.instruments import x` imports
# the submodule x, and the round-1 scanner pinned the bare package instead (13 real statements
# collapsed into two phantom `-> instruments` pairs). Planted so the self-check REDS if the
# name expansion ever regresses.
_DIR_BARE = "from snn_data_lake.instruments import phantom_named as pn\n"
# The GREEN arms, none of them the method itself: the planted twin with the instruments import
# REMOVED (the design's own control), an engine-side import of a governed NON-instruments
# module, a STRING-only path mention (posed_problem._source_receipt's shape, excluded by
# design) and the LEGAL direction -- an instruments module importing engine code.
_DIR_CLEAN = "def hydrate(event):\n    return event\n"
_DIR_ENGINE_ONLY = "from snn_data_lake.reservoir.kernel_state import a_state\n"
_DIR_STRING = 'PROBE_PATH = "snn_data_lake.instruments.phantom_probe"\n'
_DIR_REVERSE = "import snn_data_lake.engine.report_channel\n"


def _direction_selfcheck():
    """Planted direction reds, markers, green control, exactness arms; [] iff the whole rule."""
    bad = []
    with tempfile.TemporaryDirectory() as d:
        pkg = Path(d) / "snn_data_lake"
        for rel, text in {
            "engine/planted_probe.py": _DIR_LAZY,
            "growth/planted_top.py": _DIR_TOP,
            "reservoir/planted_relative.py": _DIR_RELATIVE,
            "engine/planted_bare.py": _DIR_BARE,
            "engine/planted_clean.py": _DIR_CLEAN,
            "engine/planted_engine_only.py": _DIR_ENGINE_ONLY,
            "engine/planted_strings.py": _DIR_STRING,
            "instruments/planted_reader.py": _DIR_REVERSE,
        }.items():
            target = pkg / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        sites = direction_sites(pkg)
        expected = {
            ("engine.planted_probe", "instruments.phantom_probe"): [
                "engine/planted_probe.py:2(function-local)"
            ],
            ("growth.planted_top", "instruments.phantom_probe"): [
                "growth/planted_top.py:1(module-top)"
            ],
            ("reservoir.planted_relative", "instruments.phantom_probe"): [
                "reservoir/planted_relative.py:1(module-top)"
            ],
            ("engine.planted_bare", "instruments.phantom_named"): [
                "engine/planted_bare.py:1(module-top)"
            ],
        }
        if sites != expected:
            bad.append(f"planted reds/greens: found {sites}, pinned {expected}")
        new_reds = direction_reds(sites, {})
        if len(new_reds) != 4 or not all(r.startswith("NEW") for r in new_reds):
            bad.append(f"four planted NEW reds expected: {new_reds}")
        exact = {k: len(v) for k, v in sites.items()}
        exact_reds = direction_reds(sites, exact)
        if exact_reds:
            bad.append(f"an exact allow-list must be green: {exact_reds}")
        stale = {**exact, ("engine.phantom", "instruments.phantom_probe"): 1}
        stale_reds = direction_reds(sites, stale)
        if len(stale_reds) != 1 or not stale_reds[0].startswith("STALE engine.phantom"):
            bad.append(f"the STALE arm did not fire: {stale_reds}")
        drifted = dict(exact)
        pair = min(exact)
        drifted[pair] += 1
        drift_reds = direction_reds(sites, drifted)
        if len(drift_reds) != 1 or not drift_reds[0].startswith(f"COUNT {pair[0]}"):
            bad.append(f"the COUNT arm did not fire: {drift_reds}")
    return bad


def broken(man=None, native=None, root=rust_facts.ROOT):
    """The manifest entries that do NOT import. `native=None` computes the governed `_native` refs from
    `root`/src itself; pass `{}` to skip the Rust half. Each is a silent faculty loss on the live brain.
    A real import, not importlib.util.find_spec: find_spec would catch a DELETED target but not a
    BROKEN one, and the swallows hide both identically.

    COST OF THE ROOT TIER, MEASURED so it is not discovered as a mystery slowdown. All three
    `training.*` modules `import torch` at module scope, which the 11 `reasoning.*` targets did not
    pull in: measured by calling this function with the manifest filtered both ways in one process,
    `'torch' in sys.modules` is False after the 11 `reasoning.*` targets and True after all 14.
    RE-MEASURED 2026-08-05 and the previous figure here (`1.83s -> 7.27s`) did NOT reproduce -- it
    also never said WHICH span it timed, which is why it could not be checked. Both spans, stated so
    the next reader re-derives rather than inherits; fair alternating A/B, 4 runs each, same
    interpreter and invocation, median of the middle two, WARM filesystem cache:
      this function alone, 11 targets -> 14:  0.17s -> 1.40s
      whole-process `python -m ...`, 11 -> 14: 1.03s -> 2.60s
    Cache state moves these (a cold first torch import is several times either figure), so the
    durable reading is the RATIO and the sign, not the seconds. That is torch's import, paid once
    per process. It is NOT worth avoiding with
    find_spec -- proving these modules LOAD is the entire assertion, and find_spec would green a
    module whose body raises, which is a constructed and RUN red for this gate (a `training/` whose
    `eprop_nmnist.py` raises at import is caught here as `RuntimeError`, and find_spec would miss
    it). Green under NORD_TORCH=0
    as well, because that is a runtime off-switch, not an uninstall: torch is an unconditional core
    dependency, so if it is ever absent these three targets correctly report BROKEN.

    The ROOT tier is resolved against `_ROOT_DIR`, never against the CWD. MEASURED 2026-08-05 with
    `PYTHONPATH=src` (on `training.eprop_nmnist`, then still root-tier; `training.eprop_shd` carries
    the same shape today): the root module imports when the process starts in the repo root
    (`python -m` puts the CWD at sys.path[0] -- printed 'D:\\AI-project\\spiking-neural-data-lake')
    and raises `ModuleNotFoundError: No module named 'training'` from any other directory. A
    CWD-resolved gate would therefore report the root-tier perception modules BROKEN whenever it ran from
    elsewhere: a red about the caller, not about the tree, and a gate whose colour depends on the CWD
    is not an instrument. The insert is function-scoped and undone in `finally` -- there is
    deliberately no module-scope sys.path mutation, because run_selfchecks runs part of the suite in
    one process.

    NOT COVERED -- and this was a real defect in a file this gate does not own, CLOSED 2026-08-13 by
    specs/013 and kept here because the shape recurs. A bare `from training....` import in
    `engine/brain.py::Brain.__init__` resolves only if the REPO ROOT is on
    sys.path, which `PYTHONPATH=src` alone does not put there -- it arrives as sys.path[0], set from
    the start directory at interpreter start. A brain whose process did not start in the repo root
    therefore dropped its whole perception tier into a shared `except Exception` and ticked on at the
    fallback tier. BOTH halves are gone now: specs/013 promoted the last such import in-package and
    SPLIT that handler, so vision and audio fail independently. What survives is the LESSON -- the
    next bare-root import re-creates it. MEASURED then, and the invocation form decides it, so do not
    generalise either way: under `-m` or `script.py` sys.path[0] is an ABSOLUTE path fixed at
    interpreter start, and a later `os.chdir` to the repo root does NOT repair the import (printed
    `sys.path unchanged by chdir: True`, then `ModuleNotFoundError: No module named 'training'`);
    under `python -c` sys.path[0] is `''`, which re-resolves against the CWD, so there the same chdir
    DOES repair it. This gate proves those modules EXIST AND LOAD; it does not prove brain.py can
    reach them from an arbitrary CWD, and it must not be read as if it did."""
    man = manifest() if man is None else man
    native = native_refs(Path(root) / "src") if native is None else native
    bad = native_findings(native, root)[1]
    added = _ROOT_DIR not in sys.path
    if added:
        sys.path.insert(0, _ROOT_DIR)
    try:
        for m in man:
            try:
                importlib.import_module(m)
            except Exception as e:  # noqa: BLE001 -- the point is to REPORT it, callers don't
                bad[m] = f"{type(e).__name__}: {e}"
    finally:
        if added:
            sys.path.remove(_ROOT_DIR)
    return bad


def main(argv=None):
    """Bare/--assert run the full tree check; --self-check runs the planted reds and exits 0."""
    # GAP7 plan commit 1 folds the direction rule into this module's EXISTING conventions:
    # bare == --assert (as the other gates state it), --self-check runs the gate's own
    # constructed reds on temp trees and exits 0 only when every planted red fired. The
    # runner invokes this module as `python -m snn_data_lake.gates.import_manifest` (no flags)
    # and isolates sys.argv for in-process runs, so argv=None reads sys.argv[1:] and sees [].
    argv = sys.argv[1:] if argv is None else list(argv)
    unknown = [f for f in argv if f not in ("--assert", "--self-check")]
    assert not unknown, f"unknown import_manifest flag(s): {unknown}"
    if "--self-check" in argv:
        red_bad = _native_reds()
        assert not red_bad, "Rust half self-check failed: " + "; ".join(red_bad)
        dir_bad = _direction_selfcheck()
        assert not dir_bad, "GAP7 direction self-check failed: " + "; ".join(dir_bad)
        print("self-check OK: every planted cross-tier and import-direction red fired")
        sys.exit(0)
    man = manifest()
    # A manifest that has gone empty means the scan broke, not that the coupling vanished -- a
    # constant where a computed value belongs is this project's recurring silent-degradation tell.
    assert man, "manifest is EMPTY -- the AST scan is broken, not the coupling"
    # COUNTED BEFORE IT WAS MADE TO ASSERT (the project rule: a widened gate is counted first, and a
    # rubber-stamp-sized list of failures would condemn the gate, not the tree). MEASURED 2026-08-05
    # on this tree: 14 targets / 15 call sites, of which 11/12 are `reasoning.*` (unchanged) and 3/3
    # are the newly visible root tier -- and 0 BROKEN. Three real modules, not an allowlist.
    # The floor is 13, not 14, and not the old 10:
    #   - 13 keeps exactly the one-target slack the previous 10-against-11 pair had, because
    #     promotion out of `reasoning/` into a governed region legitimately SHRINKS this manifest
    #     (P4c's stated target is zero `reasoning/`), and a floor with no slack turns every correct
    #     promotion into a red.
    #   - dropping the `UNGOVERNED_ROOT` tuple outright also trips this line today, because the
    #     count falls 14 -> 11 (constructed and RUN). But that is a COINCIDENCE of the current
    #     `reasoning.*` count, not a property: this floor is a collapse detector, and the assert
    #     below is what actually watches the root tier. Leaving the floor at 10 would have let a
    #     collapse recur silently.
    # Floor lowered 13 -> 12 on 2026-08-12: laminar_local_readout promoted to cortex/, so its
    # single manifest entry (the brain.py:1382 lazy reach) legitimately left the manifest --
    # exactly the shrink-by-promotion case the comment above licenses. The count floor and the
    # root-tier blindness detector are two separate lines (see below) precisely so this edit
    # cannot silently delete the detector.
    # Floor lowered 12 -> 11 on 2026-08-12 (#10 lane 4f): brain_adapters/executive_control
    # promoted+renamed to faculties/competence_executive, so its one target (the dlb lazy reach,
    # two call sites) legitimately left the manifest -- same shrink-by-promotion case, and the
    # floor keeps its one-target slack rather than parking on the new count of 12.
    # Floor lowered 11 -> 10 on 2026-08-12 (PROMOTE lane, nef_compute -> cortex/): its one
    # target (the nengo_bridge:471 function-level reach) legitimately left the manifest -- same
    # shrink-by-promotion case, one-target slack kept. Three more READY promotions in this lane
    # (vsa_structure_mapping, rose_language, eprop_nmnist) each remove one target; each lowers
    # this floor by one IN ITS OWN COMMIT, per the batch discipline the regenerated
    # promotion-plans.json records (a second removal without its lowering reds this line).
    # Floor lowered 10 -> 9 on 2026-08-12 (PROMOTE lane 2/4, vsa_structure_mapping -> cortex/):
    # its one target (the brain.py:924 lazy reach) left the manifest; same convention.
    # Floor lowered 9 -> 8 on 2026-08-12 (PROMOTE lane 3/4, rose_language -> cortex/): its one
    # target (the brain.py _rose_serve lazy reach; tools/ is not scanned) left the manifest.
    # Floor lowered 8 -> 7 on 2026-08-12 (PROMOTE lane 4/4, eprop_nmnist -> cortex/ TORCH_TIER):
    # its root-shape target (brain.py's perception-tier construction reach) became in-package.
    # The lane is complete; the next lowering belongs to whichever future promotion removes a
    # target, same convention.
    # Floor lowered 7 -> 6 on 2026-08-13 (specs/013 C1, surrogate_snn RETIRED): its root-shape
    # target (brain.py's surrogate-BPTT fallback branch) left the manifest because the branch and
    # the module were DELETED, not promoted -- the first lowering in this file licensed by a
    # retirement rather than a move. The removal lands in THIS commit; a floor lowered without its
    # removal is silencing a check, which is the one thing this line must never become.
    # Floor lowered 6 -> 5 on 2026-08-13 (specs/013 C3, eprop_shd -> cortex/): its root-shape
    # target became in-package, the same shrink-by-promotion case, one-target slack kept. This
    # removal empties UNGOVERNED_ROOT, so BOTH edits land in this commit -- lowering the floor
    # without the removal, or emptying the tuple without the floor, reds this file either way.
    assert len(man) >= 5, f"manifest collapsed to {len(man)} targets -- scan regression?"

    # ROOT-TIER COVERAGE, asserted STRUCTURALLY so that no COUNT arbitrates it. The comment above
    # used to claim the floor of 13 was "also the value that makes root-tier blindness itself red".
    # Measured true today and fragile by construction: it holds only while `reasoning.*` happens to
    # number 11, and P4c's stated target is to drive that count to ZERO. Whoever lowers the floor
    # during the next correct promotion would silently delete the blindness detector along with it
    # -- this tree's recurring silent-weakening shape, and the reason the two jobs are now two lines.
    #
    # This also MECHANIZES the rule `UNGOVERNED_ROOT`'s own comment states and could until now only
    # ask for ("Add a name here only when a bare-name import of it is measured"): a declared root
    # tier that no governed module actually imports by bare name is a gate claiming coverage it does
    # not have. Adding "research" or "integrations" -- which two audits proposed -- now fails here
    # instead of passing as an inert allowlist entry.
    #
    # Empty `UNGOVERNED_ROOT` is vacuously clean ON PURPOSE, checked because a new criterion owes its
    # zero/empty case: if `training/` is ever promoted INTO the package, removing the name is the
    # correct edit and must not leave an assert that can never again be satisfied.
    unmatched = sorted(set(UNGOVERNED_ROOT) - {m.split(".")[0] for m in man})
    assert not unmatched, (
        f"declared root tier(s) {unmatched} appear in UNGOVERNED_ROOT but are imported by NO "
        "governed module -- either the bare-name branch of _targets() has regressed (the perception "
        "tier goes invisible again) or the name was added on hope rather than on a measurement"
    )

    # THE GAP7 DIRECTION RULE (design section 8, plan commit 1), asserted on every bare and
    # --assert run: the findings must equal the allow-list EXACTLY, both directions.
    d_sites = direction_sites()
    d_reds = direction_reds(d_sites, ENGINE_INSTRUMENTS_ALLOWLIST)
    assert not d_reds, "GAP7 engine -> instruments direction: " + "; ".join(d_reds)

    red_bad = _native_reds()
    assert not red_bad, "Rust half self-check failed: " + "; ".join(red_bad)
    refs = native_refs()
    bad = broken(man, refs)
    native_bad = {
        k: v for k, v in bad.items() if k.startswith(("snn_data_lake._native", "native/"))
    }

    print("=" * 78)
    print("CROSS-TIER IMPORT MANIFEST (governed -> ungoverned, Policy 3)")
    print("=" * 78)
    for m, sites in man.items():
        short = m.replace("snn_data_lake.", "")
        mark = "BROKEN" if m in bad else "ok"
        print(f"  [{mark:>6}] {short}")
        for s in sites:
            print(f"             <- {s}")
    n_sites = sum(len(v) for v in man.values())
    print(
        f"\n{len(man)} ungoverned modules are load-bearing for the governed tiers, {n_sites} call sites."
    )
    print(
        "None of them is covered by ruff, brain_atlas parity, the dormancy gate, or the coverage gate."
    )

    d_total = sum(len(v) for v in d_sites.values())
    d_line = (
        f"\nENGINE -> INSTRUMENTS DIRECTION (GAP7, design section 8): {len(d_sites)} pair(s),"
        f" {d_total} statement(s), all allow-listed; the list may only shrink (commits 2-10)."
    )
    print(d_line)
    for pair, stmts in sorted(d_sites.items()):
        print(f"  {pair[0]} -> {pair[1]} ({len(stmts)} statement(s))")
        for s in stmts:
            print(f"      <- {s}")

    status = "native/ ABSENT" if not rust_facts.rust_files(rust_facts.ROOT) else "native/ PRESENT"
    n_refs = sum(len(v) for v in refs.values())
    print(
        f"\nRUST HALF: {status}; {len(refs)} governed module(s) reference _native ({n_refs} names)."
    )
    for k, msg in native_bad.items():
        print(f"  [BROKEN] {k}: {msg}")
    print("  blind spots: " + "; ".join(rust_facts.BLIND_SPOTS))
    print("  own blind spots: " + "; ".join(NATIVE_REF_BLIND_SPOTS))
    assert not bad, (
        "a module the live brain imports does not import: "
        + "; ".join(f"{m} ({e})" for m, e in bad.items())
        + " -- the caller swallows this and sets the faculty to None, so no other gate would fail"
    )
    print(f"self-check OK: all {len(man)} cross-tier targets import")


if __name__ == "__main__":
    main()
