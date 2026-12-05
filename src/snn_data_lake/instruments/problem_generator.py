r"""The many-problem generator (G10 / T128; contract g10-generator-contract-DRAFT-2026-12-05.md, r2).

A generated problem is a `taught_problems.Problem` of kind `gen`; everything about it is a pure function of
its id. v1 generates ONE class, separable: an item is a two-word probe text, a labelled word then a context
word, and the label follows the labelled word. The labelled words of a problem are always unmet by the
learner that is taught it; its context words are met ones (the first taught problem's are new as well).

  id      gen.<family>.v1.w<world>.i<index>     index = 10 * generation + slot. Every content-changing
          number (words per problem, the zone width, the slots, the shift) is fixed by the family in
          `FAMILIES`, never an argument.
  world   one fixed track of the 44 usable codes (buckets 8 to 51), one word per code, labels alternating
          along it, drawn from a string-keyed stream; after a prefix it runs in blocks of two codes
  slots   0      TRAIN: taught to the carried home; labelled = block g, context = the codes just before it
          1, 2   KEEP: sat on a fork that was taught TRAIN through g + 1; labelled = block g + 2, g + 3
          3, 4   REDRAW: as KEEP, other context words
          9      EXAM: sat on a copy of the home after TRAIN g; labelled = block g + 4
          The fork's mini-generation teaches slot 0 of generation g + 1.
  conveyor  a block is EXAM-new in one exam, then KEEP-new for two decisions, then the fork's mini, then
          taught by TRAIN; the order never reverses (`check_conveyor`). Only TRAIN spends the track.

Refusals: a non-canonical or out-of-range id; an undefined slot; a generation past the family's last; a
slot whose context words are not met yet; a home that
holds a registered problem, or another world, family or version (`same_home`).

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.problem_generator

Deterministic; ASCII-only prints; builds no Brain, touches no lake.
"""

import hashlib
import json
import random
import re

from snn_data_lake.instruments import delayed_cue as dc

# distinct-from: instruments/delayed_cue.py -- the eleven registered problems' fixed generators and their
#   construction checks; this module adds problems by id and changes none of those. Site read 2026-12-05.

VERSION = "v1"
N_CODES = dc.N_IN - dc.MIN_BUCKET  # 44 usable codes
BLOCK = 2  # new codes per problem: its two labelled words
ZONE = 2  # blocks that are KEEP-new at one decision
TRAIN, KEEP, REDRAW, EXAM = 0, (1, 2), (3, 4), 9
SHIFT_AT = 8  # the generation at which a shifting family changes shape
# A phase: (words per problem, {slot: (block offset inside the KEEP zone, context window's distance in
# codes back from the fork's frontier)}, the exam window's distance back from the home's frontier). The
# distances were found by search so that no text of a world appears under two ids (`check_texts`).
_TWO = (3, {1: (0, 2), 2: (1, 1), 3: (0, 4), 4: (1, 3)}, 0)  # 3 words: 2 items
_FOUR = (4, {1: (0, 2), 2: (1, 2), 3: (0, 6), 4: (1, 8)}, 2)  # 4 words: 4 items
# family -> its phase before SHIFT_AT and from it
FAMILIES = {
    "sep3": (_TWO, _TWO),
    "sep4": (_FOUR, _FOUR),
    "sep34": (_TWO, (4, {1: (0, 8), 2: (1, 0), 3: (0, 10), 4: (1, 2)}, 0)),
    "sep43": (_FOUR, (3, {1: (0, 1), 2: (1, 0), 3: (0, 3), 4: (1, 2)}, 0)),
}
# The all-unmet family (contract line of 2026-12-05, the shared-weights testbed's stream A): TRAIN only, a
# world's track cut into consecutive blocks of four codes, two labelled words then two context words, so no
# code is shared by two problems. It rides no conveyor and is not in `FAMILIES`.
ALL_NEW, NEW_WORDS = "new4", 4
MAX_WORLD, MAX_INDEX = 999, 999
_ID = re.compile(r"gen\.(sep3|sep4|sep34|sep43|new4)\.v1\.w(0|[1-9]\d{0,2})\.i(0|[1-9]\d{0,2})")

