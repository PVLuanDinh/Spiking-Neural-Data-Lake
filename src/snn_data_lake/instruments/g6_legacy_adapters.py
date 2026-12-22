r"""G6 / T114 part (b), the eligible-brain arm's LEGACY populations: one reversible, learning-OFF,
unit-level mask overlay per REQUIRED_UNMAPPED population of `eligible_circuit_census` (the born
population `Brain._g9_actors` is `g6_mask_binding`'s own domain).

Pre-registration: specs/022-unified-brain-arc/evidence/g6-sleep-durable-memory.md 2.4 (ii) and 2.16 A3
(all-eligible scope), the 2026-10-15 amendment A4 (b) ("both solved-problem and all-eligible real mask
domains ... reversible application") and A6 ("every actual population's identity/alias/admission and
reversible mask ... owed"). Granularity (one mask bit per UNIT, not per synapse) and the overlay reading
(a learning-OFF overlay for the search; making a prune permanent in the live brain is the save step's
job) are the option recommended to Luan on 2026-12-05 and built while the ruling is pending.

THE OVERLAY. `overlay(off)` zeroes every coupled slice of each masked unit IN PLACE on the live object,
yields, then restores the saved values in place and checks the population digest is unchanged (refused
by name otherwise). Object identity is kept (torch tensors via copy_, ndarrays by slice assignment, nested
lists element by element), so consumers holding references read the overlay. `cost(off)` is exact:
active units + nonzero coupled weights with every coupled index active, computed on copies (no mutation).
Learning must be OFF inside the overlay: a plastic write would be reverted on exit, and the digest check
refuses it rather than silently discarding it.

POPULATIONS (census owner paths), unit = the census's own identity unit:
  Brain.brain._ixn             label neuron k: neurons[k].w (one row)
  Brain.neuro._model           NGSNN unit r: W[r], b[r], beta[r] and neuro._batch_beta[r]
  Brain.attractor              neuron i: W[i, :] and W[:, i]
  AutonomousArm.learner        prototype i: prototypes[i] (zero vector: cosine 0, index kept)
  Brain._reason                codebook uid u: removed from the dict during the overlay (uid kept)
  LiveBrain._pc                level-1 cause j: w1[:, j], w2[j, :]; level-2 cause k: w2[:, k]
  AutonomousArm.jepa           latent l: We[l], be[l], Wz[l, :], Wz[:, l], Wa[l], b[l], Wt[l], bt[l]
  Brain._episode_consolidator  neuron i: W[i, :], W[:, i] (and _mask's, when wired)
  Brain._grid_held             held grid reader i: its record's beta (zeroed, sha recomputed)
ALIASES (one population under two handles; the census forbids double counting):
  Brain._plasticity -> Brain.brain._ixn; Brain.neuro.online_readout -> Brain.neuro._model (it writes
  NGSNN's beta rows and holds no matrix of its own).
Optional heads the census names (jepa Wr/br, enc_hidden/tgt_hidden) are REFUSED when present: their
coupling is not declared here, and a head must never silently drop out of the mask.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.g6_legacy_adapters   (self-check, no Brain)
"""

import contextlib

import numpy as np

from snn_data_lake.instruments.sleep_plasticity_ab import canonical_digest

# distinct-from: instruments/eligible_circuit_census.py -- the STATIC inventory of these populations; this
#   masks them at run time. distinct-from: instruments/staged_sleep_bout.py::populations -- reads three
#   weight snapshots for participation; this zeroes and restores unit slices. distinct-from:
#   instruments/sleep_pruner_census.py::_arm_patches -- neuters a pruner's call. Sites read 2026-12-05.

GRADIENT_CLAIM = {
    "_arm_learner": (
        "NOT_A_RULE",
        "builds the overlay over the arm learner's prototype rows (a name match on 'learner'); it reads "
        "shapes and holds accessors, no weight moves",
    ),
    "adapters_for": (
        "NOT_A_RULE",
        "collects one overlay per legacy population of a brain; builds accessors only, no weight moves",
    ),
}

ALIASES = {
    "Brain._plasticity": "Brain.brain._ixn",
    "Brain.neuro.online_readout": "Brain.neuro._model",
}


