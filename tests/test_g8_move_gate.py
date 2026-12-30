"""G8 S1a and S1b (specs/022 evidence g8-reorganization.md 2.4-2.6): the frozen LEGACY_* label
tables, the package_of()/module_path() join the region-keyed gates read through, move_gate's diff
engine and its registration (S1a); the legacy alias layer, its strict tripwire, the re-pointed
checkpoint provider and C8/C9 by file (S1b); C2(d)'s scanner, the census mode and the reds'
basename-only names (S1d). The tree-level reds (C1, F5, C2(b), F3(c), F2, C2(c), C5 and C2(d)'s
positive control) run through `python -m snn_data_lake.gates.move_gate --self-check --mover MOVER`,
per stage.
"""

import ast
import hashlib
import importlib
import importlib.util
import json
import os
import re
import sys

import pytest

import snn_data_lake as S
from snn_data_lake import brain_atlas
from snn_data_lake.gates import move_gate as mg

# The S0-head REGIONS / TORCH_TIER / TRAIN_TIER (393411b), digested: LEGACY_* carry their keys and
# members byte-identical and in order, and are never edited after S1a (C6). Re-derived at S1a from
# the S0 head's own tables through a git-archive export, and equal.
S0_TABLES_SHA256 = "4e3ab7cdfec8ff0f51287a2859c0875ce990fd50bdf6cddd63c6f64404982394"


def _digest(*tables):
    return hashlib.sha256(json.dumps(list(tables), sort_keys=True).encode()).hexdigest()


def test_legacy_tables_are_the_frozen_s0_tables():
    assert _digest(S.LEGACY_REGIONS, S.LEGACY_TORCH_TIER, S.LEGACY_TRAIN_TIER) == S0_TABLES_SHA256
    # the red: one planted member moves the digest
    planted = {**S.LEGACY_REGIONS, "cortex": [*S.LEGACY_REGIONS["cortex"], "planted"]}
    assert _digest(planted, S.LEGACY_TORCH_TIER, S.LEGACY_TRAIN_TIER) != S0_TABLES_SHA256
    assert "gates" not in S.LEGACY_REGIONS  # a G8 package is never a pre-G8 label (decision 4)


def test_module_path_is_the_live_join_and_resolves_by_file():
    assert S.module_path("move_gate") == "snn_data_lake.gates.move_gate"
    assert S.package_of("move_gate") == "gates"
    assert S.package_of("no_such_module") is None
    with pytest.raises(KeyError):
        S.module_path("no_such_module")
    src = os.path.dirname(S.__file__)
    for table in (S.REGIONS, S.TORCH_TIER, S.TRAIN_TIER):
        for pkg, mods in table.items():
            for m in mods:
                assert S.package_of(m) == pkg
                path = os.path.join(src, *S.module_path(m).split(".")[1:]) + ".py"
                assert os.path.isfile(path), f"{m}: module_path names no file ({path})"


def test_region_of_answers_the_frozen_label():
    for table in (S.LEGACY_REGIONS, S.LEGACY_TORCH_TIER, S.LEGACY_TRAIN_TIER):
        for region, mods in table.items():
            for m in mods:
                assert brain_atlas.region_of(m) == region
    assert brain_atlas.region_of("move_gate") is None  # code layout, not anatomy


def test_label_consumers_take_paths_from_module_path(monkeypatch):
    """F5 at unit grain: the file and the reachability of a labelled module come from
    module_path(); point it at a package that holds nothing and both censuses lose `insula`."""
    from snn_data_lake.gates import atlas_node_gate, region_charge_gate

    assert atlas_node_gate.node_references()["insula"]
    assert "insula" in region_charge_gate.reachable_regions()
    monkeypatch.setattr(S, "module_path", lambda m: f"snn_data_lake.g8_nowhere.{m}")
    assert atlas_node_gate.node_references()["insula"] == []
    assert "insula" not in region_charge_gate.reachable_regions()


def test_selfcheck_cache_anchor_is_line_anchored():
    """F17: `LEGACY_REGIONS = {` contains the bare `REGIONS = {` substring."""
    text = 'LEGACY_REGIONS = {\n    "a": ["x"],\n}\nREGIONS = {\n    "a": ["x"],\n}\n'
    naive = text.index("REGIONS = {")
    anchored = re.search(r"(?m)^REGIONS = \{", text).start()
    assert naive < text.index("\nREGIONS") < anchored  # the substring lands inside LEGACY_*
    from snn_data_lake.gates import selfcheck_cache

    assert selfcheck_cache._EXPECTED_ROSTERS["root"][3:] == tuple("LEGACY_" + t for t in mg.TABLES)


def test_move_gate_constructed_reds_fire(monkeypatch):
    assert mg.constructed_reds() == []
    monkeypatch.setattr(mg, "compare", lambda obs, declared: [])
    assert mg.constructed_reds(), "a blinded comparison must red the bare self-check"


def test_move_gate_diff_is_exact_both_ways():
    a, b = mg._mini(("x 1",)), mg._mini(("x 1", "y 2"))
    obs, probs = mg.diff(a, b, {})
    assert obs == {"gates": {"g": {"+": ["y 2"]}}} and probs
    assert mg.diff(a, b, obs)[1] == []
    assert mg.diff(a, a, obs)[1]  # declared but absent


