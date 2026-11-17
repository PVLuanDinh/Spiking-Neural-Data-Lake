"""LANE E5: the six owner-drawn engine connections as wiring-manifest entries.

The owner's engine drawing (specs/022-unified-brain-arc/evidence/engine-structure-2026-09-25.md
section 1) names six connections -- posed problem, feed, transport, reservoir, readout,
return -- and NONE was declared in the wiring manifest at lane start, so "wired and charged"
(docs/POLICIES.md P4d) could not be checked for any of them. DESIGN-E5.md (worktree root) is
the design; this phase-2 test is ONE TEST PER CONNECTION (parametrized).

LOOKED UP WHERE: each connection is asserted against the REGISTRANT REBUILD
(manifest_gate.rebuild_from_registrants()) -- the manifest the tree WOULD produce. That
exercises the declare_ports functions AND the REGISTRANTS rows that reach them: a declaration
without its registrant row is invisible to the rebuild, which is exactly the failure the
forbidden import-scan (T016) would hide. The COMMITTED artifact (tools/wiring_manifest.nir)
is held to the rebuild by manifest_gate's own DIVERGENCE red -- regenerating the artifact in
the same commit is the repo's rule, and the exact command is in LANE-REPORT-E5.md.

ATLAS BLOCKER (DESIGN-E5.md section 6): feed and return have natural holders (grown_feed,
grown_code) the FROZEN pre-G8 atlas does not know (brain_atlas.region_of -> None), so
declaring them would RED region_check ("the manifest cannot invent anatomy the atlas does
not hold"). They are pytest.mark.xfail(strict=True): each FAILS while its entry is honestly
absent, and FAILS LOUDLY (XPASS) the day anyone lands it without the atlas ruling that lets
region_check pass -- the ruling, not a workaround, is what clears the xfail.

CONTROL -- test_control_growth_stop_entry_found_by_the_same_lookup (UNCHANGED from phase 1):
growth_stop's committed T047 subscription is found by the SAME lookup in the COMMITTED
artifact, so the lookup itself is proven on an entry that IS committed.

What NONE of this shows: charge. A declared port is anatomy, not liveness -- P3's
"registration alone never greens a region" -- and the measured attribution is
instruments/port_charge_probe's to make (T022). No claim is made here that any test passes:
the orchestrator runs everything between rounds.
"""

import pytest

from snn_data_lake.engine.wiring_manifest import WiringManifest
from snn_data_lake.gates.manifest_gate import rebuild_from_registrants

#: One row per owner-drawn connection: (name, src_faculty, src_port, dst_faculty, dst_port).
#: The endpoint names are DESIGN-E5.md section 3, pinned so phase 2 cannot land a different
#: anatomy than the one designed; declaring_module/region are deliberately NOT pinned (the
#: frozen-atlas ruling of DESIGN-E5.md section 6 stays free).
ENGINE_CONNECTIONS = (
    # 1. Brain -> New neuron(s): the brain's G9 apply source (engine/brain.py:5716-5750)
    #    poses; the growth gate consumes problem-keyed (growth/growth_stop.py:188-202).
    ("posed problem", "brain", "problem_out", "growth_stop", "problem_in"),
    # 2. New neuron(s) -> Reservoir: grown_feed.feed_drive (growth/grown_feed.py:50-53) into
    #    the pool's feed port (reservoir/recurrent_pool.py:441-456 percept_fed).
    ("feed", "grown_feed", "feed_drive_out", "recurrent_pool", "feed_in"),
    # 3. Brain -> Reservoir, weights transported: the carried encoder block into
    #    replace_encoder (reservoir/recurrent_pool.py:208-229, 421-428).
    ("transport", "brain", "carried_encoder_out", "recurrent_pool", "encoder_in"),
    # 4. Reservoir -> Readout neurons: the pool's mean activity (recurrent_pool.py:458-471)
    #    shaped by pool_features (instruments/g5_readout_cells.py:725-736) into learner.respond
    #    (readout/interaction_learning.py:621).
    ("reservoir", "recurrent_pool", "activity_out", "interaction_learning", "features_in"),
    # 5. Brain -> Readout neurons, tuned by a learning rule: the RPE third factor
    #    (dopamine_nuclei.da_out, T029) gating the readout learner's R-STDP
    #    (posed_problem.py:666-688).
    ("readout", "dopamine_nuclei", "da_out", "interaction_learning", "reward_in"),
    # 6. Readout neurons -> Brain return: GrownReturnPort (growth/grown_code.py:236+) driven
    #    back into the brain's chat learner (posed_problem.py:946-982).
    ("return", "grown_code", "return_out", "interaction_learning", "grown_drive_in"),
)

