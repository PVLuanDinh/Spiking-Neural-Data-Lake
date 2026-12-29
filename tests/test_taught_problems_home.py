"""GAP7 commit 6 (owner D-654: a RELOCATION only): instruments/taught_problems.py moved to
readout/taught_problems.py with the delayed_cue vocabulary slice and `Reader`. The proof is
equivalence: the moved names are ONE object from every path, the new home imports no instrument,
the membership refusals keep their exact messages, PROBLEMS keeps its ids, and the recorded G2
constants are the same.

Run: pytest tests/test_taught_problems_home.py
"""

import ast
import copy
import hashlib
import inspect
from pathlib import Path

import pytest

from snn_data_lake.growth import growth_loop
from snn_data_lake.instruments import delayed_cue as dc
from snn_data_lake.instruments import taught_campaign as tc
from snn_data_lake.readout import posed_problem
from snn_data_lake.readout import taught_problems as tp

HOME = "snn_data_lake.readout.taught_problems"
# The names delayed_cue's remaining (witness / LP / check) half uses, imported back by name.
USED_BY_DELAYED_CUE = (
    "C1DW",  # 2026-12-28, G4 T2 (PR 231)
    "C1DW_WORDS",
    "COMBO_FAMILIES",
    "COMBOS",
    "CUE",
    "FILLER",
    "HISTORY_WINDOW",
    "ITEMS_I",
    "LABELS",
    "P_WORDS",
    "PQ",
    "Q_WORDS",
    "SPLIT_SIZES",
    "TEXTS_AII",
    "_covers_teach",
    "combo_items",
    "combo_label",
    "combo_partition",
    "combo_text",
    "episode_i",
    "label_i",
    "probe_text",
    "u_label",
    "us_labels",
)
# Moved with the slice but not used by the remaining half: delayed_cue must NOT re-export them.
MOVED_UNUSED_THERE = ("CELLS", "label_aii")
PROBLEM_IDS = [
    "i.S0C0",
    "i.S1C0",
    "i.S0C1",
    "i.S1C1",
    "c1d",
    "ac1d",
    "ii.xor",
    "ii.twin",
    "aii",
    "i.S1C0.f16",  # G2 2.21 (T131 N8, 2026-12-21): G5's live-pool row's two cells only
    "i.S1C0.f64",
    "U",
    "U_S",
    "cq.and",
    "cq.null",
    "cq.projx",
    "cq.projt",
    "cq.nand",
    "hx.draw",  # G10 held-out exam X1 (2026-12-15)
    # 2026-12-23 (G3 growth confirmation, plan r2; the re-pin is reviewers A and B's to sign)
    "gc.m1",
    "gc.u",
    "gc.easy",
    "gc.m1x6",
]
# The recorded G2 constants (g2-taught-problems.md 2.18.2a): BUCKETS_C1D / BUCKETS_AC1D at 73538ada.
BUCKETS_C1D = {
    "awl": 27,
    "bat": 11,
    "bee": 29,
    "bun": 48,
    "cab": 45,
    "car": 33,
    "cog": 8,
    "cud": 37,
    "dip": 24,
    "dot": 35,
    "dub": 25,
    "fir": 42,
}
BUCKETS_AC1D = {
    "fog": 43,
    "gel": 30,
    "gin": 18,
    "gum": 9,
    "hip": 32,
    "ink": 44,
    "jaw": 13,
    "keg": 22,
    "lop": 34,
    "mob": 17,
    "mod": 40,
    "orb": 47,
}


def _source(module):
    return Path(inspect.getsourcefile(module)).read_text(encoding="utf-8")


def _imported(tree):
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            found.add(base)
            found.update(f"{base}.{alias.name}" for alias in node.names)
    return found


def _top_level_names(tree):
    names = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            names.update(t.id for t in node.targets if isinstance(t, ast.Name))
    return names


def _assign(tree, name):
    hits = [
        node
        for node in tree.body
        if isinstance(node, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == name for t in node.targets)
    ]
    assert len(hits) == 1, (name, len(hits))
    return hits[0]