def test_move_gate_is_registered_and_imports_nothing_it_measures():
    from snn_data_lake.gates import dormancy_gate, import_manifest

    assert "move_gate" in S.REGIONS["gates"]  # beside the gates M1 moved in
    assert dormancy_gate.EXEMPT["move_gate"][0] == "permanent"
    assert "gates" in import_manifest.GOVERNED
    spec = importlib.util.find_spec("snn_data_lake.gates.move_gate")
    with open(spec.origin, encoding="utf-8") as f:
        tree = ast.parse(f.read())
    imported = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    imported |= {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
    # its subprocess probes are strings; the module itself imports nothing of the package
    assert not {m for m in imported if m.startswith("snn_data_lake")}, "stdlib only"


# ---- S1b ----------------------------------------------------------------------------------------
def test_legacy_layer_holds_exactly_the_moved_modules_and_the_provider_returns_it():
    """Each `_LEGACY` pair is a module whose live package differs from its frozen label (none
    before the first move, every moved module after); `_LEGACY_PKGS` stays empty until a package
    empties (M11a: `claustrum`, the first; M11b: seven more; M11c: two more; M11d: four more;
    M11e: `cortex`, the last)."""
    from snn_data_lake.readout import interaction_learning as ixn

    label = {
        m: k
        for t in (S.LEGACY_REGIONS, S.LEGACY_TORCH_TIER, S.LEGACY_TRAIN_TIER)
        for k, ms in t.items()
        for m in ms
    }
    moved = {m for m in label if S.package_of(m) not in (None, label[m])}
    assert S._LEGACY == {
        f"{label[m]}.{m}": S.module_path(m)[len("snn_data_lake.") :] for m in moved
    }
    assert (
        S._LEGACY_PKGS
        == frozenset(  # G8 M11a-M11e: 15 packages (1+7+2+4+1) emptied into faculties
            {
                "amygdala",
                "basal_ganglia",
                "cerebellum",
                "claustrum",
                "cortex",
                "epithalamus",
                "hippocampus",
                "hypothalamus",
                "insula",
                "medulla",
                "midbrain",
                "neuromodulation",
                "olfactory",
                "pons",
                "thalamus",
            }
        )
    )
    assert ixn._g0c_legacy_modules() is S._LEGACY  # the ONE table, read at call time (P2)
    # 286 -> 287 on 2026-10-02: gates.docs_only_battery joined REGIONS (its flat alias is derived)
    # 287 -> 286 on 2026-10-02: sensorimotor.spiking_lm_serve left REGIONS (retired)
    # 286 -> 292 on 2026-10-03: G1(c)'s six new instruments modules joined REGIONS
    # (carried_state_campaign, inseparable_mapping, carried_state_driver, carried_state_stages,
    # carried_state_controls, carried_state_report)
    # 306 -> 310 on 2026-10-10: the integrator's single re-pin at batch-3 integration, for the four
    # governed modules the G4/G7 ranges added (h01_distance_kernel, h01_partb_tangential,
    # unit_organization, wiring_prior). Measured, not assumed: origin/main imports 306 (and its pin
    # says 306), the stacked head imports 310, the set difference is exactly those four names and
    # nothing was removed. No row bumps this pin.
    # 310 -> 311 on 2026-10-11: the integrator's single re-pin at the G6-3 landing, for the
    # one governed module the G6-3 range added (sleep_mask_apply). Measured, not assumed:
    # origin/main imports 306, the batch-3 head imported 310, this head imports 311, and the
    # set difference is exactly that one name with nothing removed. _MOVED is a comprehension
    # over REGIONS taking every module whose name differs from its region, so sleep_mask_apply
    # under 'instruments' enters it. No row bumps this pin. G5-3's three Part D registrations
    # will require a further re-pin at their landing.
    # 311 -> 314 on 2026-10-11: G5 Part D adds exactly g5_part_d_adaptors,
    # g5_part_d_cells and g5_part_d_reading under instruments; no existing alias
    # is removed. This is the integrator's separately reviewed exact count pin.
    # 314 -> 315 on 2026-10-12: G6 (owner answer #1038) registers exactly one new module,
    # instruments/eligible_circuit_census, under 'instruments'; no existing alias is removed
    # and no name collides with a _LEGACY_PKGS package key, so it enters _MOVED. Measured, not
    # assumed: all six literal tables were re-read and _MOVED re-derived from its own
    # comprehension at __init__.py -- raw REGIONS members 315 -> 316, less the ONE unchanged
    # claustrum legacy-package shadow, gives _MOVED 314 -> 315. The claustrum clause is
    # unchanged and still holds.
    # 2026-10-13/G9: posed_problem adds one readout entry. Re-derived from
    # actual tables: REGIONS=318, less the claustrum package shadow -> 317.
    # 2026-10-13/COMPOSE: actual REGIONS=320, _MOVED=319 after the two G3
    # growth entries batch_reconciler/feed_readout; claustrum shadow unchanged.
    # 2026-10-16/R2: re-derived from the live tables against fcdfa7f6's parent:
    # REGIONS=321, less the unchanged claustrum shadow -> _MOVED=320.
    # Exactly instruments.replay_hydration was added by fcdfa7f6; nothing removed.
    # 2026-10-17/R0.2 (plan section 10, Rust-aware gates): measured by diffing _MOVED between
    # origin/main 06744945 (320) and claude/r02-gates-1017 (323): added exactly gates.rust_facts,
    # gates.native_dormancy, gates.native_ratchet; nothing removed; claustrum shadow unchanged.
    # 2026-10-18/B2: diffing _MOVED between origin/main d501c7aa (323) and claude/b2-int-1018 (324):
    # added exactly infra.native_build (ba23b3dd's REGIONS row); nothing removed.
    # 2026-10-23/P8: diffing _MOVED between int3 b6e3fc9e (324) and the P8 gate commit (325):
    # added exactly gates.null_scale_gate (its REGIONS row); nothing removed; LEGACY_REGIONS
    # unchanged (G8 froze it).
    # 2026-10-23/G3-T1: diffing sorted(S._MOVED) between origin/main 20e1e742 (325) and the T1 tree
    # (326): added exactly grower (its REGIONS row only, never LEGACY_REGIONS); nothing removed.
    # 2026-10-23/OG1 Stage 0: diffing REGIONS between origin/main 20e1e742 (326 members, _MOVED 325)
    # and the OG1 Stage 0 stack (327, 326): added exactly sensorimotor.organoid_ingest (its REGIONS
    # row); nothing removed; LEGACY_REGIONS and the claustrum shadow unchanged.
    # 2026-10-23/engine arc 1 union (integrator): G3-T1's grower and OG1's organoid_ingest
    # are disjoint additions, so the stacked tree holds both: 325 + 1 + 1 = 327 (measured).
    # 2026-10-24/P5b on engine arc 1 (rust-lead-1024 restack): diffing _MOVED between arc 1
    # c9d0c097 (327) and the P5b gate commit: added exactly p5b_gate (its gates REGIONS row);
    # nothing removed; LEGACY_REGIONS unchanged. 327 + 1 = 328 (measured on the rebased head).
    # 2026-10-23/E1b-harness: diffing sorted(S._MOVED) between the E1b lane's base (326, G3-T1's
    # grower included; a lane-branch commit, not on this tree) and the harness tree (327): added
    # exactly instruments.rpe_charge (its REGIONS row only, never LEGACY_REGIONS); nothing removed.
    # 2026-10-24/engine arc 2 union (integrator): the P5b stack's p5b_gate and E1b's rpe_charge
    # are disjoint additions on c9d0c097 (327): 327 + 1 + 1 = 329, measured on the stacked tree.
    # 2026-10-29/L1b-STALE landing: readout_staleness is registered in REGIONS (its row only, never
    # LEGACY_REGIONS), so _MOVED gains exactly that name: 329 + 1 = 330 (derived statically from the
    # REGIONS diff in the same commit; the integrator measures it after the campaign).
    # 2026-11-01/arc 6 registry (arc6-registry lane, derived on b8ad0890 from the REGIONS tables
    # with _MOVED's own comprehension; 330 re-measured first and equal to the pin):
    # G3 port adds growth.column_batch and instruments.growth_campaign, P1 adds
    # gates.sample_size_gate, each a REGIONS row
    # only (never LEGACY_REGIONS) and each differing from its region, so _MOVED gains exactly those
    # names: 330 + 3 = 333.
    # 2026-11-01/arc 6 registry, R1: episode_index and recall_audit are REGIONS rows only (never
    # LEGACY_REGIONS), each differing from its region: 333 + 2 = 335.
    # 2026-11-01/arc 6 P4c (arc6-p4c): aii_o6_design moved from tools/ into instruments, a REGIONS
    # row only (never LEGACY_REGIONS) differing from its region, so _MOVED gains exactly that name:
    # 335 + 1 = 336 (re-derived from the gate by import on the P4c tree, not by arithmetic alone).
    # 2026-11-04/D-R0 (D-190 cause B1): c1cdec16 registers representational_drift and
    # ophys_ingest, c868f86f moves d_r0_part_a and ophys_layout from tools/ into src; all four are
    # REGIONS rows only (never LEGACY_REGIONS), each differing from its region, and neither commit
    # re-pinned: 336 + 4 = 340 (re-derived by import on e20f11b3; exactly _MOVED's new members).
    # 2026-11-19/GAP7 commit 2: infra.paired_statistic (the seed-paired statistic, moved out of
    # instruments/paired_contrast) is a REGIONS row only (never LEGACY_REGIONS, so _LEGACY and the
    # moved set above are untouched) and differs from its region, so _MOVED gains exactly that name:
    # 340 + 1 = 341 (derived statically from the REGIONS diff; the orchestrator's run measured 341).
    # 2026-11-19/GAP7 commit 10: instruments.neuronal_avalanches was merged into
    # reservoir.criticality_regulator and its file deleted, so its REGIONS row left (LEGACY_REGIONS
    # is frozen and keeps the old label, as for spiking_lm_serve): _MOVED loses exactly that name,
    # 341 - 1 = 340 (derived statically from the REGIONS diff; nothing else changed).
    # 2026-11-23, the integrator's single re-pin at the G9LIVE + GAP7 landing (merge 27fc8f2d):
    # G9LIVE registers exactly one new module, growth.goal_handle, a REGIONS row only (never
    # LEGACY_REGIONS) that differs from its region, and the G9LIVE lane did not re-pin. Measured by
    # import, not assumed: base 565cf4e1 imports 340, the G9LIVE head 3784e145 imports 341, the
    # GAP7 head 7dd7dd52 imports 340, the merged head imports 341; the set difference merged minus
    # base is exactly goal_handle and paired_statistic added and neuronal_avalanches removed:
    # 340 + 1 = 341.
    # 2026-11-23/GAP7 commit 5, added on top of the landing's 341 above (not a restated total):
    # readout.inseparable_problem (the inseparable mapping's problem vocabulary and encoder, moved
    # out of instruments/inseparable_mapping) is one more REGIONS-only moved name (never
    # LEGACY_REGIONS) that differs from its region. Measured by import on the compose tree
    # 2026-11-29: 342; the set difference against int3 679990d3 is exactly inseparable_problem, so
    # commits 6-7 add no moved name: 341 + 1 = 342.
    # 2026-11-15/final project (P4c): allen_drift is a REGIONS row only (moved from tools/; the two
    # research studies folded into d_r0_part_a and representational_drift); ophys_layout retired
    # (its condition: read_field supplied): 340 + 1 - 1 = 340 (re-derived by import).
    # 2026-11-29/D14: gates.reservoir_rebuild_gate is a REGIONS row only (never LEGACY_REGIONS),
    # differing from its region, so _MOVED gains exactly that name: 340 + 1 = 341 (measured on
    # the merge of origin/main 64fe17cb).
    # 2026-12-03, landing int3 + the parked stacks (compose 9f96e701) onto origin/main cefb75a6:
    # both histories above are kept. Measured by import on the merged tree, not summed: 343. The set
    # difference merged minus compose is exactly allen_drift and reservoir_rebuild_gate added and
    # ophys_layout removed (origin/main's two entries above): 342 + 2 - 1 = 343.
    # Then the GAP4 lane merge (490de9a3) adds instruments.gap4_cap_printer, a REGIONS-only moved
    # name: measured by import 344, set difference exactly gap4_cap_printer: 343 + 1 = 344.
    # 2026-12-05 (G10, UNCERTIFIED drafts): PR 35's generation_twin (+1, unpinned there) and
    # engine_generation (+1): 344 + 2 = 346; measured by import.
    # 2026-12-05, PR 33 (draft only): readout.block_rank is a REGIONS-only moved name (dated EXEMPT
    # row, no caller): measured by import 345, set difference exactly block_rank: 344 + 1 = 345.
    # 2026-12-05/G4 Part D (PR 36 merging PR 23): instruments.g4_part_d is a REGIONS row only,
    # differing from its region, so _MOVED gains exactly that name: 345 + 1 = 346.
    # 2026-12-01/CI-IN (T128): reservoir.input_projection was a REGIONS row (342), then RETIRED
    # by P2 when ENC replaced the projection (RESULT-CI-IN-PROJ-1202): 342 - 1 = 341.
    # 2026-12-02: the merge of claude/g1c-new-build adds four REGIONS-only instrument rows (pool_ir,
    # ci_in_readout, g1c_sequential, g1c_records) and the owner retires gates.native_ratchet:
    # 341 + 4 - 1 = 344 (measured by import).
    # 2026-12-02: instruments.g1c_real_pool (v26 real-pool arms), one more REGIONS-only
    # row: 344 + 1 = 345.
    # 2026-12-03: instruments.ci1_stream (CI1 v6 task stream), one more REGIONS-only row: 346.
    # 2026-12-04: instruments.ci1_arms (CI1 v6 arm table), one more REGIONS-only row: 347.
    # 2026-12-04: instruments.ci1_eval (CI1 v6 eval path), one more REGIONS-only row: 348.
    # 2026-12-04: instruments.ci1_ledger (CI1 v6 ledger), one more REGIONS-only row: 349.
    # 2026-12-04: instruments.ci1_census (CI1 v6 R-L5), one more REGIONS-only row: 350.
    # 2026-12-04: instruments.ci1_store_audit (CI1 v6 s3.8), one more REGIONS-only row: 351.
    # 2026-12-04: instruments.ci1_driver (CI1 v6 per-task driver), one more REGIONS-only row: 352.
    # 2026-12-07: instruments.ci1_preseed (CI1 v6 pre-seed case table) was registered
    # without its bump;
    # one more REGIONS-only row: 353 (measured by import on the PR 14 merge head).
    # 2026-12-10, landing the G3 filtered-births stack (3426012c, ours 346 above) onto origin/main
    # 6380fd80 (theirs 353 above): both histories are kept. Measured by import on the merged
    # tree: 358 (the arithmetic 346 + 353 - 341 agrees; the sets were not diffed).
    # 2026-12-11, landing lane: six P4c promotions after that measurement add six REGIONS-only
    # instrument rows (gap4_refusal_count 4ba7754fb; growth_stop_copy_read,
    # g3_learnability_classify, retention_fresh_block, widening_runs bb36e2be0; g3_births_power_sim
    # 306013bfa): 358 + 6 = 364, measured by import and diffed as sets against 2a4eaf80a.
    # main: gates.ast_cache (2026-12-13, shared content-keyed ast.parse): 353 + 1 = 354.
    # main: growth.brian2_reference (2026-12-13, torch-free Brian2 child): 355.
    # 2026-12-14, composing the G3 landing (364 above, with PR 23 merged) onto origin/main 697c0961b
    # (355 above, = 353 + ast_cache + brian2_reference): measured by import on the merged tree, 366
    # (364 + the two main rows; 353 is common to both histories).
    # 2026-12-06, PR 44 re-merged on PR 23 0c1fdd24 (G10 drafts, UNCERTIFIED): measured by import
    # on the merged tree, not summed: 357. PR 44's side measured 355 (its pin above still read
    # 346); PR 23's 346. merged minus PR 23 = the eleven G10 instrument names (capacity_family,
    # engine_generation, g10_arms, g10_design, g10_engine_binder, g10_generator_dev,
    # g10_shared_weights, g10_stage0, generation_twin, problem_generator, sealed_exam); merged
    # minus PR 44 = block_rank, g4_part_d; none removed.
    # 2026-12-06: +1 for instruments.g10_latency_look (registered in REGIONS) -> 358;
    # +1 for instruments.g10_why_not_learned -> 359.
    # 2026-12-06: +1 for instruments.composition_family (G10 rung C) -> 360.
    # 2026-12-06: +1 for instruments.g10_selection_s0 (G10 selection row S0) -> 361.
    # 2026-12-06: +1 for instruments.g10_selection_s1 (G10 selection row S1) -> 362.
    # 2026-12-15: +1 for instruments.g10_pilot (G10 stream pilot runner, slice 1) -> 363.
    # 2026-12-06, PR 44 merging PR 40 2c80dc3d: PR 40's own pin (348) is kept in its comment below;
    # merged count measured by import: 359 (PR 40 adds no REGIONS name beyond what PR 44 holds).
    # 2026-12-05 (G10, UNCERTIFIED drafts, merging PR 35 fb9a98e3): generation_twin and
    # engine_generation (+2; PR 35 leaves the twin unpinned): 346 + 2 = 348, measured by import.
    # 2026-12-14, adding PR 86 on PR 44 (G10 drafts, 362 above) to the composed landing (366 above):
    # measured by import on the merged tree, not summed: 382.
    # 2026-12-15, G5 D2 (PR 91) merging PR 89 ae603096: + instruments.g5_part_d2 -> 383.
    # 2026-12-15, PR 81 (G4 T2 PC-X, UNCERTIFIED) merging PR 89 ae603096f: +2,
    # growth.grown_cascade (PR 45) and instruments.g4_t2_cascade, measured by import: 384.
    # 2026-12-15, fix-ulg on the PR 89 batch head 0ba4ff2f6: readout.problem_generator (PR 86,
    # unregistered; its bare name is instruments.problem_generator's) renamed and registered as
    # readout.problem_generator_pure, a REGIONS-only moved name: measured by import, 384 -> 385.
    # 2026-12-15, PR 91 merging PR 89 5f6dd288 (+ instruments.g5_part_d2 on top),
    # measured by import: 386.
    # 2026-12-15, claude/g5-d2-es1-1215 = PR 93 (9f116a8c, + readout.event_code) with PR 91
    # merged, measured by import: 387.
    # 2026-12-15, PR 93 (T131 posed E.S1 reader, UNCERTIFIED): +1, readout.event_code (registered
    # in REGIONS), measured by import: 385.
    # 2026-12-15, PR 95 merging PR 93 15c889d6, measured by import: 387.
    # 2026-12-15, PR 93 (T131 posed E.S1 reader, UNCERTIFIED): +1, readout.event_code (registered
    # in REGIONS), merged with the PR 89 head 5f6dd2888 (problem_generator_pure, +1 above): measured
    # by import, 386.
    # 2026-12-15, PR 95 merging PR 93 f982172a, measured by import: 387.
    # 2026-12-15, PR 95 merging G10's cq API 1de93483, measured by import: 387.
    # origin/main's own lines (to bd479a81a), kept as written there:
    # gates.ast_cache (2026-12-13, shared content-keyed ast.parse): 354.
    # growth.brian2_reference (2026-12-13, torch-free Brian2 child of brian2_backend): 355.
    # 2026-12-14 (cloud finish thread, PR 79): instruments.g11_cost (G11 / T142): 356;
    # with draft PR 28 merged in, six G10 REGIONS-only rows (g10_arms, g10_design,
    # problem_generator, g10_generator_dev, g10_shared_weights, sealed_exam): 362
    # (measured by import on the branch head).
    # 2026-12-14 (G9 re-cut run thread): instruments.g9_recut_run: 363.
    # 2026-12-14 (P9e driver thread): instruments.p9e_ab, one more REGIONS-only row: 363.
    # 2026-12-14 (combined branch, both rows): 364.
    # 2026-12-15:
    # merging origin/main bd479a81a (364) into the PR 89 batch H' (385+): measured by import
    # on the merged tree, not summed: 388 (main's g11_cost, g9_recut_run, p9e_ab beyond the six
    # PR 28 G10 rows both histories hold).
    # 2026-12-16 (G9 arms thread): instruments.g9_arms, one more REGIONS-only row: 389.
    # 2026-12-17 (G11 scale run thread, PR 118 merging main): instruments.g11_scale_run: 389.
    # 2026-12-17 (PR 116, G6 harness on main 55c5cf4a6): instruments.g6_mask_binding,
    # g6_legacy_adapters, g6_posed_binding (REGIONS rows): 391, measured by import on the branch.
    # 2026-12-17 (combined engine landing: PR 115 + PR 116 + PR 117 + PR 118 on main 55c5cf4a6):
    # measured by import on the merged tree: 393 = 388 + G6 g6_mask_binding, g6_legacy_adapters,
    # g6_posed_binding + g9_arms + g11_scale_run.
    # 2026-12-17 combined landing on main 55c5cf4a (owner-ordered, PRs 119-121), measured by
    # import: gates.smoke_check (PR 121) + gates.delta_battery (PR 119): 390.
    # 2026-12-17 G2 A_ii repair branch (PR 19 line) merged with origin/main b4480db3:
    # instruments.aii_stage_a,
    # one REGIONS-only row, measured by import on the merged tree: 391.
    # 2026-12-21 (same branch, Fold 20): instruments.aii_confirm, one more REGIONS-only row: 392.
    # 2026-12-17 (engine combined landing on the tools landing b4480db3): measured by import on
    # the merged tree: 395 = 390 + the five engine rows above (three G6, g9_arms, g11_scale_run).
    # 2026-12-21 (PR 116, G6 (e) REM v2 screen driver): instruments.g6_rem_v2_prereg.
    # 2026-12-22 merging origin/main 28dfb9291 (combined landing) into PR 116, measured by
    # import on the merged tree: 396.
    # 2026-12-21 (G4 Part E, T4 wiring half, PR 128 merging main 28dfb929): instruments.g4_part_e,
    # measured by import on the merged tree: 396.
    # 2026-12-22 (landing batch 2, PR 128 on batch 1): measured by import on the merged tree: 397.
    # 2026-12-15, PR 93 (T131 posed E.S1 reader, UNCERTIFIED): +1, readout.event_code (registered
    # in REGIONS), merged with the PR 89 head 5f6dd2888 (problem_generator_pure, +1 above): measured
    # by import, 386.
    # 2026-12-15, PR 93 merging PR 89 33711a2d5 (388 above): + readout.event_code, measured by
    # import on the merged tree: 389.
    # 2026-12-17 combined landing on main 55c5cf4a (owner-ordered, PRs 119-121), measured by
    # import: gates.smoke_check (PR 121) + gates.delta_battery (PR 119): 390.
    # 2026-12-21, PR 93 merging main b4480db3 (390 above): + readout.event_code, measured by
    # import on the merged tree: 391.
    # 2026-12-22, PR 139 (landing A) merging main 28dfb929 (395 above): + readout.event_code,
    # measured by import on the merged tree: 396.
    # 2026-12-15, PR 95 merging PR 93 (head after f982172a), measured by import: 390.
    # 2026-12-15, PR 91 merging PR 89 33711a2d, measured by import: 389.
    # 2026-12-15, PR 95 merging PR 91 1601eeb3, measured by import: 390.
    # 2026-12-22, landing B (landing A 316539cd + PR 95 D2 stack): + instruments.g5_part_d2,
    # measured by import on the merged tree: 397.
    # 2026-12-15, G10 held-out exam X1 B1 on PR 95: + instruments.hx_exam, measured by import: 391.
    # 2026-12-15, X1 B2: + instruments.hx_examinee, measured by import: 392.
    # 2026-12-22, landing C (landing B 1eb649ea + G10 X1 B1/B2 940b3440): + the X1 hx modules,
    # measured by import on the merged tree: 399.
    # 2026-12-22 (landing batch 3 on batch 2): measured by import on the merged tree: 401.
    # 2026-12-22 (G2 branch merging main 28dfb9291): recounted from both sides and measured by
    # import on the merged tree: 397 = 390 + G2's two (aii_stage_a, aii_confirm) + main's five
    # engine rows.
    # 2026-12-22 (PR 125 on landing batch 2): measured by import on the merged tree: 399.
    # 2026-12-22 (landing batch 3 on batch 2 with PR 125): measured by import on the merged tree:
    # 403.
    # 2026-12-15 (G10 thread): joining PR 86 (e863d27cb, the cap4d flip) into the T6b (m) stack
    # (PR 103) adds instruments.g10_pilot (E5.11 runner).
    # 2026-12-17 combined landing on main 55c5cf4a (owner-ordered, PRs 119-121): gates.smoke_check
    # (PR 121) + gates.delta_battery (PR 119). PR 103 merging G3's base with both: measured by
    # import on the merged tree, 391.
    # 2026-12-22 (landing batch 4 on batch 3): + growth.feed_law (PR 102's
    # split, registered here): measured by import on the merged tree: 405.
    # 2026-12-21, T131 vrls r1 on PR 141 4595bccc: + readout.online_ridge, measured by import: 395.
    # 2026-12-23 (landing batch 6 on batch 4): measured by import on the merged tree: 406.
    # 2026-12-23 (G3 growth confirmation): + instruments.growth_confirm, measured by import on
    # the merged tree: 407.
    # 2026-12-23 (G9 screen driver): + instruments.g9_screen, measured by import on batch 6: 408.
    # 2026-12-23 (landing batch 7 on batch 6): measured by import on the merged tree: 408 still.
    # 2026-12-23 (G3 grow on failure): + instruments.grow_on_failure, measured by import: 408.
    # 2026-12-24 (G3 shared brain): + instruments.shared_home, measured by import: 409.
    # 2026-12-24 (landing batch 8 on batch 7): measured by import on the merged tree: 409.
    # 2026-12-23 (restart records, part 2): + engine.learner_records, measured by import: 409.
    # 2026-12-24 (landing batch 9 on batch 8): measured by import on the merged tree: 410.
    # 2026-12-24 (G3 shared brain on batch 8): measured by import on the merged tree: 410.
    # 2026-12-24 (landing batch 10 on batch 9): measured by import on the merged tree: 411.
    # 2026-12-27 (training core judge): + instruments.training_core_check, measured by import: 412.
    # 2026-12-27 (web lookup, record type): + sensorimotor.web_records, measured by import: 412.
    # 2026-12-28 (landing batch 15 on batch 14): measured by import on the merged tree: 413.
    # 2026-12-28 (guard across problems on batch 15): instruments/problem_overlap.py makes 414.
    # 2026-12-28 (G9 path arms): + readout.posed_path, instruments.g9_path_arms.
    # 2026-12-28 (G9 feed controls on batch 15): + g9_feed_controls.
    # 2026-12-28 (G9 wiring, freeze, shams): + g9_wiring_freeze, g9_shams.
    # 2026-12-28 (landing batch 18): measured by import on the merged tree: 419.
    # 2026-12-28 (landing batch 19): + sleep_length_arms, measured by import on it: 420.
    # 2026-12-28 (rule correction): + corrections.
    # 2026-12-28 (landing batch 20): measured by import on the merged tree: 421.
    # 2026-12-28 (curiosity picker): + instruments.curiosity_pick, measured by import: 421.
    # 2026-12-28 (landing batch 20, with the picker): measured by import on the merged tree: 422.
    # 2026-12-28 (limited check of saved answers): + readout.saved_reads, measured by import: 423.
    # 2026-12-27 (web lookup, readers): + sensorimotor.web_lookup, measured by import: 413.
    # 2026-12-27 (web lookup, fetching): + sensorimotor.web_inbox, web_fetch, by import: 415.
    # 2026-12-27 (web lookup, into a problem): + sensorimotor.web_think, by import: 416.
    # 2026-12-27 (web lookup, the group is born): + growth.pairs_group, by import: 417.
    # 2026-12-27 (local merge of batch 14 and the web lookup): measured by import: 418.
    # 2026-12-28 (merged onto landing batch 15): measured by import on the merged tree: 418.
    # 2026-12-28 (landing batch 22, web lookup and pairs): measured by import: 428.
    # 2026-12-28 (combined skills by night): + instruments.combined_skill, by import: 429.
    # 2026-12-28 (landing batch 24): + growth.set_steps, measured by import: 430.
    # 2026-12-29 (hidden steps by night): + instruments.hidden_step, by import: 431.
    # 2026-12-29 (the owner's own problems): + readout.own_lessons, by import: 432.
    # 2026-12-28 (G4 Part B2): + instruments.h01_partb2_shared, measured by import: 433 on batch 27.
    # 2026-12-22 (ARC exam thread, PR 106 merge of main 28dfb9291): + instruments.arc_task_gen,
    # arc_alevel_run, arc_examinee = 398, measured by import on the merged tree.
    # 2026-12-22 (PR 106 merge of main 84ad400c0): both of the above = 399, measured by import.
    # 2026-12-23 (PR 106 merge of main 8480739d5, landing batch 2): 402, measured by import.
    # 2026-12-23 (PR 106 merge of main 9af75ae4d, landing batch 3): 406, measured by import.
    # 2026-12-24 (PR 106 merge of main d1dd48f23, landing batches 4 and 5): 408, measured by
    # import.
    # 2026-12-24 (PR 106 merge of main 19d081118, landing batch 6): 410, measured by import.
    # 2026-12-24 (PR 106 merge of main f204597ee, landing batch 7): 411, measured by import.
    # 2026-12-25 (PR 106 merge of main ff35cfead, landing batch 8): 412, measured by import.
    # 2026-12-25 (PR 106 merge of main dbd4dd6bb, landing batch 9): 413, measured by import.
    # 2026-12-25 (PR 106 merge of main 549f93111, landing batch 10): 414, measured by import.
    # 2026-12-28 (PR 106 merge of main 0b5926467, landing batches 11 to 15): 416, measured by
    # import.
    # 2026-12-29 (PR 106 merge of main 2b8887865, landing batches 16 to 21): 426, measured by
    # import.
    # 2026-12-29 (PR 106 merge of main 29894fac9, landing batches 22 to 26): 434, measured by
    # import.
    # 2026-12-30 (PR 106 merge of main 6e7491058, landing batch 27): 436, measured by import.
    assert len(S._MOVED) == 436 and "claustrum" not in S._MOVED
    assert {"grower", "organoid_ingest", "p5b_gate", "rpe_charge", "readout_staleness"} <= set(
        S._MOVED
    )  # A-m2


@pytest.fixture
def planted_legacy(monkeypatch):
    """A legacy package and path planted in-process: `g8probe` stands for an emptied package whose
    module `region_charge_gate` now lives in `substrate` (nothing on disk changes)."""
    monkeypatch.setattr(S, "_LEGACY_PKGS", S._LEGACY_PKGS | {"g8probe"})
    monkeypatch.setitem(S._LEGACY, "g8probe.region_charge_gate", "gates.region_charge_gate")
    yield
    for name in ("snn_data_lake.g8probe.region_charge_gate", "snn_data_lake.g8probe"):
        sys.modules.pop(name, None)
    if hasattr(S, "g8probe"):
        delattr(S, "g8probe")  # the import system bound the synthetic package on its parent


def test_legacy_path_is_the_module_and_the_package_is_synthetic(planted_legacy, monkeypatch):
    monkeypatch.delenv("SNN_ALIAS_STRICT", raising=False)
    pkg = importlib.import_module("snn_data_lake.g8probe")
    assert list(pkg.__path__) == [] and "G8" in pkg.__doc__
    old = importlib.import_module("snn_data_lake.g8probe.region_charge_gate")
    new = importlib.import_module("snn_data_lake.gates.region_charge_gate")
    assert old is new  # identity is the contract: one object, two names
    spec = S._AliasFinder().find_spec("snn_data_lake.g8probe.region_charge_gate")
    assert spec.has_location and spec.origin == new.__spec__.origin  # runpy sets __file__ from it
    code = spec.loader.get_code("snn_data_lake.g8probe.region_charge_gate")
    assert code.co_filename == new.__spec__.origin  # compiled under the target's own name
    flat = S._AliasFinder().find_spec("snn_data_lake.region_charge_gate")
    assert not hasattr(flat.loader, "get_code")  # the flat alias serves imports only (F2)


def test_strict_raises_on_legacy_names_never_on_a_flat_alias(planted_legacy, monkeypatch):
    monkeypatch.setenv("SNN_ALIAS_STRICT", "1")
    for name in ("snn_data_lake.g8probe", "snn_data_lake.g8probe.region_charge_gate"):
        with pytest.raises(ImportError, match="SNN_ALIAS_STRICT"):
            importlib.import_module(name)
    assert S._AliasFinder().find_spec("snn_data_lake.signal_loop") is not None


def test_registry_names_resolve_by_file_and_a_stale_one_reds():
    names = mg.names(mg.REPO, mg.tables(mg.REPO))
    assert mg.by_file(mg.REPO, names) == []
    stale = "snn_data_lake.faculties.gone"
    names["manifest_gate.REGISTRANTS"] = [*names["manifest_gate.REGISTRANTS"], stale]
    assert mg.by_file(mg.REPO, names) == [f"manifest_gate.REGISTRANTS: {stale}"]


def test_worktree_export_drops_a_renamed_source_and_the_directory_it_empties(tmp_path):
    """A `git mv` leaves no file at its source: the WORKTREE export must not either (M1, the
    first stage that renames, found the export keeping every moved module at its old path), and a
    directory the move empties is gone (the F4 shadow). The unrenamed file is the control."""
    import subprocess

    repo = tmp_path / "repo"
    (repo / "old").mkdir(parents=True)
    (repo / "old" / "mod.txt").write_text("m\n", encoding="utf-8")
    (repo / "keep.txt").write_text("k\n", encoding="utf-8")
    ident = ["-c", "user.email=g8@example.invalid", "-c", "user.name=g8"]
    for args in (["init", "-q"], ["add", "-A"], [*ident, "commit", "-q", "-m", "base"]):
        subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)
    (repo / "new").mkdir()
    subprocess.run(
        ["git", "mv", "old/mod.txt", "new/mod.txt"], cwd=repo, check=True, capture_output=True
    )
    dest = mg.export("WORKTREE", tmp_path / "export", repo)
    assert (dest / "new" / "mod.txt").is_file() and (dest / "keep.txt").is_file()
    assert not (dest / "old" / "mod.txt").exists(), "the rename's source survived the export"
    assert not (dest / "old").exists(), "the directory the rename emptied survived the export"