class AdapterRefused(ValueError):
    """A population this module cannot mask reversibly (an undeclared head, a write inside the overlay)."""


# ---- accessors: one array-like attribute, read as a numpy copy, written back in place ------------------
class Accessor:
    def __init__(self, obj, attr):
        self.obj, self.attr = obj, attr
        self.key = (id(obj), attr)  # two accessors of one attribute are ONE array

    def raw(self):
        return getattr(self.obj, self.attr)

    def get(self):
        v = self.raw()
        if hasattr(v, "detach"):
            return v.detach().cpu().numpy().astype(np.float64).copy()
        return np.array(v, dtype=np.float64)

    def set(self, arr):
        v = self.raw()
        if hasattr(v, "detach"):
            import torch

            with torch.no_grad():
                v.copy_(torch.as_tensor(arr, dtype=v.dtype, device=v.device))
        elif isinstance(v, np.ndarray):
            v[...] = arr
        elif v and isinstance(v[0], list):
            for row, new in zip(v, arr, strict=True):
                row[:] = [float(x) for x in new]
        else:
            v[:] = [float(x) for x in arr]


class RowsAccessor(Accessor):
    """A list of objects each holding one row (the interaction learner's neurons[k].w)."""

    def __init__(self, items, attr):
        self.items, self.attr = items, attr
        self.key = (id(items), attr)

    def raw(self):
        return [getattr(it, self.attr) for it in self.items]

    def get(self):
        return np.array(self.raw(), dtype=np.float64)

    def set(self, arr):
        for it, new in zip(self.items, arr, strict=True):
            getattr(it, self.attr)[:] = [float(x) for x in new]


def _zero(arr, axis, idx):
    sl = [slice(None)] * arr.ndim
    sl[axis] = idx
    arr[tuple(sl)] = 0.0


class UnitOverlay:
    """Groups of units over coupled accessors: `groups` = [(group, n_units, [(accessor, axis), ...])]."""

    def __init__(self, path, groups):
        self.path = path
        self.groups = [(g, int(n), list(c)) for g, n, c in groups]

    def elements(self):
        return [(g, i) for g, n, _ in self.groups for i in range(n)]

    def _accessors(self):
        seen, out = set(), []
        for _, _, coupled in self.groups:
            for acc, _ in coupled:
                if acc.key not in seen:
                    seen.add(acc.key)
                    out.append(acc)
        return out

    def _masked(self, off):
        """{id(accessor): masked numpy copy} with every off unit's coupled slices zeroed."""
        arrays = {a.key: a.get() for a in self._accessors()}
        for g, _, coupled in self.groups:
            idx = sorted(i for gg, i in off if gg == g)
            if idx:
                for acc, axis in coupled:
                    _zero(arrays[acc.key], axis, idx)
        return arrays

    def digest(self):
        return canonical_digest([a.get().tolist() for a in self._accessors()])

    def cost(self, off):
        off = set(off)
        units = sum(1 for e in self.elements() if e not in off)
        return units + int(sum(np.count_nonzero(a) for a in self._masked(off).values()))

    @contextlib.contextmanager
    def overlay(self, off):
        off = set(off)
        saved = [(a, a.get()) for a in self._accessors()]
        before = self.digest()
        masked = self._masked(off)
        for a, _ in saved:
            a.set(masked[a.key])
        entered = self.digest()
        try:
            yield self
        finally:
            written = self.digest() != entered  # a plastic write while masked
            for a, arr in saved:
                a.set(arr)
        if written or self.digest() != before:
            raise AdapterRefused(
                f"{self.path}: state changed inside the overlay (learning was not OFF)"
            )


