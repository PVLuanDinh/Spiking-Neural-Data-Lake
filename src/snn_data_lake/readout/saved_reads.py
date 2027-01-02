"""The check of saved answers, limited to what a change can touch (row G11, decision 2).

Text, signed by A and B: specs/022-unified-brain-arc/evidence/g11-cost/SAVED-CHECK-DESIGN-1228.md. Off
unless a run turns it on (`Brain.saved_reads_on`). Its cost is measured by instruments/g11_cost.py --saved;
tests/test_saved_reads.py holds the planted changes."""

import array
import contextlib
import copy
import functools
import hashlib
import json
import random
import types

import numpy as np

#: what `content` leaves out of an actor's mark, by class. Everything NOT named here counts, a new attribute
#: too, so forgetting one costs reads and never misses a change.
NOT_IN_MARK = {
    # marked apart, all but the last one: what the last read left there
    "snn_data_lake.readout.posed_problem.PosedActor": {
        "population",
        "reader",
        "port",
        "factory",
        "last_held_afferents",
    },
    # a read takes a pool fork of its own; `probe` is the boot line's word on the host
    "snn_data_lake.readout.posed_problem.OwnedPartDReader": {
        "drive",
        "reservoir_of",
        "return_port",
        "probe",
    },
    "snn_data_lake.growth.grown_code.GrownReturnPort": {"_learned"},  # see PER_UNIT
    "snn_data_lake.growth.grown_code.SparseRows": {"n"},  # the population's row count
    "snn_data_lake.readout.posed_problem.GrownPopulation": {  # the first four per unit, the rest is for learning only
        *("units", "feed", "scopes", "equal_pulse"),
        *("learned", "frozen", "frozen_by", "mid_episode_binds", "retired_over"),
        *("_units", "holders", "judged"),  # PR 252: `units` again, and the guard on changing them
    },
}
#: keys of the bind factory's `engine_binding` that only teaching reads (25,600 lessons on a real brain)
TEACH_ONLY = ("schedule", "projections")
#: the return port's lists with one entry per unit or link. Every read checks the first three whole, so the
#: read made at every check does; the last is a record that no read uses. The rest of the port's record counts
#: (a source only some answers use is missed by one read). The port's weights and rows are not in the mark
#: because a held read starts from an empty return context; `check` makes sure of that at each real read
PER_UNIT = ("targets", "birth_rows", "attachments", "wiring_refused")
SLACK = 1e-9  # relative: a drive this close under a threshold counts as firing


def content(x, h=None, inside=()):
    """sha256 of everything `x` holds: exact float bits, array bytes, types and attribute names. An object it
    cannot see into raises TypeError, which a check answers with a full read."""
    top = h is None
    h = hashlib.sha256() if top else h
    t = type(x)
    h.update(f"<{t.__module__}.{t.__qualname__}:".encode())
    if x is None or t in (bool, int, float, complex, str, bytes):
        h.update(repr(x).encode())
    elif t is np.ndarray or isinstance(x, np.generic) and t.__module__ == "numpy":
        if x.dtype.hasobject:
            raise TypeError(f"content: {t} of objects")
        h.update(f"{x.dtype.str}{x.shape}".encode())
        h.update(np.ascontiguousarray(x).tobytes())
    elif t is types.FunctionType:
        if x.__closure__ or x.__defaults__ or x.__kwdefaults__ or x.__name__ == "<lambda>":
            raise TypeError(f"content: {x} holds values of its own")
        h.update(f"{x.__module__}.{x.__qualname__}".encode())
    elif t is types.ModuleType:
        h.update(x.__name__.encode())
    elif any(x is y for y in inside):
        h.update(b"cycle")
    elif t in (list, tuple):
        h.update(str(len(x)).encode())
        if x and set(map(type, x)) == {float}:
            h.update(array.array("d", x).tobytes())
        else:
            for v in x:
                content(v, h, (*inside, x))
    elif t is dict:
        h.update(str(len(x)).encode())
        for k, v in x.items():
            content(k, h, (*inside, x))
            content(v, h, (*inside, x))
    elif t in (set, frozenset):
        h.update("".join(sorted(content(v) for v in x)).encode())
    elif t is random.Random:
        content(x.getstate(), h)
    elif isinstance(x, (types.MethodType, type)) or callable(x):
        raise TypeError(f"content: cannot see into {x!r}")
    else:
        classes = t.__mro__[:-1]
        if any("__firstlineno__" not in vars(c) for c in classes):  # not all written in Python
            raise TypeError(f"content: cannot see into {x!r}")
        held = dict(getattr(x, "__dict__", {}))
        for c in classes:  # a slot is read where it is made: a private one goes by another name
            for name, slot in vars(c).items():
                if type(slot) is types.MemberDescriptorType:
                    if name in held:  # made twice: one hides the other
                        raise TypeError(f"content: cannot see into {x!r}")
                    with contextlib.suppress(AttributeError):  # not set
                        held[name] = slot.__get__(x)
        out = NOT_IN_MARK.get(f"{t.__module__}.{t.__qualname__}", ())
        for name in sorted(set(held) - set(out)):
            h.update(name.encode())
            content(held[name], h, (*inside, x))
        h.update(b"end")
    h.update(b">")
    return h.hexdigest() if top else None


