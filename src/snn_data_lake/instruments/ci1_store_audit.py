# distinct-from: instruments/ci1_census.py -- the STATIC R-L5 census of readers of four named stores; this is the RUNTIME s3.8 census of sequence-holding attributes on a ticking CI1 brain
# distinct-from: instruments/sleep_pruner_census.py -- a sleep-pruning workload driver; no store enumeration
# distinct-from: faculties/theta_gamma_code.py -- a working-memory readout of its own items; not an audit
# distinct-from: faculties/reasoning_curriculum.py -- a rote-memoriser control learner; not an audit
# distinct-from: faculties/quality_diversity.py -- a QD search loop; not an audit
# distinct-from: sensorimotor/organoid_ingest.py -- a licence-string normaliser; unrelated
"""CI1's closed store-audit census (CI1 PREREG v6, frozen sha256 1ee6d48e...d408; s3.8 and 0b item 2b).

On a ticking CI1 brain it enumerates every list/deque attribute holding two or more items on the Brain, the arm loop,
the arm learner and the grower, and requires each to have a row in TABLE with a disposition: COVERED (by the
origin-tagged ledger), CANNOT CARRY (with the reason), DISABLED, or OWED (not yet adjudicated: a BLOCKER before data; the nine rows found on 2026-12-04 are the builder's
proposed dispositions, read from brain.py's writers and readers, owed both reviewers' acks in the CI1 A-section J1;
s3.8 "a store the census finds that has no row here is a BLOCKER"). Known positives it must find: the grower buffer
(_buf_x / _buf_y), and after a refit the growth gate's state (_growth_stop). Scope, disclosed: lists/deques of >= 2
items on four objects, plus the named refit-read objects; nothing else is enumerated. The pool's restored state (0b 2b) is a lake record, not a list, and is audited in TABLE by name.
"""

import collections

COVERED, CANNOT, DISABLED, OWED = "COVERED", "CANNOT CARRY", "DISABLED", "OWED"
KNOWN_POSITIVES = (("grower", "_buf_x"), ("grower", "_buf_y"))
#: reviewer A (CI1 A-section r0, J1): state the grower's REFIT reads, not lists: every refit calls _growth_gate_verdict,
#: which feeds _growth_stop (evidence restored from the lake) and reads the brain's _lp facade. Known positive: _growth_stop.
REFIT_READ = (("brain", "_growth_stop"), ("brain", "_lp"))
REFIT_KNOWN_POSITIVE = ("brain", "_growth_stop")

