"""LANE E5: the six owner-drawn engine connections as wiring-manifest entries.

The owner's engine drawing (specs/022-unified-brain-arc/evidence/engine-structure-2026-09-25.md
section 1) names six connections -- posed problem, feed, transport, reservoir, readout,
return -- and NONE was declared in the wiring manifest at lane start, so "wired and charged"
(docs/POLICIES.md P4d) could not be checked for any of them. DESIGN-E5.md (worktree root) is
the design; this test is ONE TEST PER CONNECTION (parametrized).

LOOKED UP WHERE: each connection is asserted against the REGISTRANT REBUILD
(manifest_gate.rebuild_from_registrants()) -- the manifest the tree WOULD produce. That
exercises the declare_ports functions AND the REGISTRANTS rows that reach them: a declaration
without its registrant row is invisible to the rebuild, which is exactly the failure the
forbidden import-scan (T016) would hide. The COMMITTED artifact (tools/wiring_manifest.nir)
is held to the rebuild by manifest_gate's own DIVERGENCE red -- regenerating the artifact in
the same commit is the repo's rule, and the exact command is in LANE-REPORT-E5.md.

PHASE 3 (owner ruling D-543, "Yes, annex them"): the atlas blocker that kept feed and return
xfail(strict) is DISCHARGED the way DESIGN-E5.md section 6 disposition 1 proposed -- a SCOPED
region annex (brain_atlas.GROWN_NEURON_ANNEX: exactly grown_feed + grown_code -> "cortex",
the EXISTING region that holds the grown units; NO invented "growth" label), a separate table
region_of reads in the same shape as LEGACY_TRAIN_TIER, editing no frozen LEGACY table. So
all six connection tests now assert green with the entries' NATURAL holders, and the xfails
are removed: an XPASS-tolerant leftover would hide a regression, and an entry that cannot
pass with its natural holder must red, not xfail.

THE NEW RED THIS PHASE OWES (test_an_unannexed_module_still_fires_region_check): the annex is
SCOPED, not an open door. A port declared by a module that is in NEITHER the frozen tables NOR
the annex (readout's posed_problem -- a real module the posed path executes, never annexed)
must STILL fire region_check; the control arm declares the same port shape on the annexed
grown_feed and must produce no finding, so the red is attributed to the annex's scope, not to
a broken check.

PHASE 4 (review fixes, boards #13015 reviewer-b / #13019 reviewer): two reviewer conditions
land as declaration honesty fixes plus ONE TEST PER FIX. (1) the posed-problem ports: every
live problem_id is a STRING (taught_problems.PROBLEMS, "i.3", "c1d"), so the phase-2 dtype
"i8" claimed an integer event-tag payload nothing carries; the manifest has no string or key
dtype, so the honest supported declaration is the repo's symbolic-token row (f4 + EVENT, the
broadcast_out TYPE HONESTY precedent) and a key dtype is recorded as a model finding.
(2) reward_in's unit: da_out is truly the [0,1] DA level and the SIGN is added off-wire
(BrainProducer.to_signed), while check_types allows only unit EQUALITY along an edge -- so
level01 stays, the signed-consumer mismatch is disclosed as a finding, and no unit is
invented. Both tests below pin the new declarations; each reds if its old wrong declaration
comes back.

CONTROL -- test_control_growth_stop_entry_found_by_the_same_lookup (UNCHANGED from phase 1):
growth_stop's committed T047 subscription is found by the SAME lookup in the COMMITTED
artifact, so the lookup itself is proven on an entry that IS committed.

What NONE of this shows: charge. A declared port is anatomy, not liveness -- P3's
"registration alone never greens a region" -- and the measured attribution is
instruments/port_charge_probe's to make (T022). No claim is made here that any test passes:
the orchestrator runs everything between rounds.
"""

import pytest

from snn_data_lake.brain_atlas import region_of
from snn_data_lake.engine.wiring_manifest import Port, WiringManifest
from snn_data_lake.gates.manifest_gate import rebuild_from_registrants

#: One row per owner-drawn connection: (name, src_faculty, src_port, dst_faculty, dst_port).
#: The endpoint names are DESIGN-E5.md section 3, pinned so phase 3 cannot land a different
#: anatomy than the one designed; the region labels are deliberately NOT pinned here (the
#: annex's ruling is pinned in test_an_unannexed_module_still_fires_region_check instead).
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
    ENGINE_CONNECTIONS,
)
def test_engine_connection_is_a_manifest_entry(name, src_f, src_p, dst_f, dst_p):
    """One owner-drawn connection per test: its ports and edge are in the registrant rebuild."""
    missing = _absent(_rebuilt(), ((name, src_f, src_p, dst_f, dst_p),))
    assert missing == [], f"engine connection {name!r} missing from the wiring manifest: {missing}"


def test_rebuilt_manifest_is_check_clean_with_the_six_entries():
    """The six declared entries are atlas-green: the rebuild passes all five manifest checks."""
    findings = _rebuilt().all_findings()
    assert findings == [], "the rebuilt manifest has red findings: " + "; ".join(findings)