# First fit over this fixed sorted list: the first word landing in each bucket is that bucket's word.
WORDS = tuple(
    "ace act add age aid aim air ale ant ape arc ark arm art ash ask axe bag ban bar bay bed beg bet bib "
    "bid big bin bit bog bow bud bug bus cap cot cow cub cue dam day den dew dig dim doe dry dye ear eel "
    "egg ego elk end eve eye fab fan fax fed fee fen few fez fig fin fit fix fly foe fur gap gas gem gig "
    "gnu gut guy hay hem hen hid hog hop hot hub hue hug hut ice ivy jab jam jet jig job jog joy jug key "
    "kid kin kit lab lad lap law lid lip log lot mad mag map mat mix mop mud mug nap net nod nut oar oat "
    "odd oil ore owe pad pan paw pay pea peg pet pie pig pin pit pod pot pub pug pup rag rap rat raw ray "
    "rib rig rim rod rot row rub rug rye sap saw sea set sip sob sod soy spa sty sum tab tag tan tap tar "
    "tax tea tin tip toe ton top toy tub tug urn van vat vet vow wag wax web wig win wit yak yam yap yew "
    "zip zoo".split()
)


class Refused(ValueError):
    """An id or a home the generator will not serve."""


def registered_buckets():
    """word -> bucket for every word of the eleven registered problems (the five bucket dictionaries)."""
    out = {}
    for table in (dc.BUCKETS_I, dc.BUCKETS_II, dc.BUCKETS_AII, dc.BUCKETS_C1D, dc.BUCKETS_AC1D):
        out.update(table)
    return out


def vocabulary(words=WORDS):
    """bucket -> word: first fit over `words`, buckets at or above 8."""
    out = {}
    for word in words:
        b = dc.bucket(word)
        if b >= dc.MIN_BUCKET:
            out.setdefault(b, word)
    return out


def parse(pid):
    """(family, world, generation, slot) of a canonical id; anything else is refused."""
    m = _ID.fullmatch(pid) if isinstance(pid, str) else None
    if m is None:
        raise Refused(f"{pid!r} is not a canonical generated id")
    family, world, index = m.group(1), int(m.group(2)), int(m.group(3))
    generation, slot = divmod(index, 10)
    if slot not in (TRAIN, *KEEP, *REDRAW, EXAM):
        raise Refused(f"{pid}: slot {slot} is not defined")
    return family, world, generation, slot


def is_generated(pid):
    return isinstance(pid, str) and pid.startswith("gen.")


def track(world):
    """The world's 44 buckets in the order the home meets them; the label of a code is its position's
    parity, so the two codes of a block carry both labels."""
    rng = random.Random(f"gen.{VERSION}.w{int(world)}")
    return tuple(rng.sample(range(dc.MIN_BUCKET, dc.N_IN), N_CODES))


def draw(pid):
    """The problem's codes as track positions: (the labelled pair, the context positions)."""
    family, _, g, slot = parse(pid)
    if g >= generations(family):
        raise Refused(f"{pid}: generation {g} is past the family's {generations(family)}")
    if family == ALL_NEW:
        if slot != TRAIN:
            raise Refused(f"{pid}: {ALL_NEW} has TRAIN problems only")
        first = g * NEW_WORDS
        return (first, first + 1), (first + 2, first + 3)
    prefix = FAMILIES[family][0][0] - BLOCK  # the first taught problem's context words
    words, table, exam_back = FAMILIES[family][g >= SHIFT_AT]
    contexts = words - BLOCK
    if slot == TRAIN:
        block, end = g, prefix + g * BLOCK
        if g == 0:
            contexts = prefix
    elif slot == EXAM:
        block, end = g + 2 + ZONE, prefix + (g + 1) * BLOCK - exam_back
    else:
        offset, back = table[slot]
        block, end = g + 2 + offset, prefix + (g + 2) * BLOCK - back
    first = prefix + block * BLOCK
    if first + BLOCK > N_CODES:
        raise Refused(f"{pid}: the draw runs past the world's {N_CODES} codes")
    if end - contexts < 0:
        raise Refused(f"{pid}: not enough met codes yet for this slot")
    labelled = sorted((first, first + 1), key=lambda p: p % 2)
    return tuple(labelled), tuple(range(end - contexts, end))


