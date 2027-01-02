# distinct-from: instruments/sleep_pressure.py::gate_from -- that closes one gate (A10's sleep off); this makes every event of an arm write nothing
"""G9 controls: the whole-engine freeze (A11, A11-planted) and the drawn wirings (A8-imp, A8-rand, A8-rule).

Instruments, not mechanisms: nothing here runs unless a G9 arm names it (`g9_arms.CONTROL_MODULES`).

  * A11 is the frozen-engine floor (prereg section 2.3): the same events as A0, nothing written.
      - teaching: every lesson of the registered schedule is heard once, in order, through the posed
        read path (a read journals its event row and moves no learner);
      - growth: each growth slot is entered and admits nothing, so a budget gets the attempts A0's gets;
      - sleep: the clock runs and the gate opens as in A0, and the tick's four handlers (`HANDLERS`)
        do nothing. The composition the design input lists (`gate_from` False, `neuter_sleep`, the
        plasticity stack off) is not enough: with the gate shut the ticks run as WAKE ticks, which
        write, and the night's other learners (`_enter_sleep`) have no switch;
      - restart: the driver's own (`g9_recut_run.state_binding` compares the booted state).
    The freeze is checked, never assumed: `engine_digest` must be equal before and after the teaching
    and around the sleep, else `G9_A11_MOVED` names the part that moved.
  * A11-planted is A11 with one known change between two readings: one reservoir unit's input row
    scaled by `PLANT`. Every drift metric must leave the floor in its direction
    (`G9_A11_PLANT_UNSEEN`), and the row is put back exactly.

`drift` reads the four D1 metrics (prereg section 3.3) on one probe set, from a reset copy of the pool:
the population vector's, the ensemble rate's and the tuning curves' correlation, and `rsa_drift`. 1.0 is
no drift, lower is drift.

  * A8-imp, A8-rand, A8-rule (prereg section 2.1, A8): the units A0's own source gives, on one sheet at
    H01's density, with exactly the same number of links between them, of the same size, drawn inside
    imposed columns, at random, or from the measured distance rule. A8-rule is a reference (reviewers A
    and B, 2026-12-28): A0's units have no links, so it is the only side imposed and random can be read
    against. It is drawn, never grown; it decides nothing, stands in for A0 nowhere, and G-R9 (vii) stays
    not tested. The engine's two admission gates on linked units stay shut (a `kept` reader, a measured
    placement source), so an arm refuses by the engine's own message until reviewers A and B open them.
    NOT READABLE on S1's source (measured 2026-12-28, seed 9900): a `column.v1` unit first fires at the
    last step of its window, so on c1d (every window 4) no link can act inside another unit's window and
    every wiring gives the same answers. `G9_A8_INERT` refuses that row instead of reporting "no
    difference" (R1.24 of the prereg draft: NOT TESTED, held as R1.20 holds A7). `reachable` is the count
    that reopens it. P3 DISPOSITION: dormant, `WIRING` is None; owner the G9 arms thread. A11 and A11-planted:
    kept for G9's campaign, whose drift readings need the frozen floor (prereg 2.3); reviewed with g9_shams, at the
    latest 2027-06-30. A8-imp, A8-rand, A8-rule: removal decided 2027-01-02 by A and B (R1.24), carried out with
    the first batch after 33, at the latest 2027-03-31; nothing may start to use them.
"""

import contextlib
import dataclasses
import hashlib
import types
import weakref
import zlib

from snn_data_lake.instruments.g9_arms import Control, G9ArmRefused

HANDLERS = ("_enter_sleep", "_sleep_tick", "_enter_wake", "_wake_tick")  # all that Brain.tick calls
COUNTERS = (
    "_cursor",
    "_g9_carriers",
)  # the chat learner's last event id and the posed reads' clock
PLANT = 2.0  # the planted twin's factor on one input row

_state = weakref.WeakKeyDictionary()  # brain -> what one arm has recorded on it