# ---- S1d ----------------------------------------------------------------------------------------
def test_c2d_scanner_reds_when_a_detector_is_blinded(monkeypatch):
    """The bare self-check's C2(d) red: the constructed source names every form; blind one
    detector and the self-check reds."""
    assert mg.constructed_reds() == []
    monkeypatch.setattr(mg, "_split_hits", lambda operands, pairs, pkgs: [])
    assert any(f.startswith("C2(d)") for f in mg.constructed_reds())


def test_c2d_reads_the_trees_own_legacy_names_and_finds_none_in_live_code():
    """The AST twin of the running alias layer: the tree's legacy pairs and packages equal
    `_LEGACY` and `_LEGACY_PKGS`, and no live `.py` spells one of them."""
    tabs = mg.tables(mg.REPO)
    running = {tuple(k.split(".")): v.split(".")[0] for k, v in S._LEGACY.items()}
    assert mg.legacy_pairs(tabs) == running
    assert mg.legacy_pkgs(tabs) == set(S._LEGACY_PKGS)
    found, n, unparsed = mg.c2d(mg.REPO)
    assert n > 500 and unparsed == [] and found == []


def test_c2d_resolves_relative_imports_from_the_source_package(tmp_path, monkeypatch):
    source = tmp_path / "src" / "snn_data_lake" / "faculties" / "probe.py"
    source.parent.mkdir(parents=True)
    monkeypatch.setattr(mg, "live_py", lambda root: ["src/snn_data_lake/faculties/probe.py"])
    old_pkg, old_mod = "plasticity", "deep_stdp"
    pairs = {(old_pkg, old_mod): "growth"}
    source.write_text(f"from ..{old_pkg}.{old_mod} import main\n", encoding="utf-8")
    found, n, unparsed = mg.c2d(tmp_path, pairs, set())
    assert (n, unparsed) == (1, [])
    assert found == [("src/snn_data_lake/faculties/probe.py", 1, "import", f"{old_pkg}.{old_mod}")]

    source.write_text(f"from ..{old_pkg} import {old_mod}\n", encoding="utf-8")
    assert mg.c2d(tmp_path, pairs, set())[0] == found

    source.write_text(f"from ..growth import {old_mod}\n", encoding="utf-8")
    assert mg.c2d(tmp_path, pairs, set())[0] == []


