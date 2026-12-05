"""D10 pilot harness, to PREREG f21474aa49f6 (A4 items 1-11, A5 items 12-14, A7 items 15-16, A8 items 17-19 with the
A8.9 VOID rules (i)-(iii); A6 WITHDRAWN).

Previous versions: pilot.ccea08e4a9b6.py (before A8), pilot.adaa81fc123b.py (kept beside this file, unchanged).
A8 (items 17-19): in TRAIN, after each teach episode the harness runs one chat `learn_turn` per turn (chat_out_teach),
so the grown `out` is taught and travels in the actor state; KP-out (deposit calls >= 1, out_max > 0) on both trees;
per-arm `out` digest in `_eval`; out = 0 is VOID. A8.9: (i) context owner, (ii) return weights unchanged across the
out-teach, (iii) the saved actor's out == the context's out after the last sync. Selfcheck reds in _selfcheck_a8.

Lives OUTSIDE both repos. Every arm runs in its own python process with ONE tree's src on PYTHONPATH
(apical = worktree b2-d10-1106, additive = control b2-d10ctl-1106 at 2f5a9c22); each head prints and
asserts every snn_data_lake module's __file__; each brain gets its own throwaway home.

Modes:
  --selfcheck            WT tree: every red is SHOWN firing (synthetic plants + constructed real-brain fixtures).
  --selfcheck-ctl        CTL tree: import check + the item-3 bug red (old pattern raises, new pattern does not).
  --run OUT.json --fixture-probe WT.json CTL.json --birth-probe WT.json CTL.json
                         the pilot. NOT before reviewer-4 code AGREE, the A5.1 probe ("differ" on both trees),
                         the census and the A4.3 birth probe with reviewer-4's acceptance (A5.5 / A7.6).
  --child-train / --child-eval   internal: one process per arm (spawned by --run).
  The A5.1 fixture probe and the A4.3 birth probe live in d10_probes.py (same code AGREE).

Design per (seed, problem):
  train : each tree trains its own state from ZERO-BORN return rows (A7.2): state A on WT (apical), state B on CTL.
          C1 (A7.2): before teach, intact == neutered brain answer on every on-target text, else VOID.
          TEACH_EPOCHS = 1 (A4.5). Learning assert: max(port.weights) > 0 and some weight != born (A4.5/A7.2).
  eval  : each tree restores each state into a PosedActor (PosedActor.restore, digest-checked), and reads the
          BRAIN's answer (A4.6): brain._g9_publish_context(actor) then brain.brain._ixn.route_text(text) in a fresh
          make_brain(seed) of that tree. INSTALL ROUTE (A4.6, owed reviewer-4 acceptance): the restored actor is
          published as the chat52 context; it is NOT inserted into brain._g9_actors. The actor's own read answer is
          the secondary column. Every read is rolled back (A4.4 regime 1); one un-rolled read per arm (regime 2).
          On-target = the 4 im.TEXTS (held-out ORDER only, A4.2); off-target = OFF_TARGET_TEXTS (A4.1).
The pilot measures the paired SD and gates the ARC7 push only (A4.8); it is never a null.
"""

import argparse
import contextlib
import hashlib
import json
import math
import os
import pickle
import random
import statistics
import subprocess
import sys
import tempfile
import time

WT = "D:/AI-project/lanes/b2-d10-1106"
CTL = "D:/AI-project/lanes/b2-d10ctl-1106"
PY = "D:/AI-project/spiking-neural-data-lake/.venv-lake/Scripts/python.exe"
PREREG_SHA12 = "f21474aa49f6"  # PREREG.md with A8 + A8.9 appended (85,889 B); c52b66a50a2f is its A7 prefix

#: A3: closed literal list, never iterated from tp.PROBLEMS.
PILOT_PROBLEMS = ("ii.xor", "ii.twin")
#: A4.5: census-clean pilot seeds, and the replacement list consumed ONLY by learning-assert drops (A7.1).
PILOT_SEEDS = (9048, 9049, 9050, 9051, 9052, 9053, 9054, 9055)
REPLACEMENT_SEEDS = (9056, 9057, 9058, 9059, 9060, 9061, 9062, 9063)
#: A4.5: one-shot pilot constant. One teach_epochs(seed, 1) epoch = one complete pass over the 4 teach items
#: (taught_problems.py:103-114), the smallest complete exposure (P1 amendment item 3); the reviewed _teach teaches
#: ONE episode; the canonical adapter's construction epoch is exactly one (growth_loop.py:672-674).
#: NOT im.TEACH_EPOCHS = 400 (G1(c)'s schedule, a different job).
TEACH_EPOCHS = 1
SPLIT = "validation"
#: A4.1: the off-target list, literal, in im.UV order (dc.TEXTS_AII; chosen by source rule, before any output).
OFF_TARGET_TEXTS = (
    "ram cup emu cod",
    "ram cup cod emu",
    "cup ram emu cod",
    "cup ram cod emu",
)
#: A7.2: every return row is born at 0.0 on both trees (the 437-replacement form).
BORN_RETURN_WEIGHT = 0.0
#: A5.2: the fixed event_id of the control pass.
FIXED_EID = "d10-pilot-eval-fixed"
#: A7.3: the all-equal bar on the per-unit relative spread s_j.
SPREAD_BAR = 1e-9
#: s4 / A1.Q4 claims (fixed before data).
E1_EFFECT, E2_MARGIN, HARM_BAR = 0.05, 0.02, 0.02
ALPHA_FIRST, POWER = 0.025, 0.8
REVERT = "REVERT off int3 (own gated commit); owner decides"
#: reviewer-2 P3-1 (BINDING, #9372) / reviewer-4 C1 (#9562): a positive pilot reading is never a plain SHIP. The words
#: name the restriction (a), and a pilot PASS alone never re-lands D10 (b).
HARNESS_TAUGHT = "with harness-taught grown out (A8.1)"
POSITIVE = (
    f"PASS GIVEN HARNESS-TAUGHT GROWN OUT (A8.1): {HARNESS_TAUGHT}; no landing until A8.7.1 is closed in src "
    "(a real engine call site on the posed path + a reachability test, or a restricted claim ruled by reviewer-2 "
    "and the orchestrator) (P3-1b)"
)
PILOT_NOTE = (
    "PILOT: paired SD + ARC7 push gate only; never a confirmatory reading and never a deletion (A4.8). "
    f"Every reading is {HARNESS_TAUGHT}: the posed teach path alone never deposits on the grown out (A8.7.1)."
)


def require_restricted_positive(decision):
    """P3-1(a): a positive decision must carry the harness-taught words and never read as a bare SHIP."""
    if decision != REVERT and (
        HARNESS_TAUGHT not in decision or "SHIP" in decision.upper()
    ):
        raise Void(
            f"VOID: P3-1 positive decision lacks the harness-taught restriction or reads SHIP: {decision!r}"
        )
    return decision


def push_decision(mean_gap):
    return require_restricted_positive(POSITIVE if mean_gap > 0 else REVERT)


VOID_RC = 3


class Void(Exception):
    """Any VOID: no push decision is read (A4.8)."""


class TransplantMismatch(Void):
    pass


# ---------------------------------------------------------------- canonical state digest
def canon(obj):
    """A type-exact canonical form: tuple/list/dict kept distinct, floats by repr, numpy arrays by bytes."""
    if isinstance(obj, dict):
        return ("dict", tuple(sorted((canon(k), canon(v)) for k, v in obj.items())))
    if isinstance(obj, tuple):
        return ("tuple", tuple(canon(x) for x in obj))
    if isinstance(obj, list):
        return ("list", tuple(canon(x) for x in obj))
    if isinstance(obj, float):
        return ("float", repr(obj))
    if hasattr(obj, "tobytes") and hasattr(obj, "dtype"):
        return ("ndarray", str(obj.dtype), tuple(obj.shape), obj.tobytes().hex())
    if hasattr(obj, "__dataclass_fields__"):
        return (type(obj).__name__, canon(obj.__dict__))
    text = repr(obj)
    if " at 0x" in text:  # an identity repr would make the digest process-dependent
        raise TypeError(f"state carries a non-canonical object {type(obj).__name__}")
    return (type(obj).__name__, text)


def digest(state):
    return hashlib.sha256(repr(canon(state)).encode()).hexdigest()


def require_same(expected_digest, state, where):
    got = digest(state)
    if got != expected_digest:
        raise TransplantMismatch(
            f"VOID: {where}: state digest {got[:12]} != saved {expected_digest[:12]}"
        )


def state_digest(brain, actor):
    """A4.4 digest scope: actor.state_dict() AND what route_text reads (chat52 learner + published context).

    Taken at a CANONICAL publish (the actor's state, intact), so the per-read context changes cannot trip it."""
    snap = actor.snapshot()
    try:
        actor_state = actor.state_dict()
        actor.return_neutered = False
        brain._g9_publish_context(actor)
        ixn = brain.brain._ixn
        parts = (actor_state, ixn._snapshot(), ixn._g9_context)
    finally:
        actor.rollback(snap)
    return digest(parts)


# ---------------------------------------------------------------- statistics (pilot readouts)
def chi2_lower(p, df):
    """Lower p-quantile of chi2(df): scipy if present, else Wilson-Hilferty (recorded in the output)."""
    try:
        from scipy.stats import chi2

        return float(chi2.ppf(p, df)), "scipy"
    except ImportError:
        z = statistics.NormalDist().inv_cdf(p)
        return df * (
            1 - 2 / (9 * df) + z * math.sqrt(2 / (9 * df))
        ) ** 3, "wilson-hilferty"


def sd_upper80(sd, k):
    """A1.Q4: sd_u = sd * sqrt((k-1) / chi2_{0.20; k-1})."""
    q, how = chi2_lower(0.20, k - 1)
    return sd * math.sqrt((k - 1) / q), how


def fixed_n(sd_u, effect, alpha=ALPHA_FIRST, power=POWER):
    nd = statistics.NormalDist()
    if sd_u == 0:
        return 2
    return math.ceil(((nd.inv_cdf(1 - alpha) + nd.inv_cdf(power)) * sd_u / effect) ** 2)


def paired(xs):
    k = len(xs)
    mean = statistics.fmean(xs)
    sd = statistics.stdev(xs) if k > 1 else 0.0
    t = mean / (sd / math.sqrt(k)) if sd > 0 else (math.inf if mean > 0 else 0.0)
    return {"k": k, "mean": mean, "sd": sd, "t": t}


def floor_passes(gaps, crit):
    """A2.B3 E2 floor (CONFIRMATORY ONLY, A4.8): one-sided paired t of the gap against 0 at a look's critical value."""
    return paired(gaps)["t"] > crit


# ---------------------------------------------------------------- A7.3 spread bar (shared with d10_probes.py)
def spread(values):
    """s_j = (max - min) / max|v|, and 0 when every v is 0 (A7.3)."""
    values = list(values)
    scale = max(abs(v) for v in values)
    return 0.0 if scale == 0 else (max(values) - min(values)) / scale


def all_equal(table):
    """table: {unit_id: [v_j(x) for x in texts]} -> True when s_j < SPREAD_BAR for every unit (A7.3)."""
    return all(spread(vs) < SPREAD_BAR for vs in table.values())


def require_kp_sighted(kp_table):
    """A7.3: KP-a vs KP-b must give s_j >= SPREAD_BAR on at least one unit, else the probe is blind (VOID)."""
    if all_equal(kp_table):
        raise Void(
            "VOID: fixture probe blind: KP-a and KP-b read all-equal under the A7.3 bar"
        )


# ---------------------------------------------------------------- tree / problem helpers
def tree_head(tree):
    src = os.path.join(tree, "src")
    sys.path.insert(0, src)
    import snn_data_lake

    show(snn_data_lake, src=src)
    return src


def show(*modules, src=None):
    """Print each module's __file__ and assert it lives under the tree's src (proves which tree was imported)."""
    src = src or os.path.join(os.environ.get("D10_TREE", WT), "src")
    for mod in modules:
        print(f"{mod.__name__}.__file__ = {mod.__file__}", flush=True)
        if not os.path.normcase(os.path.abspath(mod.__file__)).startswith(
            os.path.normcase(os.path.abspath(src))
        ):
            raise SystemExit(f"wrong tree loaded: {mod.__file__} not under {src}")


def problem(pid):
    """A3: identity check at load; a missing id is VOID, never substituted."""
    from snn_data_lake.instruments import taught_problems as tp

    if pid not in PILOT_PROBLEMS or pid not in tp.PROBLEMS:
        raise Void(f"VOID: pilot problem {pid!r} missing")
    obj = tp.PROBLEMS[pid]
    if obj is not tp.PROBLEMS[pid] or obj.id != pid:
        raise Void(f"VOID: problem identity {pid!r}")
    return obj


def on_texts():
    from snn_data_lake.instruments import inseparable_mapping as im

    return tuple(im.TEXTS[uv] for uv in im.UV)


def off_target_texts(texts=OFF_TARGET_TEXTS):
    """A4.1 load asserts; any failure is VOID, never substituted."""
    from snn_data_lake.instruments import delayed_cue as dc
    from snn_data_lake.instruments import inseparable_mapping as im

    if tuple(texts) != tuple(dc.TEXTS_AII[uv] for uv in im.UV):
        raise Void("VOID: OFF_TARGET_TEXTS != dc.TEXTS_AII in im.UV order")
    if set(texts) & set(im.TEXTS.values()):
        raise Void("VOID: OFF_TARGET_TEXTS overlap im.TEXTS")
    if set(dc.WORDS_AII) & set(im.WORDS):
        raise Void("VOID: WORDS_AII overlap im.WORDS")
    return tuple(texts)


