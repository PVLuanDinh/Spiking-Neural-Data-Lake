"""Unit-source row: the RE-CUT GROWTH DRIVER (INTENTS g3-unit-source-recut-INTENTS-1207.md r1 sec 9,
frozen by A+B 12:41Z, amendment 9.8 confirmed 13:15Z). Per (seed, arm), with arm GROWTH / SHAM /
BARE on the same seeds:

- the solved set is the forced driver's (alpha_retention_forced d9c99be1, phases 0-1 copied
  unchanged): ii.xor planted (indicator drives into the held_out capture), ii.twin real (RSTDP_D),
  c1d (Q) after PATH SHOWN, all on ONE port population;
- P = i.S1C0 joins with the silent seed unit, reader MARKED (label_margin_v1, m_r = D1, teach_cap,
  reader_band ratchet_v1 at canonical w_max), arm RSTDP_D, problem seed = the judged seed;
- teach P epoch by epoch to the 400-epoch cap; every 25 epochs with P not SOLVED-HELD, read P's
  certificate; on a licensed CAPACITY kind GROWTH and SHAM draw one candidate at a time (until one
  is admitted or the 4|S| draw cap), its column from THE producer, offered through the real
  shared-admit door with an a2 birth row (scope = [P], feed_column, feed_rule); after an admit the
  judged re-certificate; at a judged lift the jitter cases (shifts on the unit's distinct support
  texts, deduplicated by key set); BARE never draws;
- the judge: SOLVED-HELD = all right and every lead >= D1 at the stop read AND all right after 40
  held epochs (when the cap allows them); the solved set's held_out.v1 records before/after compared
  exactly under one platform key.

RESUME (9.8): every step writes one fsynced row with a STATE DIGEST. A resume replays the cheap part
(setup, teaching, recorded admits through the door), takes recorded results for certificate, draw,
re-certificate and jitter steps, and compares the digest after every replayed step byte for byte. A
mismatch is VOID-RESUME (decided before any outcome row is opened): the rows are moved aside and the
seed reruns whole once; a second mismatch is INVALID (both digests recorded). Resume is refused on a
different platform key.

Usage (cloud scratch only):
    PYTHONPATH=src:tests python tests/unit_source_recut.py --dev OUTDIR [ARM]   (brain seed 0 dev)
"""

import contextlib
import copy
import hashlib
import json
import os
import pathlib
import random
import re
import sys
import time
import zlib

import alpha_retention_port as m
import posed_reader_rule_run as rr
import unit_source_step0 as s0

P = "i.S1C0"
SEEDS = tuple(range(50190, 50198))  # proposed in intents sec 6; claimed only after the resume reds
ARMS = ("GROWTH", "SHAM", "BARE")
BIRTH_ARMS = ("FILTERED", "POOL")  # dormant (filtered births r1): not in ARMS, explicit runs only
ARM = "RSTDP_D"
CHECKPOINT, E_CAP, E_HELD = 25, 400, 40
N_NIGHTS = 16  # sec 9.12 item 1 (= 4|S|, |S| = 4), fixed pre-data (A+B 00:45Z Q1)
CONE_MOVED = "cone moved by teaching"  # sec 9.12.1: every CAPACITY kind reads w0
LABEL = "selective growth on one fixture (i.S1C0), fixture width, dev brain seed 0 binds"
JITTER_LABEL = "jitter on the unit's distinct support texts (items sharing a text shift together)"
SHAM_P = "SHAM y/p: P's reader drives on its posed key per item (random-feedback form)"
VOID_RESUME, INVALID = "VOID-RESUME", "INVALID"


class Kill(Exception):
    """Raised by the reds' kill hook to stop a run at a named step (a planted crash)."""


class ResumeMismatch(Exception):
    pass


class ResumeRefused(Exception):
    """A resume on another platform key (A 13:15Z): refused, never a VOID-RESUME or a rerun here."""


# ---- crash-safe rows ----------------------------------------------------------------------------
class Rows:
    """One (seed, arm) run's rows: `recorded` from an earlier attempt (in order), `out` the file."""

    def __init__(self, path):
        self.path = pathlib.Path(path)
        self.recorded = []
        if self.path.exists():
            with open(self.path) as f:
                self.recorded = [json.loads(line) for line in f if line.strip()]
        self.i = 0

    def next_recorded(self, name):
        if self.i < len(self.recorded):
            row = self.recorded[self.i]
            if row["step"] != name:
                raise ResumeMismatch(f"step order: recorded {row['step']!r}, now {name!r}")
            self.i += 1
            return row
        return None

    def write(self, row):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "a") as f:
            f.write(json.dumps(row, sort_keys=True, default=str) + "\n")
            f.flush()
            os.fsync(f.fileno())


def state_digest(brain, ledger, loop):
    """sha256 over P's actor snapshot (object addresses masked), the pool fingerprint, the shared
    population state, the ledger's birth rows and the loop state."""
    a = brain._g9_actors[P]
    snap = re.sub(
        r" at 0x[0-9a-f]+", "", json.dumps(a.snapshot(), default=repr, sort_keys=True), flags=re.I
    )
    blob = json.dumps(
        {
            "p": snap,
            "pool": a.reader.drive._pool.fingerprint(),
            "pop": brain._g9_population.state(),
            "births": ledger.birth_records(),
            "loop": loop,
        },
        sort_keys=True,
        default=repr,
    )
    return hashlib.sha256(blob.encode()).hexdigest()