def test_the_new_home_imports_no_instrument_module():
    imported = _imported(ast.parse(_source(tp)))
    assert "snn_data_lake.readout.inseparable_problem" in imported, imported
    assert not [m for m in imported if "instruments" in m.split(".")], sorted(imported)
    # The walker is not blind: the same walk finds instruments imports in delayed_cue.
    assert [m for m in _imported(ast.parse(_source(dc))) if "instruments" in m.split(".")]


@pytest.mark.parametrize("name", USED_BY_DELAYED_CUE)
def test_a_vocabulary_name_is_one_object_from_delayed_cue_and_readout(name):
    assert getattr(dc, name) is getattr(tp, name)
    owner = getattr(tp, name)
    if inspect.isfunction(owner):
        assert owner.__module__ == HOME


def test_delayed_cue_imports_exactly_the_names_its_remaining_half_uses():
    tree = ast.parse(_source(dc))
    imported = {
        alias.name
        for node in tree.body
        if isinstance(node, ast.ImportFrom) and node.module == HOME
        for alias in node.names
    }
    assert imported == set(USED_BY_DELAYED_CUE)
    there = _top_level_names(tree)
    # no second copy: the moved names are defined in the readout home only ...
    assert not there & (set(USED_BY_DELAYED_CUE) | set(MOVED_UNUSED_THERE))
    home = _top_level_names(ast.parse(_source(tp)))
    assert home >= set(USED_BY_DELAYED_CUE) | set(MOVED_UNUSED_THERE)
    # ... and no re-export beyond the used names; control: the half that stays is found by the walk.
    assert not [n for n in MOVED_UNUSED_THERE if hasattr(dc, n)]
    assert {"history_text", "BUCKETS_C1D", "construction_check", "witness_units"} <= there


def test_reader_is_one_object_from_the_campaign_and_the_readout():
    assert tc.Reader is tp.Reader
    assert tp.Reader.__module__ == HOME
    assert "class Reader" in _source(tp) and "class Reader" not in _source(tc)
    turns = tuple(tp.Turn(text, role, None) for text, role in dc.episode_i((1, 0, 1)))
    assert tp.Reader(None, history=False).text(turns) == "oak owl"
    assert tp.Reader(None, history=True).text(turns) == "pen box oak owl"
    assert dc.HISTORY_WINDOW == 3


def test_problems_ids_are_unchanged():
    assert list(tp.PROBLEMS) == PROBLEM_IDS
    assert all(problem.id == pid for pid, problem in tp.PROBLEMS.items())


# The three membership refusals of design section 9, copied from the code at 73538ada:
#   readout/posed_problem.py:68   OwnedPartDReader.__init__ (at :416 since G3 (l), 2026-12-15)
#   readout/posed_problem.py:464  PosedActor.__init__ (at :2186 since G3 (l), 2026-12-15)
#   growth/growth_loop.py:689     CanonicalGrowthAdapter.__init__  (this site was RE-COPIED on
#                                 2026-12-05 when c1d entered the list; no longer 73538ada's line)
REFUSAL_CUSTOM = "unknown/custom Problem factory"
# 2026-12-05 (reviewers A+B, dated pre-data line): the adapter's closed allow-list gained c1d on its
# C16 pass (g3-c16-port-control-1205.md); the site and its message name the three listed problems.
REFUSAL_ADAPTER = "registered ii.xor/ii.twin/c1d problem required"
# 2026-12-15 (G3 (l) L7, g3-growth-loop.md; RE-PIN PENDING lenses A+B's sign): the custom and
# registered sites read the ONE resolver (registered by object identity, else (l)-admitted); the
# messages are unchanged. Was: tp.PROBLEMS.get(problem.id) is problem / factory["problem_id"] in
# tp.PROBLEMS. Behaviour: tests/test_g3_generated_growth_admission.py (L-R1, L-R6, doctored red).
SITE_CUSTOM = '_need(tp.is_growth_problem(problem), "unknown/custom Problem factory")'
SITE_REGISTERED = '_need(tp.growth_refusal(factory["problem_id"]) is None, "registered problem")'
SITE_ADAPTER = 'raise ValueError("registered ii.xor/ii.twin/c1d problem required")'