def on_items(prob, seed):
    """(text index, read index, text, label) for the registered held-out ORDER read (A4.2)."""
    texts = on_texts()
    seen, out = {}, []
    for episode in prob.episodes(seed, SPLIT):
        text = episode[-1].text
        if text not in texts:
            raise Void(f"VOID: on-target probe {text!r} not in im.TEXTS")
        t = texts.index(text)
        i = seen.get(t, 0)
        seen[t] = i + 1
        out.append((t, i, text, episode[-1].label))
    return out


def off_items(seed):
    """A4.1: each OFF text as one probe turn, PASSES passes (order rule as Problem._episodes), labels dc.label_aii."""
    from snn_data_lake.instruments import delayed_cue as dc
    from snn_data_lake.instruments import inseparable_mapping as im
    from snn_data_lake.instruments import taught_problems as tp

    texts = off_target_texts()
    rng = random.Random(seed + tp.SPLIT_OFFSETS[SPLIT])
    return [
        (t, k, texts[t], dc.label_aii(*im.UV[t]))
        for k in range(tp.PASSES)
        for t in rng.sample(range(len(texts)), len(texts))
    ]


def event_id(seed, pid, split, t, i):
    """A5.2: a function of (seed, problem, split, text index, read index) ONLY: identical in every arm/state/tree."""
    return f"d10-pilot-eval-{seed}-{pid}-{split}-{t}-{i}"


# ---------------------------------------------------------------- bind / brain observable
def bind(brain, prob, seed, born_weight=BORN_RETURN_WEIGHT):
    """test_g9_posed_actor._bind's factory shape (A3), parameterized by problem and seed; return rows born at
    `born_weight` (A7.2: 0.0 on both trees; another value only in selfcheck plants)."""
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
    from snn_data_lake.readout.posed_problem import unit_rows
    from snn_data_lake.substrate import home

    labels = tuple(brain.brain._ixn.responses)
    n = 2
    units = tuple(
        GrownUnit(
            i, (0.1,) * 52, 0.5, 12, -1 if i == n - 1 else 1, (0.0,) * len(labels)
        )
        for i in range(n)
    )
    ledger = Ledger(home.knowledge_path(), BudgetValues(52, None))
    ledger.open_problem(prob.id, prob.n_teach_codes(0))
    # 9000 = the copied _bind site constant (A4.5 pairing note), identical in every cell, not a recording seed.
    admission = make_admission(
        site=(0.5 / 14, 1.5 / 4), centre_um=(0.0, 0.0), density_per_mm2=2.7e4, seed=9000
    )
    rows, ticket = admission(
        units,
        prob.id,
        0,
        resolve_problem=lambda p: p == prob.id,
        known_unit=ledger.known_unit,
    )
    ledger.record_units(units, rows, prob.id, 0)
    ledger.record_spend(prob.id, n, 3)
    ticket.consume(rows)
    factory = {
        "problem_id": prob.id,
        "labels": list(labels),
        "seed": seed,
        "arm": "RSTDP_BRAIN",
        "population_origin": "born",
        "units": unit_rows(units),
        "birth_rows": list(ledger.birth_records().values()),
        "w_feed": [[0.0] * n for _ in range(256)],
        "t_post_g": float(max(u.window for u in units) + 3),
        "source_signs": {label: 1 for label in labels},
        "attachments": [
            {
                "source": lb,
                "target": u.unit_id,
                "sign": 1,
                "weight": float(born_weight),
                "delay": 0,
                "receipt": "1" * 64,
            }
            for lb in labels
            for u in units
        ],
        "out_eligible": [[True] * len(labels) for _ in units],
    }
    brain.bind_part_d_reader(factory)
    if brain._r2_fault is not None:
        raise SystemExit(f"bind refused: {brain._r2_fault}")
    return brain._g9_actors[prob.id]


def plant_gain1(gc):
    """Item 3 fix: `_apical_gain` is touched ONLY here, i.e. only on the plant arm (CTL has no such attribute)."""

    @contextlib.contextmanager
    def ctx():
        original = gc._apical_gain
        gc._apical_gain = lambda apical, theta: 1.0
        try:
            yield
        finally:
            gc._apical_gain = original

    return ctx()


def arm_ctx(gc, plant):
    return plant_gain1(gc) if plant else contextlib.nullcontext()


def brain_answer(brain, actor, text, neutered):
    """A4.6 primary observable: publish the actor's context (neutered or not), then the brain's route_text.
    The actor is restored and the intact context re-published, so the brain is left as found."""
    snap = actor.snapshot()
    try:
        actor.return_neutered = neutered
        brain._g9_publish_context(actor)
        return brain.brain._ixn.route_text(text)
    finally:
        actor.rollback(snap)
        brain._g9_publish_context(actor)


def read_value(actor, pid, text, neutered):
    return {
        "op": "read",
        "problem_id": pid,
        "turns": [[text, "probe", None]],
        "shifted_label": None,
        "neuron_mask": [False] * len(actor.reader.learner.neurons),
        "return_mask": [False] * len(actor.port.rows),
        "return_neutered": neutered,
    }


def make_reader(brain, actor, pid, neutered, plant, gc):
    """One rolled-back read (A4.4 regime 1): (brain answer, actor secondary answer) from the same snapshot."""

    def reader(text, eid):
        snap = actor.snapshot()
        try:
            with arm_ctx(gc, plant):
                actor.return_neutered = neutered
                brain._g9_publish_context(actor)
                b = brain.brain._ixn.route_text(text)
                a = actor._effect(read_value(actor, pid, text, neutered), event_id=eid)
        finally:
            actor.rollback(snap)
        return b, a

    return reader


def agreement_pass(reader, items, eid_of):
    """A5.2: paired-id reads, the per-text agreement record, and the fixed-id control pass on disagreeing texts.

    Fixed-id reads agree -> "by construction" (all 4 registered reads kept). Still disagree -> VOID (strict, A7.1)."""
    reads, by_text = [], {}
    for t, i, text, label in items:
        b, a = reader(text, eid_of(t, i))
        reads.append([b, a, label, t, i])
        by_text.setdefault(t, (text, []))[1].append(b)
    record = {}
    for t, (text, answers) in sorted(by_text.items()):
        if len(set(answers)) == 1:
            record[t] = "agree"
            continue
        fixed = [reader(text, FIXED_EID)[0] for _ in answers]
        if len(set(fixed)) != 1:
            raise Void(
                f"VOID: read cell text {t} disagrees under the fixed id {FIXED_EID!r}: {fixed}"
            )
        record[t] = "by_construction"
    return reads, record


def c1_check(answer, texts):
    """A7.2 C1 pre-teach known negative: intact == neutered on every on-target text, else VOID."""
    bad = [x for x in texts if answer(x, False) != answer(x, True)]
    if bad:
        raise Void(f"VOID: C1 pre-teach intact != neutered on {bad}")
    return True


def learned(born, weights):
    """A4.5/A7.2: max(weights) > 0 and some weight != born (the same assert under zero-born; both bind)."""
    return (
        bool(weights)
        and max(weights) > 0.0
        and any(w != b for w, b in zip(weights, born, strict=True))
    )


def plant_equals_neutered(res):
    """A4.8: P0 reads 0 EXACT: per read, the plant's brain answer == the neutered brain answer, else VOID."""
    for split in ("on", "off"):
        plant, neut = res[f"plant_gain1/{split}"], res[f"neutered/{split}"]
        for p, n in zip(plant, neut, strict=True):
            if p[0] != n[0]:
                raise Void(
                    f"VOID: plant answer {p[0]!r} != neutered {n[0]!r} ({split}, text {p[3]}, read {p[4]})"
                )


# ---------------------------------------------------------------- A8 / A8.9: the out-teach (items 17-19)
def return_weights_digest(actor):
    """A8.9 (ii): digest of the return-port weights, the rows the out-teach must NOT train."""
    return digest(list(actor.port.weights))


def out_rows(units):
    """The grown `out` of every unit, exact (tuples of floats)."""
    return tuple(tuple(u.out) for u in units)


def out_max_of(units):
    return max((abs(v) for u in units for v in u.out), default=0.0)


def require_context_owner(ixn, pid):
    """A8.9 (i): the chat learner's grown context belongs to THIS cell's problem, else VOID."""
    ctx = ixn._g9_context
    got = ctx.get("problem_id") if type(ctx) is dict else None
    if got != pid:
        raise Void(f"VOID: A8.9(i) chat context owner {got!r} != cell problem {pid!r}")


def require_return_unchanged(before, after, where):
    """A8.9 (ii): the out-teach must leave the return-port weights byte-identical."""
    if before != after:
        raise Void(
            f"VOID: A8.9(ii) return-weight digest moved across the out-teach ({where})"
        )


def require_out_travels(actor_units, context_units):
    """A8.9 (iii): after the last sync the saved actor's out == the context's out, else VOID."""
    if out_rows(actor_units) != out_rows(context_units):
        raise Void(
            "VOID: A8.9(iii) the saved actor's out != the chat context's out (sync skipped or lost)"
        )


def require_born_zero(tree, born_out_max):
    """D-411 item 7 / A7.2 / A8.3: the known positive moves `out` through TEACHING, never birth: every grown out is born
    at exactly 0.0 on both trees, else VOID (a born-nonzero out would make KP-out pass with no teaching)."""
    if born_out_max != 0.0:
        raise Void(
            f"VOID: A8.3 born out is not 0.0 on {tree}: out_max at bind = {born_out_max}"
        )


def require_kp_out(tree, deposit_calls, out_max):
    """A8.4 KP-out: >= 1 chat_grown_deposit call in train AND out_max > 0 on the saved actor, else VOID (no fallback)."""
    if deposit_calls < 1 or not out_max > 0.0:
        raise Void(
            f"VOID: A8.4 KP-out failed on {tree}: deposit calls={deposit_calls}, out_max={out_max}"
        )


@contextlib.contextmanager
def count_deposits(posed_problem):
    """Count `chat_grown_deposit` calls (A8.5 per-cell log). interaction_learning imports it at call time, so patching
    the module attribute sees every call; the wrapper changes nothing else."""
    original = posed_problem.chat_grown_deposit
    box = {"n": 0}

    def counted(*args, **kwargs):
        box["n"] += 1
        return original(*args, **kwargs)

    posed_problem.chat_grown_deposit = counted
    try:
        yield box
    finally:
        posed_problem.chat_grown_deposit = original


@contextlib.contextmanager
def count_drive(gc):
    """E-ID instrument (g5-reviewer #9782): a test-only wrap of grown_code._drive that COUNTS, never changes, a call.
    Records over every _drive call inside the block: calls, calls with a return context (afferents not None), calls whose
    queue for the unit is non-empty, max |A| (the apical/return potential, same PSP kernel), and, at t == 1, how many
    calls the BASAL drive alone already crosses the threshold (t1_basal_cross of t1): when every first-step call
    crosses on basal alone, the integer first-crossing latency cannot differ between the apical and the additive rule."""
    original = gc._drive
    box = {
        "calls": 0,
        "with_aff": 0,
        "nonempty": 0,
        "max_abs_A": 0.0,
        "min_signed_A": None,  # reviewer-4 T1 #9809: the SIGN of A matters (A < 0 can pull a basal crossing below threshold)
        "max_signed_A": None,
        "t1": 0,
        "t1_basal_cross": 0,
        "t1_cross_actual": 0,  # t == 1 calls whose RETURNED value (the tree's own rule) is >= threshold
        "basal_mismatch": 0,  # reviewer-2 #9819: my recomputed basal sum vs _drive's own afferents=None result (must stay 0)
    }

    def counted(unit, ranks, tau, t, *, afferents=None):
        box["calls"] += 1
        if afferents is not None:
            box["with_aff"] += 1
            queue = afferents.get(unit.unit_id, ())
            if queue:
                box["nonempty"] += 1
                a = sum(w * gc._psp(t - arrival, tau) for arrival, w in queue)
                box["max_abs_A"] = max(box["max_abs_A"], abs(a))
                lo, hi = box["min_signed_A"], box["max_signed_A"]
                box["min_signed_A"] = a if lo is None else min(lo, a)
                box["max_signed_A"] = a if hi is None else max(hi, a)
        value = original(unit, ranks, tau, t, afferents=afferents)
        if t == 1:
            box["t1"] += 1
            base = sum(
                w * gc._psp(t - r, tau) for w, r in zip(unit.w_in, ranks) if w != 0.0
            )
            if base != original(
                unit, ranks, tau, t
            ):  # the counter's own basal arithmetic must equal _drive's, bit for bit
                box["basal_mismatch"] += 1
            if base >= unit.threshold:
                box["t1_basal_cross"] += 1
            if value >= unit.threshold:
                box["t1_cross_actual"] += 1
        return value

    gc._drive = counted
    try:
        yield box
    finally:
        gc._drive = original


# ---------------------------------------------------------------- A5 / A6: P1 shadow, P2 plants, floor, classifier
#: A5.5 / C9: a return weight below this is "not learning" (a CONTROL magnitude from run 2's spread, not an analysis threshold).
RETURN_FLOOR = 1e-9
#: A5.3 / C4 / C5: the P2 forced-difference magnitude (a CONTROL derived from run 2's max A of 0.040; DIAGNOSTIC only, A5.6).
PLANT_K = 12.5


def floor_verdict(return_weight_max):
    """A5.5 / C9: PASS when the return weight clears the floor, else VOID for this decider (not REVERT)."""
    return "PASS" if return_weight_max >= RETURN_FLOOR else "VOID (not learning)"


def _first_cross(unit, drive):
    """The first t in 1..window where `drive(t)` reaches the unit's threshold (None if never): `latency`'s own loop."""
    for t in range(1, unit.window + 1):
        if drive(t) >= unit.threshold:
            return t
    return None