class DictUnitOverlay:
    """A uid-keyed codebook: an off uid is removed for the overlay and reinstated after (uid kept)."""

    def __init__(self, path, obj, attr):
        self.path, self.obj, self.attr = path, obj, attr

    def _d(self):
        return getattr(self.obj, self.attr)

    def elements(self):
        return [("uid", u) for u in sorted(self._d())]

    def digest(self):
        return canonical_digest({str(k): list(v) for k, v in sorted(self._d().items())})

    def cost(self, off):
        off = {u for _, u in off}
        return sum(1 + int(np.count_nonzero(v)) for u, v in self._d().items() if u not in off)

    @contextlib.contextmanager
    def overlay(self, off):
        d = self._d()
        before = self.digest()
        removed = {u: d.pop(u) for _, u in sorted(off) if u in d}
        entered = self.digest()
        try:
            yield self
        finally:
            written = self.digest() != entered
            d.update(removed)
            items = sorted(d.items())
            d.clear()
            d.update(items)
        if written or self.digest() != before:
            raise AdapterRefused(
                f"{self.path}: state changed across the overlay (learning was not OFF)"
            )


class GridHeldOverlay:
    """The brain's held grid readers (Brain._grid_held, census identity = record index; PR 108 merge
    with main 28dfb929): unit = one held reader, coupled = its own beta (width x 10, <f4 hex with its
    sha256). An off reader's record carries a zero beta (its sha256 recomputed, so the record stays
    valid and reads as a silent reader) for the overlay; the record dict itself is kept (identity) and
    its bytes restored after. No held set = ZERO units. While open it counts in `held.overlay_open` and
    Brain._flush_grid_held writes nothing (a zero beta must never reach grid_readers.json: P4b).
    """

    def __init__(self, path, held):
        self.path, self.held = path, held

    def _recs(self):
        return [] if self.held is None else self.held.readers

    def elements(self):
        return [("reader", r["index"]) for r in self._recs()]

    def digest(self):
        """The whole held set's record (readers, uses, marks, rebind logs: reviewer D low 2), so a
        carried answer's use or a rebind's log entry inside the overlay is seen as a write."""
        return canonical_digest(None if self.held is None else self.held.record())

    def cost(self, off):
        off = {i for _, i in off}
        live = [r for r in self._recs() if r["index"] not in off]
        raw = [np.frombuffer(bytes.fromhex(r["beta_hex"]), dtype="<f4") for r in live]
        return len(live) + int(sum(np.count_nonzero(b) for b in raw))

    @contextlib.contextmanager
    def overlay(self, off):
        import hashlib

        off = {i for _, i in off}
        before = self.digest()
        saved = [(r, r["beta_hex"], r["sha256"]) for r in self._recs() if r["index"] in off]
        for r, hx, _ in saved:
            zero = bytes(len(hx) // 2)
            r["beta_hex"], r["sha256"] = zero.hex(), hashlib.sha256(zero).hexdigest()
        entered = self.digest()
        if self.held is not None:  # a count, so a nested overlay's close leaves it set (C F1);
            self.held.overlay_open = getattr(self.held, "overlay_open", 0) + 1  # flush refuses
        try:
            yield self
        finally:
            written = self.digest() != entered
            for r, hx, sha in saved:
                r["beta_hex"], r["sha256"] = hx, sha
            if self.held is not None:
                self.held.overlay_open -= 1
        if written or self.digest() != before:
            raise AdapterRefused(
                f"{self.path}: state changed inside the overlay (learning was not OFF)"
            )


# ---- the population table ------------------------------------------------------------------------------
def _ixn(brain):
    ixn = brain.brain._ixn
    rows = RowsAccessor(ixn.neurons, "w")
    return UnitOverlay("Brain.brain._ixn", [("label", len(ixn.neurons), [(rows, 0)])])


def _ngsnn(brain):
    neuro = brain.neuro
    m = neuro._model
    if m is None:  # no refit has run yet: the population exists with ZERO units (nothing to mask)
        return UnitOverlay("Brain.neuro._model", [("unit", 0, [])])
    n = int(m.W.shape[0])
    coupled = [(Accessor(m, "W"), 0), (Accessor(m, "b"), 0), (Accessor(m, "beta"), 0)]
    bb = getattr(neuro, "_batch_beta", None)
    if bb is not None:
        if int(bb.shape[0]) != n:
            raise AdapterRefused("neuro._batch_beta rows do not align with NGSNN units")
        coupled.append((Accessor(neuro, "_batch_beta"), 0))
    return UnitOverlay("Brain.neuro._model", [("unit", n, coupled)])


def _attractor(brain):
    a = brain.attractor
    acc = Accessor(a, "W")
    return UnitOverlay("Brain.attractor", [("neuron", len(a.W), [(acc, 0), (acc, 1)])])


def _arm_learner(brain):
    lr = brain.brain.arm.learner
    return UnitOverlay(
        "AutonomousArm.learner",
        [("prototype", len(lr.prototypes), [(Accessor(lr, "prototypes"), 0)])],
    )


def _reason(brain):
    return DictUnitOverlay("Brain._reason", brain._reason, "codebook")


def _pc(brain):
    pc = brain.brain._pc
    if pc is None:  # lazy-sized on the first tick: ZERO units until then
        return UnitOverlay("LiveBrain._pc", [("level1", 0, []), ("level2", 0, [])])
    w1, w2 = Accessor(pc, "w1"), Accessor(pc, "w2")
    return UnitOverlay(
        "LiveBrain._pc",
        [
            ("level1", int(pc.w1.shape[1]), [(w1, 1), (w2, 0)]),
            ("level2", int(pc.w2.shape[1]), [(w2, 1)]),
        ],
    )


def _jepa(brain):
    j = brain.brain.arm.jepa
    if j is None:  # lazy-sized on the first tick: ZERO units until then
        return UnitOverlay("AutonomousArm.jepa", [("latent", 0, [])])
    for head in ("Wr", "br", "enc_hidden", "tgt_hidden"):
        if getattr(j, head, None) is not None:
            raise AdapterRefused(
                f"AutonomousArm.jepa: optional head {head} present; its coupling is owed"
            )
    acc = {k: Accessor(j, k) for k in ("We", "be", "Wz", "Wa", "b", "Wt", "bt")}
    coupled = [(acc[k], 0) for k in ("We", "be", "Wa", "b", "Wt", "bt")]
    coupled += [(acc["Wz"], 0), (acc["Wz"], 1)]
    return UnitOverlay("AutonomousArm.jepa", [("latent", len(j.We), coupled)])


def _episodes(brain):
    e = brain._episode_consolidator
    acc = Accessor(e, "W")
    coupled = [(acc, 0), (acc, 1)]
    if getattr(e, "_mask", None) is not None:
        m = Accessor(e, "_mask")
        coupled += [(m, 0), (m, 1)]
    return UnitOverlay("Brain._episode_consolidator", [("neuron", int(e.W.shape[0]), coupled)])


def _grid_held(brain):
    return GridHeldOverlay("Brain._grid_held", brain._grid_held)


BUILDERS = {
    "Brain.brain._ixn": _ixn,
    "Brain.neuro._model": _ngsnn,
    "Brain.attractor": _attractor,
    "AutonomousArm.learner (brain.brain.arm.learner)": _arm_learner,
    "Brain._reason": _reason,
    "LiveBrain._pc (brain.brain._pc)": _pc,
    "AutonomousArm.jepa (brain.brain.arm.jepa)": _jepa,
    "Brain._episode_consolidator": _episodes,
    "Brain._grid_held": _grid_held,
}


def adapters_for(brain):
    """{census owner_path: adapter} for every legacy REQUIRED_UNMAPPED population of `brain` (aliases
    resolve through ALIASES in `g6_mask_binding.eligible_domain`). A population whose object is absent
    on this brain is refused by name, never skipped."""
    out = {}
    for path, build in BUILDERS.items():
        try:
            out[path] = build(brain)
        except AttributeError as exc:
            raise AdapterRefused(f"{path}: population absent on this brain ({exc})") from exc
    return out


@contextlib.contextmanager
def overlays(adapters, off_by_path):
    """All legacy overlays at once (nested; every one restored even when an inner one refuses)."""
    with contextlib.ExitStack() as stack:
        for path in sorted(adapters):
            stack.enter_context(adapters[path].overlay(off_by_path.get(path, ())))
        yield


# ---- A14's legacy old tasks: the reads that JUDGE a legacy mask ------------------------------------------
#: which bound old task reads which masked population. A population with units and no entry here has no
#: old task: the all-eligible arm is refused while it is in the domain (its units would drop unjudged).
JUDGED_BY = {"Brain.brain._ixn": "ixn"}


def legacy_tasks(brain):
    """{task: items in the task's frozen order} (A14: "the interaction learner's taught pairs, P-LL's
    tasks"). `ixn`: the taught (stimulus, label) pairs in the learner's replay ring, ring order; `ll:<t>`:
    each learned lifelong task's own test items, list order. Frozen HERE, before any search."""
    ixn = brain.brain._ixn
    tasks = {
        "ixn": [("ixn", list(stim), fb) for stim, fb, _key in ixn._replay if fb in ixn.responses]
    }
    for t in range(int(brain._ll_i)):
        tasks[f"ll:{t}"] = [("ll", x, y) for x, y in brain._ll_tasks[t]["test"]]
    return tasks


def legacy_task_sets(tasks):
    """A14's fixed rule: each task's items split by index parity in its frozen order (even ->
    retention_select, odd -> retention_final). Returns (select, final, bound task names); a task with
    fewer than two items cannot fill both sets and is NOT bound (the caller refuses what it judges)."""
    select, final, bound = [], [], []
    for name in sorted(tasks):
        items = tasks[name]
        if len(items) >= 2:
            select += items[::2]
            final += items[1::2]
            bound.append(name)
    return select, final, tuple(bound)


def read_legacy(brain, item):
    """One learning-OFF read of a legacy task item on the live (overlaid) brain: pure inference calls."""
    kind, x, y = item
    if kind == "ixn":
        return brain.brain._ixn.respond(x) == y
    if kind == "ll":
        return brain._ll.classify(x) == y
    raise AdapterRefused(f"unknown legacy task item kind {kind!r}")


# ---- self-check on constructed populations (no Brain) --------------------------------------------------
class _Obj:
    pass


def main():
    o = _Obj()
    o.W = [[0.0, 1.0, 2.0], [3.0, 0.0, 4.0], [5.0, 6.0, 0.0]]
    att = UnitOverlay(
        "toy.attractor", [("neuron", 3, [(Accessor(o, "W"), 0), (Accessor(o, "W"), 1)])]
    )
    ref = o.W
    full = att.cost(())
    assert full == 3 + 6
    assert att.cost({("neuron", 0)}) == 2 + 2  # only W[1,2] and W[2,1] survive
    with att.overlay({("neuron", 0)}):
        assert o.W[0] == [0.0, 0.0, 0.0] and o.W[1][0] == 0.0 and o.W is ref
    assert o.W == [[0.0, 1.0, 2.0], [3.0, 0.0, 4.0], [5.0, 6.0, 0.0]], "restored in place"
    try:
        with att.overlay({("neuron", 1)}):
            o.W[2][2] = 9.0  # a plastic write inside the overlay
        raise AssertionError("a write inside the overlay must be refused")
    except AdapterRefused:
        o.W[2][2] = 0.0
    p = _Obj()
    p.codebook = {3: [1, 0, 1], 7: [0, 1, 0]}
    cb = DictUnitOverlay("toy.codebook", p, "codebook")
    with cb.overlay({("uid", 3)}):
        assert list(p.codebook) == [7]
    assert list(p.codebook) == [3, 7] and cb.cost({("uid", 7)}) == 3
    n = _Obj()
    n.w1, n.w2 = np.ones((4, 2)), np.ones((2, 3))
    pc = UnitOverlay(
        "toy.pc",
        [
            ("level1", 2, [(Accessor(n, "w1"), 1), (Accessor(n, "w2"), 0)]),
            ("level2", 3, [(Accessor(n, "w2"), 1)]),
        ],
    )
    assert pc.cost({("level1", 0)}) == 4 + 4 + 3  # w1 col 0 and w2 row 0 gone
    print(
        "g6_legacy_adapters self-check OK: exact cost on a square matrix (both axes), in-place overlay "
        "and restore, a write inside the overlay refused, codebook uid removal reinstated in order, "
        f"two-level coupling cost; {len(BUILDERS)} populations + {len(ALIASES)} aliases declared"
    )


if __name__ == "__main__":
    main()