def test_c2d_unparsed_file_is_a_cli_failure(tmp_path, monkeypatch):
    source = tmp_path / "broken.py"
    source.write_text("def broken(:\n", encoding="utf-8")
    monkeypatch.setattr(mg, "live_py", lambda root: ["broken.py"])
    assert mg.c2d(tmp_path, {}, set()) == ([], 1, ["broken.py"])
    monkeypatch.setattr(mg, "tables", lambda root: {})
    monkeypatch.setattr(mg, "legacy_pairs", lambda tabs: {})
    monkeypatch.setattr(mg, "legacy_pkgs", lambda tabs: set())
    assert mg.main(["--c2d", "--root", str(tmp_path)]) == 1


def test_diff_refuses_two_censuses_of_different_modes(tmp_path, capsys):
    """A checkout census and an export census differ in `root` and the manifest's freshness line
    (measured at 09b68a4): `--diff` refuses a mixed pair, and a census with no mode."""
    files = {}
    for name, payload in (("declared", {}), ("expected", {"modules": {}})):
        files[name] = tmp_path / f"{name}.json"
        files[name].write_text(json.dumps(payload), encoding="utf-8")
    for pre_mode, post_mode, rc in (
        ("export", "export", 0),
        ("export", "checkout", 2),
        (None, "export", 2),
    ):
        for side, mode in (("pre", pre_mode), ("post", post_mode)):
            c = mg._mini()
            if mode:
                c["mode"] = mode
            files[side] = tmp_path / f"{side}.json"
            files[side].write_text(json.dumps(c), encoding="utf-8")
        argv = [
            "--diff",
            str(files["pre"]),
            str(files["post"]),
            "--declared",
            str(files["declared"]),
        ]
        assert mg.main([*argv, "--expected", str(files["expected"])]) == rc
    assert "REFUSED" in capsys.readouterr().out