@contextlib.contextmanager
def shadow_latency(gc, tree):
    """A5.2 / C1: wrap the MODULE attribute `gc.latency` (restored in `finally`; module level only, an instance attribute
    holding a function crashes the R2 snapshot). Per call it computes the ACTUAL result with the original and, on the same
    arguments, L_basal / L_apical / L_additive from the counter's OWN rule copies, which use `gc._psp` DIRECTLY and NEVER
    `gc._drive` (else they would inflate `count_drive.calls` and break the coverage identity spuriously, A6.6)."""
    original = gc.latency
    own = (
        "apical" if tree == "WT" else "additive"
    )  # the shadow of THIS tree's own rule must equal the actual latency
    box = {
        "n_eval": 0,
        "n_diff_rules": 0,
        "n_moved_apical": 0,
        "n_moved_additive": 0,
        "n_own_mismatch": 0,
        "margin_min": None,
        "a_over_theta_max": 0.0,
        "steps_total": 0,
        "latencies": [],
    }

    def shadowed(unit, ranks, tau, *, afferents=None):
        actual = original(unit, ranks, tau, afferents=afferents)
        queue = () if afferents is None else afferents.get(unit.unit_id, ())
        theta = unit.threshold

        def b_at(t):
            return sum(
                w * gc._psp(t - r, tau)
                for w, r in zip(unit.w_in, ranks, strict=False)
                if w != 0.0
            )

        def a_at(t):
            return sum(w * gc._psp(t - arrival, tau) for arrival, w in queue)

        l_basal = _first_cross(unit, b_at)
        if queue:
            l_apical = _first_cross(
                unit, lambda t: b_at(t) * (1.0 + math.tanh(a_at(t) / theta))
            )
            l_additive = _first_cross(unit, lambda t: b_at(t) + a_at(t))
        else:  # no return: both rules reduce to the basal drive bit for bit (A = 0)
            l_apical = l_additive = l_basal
        steps = actual if actual is not None else unit.window
        for t in range(1, (l_basal if l_basal is not None else unit.window + 1)):
            m = (theta - b_at(t)) / theta
            box["margin_min"] = (
                m if box["margin_min"] is None else min(box["margin_min"], m)
            )
        if queue:
            box["a_over_theta_max"] = max(
                box["a_over_theta_max"],
                max(abs(a_at(t)) for t in range(1, steps + 1)) / theta,
            )
        box["n_eval"] += 1
        box["steps_total"] += steps
        box["n_diff_rules"] += l_apical != l_additive
        box["n_moved_apical"] += l_apical != l_basal
        box["n_moved_additive"] += l_additive != l_basal
        box["n_own_mismatch"] += (l_apical if own == "apical" else l_additive) != actual
        box["latencies"].append(-1 if actual is None else actual)
        return actual

    gc.latency = shadowed
    try:
        yield box
    finally:
        gc.latency = original


def shadow_report(shadow_box, drive_box):
    """The JSON-able cell record: the shadow counters, `latency_digest` (C2: the file's `digest()` of the ordered ACTUAL
    integer latency vector, None as -1) and the C3 coverage identity (the shadow's steps_total == count_drive's calls)."""
    rep = {k: v for k, v in shadow_box.items() if k != "latencies"}
    rep["latency_digest"] = digest(list(shadow_box["latencies"]))
    rep["calls"] = drive_box["calls"]
    rep["coverage_ok"] = shadow_box["steps_total"] == drive_box["calls"]
    return rep


@contextlib.contextmanager
def negated_return_context(k=-PLANT_K):
    """A6.1 / C5: the K = -12.5 CONTEXT-LEVEL plant: a CLASS-level wrap of `GrownReturnPort.context` multiplying the returned
    afferent weights by k, restored in `finally`. A stored negative weight is refused (`_validate_state`, grown_code.py :545);
    `context` is read-only so this never touches learning, and `neutered=True` returns empty queues (a no-op there)."""
    from snn_data_lake.growth.grown_code import GrownReturnPort

    original = GrownReturnPort.context

    def planted(self, units, start, *, neutered=False):
        result = original(self, units, start, neutered=neutered)
        return {
            uid: [(arrival, w * k) for arrival, w in queue]
            for uid, queue in result.items()
        }

    GrownReturnPort.context = planted
    try:
        yield
    finally:
        GrownReturnPort.context = original


A5_CELL_KEYS = (
    "n_eval",
    "n_diff_rules",
    "n_moved_apical",
    "n_moved_additive",
    "margin_min",
    "a_over_theta_max",
    "steps_total",
    "calls",
    "latency_digest",
    "n_own_mismatch",
    "coverage_ok",
)


def a5_rows(wt, ctl):
    """A5.4 as pinned by A6.2 / A6.3 / A6.4: the rows whose condition holds, from two trees' cell dicts (no brain).
    `cells` keys: kp_out/<pid>, eval_child/<pid>, plant_pos/eval_child (both trees), plant_neg/eval_child (WT only)."""
    wc, cc = wt["cells"], ctl["cells"]
    learned = [
        k for k in ("eval_child/ii.xor", "eval_child/ii.twin") if k in wc and k in cc
    ]
    pos_w, pos_c, neg_w = (
        wc["plant_pos/eval_child"],
        cc["plant_pos/eval_child"],
        wc["plant_neg/eval_child"],
    )
    base_w = wc["eval_child/ii.xor"]
    instrument_bad = any(
        c.get("n_own_mismatch", 0) != 0 or c.get("coverage_ok") is False
        for cells in (wc, cc)
        for c in cells.values()
    )
    pos_equal = pos_w["latency_digest"] == pos_c["latency_digest"]
    neg_equal = neg_w["latency_digest"] == base_w["latency_digest"]
    learned_nd_pos = any(
        cells[k]["n_diff_rules"] > 0 for k in learned for cells in (wc, cc)
    )
    learned_nd_zero = all(
        cells[k]["n_diff_rules"] == 0 for k in learned for cells in (wc, cc)
    )
    learned_identical = all(
        wc[k]["latency_digest"] == cc[k]["latency_digest"] for k in learned
    )
    row4 = instrument_bad
    row2 = pos_equal and pos_w["n_intact_ne_neutered"] == 0 and neg_equal
    row3 = learned_nd_pos and learned_identical
    row1 = (
        not pos_equal
        and pos_w["n_diff_rules"] > 0
        and pos_w["n_intact_ne_neutered"] >= 1
        and neg_w["n_moved_apical"] > 0
        and not neg_equal
        and learned_nd_zero
    )
    return [n for n, ok in ((1, row1), (2, row2), (3, row3), (4, row4)) if ok]


def a5_outcome(rows_true):
    """A6.4 (single-valued): row 4 holds -> 4 whatever else; else exactly one of rows 1-3 -> that row; otherwise 5."""
    if 4 in rows_true:
        return 4
    if len(rows_true) == 1:
        return rows_true[0]
    return 5


def a5_rows_line(rows_true):
    """A6.4: the line naming EVERY row whose condition holds (printed before the outcome)."""
    return "A5 rows true: " + (
        ",".join(str(n) for n in rows_true) if rows_true else "none"
    )


def classify_a5(wt, ctl):
    """C8: print `A5 rows true: <list>` then `A5 OUTCOME: <n>`; returns (rows_true, outcome)."""
    rows_true = a5_rows(wt, ctl)
    outcome = a5_outcome(rows_true)
    print(a5_rows_line(rows_true), flush=True)
    print(f"A5 OUTCOME: {outcome}", flush=True)
    return rows_true, outcome


def a5_row5_gate(rows_true, outcome):
    if outcome == 5:
        raise Void(
            f"VOID: A5.4 row 5 UNCLASSIFIED (rows true: {rows_true or 'none'}): HALT, post to reviewer-4"
        )
    return outcome


def eval_read_stats(brain, actor, gc):
    """T3 (reviewer-4 #9809): the count_drive counters over ONE intact eval read per on-target text, through the pilot's own
    observable (`brain_answer`, intact context). The reads are rolled back by brain_answer, so the trained state is unchanged."""
    with count_drive(gc) as box:
        answers = [brain_answer(brain, actor, x, False) for x in on_texts()]
    return {**box, "reads": len(answers), "answers": answers}


def eval_child_stats(state, births, seed, pid, gc, tree="WT", plant=None):
    """T4 (reviewer-4 #9829): the DECIDING T3 cell. Mirrors what `child_eval` -> `_eval` does for the intact arm: a FRESH
    make_brain(seed) in its own throwaway home, the trained actor transplanted with `PosedActor.restore`, and every on-target
    item read through `make_reader` (brain answer AND the actor's own read), so the return context (A, the pending queue) is the
    TRANSPLANTED one, not the live train brain's. The count_drive counters span exactly those reads."""
    from snn_data_lake.engine import brain as brain_mod
    from snn_data_lake.readout.posed_problem import PosedActor
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        brain = brain_mod.make_brain(seed=seed, persist=True)
        try:
            actor = PosedActor.restore(state, births)
            reader = make_reader(brain, actor, pid, False, False, gc)
            neutered_reader = make_reader(brain, actor, pid, True, False, gc)
            items = list(on_items(problem(pid), seed))
            intact = []
            # nesting fixed (C3): count_drive outside, shadow inside; the optional -12.5 context plant is innermost
            with (
                count_drive(gc) as box,
                shadow_latency(gc, tree) as shadow,
                contextlib.ExitStack() as stack,
            ):
                if plant == "neg":
                    stack.enter_context(negated_return_context())
                for t, i, text, _label in items:
                    intact.append(reader(text, event_id(seed, pid, "on", t, i))[0])
            # C6: the NEUTERED brain answers, read outside the counters so they never enter the latency vector
            neutered = [
                neutered_reader(text, event_id(seed, pid, "on", t, i))[0]
                for t, i, text, _label in items
            ]
        finally:
            brain.close()
    return {
        **box,
        **shadow_report(shadow, box),
        "n_intact_ne_neutered": sum(
            a != b for a, b in zip(intact, neutered, strict=True)
        ),
    }


def kp_and_eval_child_stats(r2, tree, pid, gc, scale_return=None, plant=None):
    """Train the pilot fixture of `pid` on this tree through the A8.1 route (KP-out + A8.9 rules hold, else Void), transport
    the state exactly as `child_train` does (pickle), and read it in a fresh eval brain (`eval_child_stats`).
    Returns (the KP-out log, the TEACH-only counters, the EVAL-CHILD counters)."""
    prob = problem(pid)
    with r2._private_brain() as (brain, _):
        bind(brain, prob, 9048)
        with count_drive(gc) as teach_box, shadow_latency(gc, tree) as teach_shadow:
            actor, log = teach_cell(
                brain, prob, 9048, pid, tree, scale_return=scale_return
            )
        state = actor.state_dict()
        births = {r["unit_id"]: r for r in state["factory"]["birth_rows"]}
        # in-process round trip of this harness's OWN freshly built state (same transport as child_train); nothing untrusted is loaded
        state, births = pickle.loads(pickle.dumps((state, births)))
    teach_report = {**teach_box, **shadow_report(teach_shadow, teach_box)}
    return (
        log,
        teach_report,
        eval_child_stats(state, births, 9048, pid, gc, tree, plant=plant),
    )


def _decider_cells(check, r2, tree, gc):
    """T4/T5 (reviewer-4 #9829/#9833): the DECIDING eval-child cells for both pilot problems on one tree, run LAST so that
    nothing here can hide a plant. A Void in a cell is reported per A3.3 (the A8.4 reading for that problem) and the loop goes
    on; any OTHER exception is a harness defect and prints a FAIL line (PILOT-EXPECTED D.2) instead of killing the run."""
    role = "decider per Amendment 3" if tree == "WT" else "context, not the decider"
    cells = {}
    for pid in ("ii.xor", "ii.twin"):
        try:
            log2, teach2, ev2 = kp_and_eval_child_stats(r2, tree, pid, gc)
        except Void as exc:
            check(
                True,
                f"A8.4 VOID on {tree}/{pid} (decider cell, reported per A3.3; this problem's decider is VOID): {exc}",
            )
            continue
        except Exception as exc:  # noqa: BLE001 - a harness defect must FAIL loudly, not abort the remaining cells
            check(
                False,
                f"CRASH in decider cell {tree}/{pid}: {type(exc).__name__}: {exc}",
            )
            continue
        check(
            log2["born_out_max"] == 0.0
            and log2["deposit_calls"] >= 1
            and log2["out_max"] > 0.0,
            f"A8.4 KP-out ({tree}, {pid}, decider cell train): {log2}",
        )
        check(
            ev2["calls"] > 0,
            f"T4 EVAL-CHILD stats ({tree}, {pid}; S*={s_star(ev2)}; {role}): {ev2}",
        )
        cells[f"eval_child/{pid}"] = {
            **ev2,
            "out_digest": log2["out_digest"],
            "out_max": log2["out_max"],
            "return_weight_max": log2["return_weight_max"],
        }
        if pid == "ii.xor":  # A5 C7: the unplanted KP-out cell is the xor one
            check(
                teach2["coverage_ok"] and teach2["n_own_mismatch"] == 0,
                f"A5 shadow stats ({tree}, ii.xor, KP-out cell; coverage identity and own-rule shadow == actual): "
                f"{ {k: teach2[k] for k in A5_CELL_KEYS} }",
            )
            cells["kp_out/ii.xor"] = {
                **teach2,
                "out_digest": log2["out_digest"],
                "out_max": log2["out_max"],
                "return_weight_max": log2["return_weight_max"],
            }
        check(
            ev2["coverage_ok"] and ev2["n_own_mismatch"] == 0,
            f"A5 shadow stats ({tree}, {pid}, eval-child cell; coverage identity and own-rule shadow == actual): "
            f"{ {k: ev2[k] for k in A5_CELL_KEYS} }",
        )
        check(
            ev2["n_eval"] > 0,
            f"A5 intact-vs-neutered answers ({tree}, {pid}): n_intact_ne_neutered={ev2['n_intact_ne_neutered']} (reported)",
        )
        rw = log2["return_weight_max"]
        check(
            True,
            f"A5.5 floor ({tree}, {pid}): return_weight_max={rw!r} -> {floor_verdict(rw)} (RETURN_FLOOR={RETURN_FLOOR})",
        )
    return cells