class _Units:
    """What each unit of a population gives any read: its input weights, its feed column, and everything else but
    `out` (which only a composite reads). `last` {unit id: (weights, column, rest)}: what was seen of each unit
    before. A unit that is still so is not copied again; what a unit holds is compared, never what it says."""

    def __init__(self, population, last):
        from dataclasses import fields

        us = population.units
        names = [f.name for f in fields(us[0]) if f.name not in ("w_in", "out")] if us else []
        # a unit that hears a unit: not limited, read in full. A memory unit hears none
        self.linked = any(u.pre and not u.cell for u in us)
        self.ids = [u.unit_id for u in us]
        self.lines, self.width = len(population.feed), len(us[0].w_in) if us else 0
        self.same = (
            len(set(self.ids)) == len(us)
            and (self.lines > 0 or not us)
            and all(len(row) == len(us) for row in population.feed)
            and all(len(u.w_in) == self.width for u in us)
        )
        self.held = []
        # one column at a time: nothing here is as long as the population but the lists of names
        for u, column in zip(us, zip(*population.feed)) if self.same else ():
            scope = population.scopes.get(u.unit_id)
            rest = (
                *(repr(getattr(u, n)) for n in names),
                scope,
                u.unit_id in population.equal_pulse,
            )
            new = (u.w_in, column, rest, (u.threshold, u.window, scope, u.cell))
            old = last.get(u.unit_id)
            if old is None or old != new:
                last[u.unit_id] = old = new
            self.held.append(old)
        if self.same:
            for gone in last.keys() - set(self.ids):
                del last[gone]

    def moved_from(self, old):
        """(rows here, rows in `old`) of the units that differ or stand in one of the two only, or None when
        nothing can be said and every text counts as touched."""
        if self.linked or old.linked or not (self.same and old.same):
            return None
        if self.ids and old.ids and (self.width, self.lines) != (old.width, old.lines):
            return None
        at = {i: k for k, i in enumerate(old.ids)}
        here = [k for k, i in enumerate(self.ids) if i in at]
        there = [at[self.ids[k]] for k in here]
        if there != sorted(there):  # the drives would be added in another order
            return None
        differ = [
            (a, b)
            for a, b in zip(here, there, strict=True)
            if self.held[a] is not old.held[b] and self.held[a] != old.held[b]
        ]
        both, both_old = set(here), set(there)
        new = [k for k in range(len(self.ids)) if k not in both]
        gone = [k for k in range(len(old.ids)) if k not in both_old]
        return sorted(new + [a for a, _ in differ]), sorted(gone + [b for _, b in differ])

    def still(self, old):
        return self.same and old.same and self.ids == old.ids and self.held == old.held

    def may_fire(self, rows, problem_id, keys, tau):
        """Per text of `keys`: may any of the units `rows` that `problem_id` hears cross its threshold on one
        of its turns? The drive of `grown_code._drive` with no arrivals, never under it by more than
        rounding: SLACK is far above that, and a NaN counts as firing."""
        rows = [k for k in rows if self.hears(problem_id, k)]
        return self.fire(rows, keys, tau).any(axis=1)

    def hears(self, problem_id, k):
        scope = self.held[k][3][2]
        return scope is None or problem_id in scope

    def fire(self, rows, keys, tau):
        """`may_fire`'s answer for each of the units `rows` by itself, heard or not: (texts, units). A memory
        unit is asked about the whole text, in order: an earlier turn can make it fire on a later one."""
        held, out = [self.held[k] for k in rows], np.zeros((len(keys), len(rows)), dtype=bool)
        for j, r in enumerate(held):
            if r[3][3]:
                out[:, j] = _cell_fires(r[3][3], r[0], keys)
        plain = [j for j, r in enumerate(held) if not r[3][3]]
        if plain:
            ranks, having = _ranks(keys)
            for hit, items in zip(
                self._cross([held[j] for j in plain], ranks, tau), having, strict=True
            ):
                out[np.ix_(items, np.array(plain)[hit])] = True
        return out

    def _cross(self, rows, ranks, tau):
        """Per turn text of `ranks` and plain unit: may it cross? (turn texts, units)."""
        hit = np.zeros((len(ranks), len(rows)), dtype=bool)
        n = min(self.width, ranks.shape[1])
        w = np.array([r[0][:n] for r in rows], dtype=np.float64)
        bar = np.array([r[3][0] for r in rows], dtype=np.float64)
        window = np.array([r[3][1] for r in rows])
        bar = bar - SLACK * (np.abs(w).sum(axis=1) + np.abs(bar))
        for t in range(1, int(window.max()) + 1):
            dt = t - ranks[:, :n]
            psp = np.where(dt > 0, np.exp(-np.maximum(dt, 0) / tau), 0.0)
            hit |= ~(psp @ w.T < bar) & (window >= t)
        return hit