def test_the_reds_name_modules_by_basename_through_the_tables():
    """S1d: each module a tree red plants is a registered basename whose package the red reads
    from the copy's tables, so no stage re-points a red."""
    for base in (mg.F5_BASE, mg.F2_BASE, mg.C2B_BASE, mg.C5_BASE, mg.FLAT_BASE, *mg.REPOINT):
        assert "." not in base and "/" not in base
        assert S.module_path(base).endswith("." + base)
    for base in mg.C2C_TARGETS:
        assert S.module_path(base)  # every C2(c) target is a registered module


def test_c2c_ignores_brian_measurements_but_keeps_result_differences():
    first = (
        'r={"timeout_elapsed_s": 0.511, "wall_s": 3.31, '
        '"peak_working_set_bytes": 634777600, "requested_cells": 2000001}'
    )
    later = (
        'r={"timeout_elapsed_s": 0.527, "wall_s": 3.54, '
        '"peak_working_set_bytes": 634818560, "requested_cells": 2000001}'
    )
    changed = later.replace('"requested_cells": 2000001', '"requested_cells": 2000002')
    assert mg._c2c_line("brian2_backend", first, []) == mg._c2c_line("brian2_backend", later, [])
    assert mg._c2c_line("brian2_backend", first, []) != mg._c2c_line("brian2_backend", changed, [])
    assert mg._c2c_line("other_gate", first, []) != mg._c2c_line("other_gate", later, [])
    stderr_a = r'"stderr": "C:\\Temp\\brian_debug_nn_172eo.log\\nRuntimeError: GIL enabled"'
    stderr_b = r'"stderr": "C:\\Temp\\brian_debug_uv_9f13a.log\\nRuntimeError: GIL enabled"'
    assert mg._c2c_line("brian2_backend", stderr_a, []) == mg._c2c_line(
        "brian2_backend", stderr_b, []
    )
    assert mg._c2c_line("brian2_backend", stderr_a, []) != mg._c2c_line(
        "brian2_backend", stderr_b.replace("GIL enabled", "different error"), []
    )