def test_the_membership_refusal_sites_are_byte_identical():
    posed, loop = _source(posed_problem), _source(growth_loop)
    assert posed.count(SITE_CUSTOM) == 1 and posed.count(SITE_REGISTERED) == 1
    assert loop.count(SITE_ADAPTER) == 1


def test_a_custom_problem_is_refused_with_the_exact_messages():
    custom = tp.Problem("i.S0C1", "i", cell="S0C1", delay_turns=1)
    with pytest.raises(posed_problem.PosedRefused) as refused:
        posed_problem.OwnedPartDReader(custom, ("GREET", "GOAL"), 8000, "any", None)
    assert str(refused.value) == REFUSAL_CUSTOM
    # control: the registered object passes that gate and meets the NEXT refusal instead.
    with pytest.raises(posed_problem.PosedRefused) as next_gate:
        posed_problem.OwnedPartDReader(
            tp.PROBLEMS["i.S0C1"], ("GREET", "GOAL"), 8000, "no-arm", None
        )
    assert str(next_gate.value) == "unknown reader seed/arm"
    learner = tp.canonical_incumbent(seed=9900)
    with pytest.raises(ValueError) as adapter:
        growth_loop.CanonicalGrowthAdapter(learner, copy.deepcopy(tp.PROBLEMS["ii.xor"]), seed=9900)
    assert str(adapter.value) == REFUSAL_ADAPTER
    growth_loop.CanonicalGrowthAdapter(
        tp.canonical_incumbent(seed=9900), tp.PROBLEMS["ii.xor"], seed=9900
    )


# g2-taught-problems.md 2.18.2a (rows "dict VALUES" and "source text of the dict block"): the
# recorded sha256 prefixes 1c45796e35359820 and 1355ea67cc042301. Only the second is re-checked
# below.
RECORDED_TEXT_SHA = "1355ea67cc042301"
# The record's values sha 1c45796e35359820 could NOT be re-derived: g2-taught-problems.md does not
# state its encoding (about ninety candidate encodings were tried, none matched). The value below is
# the BUILDER'S OWN pin, not the record's: sha256 of repr(sorted(c1d.items())) concatenated with
# repr(sorted(ac1d.items())), ASCII, measured on the 73538ada text. The values are also pinned by
# literal equality and, through the block text, by the record's own block sha below.
PINNED_VALUES_SHA = "cd616553dd2abec8"


def test_the_bucket_constants_are_the_recorded_values():
    tree = ast.parse(_source(dc))
    c1d = ast.literal_eval(_assign(tree, "BUCKETS_C1D").value)
    ac1d = ast.literal_eval(_assign(tree, "BUCKETS_AC1D").value)
    assert c1d == BUCKETS_C1D == dc.BUCKETS_C1D
    assert ac1d == BUCKETS_AC1D == dc.BUCKETS_AC1D
    encoded = (repr(sorted(c1d.items())) + repr(sorted(ac1d.items()))).encode("ascii")
    # builder's own pin (encoding stated above), NOT the record's values sha
    assert hashlib.sha256(encoded).hexdigest().startswith(PINNED_VALUES_SHA)


def test_the_bucket_block_text_is_the_recorded_text():
    # The record's span runs from `BUCKETS_C1D = {` through the `COMBOS = ...` line that follows
    # `BUCKETS_AC1D` (re-derived at 73538ada: lines 154-182 of delayed_cue.py plus a newline hash to
    # 1355ea67cc042301). The dicts stay in delayed_cue.py; the COMBOS line moved byte-identical
    # into readout/taught_problems.py, so the span is re-assembled from the two homes.
    dc_tree = ast.parse(_source(dc))
    first, last = _assign(dc_tree, "BUCKETS_C1D"), _assign(dc_tree, "BUCKETS_AC1D")
    block = _source(dc).split("\n")[first.lineno - 1 : last.end_lineno]
    combos = _assign(ast.parse(_source(tp)), "COMBOS")
    combos_line = _source(tp).split("\n")[combos.lineno - 1]
    assert combos.lineno == combos.end_lineno
    assert combos_line == "COMBOS = tuple((a, b) for a in range(4) for b in range(4))"
    text = "\n".join([*block, combos_line]) + "\n"
    assert hashlib.sha256(text.encode("utf-8")).hexdigest().startswith(RECORDED_TEXT_SHA)