def generations(family):
    """How many generations the family holds: the last one's EXAM block still lies inside the world."""
    if family == ALL_NEW:
        return N_CODES // NEW_WORDS
    prefix = FAMILIES[family][0][0] - BLOCK
    return (N_CODES - prefix) // BLOCK - (2 + ZONE)


def ids(family, world, generation):
    """The generation's defined ids by role; the fork's mini-generation is the next generation's TRAIN.
    The last generation takes no decision, so its KEEP and REDRAW ids are defined and never used."""
    out = {}
    for role, slots in (("train", (TRAIN,)), ("keep", KEEP), ("redraw", REDRAW), ("exam", (EXAM,))):
        out[role] = []
        for slot in slots:
            pid = f"gen.{family}.{VERSION}.w{world}.i{generation * 10 + slot}"
            try:
                draw(pid)
            except Refused:
                continue
            out[role].append(pid)
    return out


def all_ids(family, world):
    return [
        pid
        for g in range(generations(family))
        for role in ids(family, world, g).values()
        for pid in role
    ]


def items(pid):
    """The problem's items: (labelled word, context word, label bit), labelled word first in the text."""
    order, vocab = track(parse(pid)[1]), vocabulary()
    labelled, context = draw(pid)
    return tuple((vocab[order[p]], vocab[order[c]], p % 2) for p in labelled for c in context)


def text(item):
    return f"{item[0]} {item[1]}"


def label(item):
    return dc.LABELS[item[2]]


def buckets(pid):
    """Every bucket the problem's texts touch."""
    order = track(parse(pid)[1])
    labelled, context = draw(pid)
    return frozenset(order[p] for p in labelled + context)


def problem(pid):
    """The `Problem` for a generated id."""
    from snn_data_lake.instruments import taught_problems as tp

    draw(pid)
    return tp.Problem(pid, "gen")


def resolve(pid):
    """A registered problem by its id, or a generated one."""
    from snn_data_lake.instruments import taught_problems as tp

    return tp.PROBLEMS[pid] if pid in tp.PROBLEMS else problem(pid)


def testbed_only(pid):
    """True for an id of a testbed-only family: never scored, never taught to a persistent home. Exported
    so a resolver can refuse it without a name list."""
    return is_generated(pid) and parse(pid)[0] == ALL_NEW


def scoreable(pid):
    """Refuse a testbed-only family: it is never sat under the sealed scorer, so it can carry no reading."""
    if testbed_only(pid):
        raise Refused(f"{pid}: {ALL_NEW} is testbed-only and is never scored")


def same_home(history, pid):
    """Refuse `pid` on a home whose history (ids taught or sat on it) holds a registered problem beside a
    generated one, or a second world, family or version: two families of one world lay their blocks at
    different track positions, so one's taught codes would be the other's new ones."""
    for old in history:
        if is_generated(old) != is_generated(pid):
            raise Refused(f"{pid} and {old}: registered and generated problems never share a home")
        if is_generated(pid) and parse(old)[:2] != parse(pid)[:2]:
            raise Refused(f"{pid} and {old}: one family, version and world per home")


def interference(pids):
    """How many buckets are a context word in one listed problem and a labelled word in another."""
    as_label, as_context = set(), set()
    for pid in pids:
        order = track(parse(pid)[1])
        labelled, context = draw(pid)
        as_label |= {order[p] for p in labelled}
        as_context |= {order[c] for c in context}
    return len(as_label & as_context)