@contextlib.contextmanager
def _replaced(obj, **new):
    """`obj`'s attributes answer `new` for the block, then are exactly as they were."""
    old = {k: vars(obj)[k] for k in new if k in vars(obj)}
    vars(obj).update(new)
    try:
        yield
    finally:
        for k in new:
            if k in old:
                setattr(obj, k, old[k])
            else:
                delattr(obj, k)


def engine_digest(brain):
    """Digests of everything this brain has learned or grown, by part: what a freeze must not move.
    `chat` is `sleep_plasticity_ab.state_digest`'s learner state (weights, ring, rng, plasticity stack)
    without its two event counters, which count the reads a frozen engine still answers."""
    from snn_data_lake.instruments import sleep_plasticity_ab as spa
    from snn_data_lake.instruments.g9_recut_run import learning_digest
    from snn_data_lake.instruments.sleep_pressure import attractor_circuit, grower_circuit

    actors = brain._g9_actors or {}
    chat = brain.brain._ixn.state_dict()["tree"]["attrs"]
    return {
        "posed": learning_digest(brain),
        # the pool's own fingerprint covers its recurrent table, not its input rows
        "encoder": hashlib.sha256(brain.reservoir.w_in.tobytes()).hexdigest(),
        "chat": spa.canonical_digest(
            [{k: v for k, v in chat.items() if k not in COUNTERS}, brain._rewirer is None]
        ),
        "units": spa.canonical_digest(
            [
                sorted(r["unit_id"] for r in brain.grower.ledger.units()),
                {pid: repr(a.units) for pid, a in actors.items()},
            ]
        ),
        "percept": spa.canonical_digest(grower_circuit(brain)()),
        "attractor": spa.canonical_digest(attractor_circuit(brain)()),
        "reasoning": spa.canonical_digest(brain._reason.state_dict()),
    }


def _same(brain, before, where):
    now = engine_digest(brain)
    moved = sorted(k for k in now if now[k] != before[k])
    if moved:
        raise G9ArmRefused(f"G9_A11_MOVED: {where} moved {', '.join(moved)}")


# ---- the drift reading ------------------------------------------------------------------------------


def responses(brain, pid, texts):
    """(probes x pool lines): the pool's response to each text, each from a reset copy of the pool."""
    from snn_data_lake.instruments.growth_confirm import _lines

    return _lines(brain._g9_actors[pid], texts)


def drift(pre, post):
    """The D1 metrics between two response matrices over the same probes and lines. A line that answers
    every probe alike on either side has no tuning curve: it is left out of `tuning` and counted."""
    from snn_data_lake.infra._mathutils import pearson, rsa_drift
    from snn_data_lake.instruments import representational_drift as rd

    tuned = [i for i in range(pre.shape[1]) if len(set(pre[:, i])) > 1 and len(set(post[:, i])) > 1]
    if not tuned:
        raise G9ArmRefused("G9_DRIFT_FLAT: no line answers two probes differently")
    return {
        "pv": rd.pv_correlation(pre.T, post.T),
        "rate": float(pearson(pre.mean(0).tolist(), post.mean(0).tolist())),
        "tuning": float(rd.tuning_correlation(pre.T[tuned], post.T[tuned]).mean()),
        "rsa": rsa_drift(pre.tolist(), post.tolist()),
        "tuned_lines": len(tuned),
    }


METRICS = ("pv", "rate", "tuning", "rsa")


# ---- A11: the whole-engine freeze -------------------------------------------------------------------