class SavedReadsMissed(RuntimeError):
    """A saved answer moved and no mark did. `items`: {problem: the items that differ from what was kept}."""

    def __init__(self, items):
        super().__init__(f"SAVED_READS_MISSED: moved, and no mark did: {items}")
        self.items = items


class SavedReads:
    """The held reads of many problems, each really taken only when something it uses moved since it was last
    taken. `check` returns exactly what `PosedActor.held_output` returns for every episode (answers and exact
    drive bits), so every rule that judges those records judges the same values.

    A read is a function of (1) its actor's own state, (2) the reservoir's reset fork, (3) per text, the
    units that fire on it in the actor's scope, with their feed columns. (1) and (2) are compared by content:
    one difference and every item of that problem is read. (3) is compared per unit: an item is read when a
    unit that differs may fire on one of its texts, as it was or as it is. Nothing here asks what a change
    says about itself. `always` items per check are read whatever the marks say, in turn: one of them always
    goes through the shared return port, and one that disagrees with its kept value raises.
    A text is read on a copy of its actor that holds only the units it hears (`on_own_units`), so a read costs
    the same in a brain of any size. The `always` items, and one of each problem when everything is read, are
    also read on the actor itself with all units: a difference between the two raises as well.
    A new process has nothing kept: its first check is the full one. Until `beside` checks that came after a
    real change of units have agreed, every check reads everything; the ledger's row carries what is left."""

    def __init__(self, always=8, beside=25):
        self.kept, self.always, self.turn, self.beside = {}, always, 0, beside
        # the last check's {"items", "touched", "read", "why": {problem: reason}, "full": why all was read}
        self.last = None
        self.seen = {}  # what was last seen of each unit: `_Units` copies what is not in here
        # {unit id: what it held} at the last check that read everything; rounds thrown away since the
        # ledger's last row, because something moved in a stop
        self.base, self.again = {}, 0
        # why the next commit needs a full read, the return port's weights and rows when the last one was
        # committed, and whether one passed whose commit is still to come
        self.owed, self.port, self.passed = "", None, False
        # the code these checks ran on: only a process on the same goes on from this `beside`
        self.code = None
        # `check_groups`: {group: (its mark, {(text, what its two parts say): its item}, the full read these
        # items were read again for, the units of its population)}, how many full reads there were, and
        # the checks side by side that the groups still have to come: a count of their own
        self.heard, self.fulls, self.beside_groups = {}, 0, beside

    def check(self, actors, episodes, *, full=False, rest=None):
        """{problem_id: held_output items} for `actors` {problem_id: actor} on `episodes`
        {problem_id: [turns, ...]}. Composite actors are refused: their reads take other actors' answers.
        `full`: True reads everything, and holds it against what this check would have kept; "commit" does so
        when anything here moved since the last full read that was committed (`committed`), or the
        return port's weights or rows are not bit for bit what they were then; "whole" reads everything
        on all units, as the last read of a counted run does.
        `rest`: called after each text read, to let the brain live in between (practice in pieces). None
        comes back, and nothing is kept, if anything a mark covers moved in one: the caller starts again."""
        plan, why, marks = {}, {}, self._marks(actors)
        if rest is not None and any(None in m[:2] for m in marks.values()):
            return None  # no mark could say that nothing moved in a stop
        for pid, actor in actors.items():
            own, pool, units = marks[pid]
            keys = [json.dumps(turns) for turns in episodes[pid]]
            name, old = actor.factory["problem_id"], self.kept.get(pid)
            touched, why[pid] = self._touched(name, actor, keys, old, own, pool, units)
            plan[pid] = (keys, touched, own, pool, units)
        turn, before = self.turn, dict(self.kept)
        due, missed, read, asked = self._due(plan), {}, 0, {}
        self.owed = self.owed or next(filter(None, why.values()), "")
        reason = "side by side" if self.beside > 0 else ""
        if full:
            port = _mark(lambda: _port_content(actors))
            still = port is not None and port == self.port
            reason = {True: "asked", "whole": "whole"}.get(full) or self.owed or reason
            reason = reason or ("" if still else "the return port")
            self.passed = False
        got = {}
        for pid, (keys, touched, _, _, units) in plan.items():
            every, whole = list(range(len(keys))), due.get(pid, set())
            if full == "whole":
                whole = set(every)
            elif reason and keys:
                whole = whole | {self._where_a_leak_shows(actors[pid], keys, units)}
            asked[pid] = sorted(whole)
            todo = every if reason else sorted(set(np.flatnonzero(touched).tolist()) | whole)
            got[pid] = _read(actors[pid], episodes[pid], todo, sorted(whole), rest)
        if rest is not None:
            now = self._marks(actors)
            for pid, (own, pool, units) in marks.items():
                if now[pid][:2] != (own, pool) or not now[pid][2].still(units):
                    self.turn, self.again = turn, self.again + 1  # the same texts are asked again
                    return None
        out = {}
        for pid, (keys, touched, own, pool, units) in plan.items():
            items = self.kept[pid]["items"] if pid in self.kept else {}
            fresh, differ, cold = got[pid]
            read += len(fresh)
            wrong = {k for k in fresh if not touched[k] and items[keys[k]] != fresh[k]}
            if wrong | differ:
                missed[pid] = sorted(wrong | differ)
            out[pid] = [fresh[k] if k in fresh else items[key] for k, key in enumerate(keys)]
            self.kept[pid] = {
                "own": own if cold else None,  # it heard the return weights: no mark has them
                "pool": pool,
                "units": units,
                # an item of another episode list was not looked at here: it goes. The caller's are copies
                "items": dict(zip(keys, copy.deepcopy(out[pid]), strict=True)),
            }
        self.last = {
            "items": sum(len(p[0]) for p in plan.values()),
            "touched": int(sum(p[1].sum() for p in plan.values())),
            "read": read,
            "whole": asked,  # {problem: the texts read on all units}
            "why": why,
            "full": reason,
        }
        if missed:
            self.kept.clear()
            self.heard.clear()
            for pid, (keys, touched, *_) in plan.items():  # the whole list, for the report
                now = actors[pid].held_output(episodes[pid])
                was = before[pid]["items"] if pid in before else {}
                wrong = [k for k, x in enumerate(now) if not touched[k] and was[keys[k]] != x]
                if wrong:
                    missed[pid] = sorted({*missed.get(pid, ()), *wrong})
            raise SavedReadsMissed(missed)
        if reason:
            self.base = {i: h for *_, u in plan.values() for i, h in zip(u.ids, u.held)}
        # "all units" (reordered, linked): everything was touched, so nothing was held against anything
        self.beside -= self.beside > 0 and any(
            w.endswith(" units") and w != "all units" for w in why.values()
        )
        self.passed = self.passed or bool(full and reason)
        self.fulls += bool(full and reason)
        return out

    def check_groups(self, actors, episodes, said, *, full=False):
        """{problem_id: held_output items} for groups that hear two answers and no word (`pairs.v1`), on `episodes`
        {problem_id: [turns, ...]} with what the two parts `said` {problem_id: [[a, b], ...]} there. The parts are
        plain problems and come from `check`; no group ever goes into it, nor into the ledger's row.

        A group's read is a function of its text, the two answers and what `_group_mark` covers: its own state,
        the reservoir's reset fork, the units it hears with their votes, and the return rows of those units, through
        which the two answers arrive. The mark is compared whole: one difference and all is read, on the units it
        hears. A new process has none. `full` (once for each full read of `check`), or a check that is still side
        by side: all is read, on the units it hears, and held against what was kept; "whole": on all units too.
        Side by side counts only a check in which a group's mark stood while other units had changed.
        The alarm: of every group one text for each different pair of answers is read on ALL units, at each
        call, live or staged. Another group's unit hears no words, so it leaks by the pair and not by the text;
        for one that hears words the text is taken on which it fires. No stop inside: the parts' answers and
        the group's belong to one moment."""
        out, missed, pools, seen, stood = {}, {}, {}, {}, False
        for pid, actor in sorted(actors.items()):
            keys = [json.dumps(turns) for turns in episodes[pid]]
            asks = [json.dumps(ask) for ask in zip(keys, said[pid], strict=True)]
            own, pool, pop = on_own_units(actor), actor.reader.reservoir_of(), actor.population
            if id(pool) not in pools:
                pools[id(pool)] = _mark(lambda p=pool: _fork_content(p))
            mark = _mark(lambda o=own: _group_mark(o))
            mark = None if mark is None or pools[id(pool)] is None else (mark, pools[id(pool)])
            if id(pop) not in seen:
                seen[id(pop)] = _Units(pop, self.seen)
            units = seen[id(pop)]
            old, kept, read_at, before = self.heard.get(pid, (None, {}, {}, units))
            if mark is None or mark != old:
                kept, read_at = {}, {}
            elif rows := units.moved_from(before):
                stood = stood or any(rows)
            every = self.beside_groups > 0
            todo = [
                k
                for k, ask in enumerate(asks)
                if every or ask not in kept or full and read_at.get(ask) != self.fulls
            ]
            pairs = {}
            for k, both in enumerate(said[pid]):
                pairs.setdefault(tuple(both), []).append(k)
            whole = [
                at[self._where_a_leak_shows(actor, [keys[k] for k in at], units)]
                for at in pairs.values()
            ]
            if full == "whole":
                whole = list(range(len(asks)))
            fresh, cold = _read_group(own, episodes[pid], said[pid], todo)
            real, _ = _read_group(actor, episodes[pid], said[pid], whole)
            items = kept | {asks[k]: item for k, item in fresh.items()}
            wrong = {k for k in fresh if asks[k] in kept and kept[asks[k]] != fresh[k]}
            wrong |= {k for k in whole if items[asks[k]] != real[k]}
            if wrong:
                missed[pid] = sorted(wrong)
            out[pid] = [copy.deepcopy(items[ask]) for ask in asks]
            read_at = read_at | {asks[k]: self.fulls for k in fresh if full}
            self.heard[pid] = mark if cold else None, items, read_at, units
        if missed:
            self.kept.clear()
            self.heard.clear()
            raise SavedReadsMissed(missed)
        self.beside_groups -= self.beside_groups > 0 and stood
        return out

    def committed(self, actors):
        """What the last commit's check read is in, as `actors` (the port's rows name the events of the trial or
        of the lake, so it is marked here). True if that check read everything."""
        if not self.passed:
            return False
        self.port, self.owed, self.passed = _mark(lambda: _port_content(actors)), "", False
        return True

    def _marks(self, actors):
        """{problem_id: (its own state, the reservoir's, the units of its population)}."""
        pools, populations, out = {}, {}, {}
        for pid, actor in actors.items():
            if "composite" in actor.factory:
                raise ValueError(f"SAVED_READS: {pid} is a composite: read it in full")
            pool, pop = actor.reader.reservoir_of(), actor.population
            if id(pool) not in pools:
                pools[id(pool)] = _mark(lambda p=pool: _fork_content(p))
            if id(pop) not in populations:
                populations[id(pop)] = _Units(pop, self.seen)
            own = _mark(lambda a=actor: _actor_content(a))
            out[pid] = own, pools[id(pool)], populations[id(pop)]
        return out

    def _touched(self, pid, actor, keys, old, own, pool, units):
        everything = np.ones(len(keys), dtype=bool)
        if old is None:
            return everything, "nothing kept"
        if own is None or own != old["own"]:
            return everything, "its own state"
        if pool is None or pool != old["pool"]:
            return everything, "the reservoir"
        rows = units.moved_from(old["units"])
        if rows is None:
            return everything, "all units"
        touched = np.array([k not in old["items"] for k in keys], dtype=bool)
        if rows[0] or rows[1]:
            tau = actor.reader.learner.tau
            touched |= units.may_fire(rows[0], pid, tuple(keys), tau)
            touched |= old["units"].may_fire(rows[1], pid, tuple(keys), tau)
        return touched, f"{len(set(rows[0]) | set(rows[1]))} units" if rows[0] or rows[1] else ""

    def _where_a_leak_shows(self, actor, keys, units):
        """The text to read on all units: a read on its own units can't see one that leaks out of its scope,
        and that shows only where it fires (B 2026-12-28). So the text on which the most units that this
        problem does not hear fire, of those born or changed since the last full read; if none does, one
        on which any fires; else any. In turn where there is a choice."""
        name, tau, texts = actor.factory["problem_id"], actor.reader.learner.tau, range(len(keys))
        deaf = [k for k in range(len(units.held)) if not units.hears(name, k)]
        new = [k for k in deaf if self.base.get(units.ids[k]) != units.held[k]]
        for rows in (new, deaf):
            count = units.fire(rows, tuple(keys), tau).sum(axis=1).tolist()
            if max(count):
                most = max(count) if rows is new else 1
                texts = [k for k in texts if count[k] >= most]
                break
        return texts[self.turn % len(texts)]

    def _due(self, plan):
        """The next `always` items in turn, over all problems of this check, one per population at least."""
        flat = [(pid, k) for pid, (keys, *_) in plan.items() for k in range(len(keys))]
        n = min(self.always, len(flat))
        chosen = [flat[(self.turn + j * max(1, len(flat) // n)) % len(flat)] for j in range(n)]
        self.turn += 1
        first = {id(p[4]): pid for pid, p in plan.items() if p[0]}
        reached = {id(plan[pid][4]) for pid, _ in chosen}
        chosen += [(pid, 0) for u, pid in first.items() if u not in reached]
        due = {}
        for pid, k in chosen:
            due.setdefault(pid, set()).add(k)
        return due


def on_own_units(actor):
    """A copy of `actor`, for held reads only, whose population holds the units it hears and no other: a unit
    outside its scope adds exactly 0.0 to every feed. The reader is shared, and a held read puts it back. The
    actor itself where that is not so: units that hear units, and a changed path."""
    from weakref import WeakValueDictionary

    from snn_data_lake.growth.grown_code import ReturnLearned

    pop, pid = actor.population, actor.factory["problem_id"]
    scopes = [pop.scopes.get(u.unit_id) for u in pop.units]
    keep = [k for k, scope in enumerate(scopes) if scope is None or pid in scope]
    if (
        len(keep) == len(scopes)
        or "path" in actor.factory
        or any(u.pre and not u.cell for u in pop.units)
    ):
        return actor
    own, small, learned = copy.copy(actor), copy.copy(pop), pop.learned
    small.holders = WeakValueDictionary()
    small._units = tuple(pop.units[k] for k in keep)
    small.feed = [[row[k] for k in keep] for row in pop.feed]
    if learned is not None:
        ids, record = {u.unit_id for u in small._units}, learned.factory
        rows = [k for k, r in enumerate(learned.rows) if r["target"] in ids]
        small.learned = ReturnLearned(
            {
                **record,
                "targets": [t for t in record["targets"] if t in ids],
                "birth_rows": [b for b in dict(record["birth_rows"]).items() if b[0] in ids],
                "attachments": [a for a in record["attachments"] if a["target"] in ids],
            },
            [learned.rows[k] for k in rows],
            [learned.weights[k] for k in rows],
        )
        own.port = type(actor.port).episode_view(small.learned)
    own.population = small
    return own


def _read(actor, episodes, todo, whole, rest):
    """({text: its item} for `todo`, the texts of `whole` that read otherwise on all units, whether every read
    was cold). A read that was not cold heard the return port: then all is read, on all units."""
    from snn_data_lake.growth import grown_code

    own, cold = on_own_units(actor), True

    def items(who, texts):
        nonlocal cold
        out = {}
        for part in [[k] for k in texts] if rest else [texts] if texts else []:
            out |= zip(part, who.held_output([episodes[k] for k in part]), strict=True)
            cold = cold and _read_cold(who)
            if rest:
                rest()
        return out

    memos = [
        (memo, list(memo))
        for memo in (grown_code._QUIET, grown_code._PLAIN, grown_code._SPIKES, grown_code._CHECKED)
    ]
    got = items(own, todo)
    if own is not actor:  # they keep the last two populations': the brain's, not this copy's
        for memo, was in memos:
            memo[:] = was
    real = got if own is actor else items(actor, whole)
    if not cold:
        got = real = items(actor, list(range(len(episodes))))
    return got, {k for k in whole if real[k] != got[k]}, cold


def _read_group(actor, episodes, said, texts):
    """({text: the group's item} for `texts`, with what its two parts `said` on each, whether the read was cold)."""
    from snn_data_lake.growth import grown_code

    if not texts:
        return {}, True
    kept = (grown_code._QUIET, grown_code._PLAIN, grown_code._SPIKES, grown_code._CHECKED)
    memos = [(memo, list(memo)) for memo in kept]
    items = actor.held_output([episodes[k] for k in texts], [list(said[k]) for k in texts])
    for memo, was in memos:  # as in `_read`: the brain's, not this copy's
        memo[:] = was
    return dict(zip(texts, items, strict=True)), _read_cold(actor)


def _group_mark(own):
    """What a group's read uses beside its text, the two answers and the reservoir. `own`: the group on the units
    it hears (`on_own_units`)."""
    pop = own.population
    port = pop.learned
    return content(
        [
            _actor_content(own),
            list(pop.units),  # with `out`, which `_Units` leaves out
            pop.feed,
            [[u.unit_id in pop.equal_pulse, pop.scopes.get(u.unit_id)] for u in pop.units],
            None
            if port is None
            else [port.rows, port.weights, [port.factory[k] for k in PER_UNIT[:3]]],
        ]
    )


def _read_cold(actor):
    """Was the actor's last held read taken with no return arrivals at any unit?"""
    from snn_data_lake.readout.posed_problem import afferent_digest

    empty = {} if actor.port is None else {u.unit_id: [] for u in actor.population.units}
    return actor.last_held_afferents == afferent_digest(empty)


def _mark(make):
    try:
        return make()
    except TypeError:  # something `content` cannot see into: never equal, so always read
        return None


def _fork_content(pool):
    from snn_data_lake.readout.posed_problem import reservoir_fork

    return content(reservoir_fork(pool))


def _port_content(actors):
    """The return weights and rows, which lessons move and no mark holds. Not the episode's half: a held read
    empties that."""
    learned = {id(a.population): a.population.learned for a in actors.values()}
    return content([None if x is None else [x.rows, x.weights] for x in learned.values()])


def _actor_content(actor):
    if "path" in actor.factory:  # G9's path arms change what a read uses, so no mark speaks for it
        raise TypeError("content: a changed path is always read in full")
    factory = dict(actor.factory)
    bound = factory.get("engine_binding")
    if type(bound) is dict:
        factory["engine_binding"] = {k: v for k, v in bound.items() if k not in TEACH_ONLY}
    learned = actor.population.learned
    port = (
        None if learned is None else {k: v for k, v in learned.factory.items() if k not in PER_UNIT}
    )
    return content([actor, actor.reader, actor.port, port, actor.population, factory])


@functools.lru_cache(maxsize=4096)
def _ranks(keys):
    """(one row of ranks per turn text, the items that hold it): a function of the texts and the code."""
    from snn_data_lake.readout import inseparable_problem as ip

    having = {}
    for k, key in enumerate(keys):
        for text in dict.fromkeys(turn[0] for turn in json.loads(key)):
            having.setdefault(text, []).append(k)
    return np.array([ip.ranks(t) for t in having], dtype=np.float64), list(having.values())


@functools.lru_cache(maxsize=4096)
def _cell_fires(cell, w_in, keys):
    """Per text of `keys`: does a memory unit of this kind with these weights spike on any of its turns? By
    the engine's own cells, new at each text."""
    from snn_data_lake.growth.neuron_zoo import MemoryCells

    unit = types.SimpleNamespace(unit_id=0, w_in=w_in, cell=cell, active=True)
    out = []
    for key in keys:
        cells = MemoryCells((unit,))
        out.append(any(cells.step(text, role)[0] for text, role, _ in json.loads(key)))
    return np.array(out, dtype=bool)