def check_conveyor(family, world=0):
    """The conveyor's four rules and the met rule, from the ids alone (track positions, so any world)."""
    new = {}  # generation -> role -> positions that are new there
    met_ok = True
    prefix = FAMILIES[family][0][0] - BLOCK
    for g in range(generations(family)):
        roles = ids(family, world, g)
        new[g] = {role: {p for pid in pids for p in draw(pid)[0]} for role, pids in roles.items()}
        taught = {"train": g, "exam": g + 1, "keep": g + 2, "redraw": g + 2}  # blocks taught before
        for role, pids in roles.items():
            frontier = prefix + taught[role] * BLOCK
            for pid in pids:
                labelled, context = draw(pid)
                met_ok &= min(labelled) >= frontier
                met_ok &= max(context) < frontier or (g == 0 and role == "train")
    last = max(new)
    mini = {g: new[g + 1]["train"] for g in new if g < last}
    sat = {g: new[g]["keep"] | new[g]["redraw"] | new[g]["exam"] | mini.get(g, set()) for g in new}
    conditions = {
        "labelled_new_contexts_met": met_ok,
        "keep_side_and_exam_share_no_new_code": not any(
            (new[g]["keep"] | new[g]["redraw"] | mini.get(g, set())) & new[g]["exam"] for g in new
        ),
        "exam_new_never_sat_before": not any(
            new[g]["exam"] & sat[h] for g in new for h in range(g)
        ),
        "keep_new_never_exam_new_later": not any(
            (new[h]["keep"] | new[h]["redraw"]) & new[g]["exam"] for g in new for h in range(g + 1)
        ),
        "keep_new_not_in_the_mini": not any(
            (new[g]["keep"] | new[g]["redraw"]) & mini.get(g, set()) for g in new
        ),
        "each_block_exam_new_once": len({p for g in new for p in new[g]["exam"]})
        == BLOCK * len(new),
        "train_spends_the_track_in_order": all(
            new[g]["train"] == {prefix + g * BLOCK, prefix + g * BLOCK + 1} for g in new
        ),
    }
    return {"ok": all(conditions.values()), "conditions": conditions}


def check_texts(family, world):
    """No text of the world appears under two ids of the family."""
    seen = {}
    for pid in all_ids(family, world):
        for it in items(pid):
            if seen.setdefault(text(it), pid) != pid:
                return {"ok": False, "text": text(it), "ids": (seen[text(it)], pid)}
    return {"ok": True, "texts": len(seen)}


def set_digest(pids, seeds):
    """sha256 over every episode of every split of every listed problem at the listed seeds, the word list,
    and each generated world's code-to-word and code-to-label maps. The source blob is recorded separately."""
    h = hashlib.sha256()
    vocab = vocabulary()
    h.update(json.dumps(WORDS).encode("ascii"))
    for world in sorted({parse(p)[1] for p in pids if is_generated(p)}):
        order = track(world)
        h.update(json.dumps([[b, vocab[b], i % 2] for i, b in enumerate(order)]).encode("ascii"))
    for pid in pids:
        p = resolve(pid)
        for seed in seeds:
            body = [list(map(list, e)) for epoch in p.teach_epochs(seed, 1) for e in epoch]
            for split in ("validation", "future"):
                body += [list(map(list, e)) for e in p.episodes(seed, split)]
            h.update(json.dumps([pid, seed, body]).encode("ascii"))
    return h.hexdigest()


def world_witness(world):
    """One weight setting for the whole world: each code votes its own label. The labelled word comes first
    in a text and drives harder than the context word, so the setting reads every item of the world."""
    order = track(world)
    unit = dc.incumbent(0)
    for index, name in enumerate(unit.responses):
        w = [0.0] * dc.N_IN
        if name in dc.LABELS:
            for position, b in enumerate(order):
                w[b] = 1.0 if dc.LABELS[position % 2] == name else -1.0
        unit.neurons[index].w = w
    return unit


def check_world(world, pids):
    """B1 and B2 for the listed problems of one world, through the real `route_text`."""
    vocab, unit = vocabulary(), world_witness(world)
    conditions = {}
    for pid in pids:
        its = items(pid)
        words = sorted({w for it in its for w in it[:2]})
        b1 = dc.check_b1(words, [text(it) for it in its])
        conditions[pid] = (
            b1["ok"]
            and len(words) <= 6
            and all(vocab[dc.bucket(w)] == w for w in words)
            and {it[2] for it in its} == {0, 1}
            and all(unit.route_text(text(it)) == label(it) for it in its)
        )
    return {"ok": all(conditions.values()), "conditions": conditions}