class Stepper:
    """step(name, compute, apply): compute() is the expensive pure part (skipped on replay, its
    recorded result used); apply(result) mutates (always run). After apply the digest is compared
    with the recorded one (replay) or written (new)."""

    def __init__(self, rows, digest, platform, kill=None):
        self.rows, self.digest, self.platform, self.kill = rows, digest, platform, kill
        self.resumed = []
        self.last_applied = None

    def step(self, name, compute=None, apply=None):
        rec = self.rows.next_recorded(name)
        if rec is not None:
            if rec["platform"] != self.platform:
                raise ResumeRefused(f"RESUME_PLATFORM: rows {rec['platform']}, now {self.platform}")
            result = rec["result"]
        else:
            result = None if compute is None else compute()
        if apply is not None:
            got = apply(result)
            if rec is not None and got is not None and got != rec.get("applied"):
                raise ResumeMismatch(f"{name}: replayed outcome {got!r} != {rec.get('applied')!r}")
        else:
            got = None
        self.last_applied = got if rec is None else rec.get("applied")
        dig = self.digest()
        if rec is not None:
            if dig != rec["digest"]:
                raise ResumeMismatch(f"{name}: digest {dig} != recorded {rec['digest']}")
            if self.rows.i == len(self.rows.recorded):
                self.resumed.append(name)
            return result
        self.rows.write(
            {
                "step": name,
                "result": result,
                "applied": got,
                "digest": dig,
                "platform": self.platform,
            }
        )
        if self.kill is not None and self.kill(name):
            raise Kill(name)
        return result


# ---- solved set (alpha_retention_forced d9c99be1, phases 0-1, unchanged) -------------------------
def _solved_set(home, brain, labels, log, seed):
    from snn_data_lake.growth.growth_loop import emit_solved

    base = m.base
    twin, xor = base.PARTS[1], base.PARTS[0]
    out = {}
    e0 = None
    for epoch in range(1, m.E0_CAP + 1):
        for ep in m._items(twin):
            brain.learn_part_d_episode(twin, tuple(ep), **m._masks(brain, twin))
        if all(m._held(brain, twin)):
            e0 = epoch
            break
    out["twin_solved_at"] = e0
    if e0 is None:
        return {**out, "void": "twin not solved by the cap (200)"}
    out["twin_solve_emitted_by_loop"] = emit_solved(brain, twin)
    if brain._g9_actors[twin].reader.solved is None:
        brain._g9_apply_source({"op": "solved", "problem_id": twin})
    home.plant[xor] = "GOAL"
    brain._g9_apply_source({"op": "solved", "problem_id": xor})
    for epoch in range(base.EPOCHS):
        order = random.Random(zlib.crc32(f"{seed}:alpha-order:{epoch}".encode())).sample(
            base.COMBOS, len(base.COMBOS)
        )
        for a, b in order:
            home.teach(a, b)
    out["phase1"] = m._judge(home, log, labels)
    if not out["phase1"]["path_shown"]:
        return {**out, "void": "Q not PATH SHOWN (solved set incomplete)"}
    brain._g9_apply_source({"op": "solved", "problem_id": base.Q})
    return out


def _bind_p(brain, seed, cold=False):
    """P joins with the silent seed unit, origin "born" (a constructed actor takes no
    admits); the reader marked as 484f33f2 measured it. `cold` (POOL counted run, filtered
    births amendment r2): P's teach gate keys cold (teach_key cold_v1), every arm alike."""
    from test_g9_posed_actor import _bind

    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout import posed_problem as pp

    d1 = rr._d1()
    real = brain.bind_part_d_reader

    def marked(f):
        f = {**f, "seed": seed, "reader_teach": rr.RULE, "m_r": d1}
        f["teach_cap"] = pp.teach_cap_for(f["problem_id"], seed)
        wm = pp.canonical_out_w_max(len(f["labels"]), f["seed"])
        f["reader_band"] = {"form": pp.READER_BAND_FORM, "w_max": wm}
        if cold:
            f["teach_key"] = pp.TEACH_KEY_COLD
        return real(f)

    unit = s0._seed_unit(len(ip._probe().responses))
    unit = type(unit)(m.P_FIRST, unit.w_in, unit.threshold, unit.window, unit.sign, unit.out)
    brain.bind_part_d_reader = marked
    try:
        ledger, _, actor = _bind(
            brain, n=1, problem_id=P, origin="born", arm=ARM, population=(unit,)
        )
    finally:
        del brain.bind_part_d_reader
    return ledger, actor, d1


# ---- P's reads ----------------------------------------------------------------------------------
def _episodes(seed):
    from snn_data_lake.readout.taught_problems import PROBLEMS

    (epoch,) = PROBLEMS[P].teach_epochs(seed, 1)
    eps = list(epoch)
    return eps, [[(t.text, t.role, None) for t in ep] for ep in eps], [ep[-1].label for ep in eps]