def _a5_plants(check, r2, tree, gc, cells):
    """A5.3 P2 forced difference, DIAGNOSTIC only (A5.6): K = +12.5 on both trees, K = -12.5 (context-level) on WT. Plant cells
    carry a `diag` flag and a [DIAG] prefix; no planted number enters any pilot reading or the A3.1 decider."""
    try:
        log_p, teach_p, ev_p = kp_and_eval_child_stats(
            r2, tree, "ii.xor", gc, scale_return=PLANT_K
        )
    except Void as exc:
        check(False, f"[DIAG] A5 P2 +12.5 plant ({tree}) VOID: {exc}")
        return
    base = cells.get("kp_out/ii.xor")
    ratio_ok = base is not None and math.isclose(
        log_p["return_weight_max"], base["return_weight_max"] * PLANT_K, rel_tol=1e-12
    )
    check(
        ratio_ok and teach_p["coverage_ok"] and teach_p["n_own_mismatch"] == 0,
        f"[DIAG] A5 P2 +12.5 KP-out ({tree}): return_weight_max={log_p['return_weight_max']!r} = {PLANT_K} x the unplanted cell's (exact within float); "
        f"{ {k: teach_p[k] for k in A5_CELL_KEYS} }",
    )
    check(
        ev_p["n_eval"] > 0 and ev_p["coverage_ok"] and ev_p["n_own_mismatch"] == 0,
        f"[DIAG] A5 P2 +12.5 eval-child stats ({tree}): { {k: ev_p[k] for k in A5_CELL_KEYS} }",
    )
    check(
        True,
        f"[DIAG] A5 P2 +12.5 intact != neutered ({tree}): n_intact_ne_neutered={ev_p['n_intact_ne_neutered']} (the A5.3 expectation is >= 1; a reading, not a requirement)",
    )
    cells["plant_pos/kp_out"] = {**teach_p, "diag": True}
    cells["plant_pos/eval_child"] = {
        **ev_p,
        "diag": True,
        "return_weight_max": log_p["return_weight_max"],
    }
    if tree != "WT":
        return
    try:
        _log_n, _teach_n, ev_n = kp_and_eval_child_stats(
            r2, tree, "ii.xor", gc, plant="neg"
        )
    except Void as exc:
        check(False, f"[DIAG] A5 P2 -12.5 plant ({tree}) VOID: {exc}")
        return
    base_ev = cells.get("eval_child/ii.xor")
    check(
        ev_n["n_eval"] > 0 and ev_n["coverage_ok"] and ev_n["n_own_mismatch"] == 0,
        f"[DIAG] A5 P2 -12.5 eval-child stats ({tree}, context-level plant): { {k: ev_n[k] for k in A5_CELL_KEYS} }",
    )
    moved = (
        ev_n["n_moved_apical"] > 0
        and base_ev is not None
        and ev_n["latency_digest"] != base_ev["latency_digest"]
    )
    check(
        True,
        f"[DIAG] A5 P2 -12.5 loses crossings ({tree}): n_moved_apical={ev_n['n_moved_apical']}, digest differs from the unplanted "
        f"WT eval-child cell: {moved} (A5.3 expects both; a reading, not a requirement)",
    )
    cells["plant_neg/eval_child"] = {**ev_n, "diag": True}
    from snn_data_lake.growth.grown_code import GrownReturnPort

    check(
        GrownReturnPort.context.__name__ == "context",
        "restored: original GrownReturnPort.context is back after the -12.5 cell (class-level plant undone)",
    )


def _a5_write(check, tree, cells):
    """C7: `a5_cells_<tree>_<sha12 of this pilot.py>.json`, written by atomic rename, then re-read and its sha12 printed."""
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.abspath(__file__), "rb") as fh:
        me = hashlib.sha256(fh.read()).hexdigest()[:12]
    path = os.path.join(here, f"a5_cells_{tree}_{me}.json")
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(
            {"tree": tree, "pilot_sha12": me, "cells": cells},
            fh,
            sort_keys=True,
            indent=1,
        )
        fh.write("\n")
    os.replace(tmp, path)
    with open(path, "rb") as fh:
        got = hashlib.sha256(fh.read()).hexdigest()[:12]
    with open(path, encoding="utf-8") as fh:
        back = json.load(fh)
    check(back["cells"].keys() == cells.keys(), f"A5 cells written: {path} sha12 {got}")


def s_star(box):
    """Condition S*: first-step saturation under the tree's own rule AND the basal drive alone also crosses at t = 1."""
    return first_step_saturated(box) and box["t1_basal_cross"] == box["t1"]


def first_step_saturated(box):
    """Condition S: EVERY latency evaluation ended at t = 1 under the tree's own rule (calls == t1 == t1_cross_actual > 0)."""
    return box["t1"] > 0 and box["calls"] == box["t1"] == box["t1_cross_actual"]


def chat_out_teach(brain, pid, episode):
    """A8.1 (item 17): after one teach episode, one `brain.brain._ixn.learn_turn(text, label, feedback=label)` per
    turn of that episode. No other call site; nothing in `_eval`. A8.9 (i) is asserted immediately before each
    learn_turn; A8.9 (ii) compares the return-weight digest before/after the episode's learn_turn calls."""
    ixn = brain.brain._ixn
    before = return_weights_digest(brain._g9_actors[pid])
    for turn in episode:
        require_context_owner(ixn, pid)
        ixn.learn_turn(turn.text, turn.label, feedback=turn.label)
    require_return_unchanged(
        before, return_weights_digest(brain._g9_actors[pid]), f"problem {pid}"
    )


def arm_out_log(saved_digest, actor, where):
    """A8.2 / A8.5 (item 19): every arm reads the one transplanted `out`. Per-arm digest of canon(out of every unit)
    must equal the train's saved digest, and an `out` of 0 is VOID (never REVERT). Returns the per-arm log fields."""
    got = digest(out_rows(actor.units))
    if got != saved_digest:
        raise Void(
            f"VOID: A8.2 per-arm out digest {got[:12]} != saved {saved_digest[:12]} ({where})"
        )
    out_max = out_max_of(actor.units)
    if not out_max > 0.0:
        raise Void(f"VOID: A8.5 out stayed 0 ({where})")
    return {
        "out_digest": got,
        "out_max": out_max,
        "return_weight_max": max(actor.port.weights),
    }


def context_units(brain):
    """The chat learner's current grown units (the context's rows, the form sync_actor_context installs)."""
    from snn_data_lake.readout.posed_problem import units_from_rows

    ixn = brain.brain._ixn
    return units_from_rows(ixn._g9_context["units"], len(ixn.responses))


def teach_cell(
    brain, prob, seed, pid, tree, *, chat_teach=chat_out_teach, scale_return=None
):
    """The shared TRAIN of one (tree, seed, problem): the Part D teach episodes, then (A8.1) the chat out-teach.
    `chat_teach=None` is the planted run with the A8.1 call removed (selfcheck item 18). Returns the actor and the
    A8.5 per-cell log fields; raises Void on any A8.4 / A8.9 failure."""
    from snn_data_lake.readout import posed_problem

    actor = brain._g9_actors[pid]
    born_out_max = out_max_of(actor.units)
    require_born_zero(
        tree, born_out_max
    )  # D-411 item 7: out moves through teaching, not birth
    n = len(actor.reader.learner.neurons)
    with count_deposits(posed_problem) as calls:
        for epoch in prob.teach_epochs(seed, TEACH_EPOCHS):
            for ep in epoch:
                brain.learn_part_d_episode(
                    pid,
                    ep,
                    neuron_mask=[True] * n,
                    return_mask=[True] * len(actor.port.rows),
                    return_neutered=False,
                )
                actor = brain._g9_actors[pid]
                if chat_teach is not None:
                    chat_teach(brain, pid, ep)
                    actor = brain._g9_actors[pid]
    if (
        scale_return is not None
    ):  # A5.3 / C4 P2 plant (DIAGNOSTIC): the sign of a row is unchanged, so grown_code.py :545 holds
        actor.port.weights[:] = [w * scale_return for w in actor.port.weights]
    require_out_travels(
        actor.units, context_units(brain)
    )  # A8.9 (iii), first: a skipped sync would also read out = 0
    out_max = out_max_of(actor.units)
    require_kp_out(
        tree, calls["n"], out_max
    )  # A8.4 / A8.5: out = 0 is VOID, never REVERT
    log = {
        "born_out_max": born_out_max,
        "deposit_calls": calls["n"],
        "out_max": out_max,
        "return_weight_max": max(actor.port.weights),
        "out_digest": digest(out_rows(actor.units)),
    }
    return actor, log


def unrolled_read(brain, actor, pid, text, neutered, plant, gc, eid):
    """A4.4 regime 2: one learn=False read NOT rolled back before its after-digest; a change is recorded and
    filed as an opening, never a void. (The harness restores the snapshot afterwards to continue the next arm.)"""
    snap = actor.snapshot()
    before = state_digest(brain, actor)
    try:
        with arm_ctx(gc, plant):
            answer = actor._effect(read_value(actor, pid, text, neutered), event_id=eid)
        after = state_digest(brain, actor)
    finally:
        actor.rollback(snap)
    return {
        "before": before,
        "after": after,
        "changed": before != after,
        "answer": answer,
    }


# ---------------------------------------------------------------- children
def child_train(tree, seed, pid, out):
    src = tree_head(tree)
    from snn_data_lake.engine import brain as brain_mod
    from snn_data_lake.growth import grown_code
    from snn_data_lake.readout import posed_problem
    from snn_data_lake.substrate import home

    show(brain_mod, grown_code, posed_problem, home, src=src)
    prob = problem(pid)
    t0 = time.perf_counter()
    with home.throwaway_home():
        home.require_isolated_home()
        brain = brain_mod.make_brain(seed=seed, persist=True)
        actor = bind(brain, prob, seed)
        born = list(actor.port.weights)
        c1_check(
            lambda x, neut: brain_answer(brain, actor, x, neut), on_texts()
        )  # A7.2 C1, VOID on mismatch
        actor, cell_log = teach_cell(
            brain, prob, seed, pid, tree
        )  # A8.1 out-teach; A8.4 KP-out; A8.9 (i)-(iii)
        weights = list(actor.port.weights)
        state = actor.state_dict()
        births = {r["unit_id"]: r for r in state["factory"]["birth_rows"]}
        out_max = cell_log["out_max"]
        brain.close()
    with (
        open(out, "wb") as fh
    ):  # harness-internal transport, own fresh mkdtemp dir, never loaded from elsewhere
        pickle.dump(
            {
                "state": state,
                "births": births,
                "digest": digest(state),
                "tree": tree,
                "born": born,
                "weights": weights,
                "learned": learned(born, weights),
                "c1": "intact == neutered on all on-target texts",
                "grown_out_abs_max": out_max,
                "cell_log": cell_log,  # A8.5: deposit calls, out_max, return-weight max, out digest
            },
            fh,
        )
    print(
        json.dumps({"train": pid, "seed": seed, "wall_s": time.perf_counter() - t0}),
        flush=True,
    )


def child_eval(tree, seed, pid, state_paths, out, plant):
    src = tree_head(tree)
    from snn_data_lake.engine import brain as brain_mod
    from snn_data_lake.growth import grown_code
    from snn_data_lake.readout import posed_problem
    from snn_data_lake.substrate import home

    show(brain_mod, grown_code, posed_problem, home, src=src)
    with home.throwaway_home():
        home.require_isolated_home()
        brain = brain_mod.make_brain(seed=seed, persist=True)
        try:
            result = _eval(brain, tree, seed, pid, state_paths, plant)
        finally:
            brain.close()
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(result, fh)