def _refuses(fn, *args):
    try:
        fn(*args)
    except Refused:
        return True
    return False


def main():
    reg, vocab = registered_buckets(), vocabulary()
    used = set(reg.values())
    free = sorted(b for b in range(dc.MIN_BUCKET, dc.N_IN) if b not in used)
    assert len(reg) == 39 and len(used) == 39 and free == [10, 12, 36, 39, 46], (len(reg), free)
    assert len(vocab) == N_CODES and not set(WORDS) & set(reg), sorted(set(WORDS) & set(reg))
    assert tuple(sorted(set(WORDS))) == WORDS
    counts = {}
    for family in FAMILIES:
        assert check_conveyor(family)["ok"], (family, check_conveyor(family))
        for world in (0, 1):
            pids = all_ids(family, world)
            assert check_texts(family, world)["ok"], check_texts(family, world)
            assert check_world(world, pids)["ok"], (family, world)
        counts[family] = (generations(family), len(pids))
    new = all_ids(ALL_NEW, 0)
    assert len(new) == 11 and interference(new) == 0 and check_world(0, new)["ok"]
    assert len({b for pid in new for b in buckets(pid)}) == N_CODES
    counts[ALL_NEW] = (generations(ALL_NEW), len(new))
    pids = all_ids("sep4", 0)
    reds = {
        "all_new_is_testbed_only": testbed_only(new[0]) and _refuses(scoreable, new[0]),
        "all_new_has_no_keep_slot": _refuses(draw, "gen.new4.v1.w0.i1"),
        "all_new_on_a_conveyor_home": _refuses(same_home, pids[:1], new[0]),
        "leading_zero": _refuses(parse, "gen.sep4.v1.w03.i0"),
        "old_prefix": _refuses(parse, "g10.sep4.v1.w3.i0"),
        "unknown_family": _refuses(parse, "gen.sep6.v1.w3.i0"),
        "world_out_of_range": _refuses(parse, "gen.sep4.v1.w1000.i0"),
        "index_out_of_range": _refuses(parse, "gen.sep4.v1.w0.i1000"),
        "undefined_slot": _refuses(parse, "gen.sep4.v1.w0.i5"),
        "past_the_end": _refuses(draw, f"gen.sep4.v1.w0.i{generations('sep4') * 10 + 9}"),
        "train_past_the_last_generation": _refuses(draw, "gen.sep4.v1.w0.i170"),
        "keep_past_the_last_generation": _refuses(resolve, "gen.sep3.v1.w0.i171"),
        "redraw_before_enough_is_met": _refuses(draw, "gen.sep4.v1.w0.i4"),
        "registered_on_generated_home": _refuses(same_home, pids[:1], "i.S0C0"),
        "generated_on_registered_home": _refuses(same_home, ["i.S0C0"], pids[0]),
        "second_world": _refuses(same_home, pids[:1], "gen.sep4.v1.w1.i0"),
        "second_family": _refuses(same_home, pids[:1], "gen.sep3.v1.w0.i0"),
        "digest_moves_with_one_id": set_digest(pids[:6], (0,)) != set_digest(pids[:5], (0,)),
    }
    assert all(reds.values()), reds
    assert not _refuses(same_home, pids[:3], pids[3])
    print(
        f"self-check OK: registered words {len(reg)} in {len(used)} buckets, free {free}; "
        f"{len(vocab)} generated words, none registered; families (generations, ids) {counts}; "
        "conveyor rules, no text under two ids, B1 and the per-world witness hold for every id of "
        f"worlds 0 and 1; interference in sep4 world 0: {interference(pids)}; "
        f"{sum(reds.values())} of {len(reds)} reds fired"
    )


if __name__ == "__main__":
    main()
