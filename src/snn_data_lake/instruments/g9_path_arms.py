# distinct-from: instruments/g9_arms.py -- that builds the arms' teach and sleep; this changes one path inside a posed read
"""G9 path arms: one path of the posed read removed, shuffled or replaced (prereg 2.1; sign-off text not touched).

A fresh process replays every taught event from the journal, so a path change is named in the posed
problem's bind row, `factory["path"] = {"hook": ..., "change": ..., ...}`, never set on a live object.
`PosedActor` calls the three hooks below where the signal passes; a factory with no `path` (the
default, and every live bind) calls none of them. A path binds on a throwaway home only.

  reservoir  what the reader sees of the pool.
             removed        A1: the pool is not stepped. Line j is 1 when unit j of the population
                            fired, so the reader reads the new neurons directly. The last line is
                            always 1: the event reader refuses a read in which nothing fired, which is
                            every read before the first birth. It says nothing about the text.
  return     the answer's way back to the grown units.
             off            A4: nothing is sent and no return weight learns, as `return_neutered`.
             shuffled       A4's control: at each lesson a random one of the last `block` answers is
                            sent instead, and each answer is sent once. The first `block` lessons only
                            fill the store and send nothing.
Every hook also has `pass` (the signal unchanged, for a sham) and `half` (a known change, for a planted
hook: every second line silent, or arrivals at half weight).
"""

import random

HOOKS = {
    "reservoir": ("removed", "pass", "half"),
    "return": ("off", "shuffled", "pass", "half"),
}
#: the bind row's fields beside hook and change
FIELDS = {"shuffled": {"seed", "block"}}


def check_path(factory):
    """The reason this factory's path may not bind, or None."""
    path = factory["path"]
    if type(path) is not dict or path.get("change") not in HOOKS.get(path.get("hook"), ()):
        return "a known hook and change"
    if set(path) != {"hook", "change"} | FIELDS.get(path["change"], set()):
        return "the change's own fields, no other"
    if any(type(path[k]) is not int for k in FIELDS.get(path["change"], ())):
        return "int fields"
    if path.get("block", 1) < 1:
        return "a block of at least one lesson"
    if {"composite", "answer", "teach_key"} & set(factory):
        return "a plain, warm-taught problem"
    if path["hook"] == "reservoir" and factory.get("reader_code") == "event.v3/vrls160":
        return "a reader of the pool's spikes"  # the online ridge reads the membrane instead
    return None


def _is(factory, hook, change):
    path = factory.get("path")
    return path is not None and path["hook"] == hook and path["change"] == change


def pool_read(factory, read, n, phi):
    """The reservoir hook: `read()` is the pool's own activity over its `n` lines, `phi` each unit's
    pulse. Returns the lines the reader gets."""
    change = factory["path"]["change"] if factory["path"]["hook"] == "reservoir" else "pass"
    if change == "removed":
        if len(phi) >= n:
            raise ValueError(f"G9_A1_LINES: {len(phi)} units on {n} lines, one of them constant")
        return [float(p > 0.0) for p in phi] + [0.0] * (n - 1 - len(phi)) + [1.0]
    raw = read()
    return [v if i % 2 else 0.0 for i, v in enumerate(raw)] if change == "half" else raw


def return_off(factory):
    return _is(factory, "return", "off")


def arrivals(factory, afferents):
    """The return hook on what reaches the units: {unit id: [(time, weight)]}."""
    if not _is(factory, "return", "half"):
        return afferents
    return {uid: [(t, w / 2) for t, w in got] for uid, got in afferents.items()}


def sent(factory, answer, lesson):
    """The return hook on what a lesson sends: (the answer to send or None, the new store or None)."""
    if not _is(factory, "return", "shuffled"):
        return answer, None
    held, block = list(factory.get("path_held", ())), factory["path"]["block"]
    if len(held) < block:
        return None, [*held, answer]
    k = random.Random(f"g9.return:{factory['path']['seed']}:{lesson}").randrange(block)
    out, held[k] = held[k], answer
    return out, held