def _eval(brain, tree, seed, pid, state_paths, plant):
    from snn_data_lake.growth import grown_code as gc
    from snn_data_lake.instruments import inseparable_mapping as im
    from snn_data_lake.readout.posed_problem import PosedActor

    sets = {"on": on_items(problem(pid), seed), "off": off_items(seed)}
    result = {"tree": tree, "seed": seed, "problem": pid, "states": {}}
    for name, path in state_paths.items():
        with open(path, "rb") as fh:
            saved = pickle.load(fh)
        actor = PosedActor.restore(saved["state"], saved["births"])
        require_same(
            saved["digest"], actor.state_dict(), f"{name} transplant BEFORE eval"
        )
        d_before = state_digest(brain, actor)
        arms = {"intact": (False, False), "neutered": (True, False)}
        if plant:
            arms["plant_gain1"] = (False, True)
        res, agreement, unrolled, arm_out = {}, {}, {}, {}
        for arm, (neutered, gain1) in arms.items():
            reader = make_reader(brain, actor, pid, neutered, gain1, gc)
            for split, items in sets.items():
                reads, record = agreement_pass(
                    reader,
                    items,
                    lambda t, i, split=split: event_id(seed, pid, split, t, i),
                )
                res[f"{arm}/{split}"] = reads
                agreement[f"{arm}/{split}"] = record
            unrolled[arm] = unrolled_read(
                brain,
                actor,
                pid,
                sets["on"][0][2],
                neutered,
                gain1,
                gc,
                f"d10-pilot-unrolled-{seed}-{pid}-{name}-{arm}",
            )
            arm_out[arm] = arm_out_log(
                saved["cell_log"]["out_digest"], actor, f"{name}/{arm}"
            )  # A8.2 / A8.5
        if plant:
            plant_equals_neutered(res)
        if state_digest(brain, actor) != d_before:
            raise TransplantMismatch(
                f"VOID: {name}: brain+actor digest changed across rolled-back reads"
            )
        require_same(
            saved["digest"], actor.state_dict(), f"{name} AFTER eval (read-only)"
        )
        tau = actor.reader.learner.tau
        thetas = sorted(u.threshold for u in actor.units)
        share = [
            any(
                0.5
                <= max(
                    gc._drive(u, im.ranks(x[2]), tau, t) for t in range(1, u.window + 1)
                )
                / u.threshold
                < 1.0
                for u in actor.units
            )
            for x in sets["on"] + sets["off"]
        ]
        aff = actor.port.context(actor.units, actor.clock)
        a_theta = [
            max(
                (
                    sum(w * gc._psp(t - a, tau) for a, w in aff[u.unit_id])
                    for t in range(1, u.window + 1)
                ),
                default=0.0,
            )
            / u.threshold
            for u in actor.units
        ]
        res["agreement"] = agreement
        res["unrolled"] = unrolled
        res["arm_out"] = arm_out
        res["train_cell_log"] = saved["cell_log"]
        res["theta_bound_units"] = {
            "min": thetas[0],
            "median": statistics.median(thetas),
            "max": thetas[-1],
        }
        res["live_share_basal_in_half_to_theta"] = sum(share) / len(share)
        res["a_over_theta_max"] = a_theta
        result["states"][name] = res
    return result


# ---------------------------------------------------------------- orchestration
def _spawn(tree, argv):
    env = dict(
        os.environ, PYTHONPATH=os.path.join(tree, "src"), PYTHONUTF8="1", D10_TREE=tree
    )
    rc = subprocess.run(
        [PY, os.path.abspath(__file__), *argv], env=env, cwd=os.path.dirname(__file__)
    ).returncode
    if rc == VOID_RC:
        raise Void(f"VOID: child {argv[:1]} on {tree}")
    if rc != 0:
        raise SystemExit(f"child {argv[:1]} on {tree} rc={rc}")


def acc(reads, col=0):
    return sum(r[col] == r[2] for r in reads) / len(reads)


def flips(r1, r2, col=0):
    return sum(a[col] != b[col] for a, b in zip(r1, r2, strict=True)) / len(r1)


def summarize(evals, birth_reading="a"):
    """Per seed (the replication unit), each statistic = mean over the two pilot problems (per-problem beside)."""
    per_seed, any_additive_flip = {}, False
    for (seed, pid), ev in evals.items():
        ap, ad = ev["apical"]["states"]["A"], ev["additive"]["states"]["A"]
        any_additive_flip |= any(
            a[0] != b[0]
            for a, b in zip(ad["intact/off"], ad["neutered/off"], strict=True)
        )
        row = {"problem": pid}
        for col, tag in (
            (0, ""),
            (1, "actor_"),
        ):  # 0 = BRAIN (primary, A4.6); 1 = actor (secondary column)
            row[tag + "gap_apical"] = acc(ap["intact/on"], col) - acc(
                ap["neutered/on"], col
            )
            row[tag + "gap_additive"] = acc(ad["intact/on"], col) - acc(
                ad["neutered/on"], col
            )
            row[tag + "gap_plant"] = acc(ap["plant_gain1/on"], col) - acc(
                ap["neutered/on"], col
            )
            row[tag + "flip_apical"] = flips(ap["intact/off"], ap["neutered/off"], col)
            row[tag + "flip_additive"] = flips(
                ad["intact/off"], ad["neutered/off"], col
            )
            # A4.1: agreement with the UNTAUGHT dc.label_aii labelling, intact minus neutered (not learned accuracy)
            row[tag + "offagree_apical"] = acc(ap["intact/off"], col) - acc(
                ap["neutered/off"], col
            )
            row[tag + "offagree_additive"] = acc(ad["intact/off"], col) - acc(
                ad["neutered/off"], col
            )
        rb_ap, rb_ad = ev["apical"]["states"]["B"], ev["additive"]["states"]["B"]
        row["rev_gap_apical"] = acc(rb_ap["intact/on"]) - acc(rb_ap["neutered/on"])
        row["rev_gap_additive"] = acc(rb_ad["intact/on"]) - acc(rb_ad["neutered/on"])
        row["live_share"] = ap["live_share_basal_in_half_to_theta"]
        row["theta_bound_units"] = ap["theta_bound_units"]
        row["a_over_theta_max"] = ap["a_over_theta_max"]
        row["agreement"] = {"apical": ap["agreement"], "additive": ad["agreement"]}
        row["unrolled_changed"] = {k: v["changed"] for k, v in ap["unrolled"].items()}
        per_seed.setdefault(seed, []).append(row)
    skip = (
        "problem",
        "theta_bound_units",
        "a_over_theta_max",
        "agreement",
        "unrolled_changed",
    )
    keys = [k for k in per_seed[next(iter(per_seed))][0] if k not in skip]
    seeds = sorted(per_seed)
    m = {
        key: [statistics.fmean(r[key] for r in per_seed[s]) for s in seeds]
        for key in keys
    }
    out = {
        "seeds": seeds,
        "per_seed": per_seed,
        "means": {k: statistics.fmean(v) for k, v in m.items()},
    }
    e1 = [a - b for a, b in zip(m["flip_additive"], m["flip_apical"], strict=True)]
    e2 = [a - b for a, b in zip(m["gap_apical"], m["gap_additive"], strict=True)]
    harm = [
        a - b for a, b in zip(m["offagree_additive"], m["offagree_apical"], strict=True)
    ]
    out["E1_known_positive"] = (
        any_additive_flip  # A4.7: any off-target flip in the C-matched additive arm
    )
    if any_additive_flip:
        p = paired(e1)
        sd_u, how = sd_upper80(p["sd"], p["k"])
        out["E1"] = {
            **p,
            "sd_upper80": sd_u,
            "chi2": how,
            "fixed_n": fixed_n(sd_u, E1_EFFECT),
            "effect": E1_EFFECT,
        }
    else:
        out["E1"] = {"status": "structural limit, not read (A4.7)"}
    for name, xs, effect in (("E2_NI", e2, E2_MARGIN), ("harm", harm, HARM_BAR)):
        p = paired(xs)
        sd_u, how = sd_upper80(p["sd"], p["k"])
        out[name] = {
            **p,
            "sd_upper80": sd_u,
            "chi2": how,
            "fixed_n": fixed_n(sd_u, effect),
            "effect": effect,
        }
    out["E2_floor_t_confirmatory_only"] = paired(m["gap_apical"])
    mean_gap = statistics.fmean(m["gap_apical"])
    out[
        "push_gate"
    ] = {  # A4.8: plant == neutered per read was asserted in every eval child (else VOID earlier)
        "mean_apical_gap": mean_gap,
        "plant_equals_neutered_every_read": True,
        "decision": push_decision(mean_gap),
    }
    out["theta"] = {
        "bound_units": "pilot.py bind literal",
        "organic": "NOT MEASURED" if birth_reading != "b" else "see birth probe",
    }
    out["campaign_does_not_run"] = statistics.fmean(m["live_share"]) == 0  # A1.N (iii)
    out["note"] = PILOT_NOTE
    return out


def plan_seeds(train_cell, eval_seed, need=None):
    """A4.5 replacement rule (learning drops ONLY, A7.1): the SEED is the unit; candidates in literal order."""
    need = len(PILOT_SEEDS) if need is None else need
    complete, drops = [], []
    for seed in PILOT_SEEDS + REPLACEMENT_SEEDS:
        if len(complete) == need:
            break
        failed = [cell for cell, ok in train_cell(seed).items() if not ok]
        if failed:
            drops.append({"seed": seed, "cause": "learning assert", "states": failed})
            continue
        eval_seed(seed)
        complete.append(seed)
    return complete, drops