def certificate(brain, seed):
    """P's certificate on its posed keys (the pick's c1 read); support = the items whose margin rows
    carry a nonzero exact multiplier (band for IN_BAND / AT_RESOLUTION, cone for IN_CONE)."""
    from snn_data_lake.growth import capacity_certificate as cc

    a = brain._g9_actors[P]
    eps, episodes, labels = _episodes(seed)
    r = a.posed_keys(episodes)
    d = cc.diagnose_posed(
        a.reader.learner,
        r["keys"],
        r["turns"],
        tuple(labels),
        units=tuple(a.units),
        digests=r["digests"],
        arm=a.reader.arm,
        teach_mask=[True] * len(a.reader.learner.neurons),
    )
    lg = d.log or {}
    n_lab = len(a.reader.learner.neurons)
    n_rows = len(eps) * (n_lab - 1)
    nz = lg.get("farkas_band_nonzero") or lg.get("farkas_nonzero") or {}
    support = sorted({int(i) // (n_lab - 1) for i in nz if int(i) < n_rows})
    return {
        "kind": d.kind,
        "why": lg.get("why"),
        "margin": lg.get("margin"),
        "T": lg.get("threshold"),
        "split": lg.get("sensitivity_split"),
        "support": support,
        "keys": [list(k) for k in r["keys"]],
    }


def _negatives(seed):
    from snn_data_lake.readout import inseparable_problem as ip

    return [tuple(ip.ranks(t)) for t in s0.negative_texts("forced", seed, exclude=(P,))]


def draw(brain, seed, arm, ordinal, uid, support, birth=None):
    """One candidate under the arm, gated_v1 (A+B 13:28Z): items = P's distinct OWN texts (probe and
    context turns). GROWTH = per-TEXT witness target (+1 on the text of the support item picked by
    the crc32 order, -1 on every other own text); SHAM = the random-feedback target, y = the mean
    one-hot of the episodes where the text is the probe (zeros for a context text), p = the mean
    reader softmax over the posed keys of the episodes holding the text. Both: the same seeded w0,
    held negatives (the solved forced set's held texts, read-only), 200 epochs, eta 0.05, clamp 4.0
    (source_arm_spec). Rank code = ip.ranks (Q5), theta 1.0, window 12, tau 8.0, sign = spec's
    (+1 in both arms, A+B 14:03Z)."""
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.grown_code import GrownUnit, latency
    from snn_data_lake.readout import inseparable_problem as ip

    a = brain._g9_actors[P]
    learner = a.reader.learner
    eps, _episodes_, labels = _episodes(seed)
    keys = certificate_keys(a, seed)
    probs = [
        gl.label_probabilities([learner._drive(n, list(keys[x])) for n in learner.neurons])
        for x in range(len(eps))
    ]
    own = list(dict.fromkeys(t.text for ep in eps for t in ep))
    n_lab = len(learner.responses)
    items = []
    for text in own:
        held = [x for x, ep in enumerate(eps) if any(t.text == text for t in ep)]
        probe = [x for x, ep in enumerate(eps) if ep[-1].text == text]
        y = [
            sum(labels[x] == c for x in probe) / len(probe) if probe else 0.0
            for c in learner.responses
        ]
        p = [sum(probs[x][c] for x in held) / len(held) for c in range(n_lab)]
        items.append((tuple(ip.ranks(text)), y, p))
    key = gl.candidate_stream_key(seed, P, ordinal)
    if birth is not None:  # filtered births r1 (FILTERED / POOL): birth j's own stream
        key = gl.birth_key(key, birth)
    spec = gl.source_arm_spec(
        "TARGETED" if arm == "GROWTH" else "SHAM",
        n_support=len(support),
        negatives=_negatives(seed),
        seed=key,
    )
    item = target = text = None
    if arm == "GROWTH":
        item = gl.witness_item(support, key, ordinal)
        text = eps[item][-1].text
        target = tuple(1 if t == text else -1 for t in own)
    row = gl.trace_train(
        list(gl.selective_w0(key, len(items[0][0]))),
        s0.THETA,
        s0.WINDOW,
        s0.TAU,
        items,
        spec["eta"],
        spec["epochs"],
        key,
        negatives=spec["negatives"],
        target=target,
        target_form=spec["target_form"],
        clamp=spec["clamp"],
    )
    unit = GrownUnit(uid, tuple(row), s0.THETA, s0.WINDOW, spec["sign"], (0.0,) * n_lab)

    def fires(text_):
        return latency(unit, tuple(ip.ranks(text_)), s0.TAU) is not None

    return {
        "key": key,
        "item": item,
        "text": text,
        "w_in": list(row),
        "uid": uid,
        "fires_on": [t for t in own if fires(t)],
        "fires_on_support": [fires(eps[x][-1].text) for x in support],
        "loud_negatives": sum(latency(unit, n, s0.TAU) is not None for n in spec["negatives"]),
        "source_form": spec["target_form"],
        "clamp": spec["clamp"],
        "sign": spec["sign"],
        **({} if birth is None else {"birth": birth}),
    }


def _stage_births(brain, seed, arm, ordinal, uid, support, kind, draw_fn, col_fn):
    """Filtered births r1: the stuck pair (lowest cold lead at this checkpoint, read before the
    draw), the no-candidate |dphi| per conflicting pair, then per birth j its candidate, column,
    staged |dphi|, the two clauses and held silence (report-only). The live actor is unchanged."""
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.readout import posed_problem as pp

    a = brain._g9_actors[P]
    eps, episodes, labels = _episodes(seed)
    pairs = gl.conflicting_pairs([[t.text for t in ep] for ep in eps], labels)
    leads = [i["lead"] for i in rr._read(brain, P, seed)[1]]
    stuck = gl.stuck_pair(pairs, leads)
    base = gl.staged_pair_dphi(a, episodes, pairs)
    births = []
    for j in range(gl.SURVIVE_K):
        cand = draw_fn(brain, seed, arm, ordinal, uid, support, birth=j)
        col = col_fn(brain, seed, cand, kind)
        unit = _unit(cand, len(a.reader.learner.responses))
        t0 = time.monotonic()
        staged = gl.staged_pair_dphi(a, episodes, pairs, unit, col["column"])
        secs = time.monotonic() - t0
        c1, c2, trivial = gl.pair_clauses(pairs, base, staged, stuck)
        attach = [
            {"source": lab, "target": uid, "sign": 1, "weight": 0.2, "delay": 0}
            for lab in a.reader.labels
        ]
        refused, _, _ = pp.held_silence(brain._g9_actors, P, (unit,), attach)  # unscoped bound
        births.append(
            {
                "j": j,
                "cand": cand,
                **col,
                "dphi": {f"{i},{k}": v for (i, k), v in staged.items()},
                "stuck_dphi": None if stuck is None else staged[stuck],
                "clause1": c1,
                "clause2": c2,
                # the door judges a scoped birth only on actors in its scope ([P]): that is the
                # refusal; the unscoped bound is kept as the breadth-vs-silence scale signal
                "held_silence_refused": sorted(h for h in refused if h == P),
                "held_silence_unscoped": sorted(refused),
                "measure_seconds": secs,
            }
        )
    return {
        "key": gl.candidate_stream_key(seed, P, ordinal),
        "stuck": stuck,
        "trivial": trivial,
        "leads": leads,
        "base": {f"{i},{k}": v for (i, k), v in base.items()},
        "births": births,
    }


def certificate_keys(a, seed):
    _, episodes, _ = _episodes(seed)
    return [list(k) for k in a.posed_keys(episodes)["keys"]]


def _unit(cand, n_out):
    from snn_data_lake.growth.grown_code import GrownUnit

    return GrownUnit(
        cand["uid"], tuple(cand["w_in"]), s0.THETA, s0.WINDOW, cand["sign"], (0.0,) * n_out
    )


def column(brain, seed, cand, kind):
    from snn_data_lake.growth import growth_loop as gl

    a = brain._g9_actors[P]
    _, episodes, labels = _episodes(seed)
    col, d, secs = gl.witness_column(
        a, _unit(cand, len(a.reader.learner.responses)), kind, episodes, labels, dale=cand["sign"]
    )
    return {"column": col, "seconds": secs, "nonzero_d": sum(1 for v in d.values() if v)}


def admit(brain, ledger, cand, col):
    """The real shared-admit door's admit op with the a2 birth row; returns the outcome kind."""
    import alpha_retention_forced as f

    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.growth_loop import make_admission
    from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2
    from snn_data_lake.readout.posed_problem import PosedRefused, unit_rows

    actor = brain._g9_actors[P]
    unit = _unit(cand, len(actor.reader.learner.responses))
    admission = make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=9000,
    )
    batch = ledger.next_batch_id()
    labels, ticket = admission(
        (unit,), P, batch, resolve_problem=lambda p: p == P, known_unit=ledger.known_unit
    )
    extra = {
        unit.unit_id: {
            "feed_column": list(col),
            "feed_rule": gl.COLUMN_RULE,
            "scope": [P],
            "source_form": cand.get("source_form"),
            "source_clamp": cand.get("clamp"),
        }
    }
    ledger.record_units((unit,), labels, P, batch, extra=extra)
    ledger.record_spend(P, 1, 1)
    seg = actor.segment_units()
    attachments = copy.deepcopy(actor.factory["attachments"]) + [
        {
            "source": label,
            "target": unit.unit_id,
            "sign": 1,
            "weight": 0.2,
            "delay": 0,
            "receipt": "2" * 64,
        }
        for label in actor.reader.labels
    ]
    try:
        brain._g9_apply_source(
            {
                "op": "admit",
                "problem_id": P,
                "units": unit_rows((*seg, unit)),
                "birth_rows": [  # P's segment and the new unit only: the shared lake holds others'
                    r
                    for r in ledger.birth_records().values()
                    if r["unit_id"] in {u.unit_id for u in (*seg, unit)}
                ],
                "w_feed": [r + [c] for r, c in zip(actor.segment_feed(), col, strict=True)],
                "attachments": attachments,
            },
            ticket=ticket,
        )
        return "admitted"
    except PosedRefused as exc:
        return f._kind(str(exc)) + ": " + str(exc)[:160]


def _read_p(brain, seed, d1):
    _, items = rr._read(brain, P, seed)
    return {
        "right": sum(i["got"] == i["want"] for i in items),
        "n": len(items),
        "min_lead": min(i["lead"] for i in items),
        "all_right": all(i["got"] == i["want"] for i in items),
        "floors": all(i["lead"] >= d1 for i in items),
    }


@contextlib.contextmanager
def _shifted(cand, support_texts, case):
    """The candidate's first-spike step shifted by case[j] on support text j (clamped to the
    window), through grown_code.latency (segment_psp and latencies both read it)."""
    from snn_data_lake.growth import grown_code
    from snn_data_lake.readout import inseparable_problem as ip

    shift = {tuple(ip.ranks(t)): d for t, d in zip(support_texts, case, strict=True)}
    real = grown_code.latency

    def lat(u, ranks, tau, **k):
        t = real(u, ranks, tau, **k)
        if u.unit_id == cand["uid"] and t is not None:
            t = min(max(t + shift.get(tuple(ranks), 0), 1), u.window)
        return t

    grown_code.latency = lat
    try:
        yield
    finally:
        grown_code.latency = real


# ---- one run ------------------------------------------------------------------------------------
@contextlib.contextmanager
def _without_units(brain, unit_ids):
    """Sec 9.12.2 (B HIGH): the feed with `unit_ids`' columns removed (zeroed after the a2 scope
    filter, in the population's unit order), for the ablation certificate only."""
    from snn_data_lake.readout import posed_problem as pp

    real = pp.scoped_feed
    drop = [u.unit_id in set(unit_ids) for u in brain._g9_population.units]

    def scoped(feed, scopes, actor):
        rows = real(feed, scopes, actor)
        return [[0.0 if d else v for v, d in zip(row, drop, strict=True)] for row in rows]

    pp.scoped_feed = scoped
    try:
        yield
    finally:
        pp.scoped_feed = real


def ablation(brain, seed, w0, unit_ids):
    """Sec 9.12.2: the ablation certificate, one more `consolidate_certificate` (the install's own
    decision: base read + the 14 signed perturbations, same budget) on the same state with the
    same w0 (the reader's weights before the install), the seed's admitted units removed from
    the feed. Live weights are restored; nothing is journaled."""
    from snn_data_lake.readout import posed_problem as pp

    a = brain._g9_actors[P]
    neurons = a.reader.learner.neurons
    live = [list(n.w) for n in neurons]
    _, episodes, labels = _episodes(seed)
    try:
        for n, row in zip(neurons, w0, strict=True):
            n.w = list(row)
        with _without_units(brain, unit_ids):
            _, record = pp.consolidate_certificate(a, episodes, labels)
    finally:
        for n, row in zip(neurons, live, strict=True):
            n.w = row
    return {k: v for k, v in record.items() if k != "digests"}


def necessary(record):
    """A2 00:31Z: growth is proven necessary only by a ROBUST CAPACITY read (every one of the 14
    perturbed reads licenses on the CAPACITY side); SEPARABLE, SENSITIVE or UNRESOLVED (budget
    included) is not proven, and the install is cone-moved."""
    from snn_data_lake.growth import capacity_certificate as cc

    return (
        record.get("kind") in cc.CAPACITY_ORDER
        and record.get("sensitivity_verdict") == "licenses"
        and record.get("sensitivity_reads_run") == len(cc.SENS_DIRECTIONS) * len(cc.SENS_MAGNITUDES)
    )


def _night(brain, night):
    """One night: the sleep install's one transaction (sec 9.12 item 1)."""
    return brain.consolidate_posed(P, night=night)


def run(
    seed,
    arm,
    path,
    *,
    e_cap=E_CAP,
    checkpoint=CHECKPOINT,
    e_held=E_HELD,
    n_nights=N_NIGHTS,
    kill=None,
    hooks=None,
    cold=False,
):
    """One (seed, arm) run, resumable from `path`. `hooks` (reds only) replaces the expensive reads:
    {"certificate": fn(brain, seed), "column": fn(brain, seed, cand, kind),
     "draw": fn(brain, seed, arm, ordinal, uid, support), "admit": fn(brain, ledger, cand, col),
     "consolidate": fn(brain, night), "read": fn(brain, seed, d1), "teach_draws": False,
     "ablation": fn(brain, seed, w0, unit_ids)}."""
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner as SIL

    hooks = hooks or {}
    cert_fn = hooks.get("certificate", certificate)
    col_fn = hooks.get("column", column)
    draw_fn = hooks.get("draw", draw)
    admit_fn = hooks.get("admit", admit)
    night_fn = hooks.get("consolidate", _night)
    read_fn = hooks.get("read", _read_p)
    ablation_fn = hooks.get("ablation", ablation)
    teach_draws = hooks.get("teach_draws", True)

    def body(make, log, spy):
        home = make(seed, m.START, m.ARM_Q)
        brain, labels = home.brain, list(home.labels)
        planted = SIL.respond

        def respond(self, features):  # the forced driver's INDICATOR capture (6.4)
            # the fixture plants xor's answer on the LIVE learner's identity; a shared admit's
            # staged copy has a new learner (same state), so the plant follows it by the mark
            # `admitted_onto` records below, kept off the learner (a learner attribute breaks its
            # carrier save) (dev finding 2026-12-07: without it every staged xor read was the
            # real, unplanted answer and the judge refused every admit, "held items lost")
            mark = next((p for x, p in staged_marks if x is self), None)
            label = home.plant[mark] if mark in home.plant else planted(self, features)
            cap = self.__dict__.get("_g9_capture")
            if cap is not None and (
                mark in home.plant
                or any(self is brain._g9_actors[p].reader.learner for p in home.plant)
            ):
                cap.append([1.0 if c == label else 0.0 for c in self.responses])
            return label

        def admitted_onto(self, value, birth_records, population):
            staged = staged_onto(self, value, birth_records, population)
            pid = self.factory["problem_id"]
            if pid in home.plant:
                staged_marks.append((staged.reader.learner, pid))
            return staged

        staged_marks = []
        staged_onto = pp.PosedActor.admitted_onto
        SIL.respond, pp.PosedActor.admitted_onto = respond, admitted_onto
        try:
            return _run(home, brain, labels, log)
        finally:
            SIL.respond, pp.PosedActor.admitted_onto = planted, staged_onto

    def _run(home, brain, labels, log):
        rows = Rows(path)
        platform = pp.platform_key()
        loop = {"epoch": 0, "draws": 0, "admitted": 0, "offers_licensed": 0, "ordinal": 0}
        ctx = {"ledger": None}

        def digest():
            if ctx["ledger"] is None:
                return hashlib.sha256(
                    json.dumps(brain._g9_population.state(), sort_keys=True, default=repr).encode()
                ).hexdigest()
            return state_digest(brain, ctx["ledger"], loop)

        st = Stepper(rows, digest, platform, kill)
        out = {"seed": seed, "arm": arm, "label": LABEL, "platform": platform}

        def setup(_):
            r = _solved_set(home, brain, labels, log, seed)
            return r.get("void") or "ok"

        st.step("setup", apply=setup)
        if st.last_applied != "ok":
            return {**out, "void": st.last_applied}
        held_pids = [p for p in brain._g9_actors]
        before = {p: brain.held_output_record(p) for p in held_pids}

        def bind(_):
            ctx["ledger"], _a, ctx["d1"] = _bind_p(brain, seed, **({"cold": True} if cold else {}))
            return "bound"

        st.step("bind", apply=bind)
        d1 = ctx["d1"]
        ledger = ctx["ledger"]

        def offers(cp, kind):
            """9.4 draws at a licensed CAPACITY read (teach checkpoint or night): one candidate at a
            time until one is admitted or the caps; after an admit the judged re-certificate."""
            if arm == "BARE" or loop.get("stopped") or not gl.source_licensed(kind) or not support:
                return
            admits_cap, draws_cap = gl.source_caps(len(support))
            while loop["admitted"] < admits_cap and loop["draws"] < draws_cap:
                if arm in BIRTH_ARMS:  # dormant (filtered births r1): one draw = k staged births
                    _births(cp, kind)
                    if loop.get("stopped") or not cp["offers"][-1]["admitted"]:
                        break  # all refused: grow nothing, no redraw; the next checkpoint proceeds
                    continue
                loop["draws"] += 1
                loop["ordinal"] += 1
                ordinal = loop["ordinal"]
                uid = max(
                    ledger.next_unit_id(),
                    max(u.unit_id for u in brain._g9_population.units) + 1,
                )

                def compute(ordinal=ordinal, uid=uid, sup=support, kind=kind):
                    cand = draw_fn(brain, seed, arm, ordinal, uid, sup)
                    return {"cand": cand, **col_fn(brain, seed, cand, kind)}

                def offer(res):
                    outcome = admit_fn(brain, ledger, res["cand"], res["column"])
                    if outcome == "admitted":
                        loop["admitted"] += 1
                    return outcome

                res = st.step(f"draw:{ordinal}", compute=compute, apply=offer)
                outcome = st.last_applied
                cp["offers"].append(
                    {
                        "ordinal": ordinal,
                        "uid": res["cand"]["uid"],
                        "item": res["cand"]["item"],
                        "fires_on_support": res["cand"]["fires_on_support"],
                        "column_seconds": res["seconds"],
                        "outcome": outcome,
                    }
                )
                if outcome != "admitted":
                    continue
                recert = st.step(f"recert:{ordinal}", compute=lambda: cert_fn(brain, seed))
                judged = gl.judged_lift(recert)
                cp["offers"][-1]["recert"] = {k: v for k, v in recert.items() if k != "keys"}
                cp["offers"][-1]["judged"] = judged
                if judged["lift"]:
                    cp["offers"][-1]["jitter"] = _jitter(
                        st, brain, seed, res["cand"], support, cert_fn, ordinal
                    )
                    loop["stopped"] = "judged lift"
                break

        def _births(cp, kind):
            """Filtered births r1: k = SURVIVE_K births on their own streams, each staged ALONE
            for the pair measure (clauses 1 + 2) and held silence (report-only); FILTERED offers
            the passing ones in j order until the door admits one, POOL offers random picks from
            all k (no filter)."""
            loop["draws"] += 1
            loop["ordinal"] += 1
            ordinal = loop["ordinal"]
            uid = max(ledger.next_unit_id(), max(u.unit_id for u in brain._g9_population.units) + 1)

            def compute(ordinal=ordinal, uid=uid, sup=support, kind=kind):
                return _stage_births(brain, seed, arm, ordinal, uid, sup, kind, draw_fn, col_fn)

            def offer(res):
                ok = [b["j"] for b in res["births"] if b["clause1"] and b["clause2"]]
                order = []
                if arm == "FILTERED":
                    order = ok
                else:
                    left = [b["j"] for b in res["births"]]
                    while left:
                        j = gl.survive_pick(
                            [(x, None, 0.0) for x in left],
                            "POOL-RANDOM",
                            f"{res['key']}:{len(order)}",
                        )
                        order.append(j)
                        left.remove(j)
                tried = []
                for j in order:
                    b = res["births"][j]
                    outcome = admit_fn(brain, ledger, b["cand"], b["column"])
                    tried.append({"j": j, "outcome": outcome})
                    if outcome == "admitted":
                        loop["admitted"] += 1
                        return {"admitted": j, "tried": tried}
                return {"admitted": None, "tried": tried}

            res = st.step(f"draw:{ordinal}", compute=compute, apply=offer)
            got = st.last_applied
            births_log = [
                {
                    k: b[k]
                    for k in ("j", "clause1", "clause2", "held_silence_refused", "measure_seconds")
                }
                | {"fires_on": b["cand"]["fires_on"], "stuck_dphi": b["stuck_dphi"]}
                for b in res["births"]
            ]
            cp["offers"].append(
                {
                    "ordinal": ordinal,
                    "uid": uid,
                    "stuck": res["stuck"],
                    "trivial": res["trivial"],
                    "births": births_log,
                    "tried": got["tried"],
                    "admitted": got["admitted"],
                    "best_rejected": None
                    if got["admitted"] is not None
                    else gl.best_rejected(
                        [
                            (
                                b["j"],
                                "CLAUSE" if not (b["clause1"] and b["clause2"]) else "DOOR",
                                b["stuck_dphi"],
                            )
                            for b in res["births"]
                        ]
                    ),
                }
            )
            if got["admitted"] is None:
                return
            cand = res["births"][got["admitted"]]["cand"]
            recert = st.step(f"recert:{ordinal}", compute=lambda: cert_fn(brain, seed))
            judged = gl.judged_lift(recert)
            cp["offers"][-1]["judged"] = judged
            if judged["lift"]:
                cp["offers"][-1]["jitter"] = _jitter(
                    st, brain, seed, cand, support, cert_fn, ordinal
                )
                loop["stopped"] = "judged lift"

        checkpoints, solved_at = [], None
        n_out = len(brain._g9_actors[P].reader.learner.responses)
        support = None
        while loop["epoch"] < e_cap:

            def teach(_):
                rows_ = rr._teach(brain, brain._g9_actors[P], P, seed, 1, start=loop["epoch"])
                loop["epoch"] += 1
                r = rows_[-1]
                return [r["right"], r["min_lead"], max(r["max_abs"])]

            st.step(f"teach:{loop['epoch'] + 1}", apply=teach)
            t = st.last_applied
            if loop["epoch"] % checkpoint:
                continue
            now = read_fn(brain, seed, d1)
            if now["all_right"] and now["floors"]:
                solved_at = loop["epoch"]
                break
            cp = {"epoch": loop["epoch"], "teach": t, "read": now}
            cert = st.step(f"cert:{loop['epoch']}", compute=lambda: cert_fn(brain, seed))
            cp["certificate"] = {k: v for k, v in cert.items() if k != "keys"}
            if support is None and gl.source_licensed(cert["kind"]):
                support = cert["support"]
            cp["offers"] = []
            if teach_draws:
                offers(cp, cert["kind"])
            checkpoints.append(cp)  # after a judged lift draws stop; teaching continues (9.4)
        nights, install_night, night_stop, abl = [], None, None, None
        faults = []
        if solved_at is None:  # sec 9.12 item 1: nights only after the teach phase ends unsolved
            prev = None
            for k in range(1, n_nights + 1):
                others = {p: brain.held_output_record(p) for p in held_pids if p != P}
                draws_before = loop["draws"]
                night = {"night": k, "offers": []}
                w0 = [list(n.w) for n in brain._g9_actors[P].reader.learner.neurons]

                def sleep(_, k=k, night=night):
                    t0 = time.monotonic()
                    try:
                        row = night_fn(brain, k)
                        outcome = "over budget" if row is None else "installed"
                    except pp.PosedRefused as exc:
                        outcome = str(exc)[:200]
                    night["seconds"] = round(time.monotonic() - t0, 3)
                    return outcome

                st.step(f"night:{k}", apply=sleep)
                night["outcome"] = outcome = st.last_applied
                if outcome == "installed":
                    install_night = k
                    uids = [
                        o["uid"]
                        for c in [*checkpoints, *nights, night]
                        for o in c.get("offers", ())
                        if o["outcome"] == "admitted"
                    ]
                    # B HIGH 01:31Z: with no admit the ablation IS the install's own certificate
                    # (SEPARABLE), so it is not recomputed
                    abl = (
                        {"kind": "SEPARABLE_IN_CONE", "why": "no admitted unit: the install's own"}
                        if not uids
                        else st.step(
                            f"ablation:{k}",
                            compute=lambda w0=w0, uids=uids: ablation_fn(brain, seed, w0, uids),
                        )
                    )
                    abl = {**abl, "removed": uids}
                    moved_k = sorted(
                        p
                        for p in others
                        if not pp.compare_held_out(others[p], brain.held_output_record(p), ())
                    )
                    if moved_k:
                        faults.append(f"held_out moved at install night {k}: {moved_k}")
                    nights.append(night)
                    night_stop = "installed: later nights are no-ops"  # A2
                    break
                if outcome.startswith("CONSOLIDATE_CAPACITY_TO_GROWTH"):
                    kind = outcome.split(": ", 1)[1].split(";", 1)[0]
                    offers(night, kind)
                nights.append(night)
                now_digest = digest()
                if loop["draws"] == draws_before and now_digest == prev:  # B LOW
                    night_stop = f"early stop: no draw and the state digest equals night {k - 1}'s"
                    break
                prev = now_digest
            else:
                night_stop = f"all {n_nights} nights run"
        stop = read_fn(brain, seed, d1)
        held_read = None
        if install_night is None and stop["all_right"] and stop["floors"]:
            try:
                for _ in range(e_held):
                    rr._teach(brain, brain._g9_actors[P], P, seed, 1, start=loop["epoch"])
                    loop["epoch"] += 1
                held_read = read_fn(brain, seed, d1)
            except pp.PosedRefused as exc:
                held_read = {"refused": str(exc)[:200]}
        if install_night is not None:  # Q3: one judge read straight after the install
            tier = "SOLVED-HELD" if stop["all_right"] and stop["floors"] else "NOT SOLVED"
            if tier != "SOLVED-HELD":
                faults.append(f"install not held at the judge read (night {install_night})")
        else:
            tier = (
                "SOLVED-HELD"
                if stop["all_right"]
                and stop["floors"]
                and held_read is not None
                and held_read.get("all_right")
                else "SOLVED-THIN"
                if stop["all_right"]
                else "NOT SOLVED"
            )
        # sec 9.12.2 (B HIGH + A 01:31Z): an install counts only when the ablation certificate
        # (admitted units removed, same w0) reads a ROBUST CAPACITY kind; otherwise it is "cone
        # moved by teaching" (BARE always), reported apart, never counted, never a fault
        cone_moved = install_night is not None and not necessary(abl or {})
        provenance = (
            "INSTALLED"
            if install_night is not None
            else "LEARNED"
            if tier == "SOLVED-HELD"
            else None
        )
        after = {p: brain.held_output_record(p) for p in held_pids}
        moved = sorted(p for p in held_pids if not pp.compare_held_out(before[p], after[p], ()))
        w_max = pp.canonical_out_w_max(n_out, seed)
        max_w = max(max(abs(v) for v in n.w) for n in brain._g9_actors[P].reader.learner.neurons)
        if moved:
            faults.append(f"held_out moved: {moved}")
        if max_w > w_max:
            faults.append(f"max|w| {max_w} > w_max {w_max}")
        out.update(
            {
                "tier": tier,
                "solved_at": solved_at,
                "stop_read": stop,
                "held_read": held_read,
                "checkpoints": checkpoints,
                "nights": nights,
                "install_night": "none" if install_night is None else install_night,
                "night_stop": night_stop,
                "provenance": provenance,
                "cone_moved_by_teaching": cone_moved,
                "ablation": abl,
                "counted_solve": tier == "SOLVED-HELD" and not cone_moved,
                "loop": loop,
                "held_moved": moved,
                "max_abs_w": max_w,
                "w_max": w_max,
                "faults": faults,
                "resumed_at": st.resumed,
                "jitter_label": JITTER_LABEL,
                "sham_label": SHAM_P if arm == "SHAM" else None,
            }
        )
        return out

    return m._instrumented(body)


def _jitter(st, brain, seed, cand, support, cert_fn, ordinal):
    """13.3 on the unit's distinct support texts; cases whose key set equals an earlier case's take
    its verdict (same input, same read), the count of distinct key sets reported."""
    from snn_data_lake.growth import growth_loop as gl

    eps, _, _ = _episodes(seed)
    texts = list(dict.fromkeys(eps[x][-1].text for x in support))
    cases, label = gl.jitter_cases(len(texts), cand["key"])
    results, by_keys = {}, {}
    for c in cases:
        name = f"jitter:{ordinal}:{','.join(map(str, c))}"
        with _shifted(cand, texts, c):
            keys = certificate_keys(brain._g9_actors[P], seed)
        h = hashlib.sha256(json.dumps(keys).encode()).hexdigest()
        if h in by_keys:
            results[c] = by_keys[h]
            continue

        def compute(c=c):
            with _shifted(cand, texts, c):
                return cert_fn(brain, seed)

        r = st.step(name, compute=compute)
        by_keys[h] = results[c] = gl.judged_lift(r)["lift"]
    return {
        "label": label,
        "texts": texts,
        "distinct_key_sets": len(by_keys),
        "reading": gl.jitter_reading(results, label),
    }


# ---- resume policy ------------------------------------------------------------------------------
def run_resumable(seed, arm, outdir, **kw):
    """9.8 + A/B folds: resume; a mismatch -> VOID-RESUME (rows moved to .void1, whole rerun); a
    mismatch with .void1 present -> INVALID (both digests recorded, never replaced)."""
    out = pathlib.Path(outdir)
    path = out / f"{seed}-{arm}.rows.jsonl"
    void1 = out / f"{seed}-{arm}.rows.void1.jsonl"
    try:
        return run(seed, arm, path, **kw)
    except ResumeMismatch as exc:
        if void1.exists():
            rec = {"seed": seed, "arm": arm, "status": INVALID, "why": str(exc)}
            (out / f"{seed}-{arm}.INVALID.json").write_text(json.dumps(rec))
            return rec
        path.rename(void1)
        (out / f"{seed}-{arm}.VOID-RESUME.json").write_text(
            json.dumps({"seed": seed, "arm": arm, "status": VOID_RESUME, "why": str(exc)})
        )
        r = run(seed, arm, path, **kw)
        r["void_resume"] = str(exc)
        return r


def dev(outdir, arm="GROWTH"):
    """Dev smoke: one run on an unclaimed dev seed (0) per arm named."""
    r = run_resumable(0, arm, outdir)
    pathlib.Path(outdir, f"dev-0-{arm}.json").write_text(json.dumps(r, indent=1, default=str))
    print(json.dumps({k: r.get(k) for k in ("tier", "faults", "held_moved", "loop")}, default=str))


GUARD_LABEL = "fixture plants by live identity"  # design posed-sleep-install sec 15 (A 2)


def judged(outdir, seed, arm):
    """One judged job (A+B GO 2026-12-08 01:48Z at dd7d28d4a): a finished job never reruns; a
    partial one resumes under the 9.8 policy. Nothing is read here."""
    seed = int(seed)
    if seed not in SEEDS or arm not in ARMS:
        raise SystemExit(f"not a judged job: {seed} {arm}")
    done = pathlib.Path(outdir, f"{seed}-{arm}.json")
    if done.exists():
        return
    r = run_resumable(seed, arm, outdir)
    r["guard_label"] = GUARD_LABEL
    tmp = done.with_suffix(".tmp")
    tmp.write_text(json.dumps(r, indent=1, default=str))
    os.replace(tmp, done)


# filtered births amendment r2 (A+B 19:41Z): POOL vs TEXT (GROWTH), SHAM report-only;
# cold teach, no nights
POOL_SEEDS = tuple(range(50206, 50230))  # 24 fresh, size = cap; SEEDS.md claim line names the block
POOL_JOB_ARMS = ("POOL", "GROWTH", "SHAM")
# FILTERED guard row r3 (A+B 04:39Z Dec 9): FILTERED counted on fresh seeds,
# SHAM report-only beside it;
# FILTERED replayed on the spent POOL seeds as a report-only dev check
GUARD_SEEDS = tuple(range(50254, 50278))  # 24 fresh; SEEDS.md claim line names the block
GUARD_JOB_ARMS = ("FILTERED", "SHAM")


def judged_pool(outdir, seed, arm):
    """One POOL-row judged job: cold teach, no nights (installs off), endpoint SOLVED-LEARNED
    (tier SOLVED-HELD, provenance LEARNED). A finished job never reruns. Nothing is read here."""
    seed = int(seed)
    ok = (seed in POOL_SEEDS and arm in POOL_JOB_ARMS + ("FILTERED",)) or (
        seed in GUARD_SEEDS and arm in GUARD_JOB_ARMS
    )
    if not ok:
        raise SystemExit(f"not a POOL-row job: {seed} {arm}")
    done = pathlib.Path(outdir, f"{seed}-{arm}.json")
    if done.exists():
        return
    r = run_resumable(seed, arm, outdir, cold=True, n_nights=0)
    r["guard_label"] = GUARD_LABEL
    tmp = done.with_suffix(".tmp")
    tmp.write_text(json.dumps(r, indent=1, default=str))
    os.replace(tmp, done)


if __name__ == "__main__":
    if sys.argv[1] == "--dev":
        dev(*sys.argv[2:])
    elif sys.argv[1] == "--judged":
        judged(*sys.argv[2:])
    elif sys.argv[1] == "--pool-judged":
        judged_pool(*sys.argv[2:])
    else:
        raise SystemExit(
            "usage: --dev OUTDIR [ARM] | --judged OUTDIR SEED ARM | --pool-judged OUTDIR SEED ARM"
        )
