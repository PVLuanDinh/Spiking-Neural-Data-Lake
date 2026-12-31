"""The GAP7 import-direction rule (DESIGN-GAP7-IMPORT-DIRECTION.md section 8, plan commit 1):
no module under the ENGINE_SIDE packages may import snn_data_lake.instruments or any
submodule -- import STATEMENTS only, module top or function-local.

RED AT BIRTH: on the base commit every test here fails with AttributeError at call time --
import_manifest has no direction primitives yet, so no mechanism on the tree can see a
planted engine-to-instruments import. That is the right reason for the red: the planted edge
is reachable and nothing reports it.

Run: pytest tests/test_import_direction.py
"""

import pytest

from snn_data_lake.gates import import_manifest

_LAZY = (
    "def hydrate(event):\n"
    "    from snn_data_lake.instruments.phantom_probe import decode_bout\n"
    "    return decode_bout(event)\n"
)
_TOP = "from snn_data_lake.instruments.phantom_probe import decode_bout\n"
_BARE = "from snn_data_lake.instruments import phantom_named as pn\n"
_PKG_ROOT = "from snn_data_lake import instruments\n"
_CLEAN = "def hydrate(event):\n    return event\n"
_ENGINE_ONLY = "from snn_data_lake.reservoir.kernel_state import a_state\n"
_STRING_ONLY = 'PROBE_PATH = "snn_data_lake.instruments.phantom_probe"\n'
_REVERSE = "import snn_data_lake.engine.report_channel\n"
# GAP7 commit 2: the paired_contrast statistic's LEGACY import shape, for the planted control.
_TOP_LEGACY = "from snn_data_lake.instruments.paired_contrast import T_BAR\n"
# GAP7 commit 2 (design section 7 item 2): the T_BAR/T_BAR_S31 pair, the MITM constants, Contrast,
# contrast, paired_t, permutation_fpr, permutation_fpr_detail and the helpers they call -- the whole
# statistic one commit moves into infra/paired_statistic. Byte-identity of the body is why this
# is the full list and not a sample: a name missing here could be silently redefined, not moved.
_MOVED_STATISTIC = (
    "T_BAR",
    "T_BAR_S31",
    "MITM_MAX_N",
    "MITM_MAX_BAND",
    "_U",
    "_Q_MIN",
    "_Q_MAX",
    "Contrast",
    "paired_t",
    "_signed_sums",
    "_threshold",
    "_band_eps",
    "_flipped",
    "_decide",
    "_equal_flip_masks",
    "permutation_fpr_detail",
    "permutation_fpr",
    "contrast",
)


def _planted(tmp_path, files):
    """Write one synthetic package tree and return its snn_data_lake dir for direction_sites."""
    pkg = tmp_path / "snn_data_lake"
    for rel, text in files.items():
        target = pkg / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    return pkg


def test_planted_function_local_reds_and_names_its_site(tmp_path):
    """A lazy, function-local engine-to-instruments import reds as NEW and names the site (a, d)."""
    # The REAL sites' own shape: brain.py and interaction_learning.py hold exactly this
    # lazy shape, so the gate must be an ast.walk, never a module-top-only scan.
    pkg = _planted(tmp_path, {"engine/planted_probe.py": _LAZY})
    sites = import_manifest.direction_sites(pkg)
    pair = ("engine.planted_probe", "instruments.phantom_probe")
    assert list(sites) == [pair], sites
    assert sites[pair] == ["engine/planted_probe.py:2(function-local)"], sites
    reds = import_manifest.direction_reds(sites, allow={})
    assert len(reds) == 1, reds
    assert "engine.planted_probe -> instruments.phantom_probe" in reds[0], reds
    assert "engine/planted_probe.py:2(function-local)" in reds[0], reds


def test_planted_module_top_reds(tmp_path):
    """The module-top spelling reds the same way, with its own shape mark (a)."""
    pkg = _planted(tmp_path, {"growth/planted_probe.py": _TOP})
    sites = import_manifest.direction_sites(pkg)
    pair = ("growth.planted_probe", "instruments.phantom_probe")
    assert list(sites) == [pair], sites
    assert sites[pair] == ["growth/planted_probe.py:1(module-top)"], sites
    reds = import_manifest.direction_reds(sites, allow={})
    assert len(reds) == 1 and "growth.planted_probe" in reds[0], reds