def sanitize(obj):
    """A4.8: the word 'null' never appears in the pilot output (None is written as 'NONE')."""
    if obj is None:
        return "NONE"
    if isinstance(obj, dict):
        return {str(k): sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [sanitize(v) for v in obj]
    return obj


def write_out(out_json, result):
    text = json.dumps(sanitize(result), indent=1, sort_keys=True, default=str) + "\n"
    if "null" in text.lower():
        raise SystemExit("output carries the word 'null' (A4.8)")
    with open(out_json, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def _read_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def run(out_json, fixture_paths, birth_paths):
    probes = [_read_json(p) for p in fixture_paths]
    if any(p.get("reading") != "differ" for p in probes):
        raise SystemExit(
            "A5.1: the fixture probe must read 'differ' on BOTH trees before the pilot runs"
        )
    births = [_read_json(p) for p in birth_paths]
    if len({b.get("reading") for b in births}) != 1 or births[0].get("reading") not in (
        "a",
        "b",
    ):
        raise SystemExit(
            "A4.3: the birth probe must read the same (a) or (b) on WT and CTL"
        )
    work = tempfile.mkdtemp(prefix="d10_pilot_")
    evals, cost = {}, []

    def train_cell(seed):
        ok = {}
        for pid in PILOT_PROBLEMS:
            for tag, tree in (("A", WT), ("B", CTL)):
                path = os.path.join(work, f"{tag}_{seed}_{pid}.pkl")
                _spawn(tree, ["--child-train", tree, str(seed), pid, path])
                with open(path, "rb") as fh:
                    ok[f"{tag}/{pid}"] = pickle.load(fh)["learned"]
        return ok

    def eval_seed(seed):
        t0 = time.perf_counter()
        for pid in PILOT_PROBLEMS:
            states = json.dumps(
                {t: os.path.join(work, f"{t}_{seed}_{pid}.pkl") for t in ("A", "B")}
            )
            ea, eb = (
                os.path.join(work, f"evA_{seed}_{pid}.json"),
                os.path.join(work, f"evB_{seed}_{pid}.json"),
            )
            _spawn(WT, ["--child-eval", WT, str(seed), pid, states, ea, "1"])
            _spawn(CTL, ["--child-eval", CTL, str(seed), pid, states, eb, "0"])
            evals[(seed, pid)] = {"apical": _read_json(ea), "additive": _read_json(eb)}
        cost.append({"seed": seed, "wall_s": time.perf_counter() - t0})

    try:
        complete, drops = plan_seeds(train_cell, eval_seed)
    except Void as exc:
        write_out(
            out_json,
            {
                "VOID": str(exc),
                "push_gate": "no push decision is read; D10 does not ship in ARC7",
            },
        )
        return VOID_RC
    if len(complete) < len(PILOT_SEEDS):
        write_out(
            out_json,
            {
                "stopped": "structural limit: the return does not learn in one pass on this fixture",
                "drops": drops,
                "work_dir": work,
            },
        )
        return 0
    result = summarize(evals, births[0]["reading"])
    result.update(drops=drops, cost=cost, work_dir=work, prereg=PREREG_SHA12)
    write_out(out_json, result)
    return 0


# ---------------------------------------------------------------- selfcheck (WT), every red SHOWN firing
class _Check:
    def __init__(self):
        self.fails = []

    def __call__(self, ok, what):
        print(("OK   " if ok else "FAIL ") + what, flush=True)
        if not ok:
            self.fails.append(what)

    def fires(self, fn, what, exc=Void):
        try:
            fn()
        except exc as e:
            self(True, f"RED fired: {what}: {e}")
            return
        self(False, f"RED did not fire: {what}")


def _selfcheck_synthetic(check):
    from dataclasses import replace

    import numpy as np
    from snn_data_lake.growth import grown_code as gc
    from snn_data_lake.growth.grown_code import GrownUnit

    # transplant byte-check
    state = {
        "w": [0.2, 0.25],
        "pending": [(0, 1.5)],
        "clock": 3.0,
        "u": (GrownUnit(0, (0.1,), 0.5, 12, 1, (0.0,)),),
    }
    d = digest(state)
    require_same(d, dict(state), "identical")
    check(True, "transplant: identical state passes")
    for name, planted in {
        "last-bit float": {**state, "w": [0.2, math.nextafter(0.25, 1.0)]},
        "tuple->list": {**state, "pending": [[0, 1.5]]},
        "unit theta": {**state, "u": (replace(state["u"][0], threshold=0.5000001),)},
        "ndarray dtype": {**state, "w": np.zeros(2, dtype=np.float32)},
    }.items():
        check.fires(
            lambda p=planted, n=name: require_same(d, p, n), f"transplant {name}"
        )

    # item 2 / A4.1
    check(
        off_target_texts() == OFF_TARGET_TEXTS,
        "A4.1 OFF_TARGET_TEXTS passes its load asserts",
    )
    check.fires(
        lambda: off_target_texts(OFF_TARGET_TEXTS + ("cat dog sun sky",)),
        "A4.1 planted overlap",
    )
    check.fires(
        lambda: off_target_texts(("ram cup emu cat",) + OFF_TARGET_TEXTS[1:]),
        "A4.1 planted literal drift",
    )
    from snn_data_lake.instruments import delayed_cue as dc
    from snn_data_lake.instruments import inseparable_mapping as im

    for mod, name, planted, what in (
        (
            im,
            "TEXTS",
            {**im.TEXTS, (9, 9): OFF_TARGET_TEXTS[0]},
            "A4.1 overlap assert (im.TEXTS planted)",
        ),
        (
            dc,
            "WORDS_AII",
            dc.WORDS_AII + ("cat",),
            "A4.1 WORDS_AII/im.WORDS disjointness assert",
        ),
    ):
        saved = getattr(mod, name)
        setattr(mod, name, planted)
        try:
            check.fires(off_target_texts, what)
        finally:
            setattr(mod, name, saved)
    check(
        off_target_texts() == OFF_TARGET_TEXTS,
        "A4.1 asserts pass again after the plants are removed",
    )

    # item 13 / A5.2 paired event_id
    ids = {
        arm: [event_id(9048, "ii.xor", "on", t, i) for t in range(4) for i in range(4)]
        for arm in ("a", "b", "c")
    }
    check(
        ids["a"] == ids["b"] == ids["c"] and len(set(ids["a"])) == 16,
        "A5.2 event_id identical across arms, unique per read",
    )
    k = iter(range(10**6))
    glob = {arm: [f"d10-pilot-eval-{next(k)}" for _ in range(16)] for arm in ("a", "b")}
    check(
        glob["a"] != glob["b"],
        "A5.2 RED shown: the old global-k id differs between arms on the same read",
    )

    # item 14 / A5.2 agreement + fixed-id control
    items = [(t, i, f"x{t}", "L") for i in range(4) for t in range(2)]
    eid_of = lambda t, i: event_id(1, "p", "on", t, i)  # noqa: E731
    reads, rec = agreement_pass(lambda text, eid: ("G", "G"), items, eid_of)
    check(set(rec.values()) == {"agree"}, "A5.2 a constant reader agrees on every text")
    _, rec = agreement_pass(
        lambda text, eid: ("G" if eid == FIXED_EID or eid.endswith("-0") else "H", "-"),
        items,
        eid_of,
    )
    check(
        set(rec.values()) == {"by_construction"},
        f"A5.2 an eid-dependent reader is 'by construction': {rec}",
    )
    hidden = iter(range(10**6))
    check.fires(
        lambda: agreement_pass(
            lambda text, eid: ("G" if next(hidden) % 3 else "H", "-"), items, eid_of
        ),
        "A5.2 hidden-counter reader disagrees under the fixed id -> VOID",
    )

    # item 9 / A4.8 plant per read, push gate, no 'null'
    r = [["G", "G", "G", 0, 0], ["H", "H", "G", 1, 0]]
    plant_equals_neutered(
        {"plant_gain1/on": r, "neutered/on": r, "plant_gain1/off": r, "neutered/off": r}
    )
    check(True, "A4.8 plant == neutered passes when equal")
    bad = [["H", "G", "G", 0, 0], r[1]]
    check.fires(
        lambda: plant_equals_neutered(
            {
                "plant_gain1/on": bad,
                "neutered/on": r,
                "plant_gain1/off": r,
                "neutered/off": r,
            }
        ),
        "A4.8 plant != neutered on one read -> VOID",
    )
    check(sanitize({"a": None}) == {"a": "NONE"}, "A4.8 None is written as NONE")
    tmp = os.path.join(tempfile.mkdtemp(prefix="d10_sc_"), "o.json")
    try:
        write_out(tmp, {"a": "nullable"})
        check(False, "A4.8 RED did not fire on the word null")
    except SystemExit as exc:
        check(True, f"A4.8 RED fired: {exc}")

    # item 7 / A4.5 learning assert, seed literals, replacement rule (learning drops ONLY)
    check(
        learned([0.0, 0.0], [0.0, 1e-17]),
        "A7.2 learning assert passes on a moved zero-born row",
    )
    check(
        not learned([0.0, 0.0], [0.0, 0.0]),
        "A7.2 RED shown: an unmoved zero-born port fails the learning assert",
    )
    check(
        not learned([0.2, 0.2], [0.2, 0.2]),
        "A4.5 RED shown: the 0.2-born vacuity is caught by the delta assert",
    )
    check(
        type(PILOT_SEEDS) is tuple
        and type(REPLACEMENT_SEEDS) is tuple
        and all(
            type(s) is int and 9000 <= s < 10000
            for s in PILOT_SEEDS + REPLACEMENT_SEEDS
        )
        and len(set(PILOT_SEEDS + REPLACEMENT_SEEDS)) == 16,
        "A4.5 seed literals: 16 distinct ints in the block",
    )
    evald = []
    complete, drops = plan_seeds(
        lambda s: {
            "A/ii.xor": True,
            "B/ii.xor": s != 9050,
            "A/ii.twin": True,
            "B/ii.twin": True,
        },
        evald.append,
    )
    check(
        9050 not in complete
        and complete[-1] == 9056
        and drops[0]["seed"] == 9050
        and 9050 not in evald,
        f"A4.5 RED shown: a non-learning cell drops its whole seed; next replacement consumed: {drops}",
    )

    # item 16 / A7.3 spread bar
    check(
        all_equal({0: [2.0, 2.0 + 1e-15, 2.0]}),
        "A7.3 a constant+1e-15 jitter column reads all-equal",
    )
    check(all_equal({0: [0.0, 0.0]}), "A7.3 s_j = 0 when every v is 0")
    check(
        not all_equal({0: [1.0, 1.0 + 1e-6]}),
        "A7.3 a 1e-6 relative spread reads differ",
    )
    check.fires(
        lambda: require_kp_sighted({0: [0.7, 0.7], 1: [0.3, 0.3]}),
        "A7.3 constant-column plant on KP -> VOID",
    )

    # item 3: plant context touches _apical_gain only when plant=True
    class NoGain:
        pass

    with arm_ctx(NoGain, False):
        check(
            True, "item 3: a non-plant arm never reads _apical_gain (module without it)"
        )
    check.fires(
        lambda: arm_ctx(NoGain, True).__enter__(),
        "item 3: the plant arm on a gain-less module",
        AttributeError,
    )
    original = gc._apical_gain
    with arm_ctx(gc, True):
        check(gc._apical_gain(5.0, 1.0) == 1.0, "item 3: plant arm forces gain 1")
    check(gc._apical_gain is original, "item 3: plant arm restores the original gain")

    # statistics helpers
    factor = sd_upper80(1.0, 8)
    # NOT DECIDED HERE (reported): A1.Q4's formula at chi2_{0.20;7} gives ~1.353; A2.Q4 states ~1.57, which is the
    # chi2_{0.10;7} (90%) factor. The harness implements A1.Q4's formula as written and prints both.
    q10 = math.sqrt(7 / chi2_lower(0.10, 7)[0])
    check(
        abs(factor[0] - 1.353) < 0.01,
        f"sd upper-80 factor at k=8 = {factor[0]:.3f} ({factor[1]}); A2.Q4's ~1.57 = "
        f"the 90% factor {q10:.3f}: CONFLICT reported, not decided",
    )
    check(fixed_n(0.1, 0.05) > fixed_n(0.05, 0.05), "fixed n grows with SD")
    check(
        floor_passes([0.25, 0.5] * 4, 2.0) and not floor_passes([0.0] * 8, 2.0),
        "A2.B3 floor helper (confirmatory)",
    )


def _fixture437(brain):
    """The gated 437-replacement fixture (tests/test_g9_posed_actor.py:499-546), through the test's own helpers."""
    import test_g9_posed_actor as t437
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.instruments import inseparable_mapping as im

    ixn = brain.brain._ixn
    episode = t437._episode()
    ranks = im.ranks(episode[-1].text)
    index, other, window, query, iso_query = t437._d10_fixture(ranks, ixn.tau)
    baseline = ixn.route_text(query)
    target = next(label for label in ixn.responses if label != baseline)
    w = tuple(1e-17 if k in (index, other) else 0.0 for k in range(52))
    theta = 1e-17 * math.exp(-1.0 / ixn.tau) / t437._D10_PROBE_RATIO
    output = tuple(10000.0 if label == target else 0.0 for label in ixn.responses)
    units = (
        GrownUnit(0, w, theta, window, 1, output),
        GrownUnit(1, w, theta, window, -1, (0.0,) * len(output)),
    )
    routing = [
        {
            "source": label,
            "target": uid,
            "sign": 1,
            "weight": 0.0,
            "delay": 0,
            "receipt": "3" * 64,
        }
        for label in ixn.responses
        for uid in (0, 1)
    ]
    _, _, actor = t437._bind(brain, population=units, routing=routing)
    pre = {"actor": actor, "query": query, "baseline": baseline, "target": target}
    return pre, episode, t437


def _selfcheck_brain(check):
    """Real-brain reds: C1 (item 15), the observable known positive (A4.6), regime 1/2 (A4.4), P0 on a real plant."""
    sys.path.insert(0, os.path.join(WT, "tests"))
    import test_r2_replay_hydration as r2
    from snn_data_lake.growth import grown_code as gc

    answer = brain_answer
    for born in (
        0.0,
        0.2,
    ):  # item 15: the pilot fixture pre-teach, zero-born and the 0.2 plant
        with r2._private_brain() as (brain, _):
            actor = bind(brain, problem("ii.xor"), 9048, born_weight=born)
            same = [
                answer(brain, actor, x, False) == answer(brain, actor, x, True)
                for x in on_texts()
            ]
            pend = len(actor.port.pending)
            check(
                True,
                f"item 15 pilot fixture born={born}: pre-teach intact==neutered on {sum(same)}/4 texts "
                f"(pending arrivals at bind = {pend}); max|out| = "
                f"{max(abs(v) for u in actor.units for v in u.out)}",
            )
            if born == 0.0:
                check(
                    c1_check(
                        lambda x, n, b=brain, a=actor: answer(b, a, x, n), on_texts()
                    ),
                    "C1 passes zero-born",
                )
    with r2._private_brain() as (brain, _):
        pre, episode, t437 = _fixture437(brain)
        actor, query = pre["actor"], pre["query"]
        check(
            c1_check(lambda x, n: answer(brain, actor, x, n), [query]),
            "C1 passes on the 437 fixture pre-teach",
        )
        t437._teach(brain, actor, episode)
        check(
            max(actor.port.weights) > 0.0,
            "437 runtime known positive: one _teach moves zero-born weights",
        )
        intact, neut = (
            answer(brain, actor, query, False),
            answer(brain, actor, query, True),
        )
        check(
            intact == pre["target"] and neut == pre["baseline"],
            f"A4.6 observable known positive through the harness: intact={intact} neutered={neut}",
        )

        def blind(
            b, a, x, neutered
        ):  # a planted harness that never publishes the neutered context
            return answer(b, a, x, False)

        def observable_kp(fn):
            if fn(brain, actor, query, False) == fn(brain, actor, query, True):
                raise Void(
                    "VOID: harness observable blind (intact == neutered on the 437 fixture)"
                )

        observable_kp(answer)
        check.fires(lambda: observable_kp(blind), "A4.6 planted blind observable")
        check.fires(
            lambda: c1_check(lambda x, n: answer(brain, actor, x, n), [query]),
            "item 15 C1 plant: the 437 post-teach (non-zero) return state presented as pre-teach",
        )
        with plant_gain1(gc):
            p = answer(brain, actor, query, False)
        check(
            p == neut,
            f"A4.8 real plant answer {p} == neutered {neut} (the plant reaches the observable)",
        )
        reader = make_reader(brain, actor, "ii.xor", False, False, gc)
        d0 = state_digest(brain, actor)
        reader(query, "d10-sc-1")
        check(
            state_digest(brain, actor) == d0,
            "A4.4 regime 1: a rolled-back read leaves the digest unchanged",
        )
        ixn = brain.brain._ixn
        ixn.neurons[0].w[0] += (
            1e-6  # planted mutating read: a state rollback does not restore
        )

        def regime1():
            if state_digest(brain, actor) != d0:
                raise TransplantMismatch(
                    "VOID: brain+actor digest changed across rolled-back reads"
                )

        check.fires(regime1, "A4.4 regime 1 planted mutating read")
        ixn.neurons[0].w[0] -= 1e-6
        u = unrolled_read(
            brain, actor, "ii.xor", query, False, False, gc, "d10-sc-unrolled"
        )
        check(
            True,
            f"A4.4 regime 2 un-rolled read recorded, changed={u['changed']} (no void)",
        )


def _need_red(check):
    def need(
        fn, tag, what
    ):  # the red must fire AND name its own rule (a wrong rule firing is not this red)
        try:
            fn()
        except Void as e:
            check(tag in str(e), f"RED fired ({tag}): {what}: {e}")
            return
        check(False, f"RED did not fire ({tag}): {what}")

    return need


def _drive_wrap_known_positive(check, gc, tree):
    """Known positive for the E-ID counter (it must SEE a non-zero A before a zero is believed) and the passthrough check."""
    from snn_data_lake.growth.grown_code import GrownUnit

    unit = GrownUnit(0, (0.1,) * 52, 0.5, 12, 1, (0.0,) * 9)
    ranks = (0, 1, 2)
    aff = {0: [(0.0, 0.5)]}
    plain = gc._drive(unit, ranks, 1.0, 3, afferents=aff)
    with count_drive(gc) as seen:
        wrapped = gc._drive(unit, ranks, 1.0, 3, afferents=aff)
    check(
        wrapped == plain,
        f"E-ID counter ({tree}): the wrap is a pass-through (same value {plain!r})",
    )
    check(
        seen["calls"] == 1
        and seen["with_aff"] == 1
        and seen["nonempty"] == 1
        and seen["max_abs_A"] > 0.0,
        f"E-ID counter ({tree}) KNOWN POSITIVE: a planted 1-arrival queue reads |A| > 0: {seen}",
    )
    with count_drive(gc) as seen0:
        gc._drive(unit, ranks, 1.0, 1, afferents={})
        gc._drive(unit, ranks, 1.0, 1)
    check(
        seen0["calls"] == 2
        and seen0["nonempty"] == 0
        and seen0["max_abs_A"] == 0.0
        and seen0["t1"] == 2,
        f"E-ID counter ({tree}): an empty queue / no context reads A = 0 and counts both t=1 calls: {seen0}",
    )
    check(
        gc._drive.__name__ == "_drive",
        f"E-ID counter ({tree}): the original _drive is restored after the wrap",
    )
    # T1 (reviewer-4 #9809): basal crossing at t=1 does NOT imply crossing under the tree's own rule when A < 0. KNOWN POSITIVE:
    # a unit whose basal drive crosses at t=1 but whose planted strongly NEGATIVE return pulls the actual drive below threshold.
    low = GrownUnit(0, (0.1,) * 52, 1e-9, 12, 1, (0.0,) * 9)
    with count_drive(gc) as neg:
        gc._drive(low, ranks, 1.0, 1, afferents={0: [(0.0, -50.0)]})
    check(
        neg["t1"] == 1
        and neg["t1_basal_cross"] == 1
        and neg["t1_cross_actual"] == 0
        and neg["min_signed_A"] is not None
        and neg["min_signed_A"] < 0.0,
        f"E-ID counter ({tree}) T1 KNOWN POSITIVE: basal crosses at t=1, a planted negative A makes the ACTUAL drive miss: {neg}",
    )
    with count_drive(gc) as pos:
        gc._drive(low, ranks, 1.0, 1, afferents={0: [(0.0, 0.5)]})
    check(
        pos["t1_basal_cross"] == 1
        and pos["t1_cross_actual"] == 1
        and pos["min_signed_A"] > 0.0,
        f"E-ID counter ({tree}): a positive A keeps the t=1 crossing, min_signed_A > 0: {pos}",
    )
    # reviewer-2 #9819 consistency: with NO return (None or an empty queue) the counter's basal-crossing score must equal the
    # real _drive result's crossing on every t=1 call, and its recomputed basal sum must equal _drive's bit for bit.
    with count_drive(gc) as plain_calls:
        for thr_unit in (unit, low):
            gc._drive(thr_unit, ranks, 1.0, 1)
            gc._drive(thr_unit, ranks, 1.0, 1, afferents={})
    check(
        plain_calls["t1"] == 4
        and plain_calls["basal_mismatch"] == 0
        and plain_calls["t1_basal_cross"] == plain_calls["t1_cross_actual"] == 2,
        f"E-ID counter ({tree}) consistency: no-return t=1 calls, basal score == real crossing (2 of 4 cross), 0 mismatch: {plain_calls}",
    )


def _shadow_known_positive(check, gc, tree):
    """A5.2 / C1-C3 KNOWN POSITIVES on constructed units (no brain): five OK lines per tree."""
    from snn_data_lake.growth.grown_code import GrownUnit

    e1 = math.exp(-1.0)
    # B(1) = 0.45, theta = 0.5, A(1) = 0.052: the apical gain 1 + tanh(0.104) = 1.1036 gives D = 0.4966 (MISSES), the additive
    # rule gives 0.502 (CROSSES), so n_diff_rules must read exactly 1 (this is THE reachable red of PILOT-BUILD-PLAN s4)
    unit = GrownUnit(0, (0.45 / e1,) + (0.0,) * 51, 0.5, 3, 1, (0.0,) * 9)
    aff = {0: [(0.0, 0.052 / e1)]}
    low = GrownUnit(0, (0.1,) * 52, 1e-9, 12, 1, (0.0,) * 9)  # basal crosses at t = 1
    with count_drive(gc) as db, shadow_latency(gc, tree) as sb:
        gc.latency(unit, (0,), 1.0, afferents=aff)
        one = dict(sb)
        gc.latency(unit, (0,), 1.0, afferents={})
        gc.latency(unit, (0,), 1.0)
        gc.latency(low, (0, 1, 2), 1.0, afferents={0: [(0.0, 0.5)]})
    check(
        sb["n_eval"] == 4
        and sb["n_own_mismatch"] == 0
        and db["calls"] == sb["steps_total"],
        f"A5.2 shadow of the tree's OWN rule == actual on every constructed evaluation ({tree}): n_eval={sb['n_eval']}, mismatch={sb['n_own_mismatch']}",
    )
    with shadow_latency(gc, tree) as neg:
        gc.latency(
            low, (0, 1, 2), 1.0, afferents={0: [(0.0, -50.0)]}
        )  # a hand-built NEGATIVE A loses the basal crossing
    check(
        one["n_diff_rules"] == 1 and neg["n_moved_apical"] > 0,
        f"A5.2 constructed unit (B=0.45, theta=0.5, A=0.052): n_diff_rules == {one['n_diff_rules']} (want 1) and a negative A moves "
        f"the apical latency (n_moved_apical={neg['n_moved_apical']}) ({tree})",
    )
    d3, d3b, d3c = digest([1, 2, 3]), digest([1, 2, 3]), digest([1, 2, 4])
    check(
        d3 == d3b and d3 != d3c and digest([1, -1, 3]) != d3,
        f"A5 latency_digest sensitivity ({tree}): equal vectors equal, one changed latency (and a None as -1) differs",
    )
    e_u = GrownUnit(0, (0.1,) * 52, 0.5, 12, 1, (0.0,) * 9)
    i_u = GrownUnit(1, (0.1,) * 52, 0.5, 12, -1, (0.0,) * 9)
    with count_drive(gc) as db2, shadow_latency(gc, tree) as sb2:
        gc.latency(e_u, (0, 1, 2), 1.0, afferents=aff)
        held = sb2["steps_total"] == db2["calls"] > 0
        gc.column_latencies(
            [e_u, i_u], (0, 1, 2), 1.0, 0.0
        )  # drives `_drive` itself, bypassing `latency`
        broken = sb2["steps_total"] != db2["calls"]
    check(
        held and broken,
        f"A5 coverage identity ({tree}): holds on a direct latency call and reads BROKEN after a column_latencies call "
        f"(steps_total={sb2['steps_total']} != calls={db2['calls']})",
    )
    with count_drive(gc) as db3, shadow_latency(gc, tree) as sb3:
        pass
    check(
        db3["calls"] == 0 and sb3["n_eval"] == 0 and gc.latency.__name__ == "latency",
        f"A5 C3 note ({tree}): shadow ON with NO actual latency call leaves count_drive.calls at 0, and latency is restored",
    )


def _selfcheck_a8(check, brain=True):
    """A8 items 17-19 and A8.9 (i)-(iii): every red SHOWN firing. Synthetic part first, then the real-brain plants."""
    from types import SimpleNamespace as NS

    need = _need_red(check)
    unit = lambda *out: NS(out=out)  # noqa: E731
    # A8.9 (i) context owner
    need(
        lambda: require_context_owner(
            NS(_g9_context={"problem_id": "ii.twin"}), "ii.xor"
        ),
        "A8.9(i)",
        "another problem",
    )
    need(
        lambda: require_context_owner(NS(_g9_context=None), "ii.xor"),
        "A8.9(i)",
        "missing context",
    )
    require_context_owner(NS(_g9_context={"problem_id": "ii.xor"}), "ii.xor")
    check(True, "A8.9 (i): the cell's own context passes")
    # A8.9 (ii) return weights
    d0 = return_weights_digest(NS(port=NS(weights=[0.0, 0.0])))
    need(
        lambda: require_return_unchanged(
            d0, return_weights_digest(NS(port=NS(weights=[0.0, 1e-17]))), "plant"
        ),
        "A8.9(ii)",
        "a 1e-17 return-weight change",
    )
    require_return_unchanged(
        d0, return_weights_digest(NS(port=NS(weights=[0.0, 0.0]))), "same"
    )
    check(True, "A8.9 (ii): unchanged return weights pass")
    # A8.9 (iii) the out travels
    need(
        lambda: require_out_travels([unit(0.0, 0.0)], [unit(0.0, 0.02)]),
        "A8.9(iii)",
        "actor out 0 vs context out 0.02 (a skipped sync)",
    )
    require_out_travels([unit(0.0, 0.02)], [unit(0.0, 0.02)])
    check(True, "A8.9 (iii): equal outs pass")
    # A8.4 KP-out
    need(
        lambda: require_kp_out("WT", 0, 0.0),
        "A8.4",
        "0 calls / out 0 (the A8.1 call removed)",
    )
    need(lambda: require_kp_out("CTL", 3, 0.0), "A8.4", "calls but out stayed 0")
    need(lambda: require_kp_out("CTL", 0, 0.5), "A8.4", "an out with no deposit call")
    require_kp_out("WT", 1, 0.02834)
    check(True, "A8.4 KP-out: 1 call, out 0.02834 passes")
    # P3-1 (reviewer-2 BINDING #9372; reviewer-4 C1 #9562): the positive pilot reading carries the restriction, never SHIP
    check(
        push_decision(0.1) == POSITIVE
        and HARNESS_TAUGHT in push_decision(0.1)
        and "SHIP" not in push_decision(0.1).upper(),
        f"P3-1: a positive gap reads {push_decision(0.1)!r}",
    )
    check(
        push_decision(0.0) == REVERT and push_decision(-0.1) == REVERT,
        "P3-1: a non-positive gap reads REVERT",
    )
    check(
        HARNESS_TAUGHT in PILOT_NOTE,
        "P3-1: out['note'] carries the harness-taught sentence",
    )
    need(lambda: require_restricted_positive("SHIP"), "P3-1", "a bare SHIP decision")
    need(
        lambda: require_restricted_positive("PASS"),
        "P3-1",
        "a positive without the harness-taught words",
    )
    # D-411 item 7: a born-nonzero out (the 437 fixture's 10000.0) would pass KP-out with no teaching: VOID
    need(
        lambda: require_born_zero("WT", 10000.0),
        "A8.3",
        "born out 10000.0 (the 437 fixture's birth-made signal)",
    )
    need(lambda: require_born_zero("CTL", 1e-300), "A8.3", "born out 1e-300")
    require_born_zero("WT", 0.0)
    check(True, "A8.3: out born at exactly 0.0 passes")
    # A8.2 / A8.5 per-arm out digest, out = 0
    actor = NS(units=[unit(0.0, 0.02)], port=NS(weights=[0.1]))
    saved = digest(out_rows(actor.units))
    log = arm_out_log(saved, actor, "ok")
    check(
        log["out_max"] == 0.02 and log["out_digest"] == saved,
        f"A8.2 per-arm out log: {log}",
    )
    need(
        lambda: arm_out_log(
            saved, NS(units=[unit(0.0, 0.02 + 1e-17)], port=actor.port), "plant"
        ),
        "A8.2",
        "per-arm out perturbed",
    )
    zero = NS(units=[unit(0.0, 0.0)], port=actor.port)
    need(
        lambda: arm_out_log(digest(out_rows(zero.units)), zero, "zero"),
        "A8.5",
        "out = 0 cell is VOID, not REVERT",
    )
    from snn_data_lake.growth import grown_code as gc_wt

    _drive_wrap_known_positive(check, gc_wt, "WT")
    _shadow_known_positive(check, gc_wt, "WT")
    if brain:
        _selfcheck_a8_brain(check, need)


def _selfcheck_a8_brain(check, need):
    """Real brain: KP-out shown on the pilot fixture, then the four plants (item 17/18, A8.9 (i)-(iii))."""
    sys.path.insert(0, os.path.join(WT, "tests"))
    import test_r2_replay_hydration as r2

    prob = problem("ii.xor")
    restores = []  # undo callables for class-level plants (see skip_sync)

    originals = {}  # the class attributes the plants replace, captured BEFORE any plant (reviewer-4 #9770)

    def restored_original():
        """True when the class-level plants were undone: the very same function objects are back."""
        return (
            type(originals["brain"]).__dict__["_g9_sync_context"] is originals["sync"]
            and type(originals["ixn"]).__dict__["learn_turn"] is originals["learn"]
        )

    def cell(
        chat_teach=chat_out_teach, before=None, after=None, gc=None, drive_out=None
    ):
        try:
            with r2._private_brain() as (brain, _):
                if not originals:
                    originals.update(
                        brain=brain,
                        ixn=brain.brain._ixn,
                        sync=type(brain).__dict__["_g9_sync_context"],
                        learn=type(brain.brain._ixn).__dict__["learn_turn"],
                    )
                bind(brain, prob, 9048)
                if before:
                    before(brain)
                with (
                    contextlib.ExitStack() as stack
                ):  # the drive counter spans the TEACH only, never the eval reads below
                    drv = (
                        stack.enter_context(count_drive(gc)) if gc is not None else None
                    )
                    result = teach_cell(
                        brain, prob, 9048, "ii.xor", "WT", chat_teach=chat_teach
                    )
                if drv is not None:
                    drive_out.update(drv)
                if after:
                    after(brain, result[0])
                return result
        finally:
            while restores:  # undo any class-level plant, even when the cell VOIDs
                restores.pop()()

    from snn_data_lake.growth import grown_code as gc_wt

    eval_wt, drive_stats = {}, {}
    _, log = cell(
        gc=gc_wt,
        drive_out=drive_stats,
        after=lambda b, a: eval_wt.update(eval_read_stats(b, a, gc_wt)),
    )
    check(
        log["deposit_calls"] >= 1 and log["out_max"] > 0.0,
        f"A8.4 KP-out (WT, the pilot fixture through the A8.1 route): {log}",
    )
    check(
        drive_stats["calls"] > 0,
        f"E-ID drive stats (WT, KP-out cell; read per PILOT-EXPECTED E-ID): {drive_stats}",
    )
    check(
        eval_wt.get("calls", 0) > 0,
        f"T3 eval-read stats (WT, TRAIN brain, 4 intact reads; CONTEXT only, A2.3/A3): {eval_wt}",
    )

    def other_owner(
        b, pid, ep
    ):  # (i) plant: the chat learner carries another actor's context
        b.brain._ixn._g9_context["problem_id"] = "ii.twin"
        chat_out_teach(b, pid, ep)

    # Plants (ii) and (iii) patch the CLASS, never an instance: the R2 snapshot encodes every instance attribute of the chat
    # learner and refuses a function ("unsupported checkpoint value: builtins.function"); run 1 of this selfcheck crashed
    # exactly there (PILOT-EXPECTED D.2: a non-Void exception is a harness defect, fixed on a new sha, whole run repeated).
    def moves_return(
        b, pid, ep
    ):  # (ii) plant: a return-weight change inside the A8.1 learn_turn calls
        cls = type(b.brain._ixn)
        real = cls.learn_turn

        def learn(self, *a, **k):
            r = real(self, *a, **k)
            b._g9_actors[pid].port.weights[0] += 0.25
            return r

        cls.learn_turn = learn
        try:
            chat_out_teach(b, pid, ep)
        finally:
            cls.learn_turn = real

    def skip_sync(
        b,
    ):  # (iii) plant: the sync after learn_turn never runs (class-level; restored by cell())
        cls = type(b)
        real = cls._g9_sync_context
        cls._g9_sync_context = lambda self, **kw: None
        restores.append(lambda: setattr(cls, "_g9_sync_context", real))

    def born_nonzero(
        b,
    ):  # D-411 item 7 plant: a birth-made out, so KP-out could pass without any teaching
        from dataclasses import replace

        actor = b._g9_actors["ii.xor"]
        actor.units = tuple(replace(u, out=(0.5,) * len(u.out)) for u in actor.units)

    check(
        log["born_out_max"] == 0.0 and log["out_max"] > log["born_out_max"],
        "D-411 item 7: out moved 0.0 -> >0 by teaching",
    )
    need(
        lambda: cell(before=born_nonzero),
        "A8.3",
        "D-411 item 7: a born-nonzero out is VOID before teaching",
    )
    need(
        lambda: cell(chat_teach=None),
        "A8.4",
        "item 18: the A8.1 call removed -> 0 calls / out 0",
    )
    need(
        lambda: cell(chat_teach=other_owner),
        "A8.9(i)",
        "item 17 / A8.9 (i): another problem's context",
    )
    need(
        lambda: cell(chat_teach=moves_return),
        "A8.9(ii)",
        "A8.9 (ii): a return-weight move inside A8.1",
    )
    check(
        restored_original(),
        "restored: original learn_turn is back after the (ii) cell (class-level plant undone)",
    )
    need(lambda: cell(before=skip_sync), "A8.9(iii)", "A8.9 (iii): the sync skipped")
    check(
        restored_original(),
        "restored: original _g9_sync_context is back after the (iii) cell (class-level plant undone)",
    )
    cells = _decider_cells(
        check, r2, "WT", gc_wt
    )  # last: nothing in the decider cells can hide a plant (reviewer-4 T5 #9833)
    _a5_plants(
        check, r2, "WT", gc_wt, cells
    )  # A5.3 P2 plants, DIAGNOSTIC (A5.6): after the deciders, class-level, restored
    _a5_write(check, "WT", cells)


def selfcheck():
    tree_head(WT)
    from snn_data_lake.growth import grown_code
    from snn_data_lake.readout import posed_problem

    show(grown_code, posed_problem, src=os.path.join(WT, "src"))
    check = _Check()
    _selfcheck_synthetic(check)
    import d10_probes

    d10_probes.selfcheck_reds(check)
    _selfcheck_brain(check)
    _selfcheck_a8(check)
    print(
        json.dumps(
            {"selfcheck": "OK" if not check.fails else "FAIL", "fails": check.fails}
        ),
        flush=True,
    )
    return 0 if not check.fails else 1


def _selfcheck_a8_ctl(check):
    """A8.4 'shown before data, on BOTH trees' (reviewer-4 C2 #9562): KP-out on the CTL tree, pilot fixture, through the
    A8.1 route, plus the item-18 plant (the A8.1 call removed -> A8.4 VOID) on CTL."""
    sys.path.insert(0, os.path.join(CTL, "tests"))
    import test_r2_replay_hydration as r2

    need = _need_red(check)
    prob = problem("ii.xor")

    def cell(chat_teach=chat_out_teach, after=None, gc=None, drive_out=None):
        with r2._private_brain() as (brain, _):
            bind(brain, prob, 9048)
            with (
                contextlib.ExitStack() as stack
            ):  # the drive counter spans the TEACH only, never the eval reads below
                drv = stack.enter_context(count_drive(gc)) if gc is not None else None
                result = teach_cell(
                    brain, prob, 9048, "ii.xor", "CTL", chat_teach=chat_teach
                )
            if drv is not None:
                drive_out.update(drv)
            if after:
                after(brain, result[0])
            return result

    from snn_data_lake.growth import grown_code as gc_ctl

    _drive_wrap_known_positive(check, gc_ctl, "CTL")
    _shadow_known_positive(check, gc_ctl, "CTL")
    eval_ctl, drive_stats = {}, {}
    _, log = cell(
        gc=gc_ctl,
        drive_out=drive_stats,
        after=lambda b, a: eval_ctl.update(eval_read_stats(b, a, gc_ctl)),
    )
    check(
        log["born_out_max"] == 0.0
        and log["deposit_calls"] >= 1
        and log["out_max"] > 0.0,
        f"A8.4 KP-out (CTL, the pilot fixture through the A8.1 route, out moved by teaching): {log}",
    )
    check(
        drive_stats["calls"] > 0,
        f"E-ID drive stats (CTL, KP-out cell; read per PILOT-EXPECTED E-ID): {drive_stats}",
    )
    check(
        eval_ctl.get("calls", 0) > 0,
        f"T3 eval-read stats (CTL, TRAIN brain, 4 intact reads; CONTEXT only): {eval_ctl}",
    )
    need(
        lambda: cell(chat_teach=None),
        "A8.4",
        "item 18 on CTL: the A8.1 call removed -> 0 calls / out 0",
    )
    cells = _decider_cells(
        check, r2, "CTL", gc_ctl
    )  # last, as on WT (context cells, not the decider)
    _a5_plants(check, r2, "CTL", gc_ctl, cells)
    _a5_write(check, "CTL", cells)


def selfcheck_ctl():
    """Item 3: on the CTL tree the old pattern raises AttributeError; the new arm code runs the non-plant arms."""
    tree_head(CTL)
    from snn_data_lake.growth import grown_code as gc

    show(gc, src=os.path.join(CTL, "src"))
    check = _Check()
    check(
        not hasattr(gc, "_apical_gain"),
        "CTL grown_code has no _apical_gain (the 2f5a9c22 additive build)",
    )

    def old_pattern():
        original = gc._apical_gain  # adaa81fc123b :279, read on EVERY arm
        return original

    check.fires(old_pattern, "item 3 bug on CTL: the old per-arm read", AttributeError)
    for neutered in (False, True):
        with arm_ctx(gc, False):
            check(
                True,
                f"item 3 fix on CTL: arm neutered={neutered} enters without touching _apical_gain",
            )
    _selfcheck_a8_ctl(check)
    print(
        json.dumps(
            {"selfcheck_ctl": "OK" if not check.fails else "FAIL", "fails": check.fails}
        ),
        flush=True,
    )
    return 0 if not check.fails else 1


def _c(digest_="L", nd=0, ap=0, ad=0, ne=0, own=0, cov=True):
    """A constructed A5 cell record (the classifier's synthetic table; no brain)."""
    return {
        "n_eval": 4,
        "n_diff_rules": nd,
        "n_moved_apical": ap,
        "n_moved_additive": ad,
        "margin_min": 0.9,
        "a_over_theta_max": 0.08,
        "steps_total": 36,
        "calls": 36,
        "latency_digest": digest_,
        "n_own_mismatch": own,
        "coverage_ok": cov,
        "n_intact_ne_neutered": ne,
    }


def _trees(learned_nd=0, pos_w=None, pos_c=None, neg=None, own=0, learned_ctl=None):
    """Two constructed trees' cell dicts: unplanted learned-scale eval-child cells plus the P2 plant cells."""
    wt = {
        f"eval_child/{p}": _c("L", nd=learned_nd, own=own)
        for p in ("ii.xor", "ii.twin")
    }
    ctl = {
        f"eval_child/{p}": learned_ctl or _c("L", nd=learned_nd)
        for p in ("ii.xor", "ii.twin")
    }
    wt["plant_pos/eval_child"], ctl["plant_pos/eval_child"] = pos_w, pos_c
    wt["plant_neg/eval_child"] = neg
    return {"cells": wt}, {"cells": ctl}


def _classify_table(check):
    """C8's synthetic table: rows 1-5 reached by constructed inputs, the two row-5 plants, the rows-true print, row 4 + row 2."""
    need = _need_red(check)
    row1 = _trees(pos_w=_c("Pw", nd=2, ne=3), pos_c=_c("Pc"), neg=_c("N", ap=4))
    row2 = _trees(pos_w=_c("P"), pos_c=_c("P"), neg=_c("L"))
    row3 = _trees(learned_nd=1, pos_w=_c("Pw"), pos_c=_c("Pc"), neg=_c("N"))
    row4 = _trees(pos_w=_c("Pw"), pos_c=_c("Pc"), neg=_c("N"), own=1)
    overlap = _trees(
        learned_nd=1, pos_w=_c("P"), pos_c=_c("P"), neg=_c("L")
    )  # rows 2 and 3 both true
    none = _trees(pos_w=_c("Pw"), pos_c=_c("Pc"), neg=_c("N"))  # no row true
    row42 = _trees(
        pos_w=_c("P"), pos_c=_c("P"), neg=_c("L"), own=1
    )  # row 2 AND row 4 true
    for n, trees in ((1, row1), (2, row2), (3, row3), (4, row4), (5, overlap)):
        rows = a5_rows(*trees)
        check(
            a5_outcome(rows) == n,
            f"A5.4 row {n} reached by a constructed input: rows true {rows}, outcome {a5_outcome(rows)}",
        )
    for what, trees in (("rows 2 and 3 both true", overlap), ("no row true", none)):
        rows = a5_rows(*trees)
        need(
            lambda r=rows: a5_row5_gate(r, a5_outcome(r)),
            "A5.4 row 5",
            f"UNCLASSIFIED plant: {what}",
        )
    rows = a5_rows(*overlap)
    check(
        a5_rows_line(rows) == "A5 rows true: 2,3",
        f"A5 rows-true print lists EXACTLY the true rows on an overlap input: {a5_rows_line(rows)!r}",
    )
    rows = a5_rows(*row42)
    check(
        a5_rows_line(rows) == "A5 rows true: 2,4" and a5_outcome(rows) == 4,
        f"A5.4 row 4 pre-empts and reads 4 whatever else holds: {a5_rows_line(rows)!r} -> OUTCOME {a5_outcome(rows)}",
    )


def classify_main(wt_path, ctl_path):
    """`--classify-a5 WT.json CTL.json`: the synthetic table first, then the pure classifier over the two trees' cell files."""
    check = _Check()
    _classify_table(check)
    with open(wt_path, encoding="utf-8") as fh:
        wt = json.load(fh)
    with open(ctl_path, encoding="utf-8") as fh:
        ctl = json.load(fh)
    try:
        rows_true, outcome = classify_a5(wt, ctl)
    except KeyError as exc:  # a required cell is missing (e.g. a decider cell VOIDed): UNCLASSIFIED, never a classification
        print(f"A5 required cell missing: {exc}; A5.4 row 5 UNCLASSIFIED", flush=True)
        print(a5_rows_line([]), flush=True)
        rows_true, outcome = [], 5
        print(f"A5 OUTCOME: {outcome}", flush=True)
    verdict = "OK" if not check.fails else "FAIL"
    summary = {
        "classify_a5": verdict,
        "rows_true": rows_true,
        "outcome": outcome,
        "fails": check.fails,
    }
    if outcome != 1:
        summary["summary"] = (
            "HALT"  # A6.5: outcomes 2-5 exit VOID_RC (3) with summary HALT
        )
    print(json.dumps(summary), flush=True)
    if check.fails:
        return 1
    return 0 if outcome == 1 else VOID_RC


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--classify-a5", nargs=2, metavar=("WT_JSON", "CTL_JSON"))
    ap.add_argument("--selfcheck", action="store_true")
    ap.add_argument("--selfcheck-ctl", action="store_true")
    ap.add_argument("--run")
    ap.add_argument("--fixture-probe", nargs=2)
    ap.add_argument("--birth-probe", nargs=2)
    ap.add_argument("--child-train", nargs=4)
    ap.add_argument("--child-eval", nargs=6)
    a = ap.parse_args()
    try:
        if a.classify_a5:
            return classify_main(*a.classify_a5)
        if a.selfcheck:
            return selfcheck()
        if a.selfcheck_ctl:
            return selfcheck_ctl()
        if a.child_train:
            tree, seed, pid, out = a.child_train
            child_train(tree, int(seed), pid, out)
            return 0
        if a.child_eval:
            tree, seed, pid, states, out, plant = a.child_eval
            child_eval(tree, int(seed), pid, json.loads(states), out, plant == "1")
            return 0
        if a.run:
            if not (a.fixture_probe and a.birth_probe):
                ap.error(
                    "--run needs --fixture-probe WT CTL and --birth-probe WT CTL (A5.5 / A7.6)"
                )
            return run(a.run, a.fixture_probe, a.birth_probe)
    except Void as exc:
        print(json.dumps({"VOID": str(exc)}), flush=True)
        return VOID_RC
    ap.error("one mode required")


if __name__ == "__main__":
    sys.modules.setdefault(
        "pilot", sys.modules[__name__]
    )  # one Void class for d10_probes
    sys.exit(main())