@contextlib.contextmanager
def freeze_teach(brain, pid):
    """The pose is A0's; after it every lesson is heard, never taught, and every growth slot is empty."""
    pose_taught = brain.grower.pose_taught

    def pose(owner, problem, **kw):
        if kw.get("fixed_schedule") is not True:  # a passed check would stamp the reader as solved
            raise G9ArmRefused("G9_A11_SCHEDULE: a frozen engine needs fixed_schedule=True")
        loop = pose_taught(owner, problem, **kw)
        lessons = [e for epoch in kw["teach_schedule"] for e in epoch]
        texts = sorted({e[-1].text for e in lessons})
        rec = _state[brain] = {"heard": 0, "slots": 0, "lessons": lessons, "texts": texts}
        rec["digest"], rec["pre"] = engine_digest(brain), responses(brain, pid, texts)
        run = [0]  # the growth slots of this budget so far

        def no_growth():
            if run[0] == int(loop.ledger.ledger(pid).budget // loop.batch):
                run[0] = 0
                return False
            run[0] += 1
            rec["slots"] += 1
            return True

        loop._grow = no_growth
        return loop

    def hear(problem_id, _episode, **masks):
        # the schedule's cursor counts TAUGHT lessons and stays at 0, so the next lesson is ours to pick
        rec = _state[brain]
        lesson = tuple(t._replace(label=None) for t in rec["lessons"][rec["heard"]])
        rec["heard"] += 1
        return brain.read_part_d_episode(problem_id, lesson, **masks)

    with _replaced(brain.grower, pose_taught=pose), _replaced(brain, learn_part_d_episode=hear):
        yield


def check_frozen(brain, pid, kw):
    """A11's red: everything was presented, nothing was written. Returns the drift floor."""
    rec = _state[brain]
    _same(brain, rec["digest"], "the teaching")
    values, batch = brain.grower.ledger.values, brain.grower.posed[pid]["batch"]
    slots = values.k_max * int(brain.grower.ledger.ledger(pid).budget // batch)
    if rec["heard"] != len(rec["lessons"]) or rec["slots"] != slots:
        raise G9ArmRefused(
            f"G9_A11_EVENTS: {rec['heard']} lessons of {len(rec['lessons'])}, "
            f"{rec['slots']} growth slots of {slots}"
        )
    return {
        "heard": rec["heard"],
        "slots": rec["slots"],
        "floor": drift(rec["pre"], responses(brain, pid, rec["texts"])),
    }


@contextlib.contextmanager
def freeze_sleep(brain):
    """The clock runs and the gate opens; no handler of the tick does anything."""
    if brain._night_practice is not None:
        raise G9ArmRefused("G9_A11_PRACTICE: the brain practises at night, a write path of its own")
    before = engine_digest(brain)
    with _replaced(brain, **dict.fromkeys(HANDLERS, lambda: None)):
        yield
    _same(brain, before, "the sleep")


def check_planted(brain, pid, kw):
    """A11's planted twin: the most tuned line's input row scaled by PLANT, read, and put back."""
    out, rec = check_frozen(brain, pid, kw), _state[brain]
    pool = brain._g9_actors[pid].reader.reservoir_of()
    line = int(rec["pre"].std(0).argmax())
    row = pool.w_in[line].copy()
    pool.w_in[line] = PLANT * row
    try:
        moved = drift(rec["pre"], responses(brain, pid, rec["texts"]))
        seen = engine_digest(brain)["encoder"] != rec["digest"]["encoder"]
    finally:
        pool.w_in[line] = row
    _same(brain, rec["digest"], "the planted change, after it was put back,")
    unseen = [m for m in METRICS if not moved[m] < out["floor"][m]]
    if unseen or not seen:
        raise G9ArmRefused(f"G9_A11_PLANT_UNSEEN: {unseen}, digest moved: {seen}")
    return {**out, "planted": {"line": line, "factor": PLANT, **moved}}


# ---- A8: imposed columns, random attachment, and their drawn reference -------------------------------

#: The pre-registration's values, none picked here: {"links": M, "column": k, "weight": a link's size (its
#: sign is its source's), "overlap_max": the largest `overlap` at which rule and random are still read apart,
#: "kept": the sleep review's reader of kept unit ids}. None: the three arms refuse `G9_A8_UNREGISTERED`.
WIRING = None
FORMS = {"A8-imp": "imposed", "A8-rand": "random", "A8-rule": "rule"}
DRAWS = 10_000  # a drawn wiring the engine cannot host is drawn again, at most this often
DRAWN = "wiring drawn by our code from the measured distance rule, never grown"
PLACED = "measured: H01 L2-L6 density, edges_sha256 "


def _record():
    """(the F4 lateral record, its kernel over distances in um, its density)."""
    from snn_data_lake.growth.wiring_prior import LATERAL_CLEARANCE, lateral_clearance
    from snn_data_lake.instruments.g4_part_e import t4_inputs

    record = lateral_clearance(LATERAL_CLEARANCE)[1]
    kernel, _, density, *_ = t4_inputs(record)
    return record, kernel, density


def _distances(xy):
    import numpy as np

    return np.hypot(*(xy[:, None] - xy[None]).transpose(2, 0, 1))


def _chain(edges, delays, n):
    """Per unit, the step its deepest chain of links can first act (`grown_cascade.chain_of`)."""
    chain = [1] * n
    for i, j in sorted(edges, key=lambda e: e[1]):  # a link runs from the earlier born to the later
        chain[j] = max(chain[j], chain[i] + int(delays[i, j]) + 1)
    return chain


def draw_wiring(form, m, *, xy, kernel, column, batch, windows, delays, seed):
    """(edges, draws): exactly `m` links (source, target) in birth order, by T4's own samplers. A draw is
    kept only if the engine can host it: no link inside one batch (a source needs its birth row first), and
    every chain lands inside its unit's window. The rule is the same for every form."""
    from snn_data_lake.instruments import g4_part_e as pe
    from snn_data_lake.instruments import unit_organization as uo

    n = len(xy)
    for t in range(DRAWS):
        stream = zlib.crc32(f"g9-a8/{form}/{seed}/{t}".encode())
        try:
            if form == "random":
                edges = uo.random_seq(n, m, seed=stream)
            else:
                columns = pe.columns(xy, column) if form == "imposed" else None
                edges = uo.sample_exact_m(n, m, xy=xy, kernel=kernel, columns=columns, seed=stream)
        except uo.Infeasible as e:
            raise G9ArmRefused(f"G9_A8_INFEASIBLE: {form}: {e}") from e
        edges = sorted((int(i), int(j)) for i, j in edges)
        if any(i // batch == j // batch for i, j in edges):
            continue
        targets = {j for _, j in edges}
        if all(_chain(edges, delays, n)[j] <= windows[j] for j in targets):
            return edges, t + 1
    raise G9ArmRefused(
        f"G9_A8_NOT_HOSTABLE: {form}: no draw of {m} links in {DRAWS} fits the units"
    )


def overlap(xy, kernel, batch):
    """How alike rule and random are on this sheet, without any score: the shared mass of the two laws over
    the pairs a link may join (1.0 = the same law)."""
    import numpy as np

    i, j = np.triu_indices(len(xy), 1)
    free = i // batch != j // batch
    p = kernel(_distances(xy)[i[free], j[free]])
    return float(np.minimum(p / p.sum(), 1.0 / p.size).sum())


def wiring_pose(brain, problem, kw):
    """A0's pose on one sheet at the record's density, with the record as the loop's wiring record. The
    engine's own gates stay: no `kept` reader or an unregistered placement source refuses a linked unit."""
    from snn_data_lake.gates.unit_label_gate import require_admissible

    if WIRING is None:
        raise G9ArmRefused("G9_A8_UNREGISTERED: the pre-registration names the wiring's values")

    def admission(units, problem_id, batch_id, *, resolve_problem, known_unit):
        plan = _state[brain]
        labels = [
            {
                **plan["sheet"][plan["ids"].index(u.unit_id)],
                "unit_id": u.unit_id,
                "batch_id": batch_id,
            }
            for u in units
        ]
        return labels, require_admissible(
            labels, resolve_problem=resolve_problem, known_unit=known_unit
        )

    return {**kw, "admission": admission, "kept": WIRING["kept"], "wiring_record": _record()[0]}


def _plan(form, kw, learner, batch, pid):
    """The whole arm's wiring, drawn before the first birth: the units A0's source will give, one sheet of
    positions for them, and the links between them."""
    import numpy as np

    from snn_data_lake.gates.unit_label_gate import require_admissible
    from snn_data_lake.growth.placement import place_labeled
    from snn_data_lake.instruments.g4_part_e import SITE

    record, kernel, density = _record()
    n, seed = len(kw["projections"]), kw["factory"]["seed"]
    unborn = types.SimpleNamespace(next_unit_id=lambda: 0, units=lambda: [])
    ahead = learner.grown_source(unborn)  # the engine's own source, drawn once ahead of the births
    units = [u for _ in range(0, n, batch) for u in ahead(batch)[0]]
    sheet = place_labeled(
        n,
        unit_ids=range(n),
        region="cortex",
        site=SITE,
        problem_id=pid,
        batch_id=0,
        seed=seed,
        roles=["E" if u.sign > 0 else "I" for u in units],
        centre_um=(0.0, 0.0),
        density_per_mm2=density,
    )
    require_admissible(  # G7 admission, as g4_part_e gates its draws; the births are gated again
        sheet, resolve_problem=pid.__eq__, known_unit=lambda uid: False
    )
    sheet = [{**r, "placement_source": PLACED + record["edges_sha256"][:12]} for r in sheet]
    xy = np.array([r["position"][2:4] for r in sheet])
    drawn = {
        f: draw_wiring(
            f,
            WIRING["links"],
            xy=xy,
            kernel=kernel,
            column=WIRING["column"],
            batch=batch,
            windows=[u.window for u in units],
            delays=_distances(xy) // record["um_per_step"],
            seed=seed,
        )
        for f in FORMS.values()
    }
    edges, draws = drawn[form]
    return {
        "units": units,
        "sheet": sheet,
        "xy": xy,
        "edges": edges,
        "draws": draws,
        "shared": {f: len(set(e) & set(edges)) for f, (e, _) in drawn.items() if f != form},
        "ids": [],
        "um_per_step": record["um_per_step"],
        "overlap": overlap(xy, kernel, batch),
    }


def _linked(unit, plan, by_id):
    """`unit` with the links the plan gives its ordinal (the unit itself when it has none)."""
    from snn_data_lake.growth.grown_cascade import (
        Link,
        chain_of,
        delay_of,
        depth_of,
        link_distance_um,
    )

    ordinal, step, links = plan["ids"].index(unit.unit_id), plan["um_per_step"], []
    for source in (by_id[plan["ids"][i]] for i, j in plan["edges"] if j == ordinal):
        i = plan["ids"].index(source.unit_id)
        um = link_distance_um(plan["sheet"][i], plan["sheet"][ordinal])
        weight = source.sign * WIRING["weight"]
        links.append(Link(source.unit_id, source.sign, weight, delay_of(um, step), um, step))
    if not links:
        return unit
    unit = dataclasses.replace(unit, pre=tuple(links))
    return dataclasses.replace(unit, depth=depth_of(unit, by_id), chain=chain_of(unit, by_id))


def wiring_teach(form):
    """The arm's teaching: every unit A0's source gives is born with the links its wiring gives it."""

    @contextlib.contextmanager
    def teach(brain, pid):
        pose_taught = brain.grower.pose_taught

        def pose(owner, problem, **kw):
            loop = pose_taught(owner, problem, **kw)
            plan = _state[brain] = _plan(form, kw, loop.learner, loop.batch, pid)
            drawn = loop.source

            def source(count):
                units, evals = drawn(count)
                due = plan["units"][len(plan["ids"]) :][: len(units)]
                if [(u.w_in, u.window, u.sign) for u in units] != [
                    (u.w_in, u.window, u.sign) for u in due
                ]:
                    raise G9ArmRefused("G9_A8_UNITS: the source gave other units than the plan's")
                plan["ids"] += [u.unit_id for u in units]
                by_id = {u.unit_id: u for u in loop.learner.segment}
                return [_linked(u, plan, by_id) for u in units], evals

            stamp, placed = loop.learner.birth_extra, plan["sheet"][0]["placement_source"]

            def birth_extra(units):  # a link's source must show where its place came from
                known = stamp(units) or {}
                return {
                    u.unit_id: {**known.get(u.unit_id, {}), "placement_source": placed}
                    for u in units
                }

            loop.source, loop.learner.birth_extra = source, birth_extra
            return loop

        with _replaced(brain.grower, pose_taught=pose):
            yield

    return teach


def _crossings_moved(actor, texts):
    """(unit, text) pairs whose first spike the links move, against the same units without links."""
    from snn_data_lake.growth.grown_code import latencies
    from snn_data_lake.readout import inseparable_problem as ip

    bare = [dataclasses.replace(u, pre=(), depth=0, chain=0) for u in actor.units]
    tau, moved = actor.reader.learner.tau, 0
    for text in texts:
        r = ip.ranks(text)
        moved += sum(
            a != b for a, b in zip(latencies(actor.units, r, tau), latencies(bare, r, tau))
        )
    return moved


def reachable(units, texts, tau):
    """The share of `units` a link could act in on at least one of `texts`, whatever the wiring: another unit
    fires at least one step before the unit's own first spike, or before its window ends when it is silent
    (an arrival adds nothing in the step it lands). Reviewers A and B, 2026-12-28: counted for each growth
    source before any A8 seed; at 0 the arm is not run."""
    from snn_data_lake.growth.grown_code import latencies
    from snn_data_lake.readout import inseparable_problem as ip

    units = sorted((dataclasses.replace(u, pre=(), depth=0, chain=0) for u in units), key=_uid)
    reached = set()
    for text in texts:
        fired = latencies(units, ip.ranks(text), tau)
        first = min((t for t in fired if t is not None), default=None)
        if first is not None:  # the earliest unit itself never passes: its limit is `first`
            reached |= {
                u.unit_id for u, t in zip(units, fired) if first < (u.window if t is None else t)
            }
    return len(reached) / len(units)


def _uid(unit):
    return unit.unit_id


def check_wiring_arm(form):
    """The arm's red: the brain's units hold exactly the drawn links, each of the form's kind, and the links
    reach at least one spike. Returns what the wiring is, and what its forms cannot match."""

    def check(brain, pid, kw):
        import numpy as np

        from snn_data_lake.instruments.g4_part_e import columns

        plan, actor = _state[brain], brain._g9_actors[pid]
        ids, edges = plan["ids"], plan["edges"]
        held = sorted(
            (ids.index(k.source), ids.index(u.unit_id)) for u in actor.units for k in u.pre
        )
        if len(ids) != len(plan["units"]) or held != edges or len(edges) != WIRING["links"]:
            raise G9ArmRefused(
                f"G9_A8_WIRING: {len(held)} links on {len(ids)} units, "
                f"{WIRING['links']} on {len(plan['units'])} drawn"
            )
        column = columns(plan["xy"], WIRING["column"])
        inside = sum(int(column[i] == column[j]) for i, j in edges)
        if form == "imposed" and inside != len(edges):
            raise G9ArmRefused(f"G9_A8_COLUMNS: {len(edges) - inside} links leave their column")
        texts = sorted({e[-1].text for ep in kw["teach_schedule"] for e in ep})
        moved = _crossings_moved(actor, texts)
        reach = reachable(actor.units, texts, actor.reader.learner.tau)
        if not moved:
            raise G9ArmRefused(
                "G9_A8_INERT: no link moves any unit's spike on the taught texts; "
                f"share of units a link could reach: {reach:.3f}"
            )
        um = _distances(plan["xy"])
        n, degree = len(ids), np.bincount([k for e in edges for k in e], minlength=len(ids))
        return {
            "form": form,
            "wiring": DRAWN if form == "rule" else f"{form} wiring drawn by our code, never grown",
            "claims": "G-R9 (vii) not tested; not tested at H01's degree",
            "rule_against_random": "NOT RUN" if plan["overlap"] > WIRING["overlap_max"] else "READ",
            "overlap": plan["overlap"],
            "links": len(edges),
            "mean_degree": 2 * len(edges) / n,
            "max_degree": int(degree.max()),
            "width_um": float(np.ptp(plan["xy"], 0).max()),
            "mean_link_um": float(np.mean([um[e] for e in edges])),
            "inside_columns": inside,
            "inhibitory_links": sum(plan["units"][i].sign < 0 for i, _ in edges),
            "deepest": max(u.depth for u in actor.units),
            "draws": plan["draws"],
            "links_shared_with": plan["shared"],
            "spikes_moved": moved,
            "reachable_units": reach,
        }

    return check


_WIRING_KEYS = frozenset({"admission", "kept", "wiring_record"})
CONTROLS = {
    "A11": Control(check=check_frozen, teach=freeze_teach, sleep=freeze_sleep, frozen=True),
    "A11-planted": Control(
        check=check_planted, teach=freeze_teach, sleep=freeze_sleep, frozen=True
    ),
    **{
        arm_id: Control(
            check=check_wiring_arm(form),
            pose=wiring_pose,
            changes=_WIRING_KEYS,
            teach=wiring_teach(form),
        )
        for arm_id, form in FORMS.items()
    },
}


# ---- self-check -------------------------------------------------------------------------------------


def planted_checks():
    """(name, passed) for the drift reading and the drawn wirings; no brain is built."""
    import numpy as np

    def refuses(fn, name):
        try:
            fn()
        except G9ArmRefused as e:
            return str(e).startswith(name)
        return False

    rng = np.random.default_rng(0)
    pre = rng.random((6, 20))
    post = pre.copy()
    post[:, 3] = 3.0 * pre[::-1, 3]
    same, moved = drift(pre, pre), drift(pre, post)
    xy = rng.uniform(-400.0, 400.0, (90, 2))
    kw = {"xy": xy, "kernel": _record()[1], "column": 9, "batch": 9, "windows": [12] * 90}
    kw |= {"delays": np.zeros((90, 90)), "seed": 9900}
    counts = {len(set(draw_wiring(f, 45, **kw)[0])) for f in FORMS.values()}
    return [
        ("the same responses read no drift", all(same[m] > 1.0 - 1e-9 for m in METRICS)),
        ("one changed line reads as drift in every metric", all(moved[m] < 1.0 for m in METRICS)),
        ("a flat response refuses", refuses(lambda: drift(pre, 0 * pre), "G9_DRIFT_FLAT")),
        ("every form draws the same number of links", counts == {45}),
        (
            "too many links for the columns refuse",
            refuses(lambda: draw_wiring("imposed", 455, **kw), "G9_A8_INFEASIBLE"),
        ),
        (
            "an unregistered wiring refuses",
            refuses(lambda: wiring_pose(None, None, {}), "G9_A8_UNREGISTERED"),
        ),
    ]


def main():
    checks = planted_checks()
    for name, ok in checks:
        print(f"{'OK' if ok else 'FAIL'} {name}")
    print(f"g9_wiring_freeze self-check: {sum(ok for _, ok in checks)}/{len(checks)}")
    return 0 if all(ok for _, ok in checks) else 1


if __name__ == "__main__":
    import sys

    sys.exit(main())