def test_an_unannexed_module_still_fires_region_check():
    """RED phase 3: an unannexed module's port still fires region_check; the control does not."""
    assert region_of("posed_problem") is None, (
        "posed_problem is neither a frozen-label nor an annexed module; if region_of now "
        "resolves it, the atlas vocabulary grew and this pin must be re-read, not deleted"
    )

    def probe(declaring_module):
        """One OUT port declared on `declaring_module`, claiming the annex label it lacks."""
        manifest = WiringManifest()
        manifest.declare_port(
            declaring_module,
            Port(
                name="probe_out",
                region="cortex",
                shape=(1,),
                dtype="f4",
                unit="drive",
                encoding="VEC_DENSE",
                kind="OUT",
                declaring_module=declaring_module,
                delivery_policy="all-or-none",
            ),
        )
        return manifest

    red = probe("posed_problem").region_check()
    assert red, "region_check went deaf: a port on an unannexed module must still fire it"
    assert all("posed_problem" in f for f in red), red
    assert probe("grown_feed").region_check() == [], (
        "the CONTROL arm reds: the annexed module's label no longer matches -- the annex and "
        "its port declaration have diverged"
    )


def _port(port, **overrides):
    """Re-declare a rebuilt port as a constructed Port (Port's own to_dict round-trip shape)."""
    d = port.to_dict()
    d["shape"] = tuple(d["shape"])
    d.update(overrides)
    return Port(**d)


def test_problem_ports_do_not_claim_an_integer_payload():
    """FIX 1: the posed-problem ports declare the STRING problem key, not an int event tag.

    Every live problem_id is a string key into taught_problems.PROBLEMS ("i.3", "c1d",
    readout/taught_problems.py:285-294), so the phase-2 dtype "i8" claimed an integer
    event-tag payload nothing carries -- the reviewer condition this fix discharges. Port
    validates only encoding and kind, never dtype (engine/wiring_manifest.py:60, :83), and
    no string or key dtype exists; the honest declaration in the supported vocabulary is
    the repo's symbolic-token row (broadcast_out's TYPE HONESTY precedent): f4 + EVENT.
    RED ON THE BASE for the right reason: both endpoints still declare the old i8 row, and
    halving the fix (one endpoint only) reds check_types as a dtype mismatch the existing
    check-clean test already holds visible.

    RE-READ 2026-12-05 (GAP5 V1, reviewers C + D, option A), as this pin asked: a real key
    dtype landed (wiring_manifest.KEY_DTYPE), so both endpoints declare "key" -- still not
    an integer (i8 stays struck), and no longer the f4 stand-in."""
    rebuilt = _rebuilt()
    for key in (("brain", "problem_out"), ("growth_stop", "problem_in")):
        port = rebuilt.ports[key]
        assert port.encoding == "EVENT", (
            f"{key}: the posed-problem payload is a symbolic token; losing EVENT drops the "
            "one marker the manifest has for it"
        )
        assert port.dtype == "key", (
            f"{key}: dtype {port.dtype!r} -- the pose is the STRING taught_problems key and "
            "rides as wiring_manifest.KEY_DTYPE; i8 re-claims the integer event tag the "
            "reviewer struck, f4 the stand-in the key dtype replaced"
        )
        assert port.unit == "problem_id"


def test_reward_in_names_the_wire_and_the_sign_stays_off_wire():
    """FIX 2: reward_in's unit stays the WIRE's ([0,1] DA level); the signed factor is off-wire.

    da_out is the [0,1] phasic DA level (da_level rectifies and clips,
    faculties/dopamine_nuclei.py:126-129) and the -1.0 deposit factor is added beyond the
    port (BrainProducer.to_signed, instruments/g5_readout_cells.py:619-623); check_types
    allows only unit EQUALITY along an edge, so level01 is the only unit reward_in may
    carry while da_out keeps it, and inventing a signed unit is refused. This pin holds
    the disclosure's facts mechanically so the old silent mismatch cannot come back as
    EITHER a re-declared unit (reds the equality arm) or a mechanism finally matching the
    [0,1] claim (reds the deposit arm: a reachable scalar feedback of -1.0 must reach the
    R-STDP gate unchanged)."""
    rebuilt = _rebuilt()
    da_out = rebuilt.ports[("dopamine_nuclei", "da_out")]
    reward_in = rebuilt.ports[("interaction_learning", "reward_in")]
    assert da_out.unit == reward_in.unit == "level01", (
        "the wire's unit must stay level01 at BOTH ends -- any other pair either reds "
        "check_types (the constructed control below) or re-opens the mismatch silently"
    )
    assert ("dopamine_nuclei", "da_out", "interaction_learning", "reward_in") in rebuilt.edges

    from snn_data_lake.faculties.dopamine_nuclei import DopamineNuclei

    nucleus = DopamineNuclei(seed=0)
    assert nucleus.da_level(1e6) == 1.0 and nucleus.da_level(-1e6) == 0.0, (
        "da_level must rectify and clip -- a source that could go negative would make the "
        "declared level01 false of the wire"
    )

    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    learner = SpikingInteractionLearner(["a", "b"], n_in=8, seed=0)
    learner.interact([float(i) for i in range(8)], -1.0)
    assert learner._last[3] == -1.0, (
        "the deposit's third factor must stay SIGNED: clipping it to [0,1] would make the "
        "declared level01 true by editing the mechanism -- the exact disclosure this test "
        "holds in place instead"
    )

    fresh = WiringManifest()
    fresh.declare_port("dopamine_nuclei", _port(da_out))
    fresh.declare_port("interaction_learning", _port(reward_in, unit="signed01"))
    fresh.declare_edge("dopamine_nuclei", "da_out", "interaction_learning", "reward_in")
    unit_reds = [f for f in fresh.check_types() if "unit" in f]
    assert unit_reds, (
        "the CONTROL: a consumer-only honest signed unit must red under the manifest's "
        "own check -- the disclosed finding is the only disposition available"
    )
    assert _port(reward_in).unit == "level01", "the unmodified declaration must round-trip"