#: The CONTROL connection: growth_stop's committed T047 subscription, green on the base.
CONTROL_CONNECTION = ("growth_stop lp_in", "learning_progress", "lp_out", "growth_stop", "lp_in")

#: The connections whose natural source holders the frozen atlas does not know
#: (DESIGN-E5.md section 6): honestly absent today; xfail(strict) so landing them without
#: the atlas annex is LOUD, not silent.
ATLAS_BLOCKED = frozenset({"feed", "return"})

#: The lane's own wording for what feed and return wait on.
ATLAS_PENDING_REASON = (
    "atlas annex pending: grown_feed/grown_code unknown to the frozen pre-G8 atlas"
)


def _committed():
    """The committed artifact, loaded exactly as manifest_gate.run loads it (strict=False)."""
    return WiringManifest.load_artifact(strict=False)


def _rebuilt():
    """The manifest the tree WOULD produce: exactly the REGISTRANTS' declare_ports calls."""
    return rebuild_from_registrants()


def _absent(manifest, connections):
    """Every way a connection is undeclared: missing port, wrong kind, missing policy, no edge."""
    out = []
    edges = set(manifest.edges)
    for name, src_f, src_p, dst_f, dst_p in connections:
        src = manifest.ports.get((src_f, src_p))
        dst = manifest.ports.get((dst_f, dst_p))
        if src is None:
            out.append(f"{name}: no port {(src_f, src_p)}")
        elif src.kind != "OUT" or src.delivery_policy is None:
            out.append(f"{name}: source {(src_f, src_p)} is not a policy-declared OUT port")
        if dst is None:
            out.append(f"{name}: no port {(dst_f, dst_p)}")
        elif dst.kind != "IN" or dst.join_policy is None:
            out.append(f"{name}: sink {(dst_f, dst_p)} is not a join-declared IN port")
        if (src_f, src_p, dst_f, dst_p) not in edges:
            out.append(f"{name}: no edge {(src_f, src_p)} -> {(dst_f, dst_p)}")
    return out


def test_control_growth_stop_entry_found_by_the_same_lookup():
    """CONTROL (green on base): the same lookup finds growth_stop's committed lp_in edge."""
    assert _absent(_committed(), (CONTROL_CONNECTION,)) == []


@pytest.mark.parametrize(
    "name,src_f,src_p,dst_f,dst_p",
    [
        pytest.param(
            name,
            src_f,
            src_p,
            dst_f,
            dst_p,
            marks=pytest.mark.xfail(strict=True, reason=ATLAS_PENDING_REASON),
        )
        if name in ATLAS_BLOCKED
        else (name, src_f, src_p, dst_f, dst_p)
        for name, src_f, src_p, dst_f, dst_p in ENGINE_CONNECTIONS
    ],
)
def test_engine_connection_is_a_manifest_entry(name, src_f, src_p, dst_f, dst_p):
    """One owner-drawn connection per test: its ports and edge are in the registrant rebuild."""
    missing = _absent(_rebuilt(), ((name, src_f, src_p, dst_f, dst_p),))
    assert missing == [], (
        f"engine connection {name!r} missing from the wiring manifest: {missing}"
    )


def test_rebuilt_manifest_is_check_clean_with_the_four_entries():
    """The four landed entries are atlas-green: the rebuild passes all five manifest checks."""
    findings = _rebuilt().all_findings()
    assert findings == [], "the rebuilt manifest has red findings: " + "; ".join(findings)