def test_unordered_gate_report_rows_keep_every_element_visible():
    immortal_a = (
        "excluded, scratch-home deletions (cannot reach the durable lake): 2 "
        "[('a/x', 'f'), ('b/y', 'g')]"
    )
    immortal_b = (
        "excluded, scratch-home deletions (cannot reach the durable lake): 2 "
        "[('b/y', 'g'), ('a/x', 'f')]"
    )
    assert mg._gate_lines("immortal_retention", [immortal_a], {}) == mg._gate_lines(
        "immortal_retention", [immortal_b], {}
    )
    assert mg._gate_lines("immortal_retention", [immortal_a], {}) != mg._gate_lines(
        "immortal_retention", [immortal_b.replace("b/y", "b/z")], {}
    )
    method_a = "  UNCERTAIN x [name-matched in: a.x, b.y, c.z]"
    method_b = "  UNCERTAIN x [name-matched in: c.z, a.x, b.y]"
    assert mg._gate_lines("method_dormancy_gate", [method_a], {}) == mg._gate_lines(
        "method_dormancy_gate", [method_b], {}
    )
    assert mg._gate_lines("method_dormancy_gate", [method_a], {}) != mg._gate_lines(
        "method_dormancy_gate", [method_b.replace("c.z", "c.q")], {}
    )


def test_geometry_seed_pin_stays_on_frozen_label_after_move():
    from snn_data_lake.infra import brain_geometry

    assert S.module_path("rank_order_coding") == "snn_data_lake.sensorimotor.rank_order_coding"
    assert S._LABEL["rank_order_coding"] == "cortex"
    assert brain_geometry._SEED_PIN_KEY == f"{S._LABEL['rank_order_coding']}/rank_order_coding"
    assert brain_geometry.layout()["modules"][0]["key"] == brain_geometry._SEED_PIN_KEY