def test_every_control_stays_green(tmp_path):
    """The controls, none of them the method itself, produce zero findings and zero reds (b)."""
    # Four green arms: the planted twin MINUS the instruments import (the design's own
    # control); an engine-side import of a governed NON-instruments package; a STRING-only
    # path mention -- posed_problem._source_receipt's keys carry exactly this shape -- which
    # the rule excludes by design; and an INSTRUMENTS module importing engine code, the
    # legal direction used today.
    pkg = _planted(
        tmp_path,
        {
            "engine/planted_probe.py": _CLEAN,
            "engine/planted_engine_use.py": _ENGINE_ONLY,
            "engine/planted_strings.py": _STRING_ONLY,
            "instruments/planted_reader.py": _REVERSE,
        },
    )
    sites = import_manifest.direction_sites(pkg)
    assert sites == {}, sites
    assert import_manifest.direction_reds(sites, allow={}) == []


def test_allowlist_is_exact_and_pins_the_design_inventory():
    """Exactness both ways on the REAL tree: findings equal the allow-list, and drift reds (c)."""
    sites = import_manifest.direction_sites()
    allow = import_manifest.ENGINE_INSTRUMENTS_ALLOWLIST
    # The gate's finding set MUST equal the allow-list, key by key and statement by
    # statement: {k: len(v) for k, v in sites.items()} == allow. Birth inventory (commit 1):
    # 25 statements in 6 files across 14 pairs reaching 10 instruments modules, reconciled with
    # the design's section-1 table. COMMIT 2 (the paired statistic moved to infra/paired_statistic)
    # retired the growth.feed_readout -> instruments.paired_contrast pair: now 24 import
    # statements in 5 files across 13 pairs reaching 9 instruments modules. COMMIT 3
    # (_t081_top_margin moved to engine/report_channel) retired the engine.brain ->
    # instruments.report_order_probe pair: now 23 statements in 5 files across 12 pairs
    # reaching 8 instruments modules. COMMIT 4 (staged_sleep_bout moved to engine/) retired both its
    # pairs (engine.brain, readout.interaction_learning): now 21 statements in 4 files across 10
    # pairs reaching 7 instruments modules. COMMIT 10 (neuronal_avalanches merged into
    # reservoir/criticality_regulator) retired reservoir.criticality_regulator ->
    # instruments.neuronal_avalanches: now 20 statements in 3 files across 9 pairs reaching 6
    # instruments modules. COMMIT 5 (inseparable_mapping's problem vocabulary and encoder moved
    # to readout/inseparable_problem; growth.growth_loop and readout.posed_problem re-pointed)
    # retired both pairs naming instruments.inseparable_mapping (1 + 3 statements): now 16
    # statements in 3 files across 7 pairs reaching 5 instruments modules.
    # COMMIT 6 (taught_problems, its delayed_cue vocabulary slice and Reader moved to
    # readout/taught_problems; engine.brain, growth.growth_loop and readout.posed_problem
    # re-pointed)
    # retired the four pairs naming instruments.taught_problems / instruments.taught_campaign
    # (1 + 1 + 5 + 3 = 10 statements): now 6 statements in 2 files across 3 pairs reaching 3
    # instruments modules. LANDING 2026-12-03: D14's engine.brain -> instruments.g5_readout_cells
    # (PD_POOL_CONFIG) joins: now 7 statements in 3 files across 4 pairs reaching 3 instruments
    # modules (disclosed growth of the list; it retires with commit 8). ONE-GROWER T5 2026-12-05
    # (PR 23): growth.grower -> instruments.sleep_mask_apply (commit_percept journals its prune
    # through G6's own mask transaction) joins: now 8 statements in 4 files across 5 pairs reaching
    # 4 instruments modules (disclosed growth of the list; it retires with commit 9). G3 ONTO MAIN
    # 2026-12-10: readout.posed_problem's two pairs grow 2 -> 3 and 2 -> 4 (da17959fb's behaviour
    # probe, 7a951ce32's unit-to-answer read; reasons on the manifest rows): now 11 statements in 4
    # files across 5 pairs reaching 4 instruments modules (disclosed; they retire with commit 8).
    # LANDING BATCH PR 89 2026-12-15 (8cd2c52a): growth.feed_readout -> instruments.g5_readout_cells
    # (2 function-local PD_POOL_CONFIG reads, PR 31 lineage) joins: now 13 statements in 5 files
    # across 6 pairs reaching 4 instruments modules (disclosed; it retires with commit 8).
    # COMBINED ENGINE LANDING 2026-12-21 (PR 116 merge 297af00df): substrate.learner_events ->
    # instruments.sleep_mask_apply (the function-local __getattr__ re-export of check_applied_mask,
    # Ruling 33/D21) joins: now 14 statements in 6 files across 7 pairs reaching 4 instruments
    # modules (disclosed; it retires with commit 9).
    # PR 93 ONTO MAIN 2026-12-21 (T131 posed E.S1 reader, merged with main b4480db3):
    # readout.posed_problem -> instruments.g5_part_d_cells grows 3 -> 4 (_reader_learner; reason
    # on the manifest row, lenses C+D read 15c889d60): now 14 statements in 5 files across 6 pairs
    # reaching 4 instruments modules (disclosed; it retires with commit 8).
    # PR 139 (landing A) MERGING MAIN 28dfb929 2026-12-22: both rows above hold (posed_problem ->
    # g5_part_d_cells 4 and learner_events -> sleep_mask_apply): measured on the merged tree, 15
    # statements in 6 files across 7 pairs reaching 4 instruments modules.
    assert {k: len(v) for k, v in sites.items()} == allow, sorted(set(sites) ^ set(allow))
    # 2026-12-22 (landing batch 4: PR 93's and PR 102's lines both in): measured on the merged tree.
    # 2026-12-23 (landing batch 6): _pd_reader_learner folded into _reader_learner, 16 -> 15.
    # COMMIT 8, 2026-12-31 (the Part D reader parts moved to readout/part_d; engine.brain,
    # growth.feed_readout and readout.posed_problem re-pointed) retired its four pairs (1 + 2 + 4
    # + 4 = 11 statements): now 4 statements in 3 files across 3 pairs reaching 2 instruments
    # modules.
    assert sum(allow.values()) == 4
    assert len({k[0] for k in allow}) == 3
    assert len({k[1] for k in allow}) == 2
    assert import_manifest.direction_reds(sites, allow) == []
    # A NEW engine-to-instruments import reds: an allow-list with the entry trimmed must
    # fire DIRECTION-NEW naming the pair. An entry whose import has gone reds as STALE --
    # the list may only shrink. A count drift in either direction reds as COUNT.
    pair = min(allow)
    trimmed = dict(allow)
    del trimmed[pair]
    reds = import_manifest.direction_reds(sites, trimmed)
    assert len(reds) == 1 and reds[0].startswith(f"NEW {pair[0]} -> {pair[1]}"), reds
    phantom = dict(allow)
    phantom[("engine.phantom", "instruments.phantom_probe")] = 1
    reds = import_manifest.direction_reds(sites, phantom)
    assert len(reds) == 1 and reds[0].startswith("STALE engine.phantom"), reds
    drifted = dict(allow)
    drifted[pair] = allow[pair] + 1
    reds = import_manifest.direction_reds(sites, drifted)
    assert len(reds) == 1 and reds[0].startswith(f"COUNT {pair[0]} -> {pair[1]}"), reds