TABLE = {
    ("grower", "_buf_x"): (COVERED, "the grower's refit buffer; ledger site (iii)"),
    ("grower", "_buf_y"): (COVERED, "the buffer's class targets; ledger site (iii)"),
    ("grower", "_buf_s"): (COVERED, "CI0's per-pair task scope, read by the scoped refit"),
    ("grower", "_buf_o"): (COVERED, "CI0's per-pair origin, read by the ledger"),
    ("grower", "_prev"): (
        CANNOT,
        "the live chain's last percept; break_chain clears it at every recording (K1)",
    ),
    ("brain", "_episode_window"): (CANNOT, "s3.8 row 7b: episode records feed chat recall only"),
    ("grower", "trajectory"): (
        CANNOT,
        "(tick, n_units, held-out acc) per refit; the growth gate's evidence; scalars, no sample or latent",
    ),
    ("grower", "baselines"): (CANNOT, "held-out baseline accuracies per refit; scalars, no sample"),
    ("grower", "_placement"): (
        CANNOT,
        "each grown unit's (depth, layer, sign) home; structural labels, no sample",
    ),
    ("brain", "_growth_stop"): (
        CANNOT,
        "growth-gate evidence (per-region trajectory statistics, restored from the lake) decides IF the grower grows; "
        "a scalar progress record, not a past sample or latent; disclosed as a cross-task capacity channel",
    ),
    ("brain", "_lp"): (
        CANNOT,
        "learning-progress facade fed the percept surprise; read by the growth gate; scalar EMAs, no sample",
    ),
    ("brain", "reservoir_pool.json"): (
        CANNOT,
        "0b 2b: restored pool state, plus the eval pool drive; phi is not consumed in v1",
    ),
    ("brain", "grid_readers.json"): (
        CANNOT,
        "GD (T146): held grid readers, written and read only by answer_grid_task and rebind_grid_held (readout "
        "weights over a reservoir copy; a rebind replays only the set's own stored demos); CI1 answers no grid "
        "task, so it holds none, and nothing the grower or the arm learner reads",
    ),
    ("brain", "_cf_prev"): (
        CANNOT,
        "counterfactual forward model's last latent (_cfsim.learn); trains its own model, never grower.observe's args",
    ),
    ("brain", "_explore"): (
        CANNOT,
        "the default loop's rotating stimuli; unused as the percept when the CI1 harness's percept_source feeds frames",
    ),
    ("brain", "_gsm_prev"): (
        CANNOT,
        "the self-model's previous self-signal (_gsm.predict); its own model only",
    ),
    ("brain", "_ll_tasks"): (
        CANNOT,
        "lifelong-learning's own synthetic task set (_ll.rebuild_memory); no SHD frame or class",
    ),
    ("brain", "_patterns"): (
        CANNOT,
        "the attractor demo's three fixed patterns (attractor.store / accuracy); constant, no input history",
    ),
    ("brain", "_task_film"): (
        CANNOT,
        "task-set FiLM payload -> _task_pref -> action eligibility; action selection only",
    ),
    ("brain", "_task_pref"): (
        CANNOT,
        "task-set preference -> elig['taskset'] in action selection; action selection only",
    ),
    ("brain", "_xmodal_bound_hist"): (
        CANNOT,
        "cross-modal binding telemetry (state() mean); read by nothing that learns",
    ),
    ("grower", "_unit_ids"): (
        CANNOT,
        "PERSISTED and RESTORED (compose 2026-12-10, A+B): each active row's unit id, written in the growth "
        "blob (unit_ids) and checked at restore against the journal's live births, unique per lake (guard 2, "
        "grower.check_active: the one-grower R-KEY-UNIQUE); identities, no sample. Red: "
        "test_ci1_store_audit::test_unit_ids_persist_restore_and_a_duplicate_is_refused",
    ),
    ("grower", "refit_records"): (
        CANNOT,
        "EPHEMERAL (compose 2026-12-10, A+B): GAP4's per-refit diagnostics (counts, causes, timings), never "
        "written to the lake and never read by restore or replay; read only by reports (starvation_reading, "
        "the T4 bench). Red: test_ci1_store_audit::test_refit_records_are_ephemeral_and_restore_never_reads_them",
    ),
    ("learner", "prototypes"): (
        CANNOT,
        "the arm learner's prototypes give the unit id; under CI1 the grower target is the CLASS label (brain.py _wake_tick: target = self._grower_target)",
    ),
}


def find_stores(brain):
    """[(owner, attribute, length)] of list/deque attributes with >= 2 items."""
    objs = {
        "brain": brain,
        "arm": getattr(brain, "brain", None),
        "grower": getattr(brain, "neuro", None),
    }
    arm = getattr(objs["arm"], "arm", None)
    objs["learner"] = getattr(arm, "learner", None)
    found = []
    for owner, obj in objs.items():
        if obj is None:
            continue
        for name, value in sorted(vars(obj).items()):
            if isinstance(value, list | collections.deque) and len(value) >= 2:
                found.append((owner, name, len(value)))
    return found


def audit(brain, after_refit=False):
    """{'missing_positives', 'unlisted', 'owed'}: all empty = the table is closed for this run."""
    found = {(o, n) for o, n, _ in find_stores(brain)}
    found |= {(o, n) for o, n in REFIT_READ if getattr(brain, n, None) is not None}
    positives = KNOWN_POSITIVES + ((REFIT_KNOWN_POSITIVE,) if after_refit else ())
    return {
        "missing_positives": [k for k in positives if k not in found],
        "unlisted": sorted(k for k in found if k not in TABLE),
        "owed": sorted(k for k, (d, _r) in TABLE.items() if d == OWED),
    }


def main() -> int:
    """No-brain self-check on a stub: an unlisted store and a missing known positive are both reported."""

    class _O:
        pass

    brain, grower = _O(), _O()
    grower._buf_x, grower._buf_y, grower._mystery = [1, 2], [3, 4], [5, 6]
    brain.neuro = grower
    out = audit(brain)
    assert out["unlisted"] == [("grower", "_mystery")] and out["missing_positives"] == []
    del grower._buf_y
    assert audit(brain)["missing_positives"] == [("grower", "_buf_y")]
    print("ci1_store_audit: unlisted stores and missing known positives are reported")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