def test_a_control_arm_cannot_build_a_production_posed_reader():
    # P8: a LABEL_ARMS row outside PRODUCTION_ARMS is a control/diagnostic, refused at the arm gate
    from snn_data_lake.instruments.g5_part_d_cells import LABEL_ARMS

    controls = [a for a in LABEL_ARMS if a not in posed_problem.PRODUCTION_ARMS]
    assert "RSTDP_BRAIN_SHUF" in controls and "RSTDP_BRAIN_PRODNEUTER" in controls
    for arm in controls:
        with pytest.raises(posed_problem.PosedRefused) as refused:
            posed_problem.OwnedPartDReader(
                tp.PROBLEMS["i.S0C1"], ("GREET", "GOAL"), 8000, arm, None
            )
        assert str(refused.value) == "unknown reader seed/arm", arm
    # control: each production arm passes the arm gate and meets the NEXT refusal (no provider:
    # the posed door builds no pool of its own), then builds on a provider
    from snn_data_lake.engine.brain import make_reservoir

    live = make_reservoir(0)
    for arm in posed_problem.PRODUCTION_ARMS:
        assert arm in LABEL_ARMS
        args = (tp.PROBLEMS["i.S0C1"], ("GREET", "GOAL"), 8000, arm)
        with pytest.raises(posed_problem.PosedRefused) as retired:
            posed_problem.OwnedPartDReader(*args, None)
        assert str(retired.value) == posed_problem.POOL_RETIRED
        posed_problem.OwnedPartDReader(*args, lambda: live)


def test_a_posed_reader_reads_a_reset_fork_and_never_drives_the_live_reservoir():
    """F32 (owner 2026-12-05 04:56Z; RESET per probe 92af39d4): the reader's pool is a reset fork of
    THE reservoir; a posed read leaves the live pool untouched; each episode gets a fresh fork."""
    import numpy as np

    from snn_data_lake.engine.brain import make_reservoir
    from snn_data_lake.instruments.g5_readout_cells import pool_features
    from snn_data_lake.reservoir.recurrent_pool import N_IN

    live, rng = make_reservoir(0), np.random.default_rng(0)
    for _ in range(10):
        live.percept(rng.random(N_IN))
    before = live.fingerprint()
    reader = posed_problem.OwnedPartDReader(
        tp.PROBLEMS["i.S0C1"], ("GREET", "GOAL"), 8000, "RSTDP_D", reservoir_of=lambda: live
    )
    fork = reader.drive._pool
    assert fork is not live and fork.params_fingerprint() == live.params_fingerprint()
    got = pool_features(fork, "hello there friend")
    assert live.fingerprint() == before  # the live pool is never driven by a posed read
    fresh = make_reservoir(0)
    fresh.reset_carriers()
    assert np.array_equal(got, pool_features(fresh, "hello there friend"))  # reset, ungrown
    # red (reachable): the hazard the fork removes -- a read on the live pool shifts its state
    pool_features(live, "hello there friend")
    assert live.fingerprint() != before
    # each posed episode gets its own fork: a second fork is a new object with clean carriers
    again = posed_problem.reservoir_fork(live)
    assert again is not fork and np.array_equal(got, pool_features(again, "hello there friend"))
    # a fork carries none of the live pool's history, its percept count included: the same
    # continuation as a fork of a pool that never ticked (red: without the zeroed count the
    # two fingerprints differ, so a saved posed carrier depended on the live tick count)
    assert live.count > 0
    late, never = posed_problem.reservoir_fork(live), posed_problem.reservoir_fork(fresh)
    assert late.count == 0 and late.fingerprint() == never.fingerprint()