def test_bare_package_import_pins_the_imported_submodule(tmp_path):
    """`from ...instruments import x` pins the SUBMODULE x, never the bare package (fix r1)."""
    # The round-1 scanner took node.module as the candidate, so all 13 real statements of this
    # shape collapsed into phantom `-> instruments` pairs and the allow-list red NEW+STALE+COUNT
    # together. Pinned here so the representation cannot rot back silently.
    pkg = _planted(tmp_path, {"engine/planted_bare.py": _BARE})
    sites = import_manifest.direction_sites(pkg)
    pair = ("engine.planted_bare", "instruments.phantom_named")
    assert {k: len(v) for k, v in sites.items()} == {pair: 1}, sites
    reds = import_manifest.direction_reds(sites, allow={})
    assert len(reds) == 1 and "instruments.phantom_named" in reds[0], reds


def test_package_root_import_pins_the_package_itself(tmp_path):
    """`from snn_data_lake import instruments` pins the PACKAGE -- no name expansion (fix r1)."""
    pkg = _planted(tmp_path, {"engine/planted_pkg.py": _PKG_ROOT})
    sites = import_manifest.direction_sites(pkg)
    pair = ("engine.planted_pkg", "instruments")
    assert {k: len(v) for k, v in sites.items()} == {pair: 1}, sites


def test_statistic_home_imports_no_instruments_module():
    """GAP7 commit 2: infra/paired_statistic, the statistic's new home, imports NO instruments
    module, and growth/feed_readout (its former engine-side importer) holds no paired_contrast
    import, and since commit 8 (2026-12-31) no instruments import at all.

    RED on base: the pair ("growth.feed_readout", "instruments.paired_contrast") is on the tree
    (module top), so the scanner finds it and this fails -- the move is exactly what removes it.
    """
    sites = import_manifest.direction_sites()
    home = sorted(k for k in sites if k[0] == "growth.feed_readout")
    assert home == [], (home, sites)
    from snn_data_lake.infra import paired_statistic

    with open(paired_statistic.__file__, encoding="utf-8") as handle:
        stmts = [ln for ln in handle if ln.startswith(("import ", "from "))]
    assert stmts and not [ln for ln in stmts if "instruments" in ln], stmts


def test_old_statistic_import_paths_gone_from_engine_side(tmp_path):
    """GAP7 commit 2: no engine-side import of instruments.paired_contrast survives the move.

    RED on base by the same pair. The CONTROL is a planted engine-side tree holding the old-path
    import: the scanner must still FIND it, so a green run is never vacuous.
    """
    pkg = _planted(tmp_path, {"growth/planted_old_home.py": _TOP_LEGACY})
    planted = import_manifest.direction_sites(pkg)
    assert list(planted) == [("growth.planted_old_home", "instruments.paired_contrast")], planted
    sites = import_manifest.direction_sites()
    stale = sorted(k for k in sites if k[1] == "instruments.paired_contrast")
    assert stale == [], (stale, sites)


def test_statistic_moved_into_infra_paired_statistic():
    """GAP7 commit 2: every moved statistic name lives in infra/paired_statistic, its home.

    RED on base: infra/paired_statistic does not exist, so the import fails and no moved name
    resolves there.
    """
    from snn_data_lake.infra import paired_statistic

    missing = [name for name in _MOVED_STATISTIC if not hasattr(paired_statistic, name)]
    assert missing == [], missing


def test_top_margin_lives_in_the_report_channel_and_brain_does_not_import_the_probe():
    """GAP7 commit 3: `_t081_top_margin` lives in engine/report_channel, the probe uses that same
    object, and Brain.state no longer reaches instruments.report_order_probe.

    RED on base: report_channel has no `_t081_top_margin` and the pair
    ("engine.brain", "instruments.report_order_probe") is on the tree.
    """
    from snn_data_lake.engine import report_channel
    from snn_data_lake.instruments import report_order_probe

    assert report_order_probe._t081_top_margin is report_channel._t081_top_margin

    class _Ws:
        def __init__(self, charges):
            self._charges = charges

        def _slot(self):
            return [("s", "c", g) for g in self._charges]

    assert report_channel._t081_top_margin(_Ws([4.0, 1.0])) == 0.75
    assert report_channel._t081_top_margin(_Ws([4.0])) == 0.0
    assert report_channel._t081_top_margin(_Ws([0.0, 0.0])) == 0.0
    sites = import_manifest.direction_sites()
    assert [k for k in sites if k[1] == "instruments.report_order_probe"] == []


def test_staged_sleep_bout_lives_in_engine_and_nothing_engine_side_imports_its_old_path():
    """GAP7 commit 4: the staged sleep-bout codec lives in engine/, and no engine-side module
    imports the old instruments path.

    RED on base: `snn_data_lake.engine.staged_sleep_bout` does not exist and the two pairs
    (engine.brain, readout.interaction_learning) -> instruments.staged_sleep_bout are on the tree.
    """
    import importlib.util

    from snn_data_lake.engine import staged_sleep_bout

    for name in ("run_bout", "bout_payload", "bout_progress", "decode_bout", "learner_bout"):
        assert callable(getattr(staged_sleep_bout, name)), name
    assert importlib.util.find_spec("snn_data_lake.instruments.staged_sleep_bout") is None
    sites = import_manifest.direction_sites()
    assert [k for k in sites if k[1] == "instruments.staged_sleep_bout"] == []


def test_branching_network_lives_in_the_criticality_regulator_and_the_instrument_is_gone():
    """GAP7 commit 10: `BranchingNetwork` lives in reservoir/criticality_regulator, the regulator
    imports no instruments module, and instruments/neuronal_avalanches no longer exists.

    RED on base: the regulator imports BranchingNetwork from instruments.neuronal_avalanches (the
    pair is on the tree) and that module file exists.
    """
    import importlib.util

    from snn_data_lake.reservoir import criticality_regulator

    assert criticality_regulator.BranchingNetwork.__module__ == criticality_regulator.__name__
    assert importlib.util.find_spec("snn_data_lake.instruments.neuronal_avalanches") is None
    sites = import_manifest.direction_sites()
    assert [k for k in sites if k[0] == "reservoir.criticality_regulator"] == []
    net = criticality_regulator.BranchingNetwork(n=200, sigma=1.0, seed=0)
    net.run(200)
    ratio = criticality_regulator.BranchingNetwork.measured_branching_ratio(net.branching_trace)
    assert 0.5 < ratio < 1.6


def test_self_check_cli_exits_zero():
    """The module's own --self-check exits 0 only when every planted red fired (design 7.1)."""
    with pytest.raises(SystemExit) as exc:
        import_manifest.main(["--self-check"])
    assert exc.value.code == 0, ("GAP7 direction self-check failed",)
