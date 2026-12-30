r"""The many-problem generator, its PURE half (ids, tracks, draws, items, refusals) (G10 / T128; contract g10-generator-contract-DRAFT-2026-12-05.md, r2).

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
  capacity  `cap4r`/`cap4` (below) are TRAIN only, index = 10 x served position, except on a cap4r STREAM
          world (100-123; cap4d: 200-223, 300-307; claim worlds 400-423 have no REDRAW, KEEP 1-K): there slots are TRAIN 0, KEEP 1-3, REDRAW 4-6, EXAM 9 (family-
          scoped: slot 3 is KEEP here, REDRAW in v1), and each role id's served position is read from the
          committed role map
  conveyor  a block is EXAM-new in one exam, then KEEP-new for two decisions, then the fork's mini, then
          taught by TRAIN; the order never reverses (`check_conveyor`). Only TRAIN spends the track.

Refusals: a non-canonical or out-of-range id; an undefined slot; a generation past the family's last; a
slot whose context words are not met yet; a home that
holds a registered problem, or another world, family or version (`same_home`).

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.problem_generator

Deterministic; ASCII-only prints; builds no Brain, touches no lake.
"""

import functools
import hashlib
import json
import random
import re
from pathlib import Path

from snn_data_lake.readout import inseparable_problem as im

# Engine-side home (moved 2026-12-05 for the import-direction rule: readout/taught_problems resolves
# generated ids and may not import instruments). The construction checks, the witness, the digest and the
# self-check stay in instruments/problem_generator.py, which re-exports every name here.
# distinct-from: instruments/delayed_cue.py -- the eleven registered problems' fixed generators and their
#   construction checks; this module adds problems by id and changes none of those. Site read 2026-12-05.

N_IN = im.N_IN
MIN_BUCKET = 8  # as instruments/delayed_cue.MIN_BUCKET; the instruments half's self-check asserts the two agree
LABELS = (
    im.GREET,
    im.GOAL,
)  # bit 0 -> GREET, bit 1 -> GOAL; asserted equal to taught_problems.LABELS there
bucket = im._bucket

VERSION = "v1"
N_CODES = N_IN - MIN_BUCKET  # 44 usable codes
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
_ID = re.compile(
    r"gen\.(sep3|sep4|sep34|sep43|new4|cap4r|cap4d|cap4)\.v1\.w(0|[1-9]\d{0,2})\.i(0|[1-9]\d{0,2})"
)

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


def vocabulary(words=WORDS):
    """bucket -> word: first fit over `words`, buckets at or above 8."""
    out = {}
    for word in words:
        b = bucket(word)
        if b >= MIN_BUCKET:
            out.setdefault(b, word)
    return out


def parse(pid):
    """(family, world, generation, slot) of a canonical id; anything else is refused."""
    m = _ID.fullmatch(pid) if isinstance(pid, str) else None
    if m is None:
        raise Refused(f"{pid!r} is not a canonical generated id")
    family, world, index = m.group(1), int(m.group(2)), int(m.group(3))
    generation, slot = divmod(index, 10)
    if family in CAP_ALL and world in CAP_STREAM_WORLDS.get(family, ()):
        if slot not in {s for slots in cap_slots(family, world).values() for s in slots}:
            raise Refused(f"{pid}: slot {slot} is not in the {family} block rule")
        return family, world, generation, slot
    if slot not in (TRAIN, *KEEP, *REDRAW, EXAM):
        raise Refused(f"{pid}: slot {slot} is not defined")
    if family in CAP_ALL and slot != TRAIN:
        raise Refused(
            f"{pid}: the capacity family has TRAIN problems only (slot 0) outside its stream worlds"
        )
    return family, world, generation, slot


def is_generated(pid):
    return isinstance(pid, str) and pid.startswith("gen.")


def track(world):
    """The world's 44 buckets in the order the home meets them; the label of a code is its position's
    parity, so the two codes of a block carry both labels."""
    rng = random.Random(f"gen.{VERSION}.w{int(world)}")
    return tuple(rng.sample(range(MIN_BUCKET, N_IN), N_CODES))


def draw(pid):
    """The problem's codes as track positions: (the labelled pair, the context positions)."""
    family, _, g, slot = parse(pid)
    if family in CAP_ALL:  # buckets, not track positions: the capacity family has no track
        quad = cap_quad(pid)
        return quad[:2], quad[2:]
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


def generations(family, world=None):
    """How many generations the family holds: the last one's EXAM block still lies inside the world. A
    capacity stream world holds the generations its committed role map names; the TRAIN-only count is the
    longest TRAIN-only world (stream worlds never move it)."""
    if family == ALL_NEW:
        return N_CODES // NEW_WORDS
    if family in CAP_ALL and world in CAP_STREAM_WORLDS.get(family, ()):
        roles = cap_roles().get(family, {}).get(world) or {}
        return max(roles) // 10 + 1 if roles else 0
    if family in CAP_ALL:
        stream = CAP_STREAM_WORLDS.get(family, ())
        longest = max(len(qs) for w, qs in cap_table()[family].items() if w not in stream)
        return min(
            longest, MAX_INDEX // 10 + 1
        )  # TRAIN-only ids reach positions 0-99 (the grammar)
    prefix = FAMILIES[family][0][0] - BLOCK
    return (N_CODES - prefix) // BLOCK - (2 + ZONE)


def ids(family, world, generation):
    """The generation's defined ids by role; the fork's mini-generation is the next generation's TRAIN.
    The last generation takes no decision, so its KEEP and REDRAW ids are defined and never used."""
    out, roles = {}, (("train", (TRAIN,)), ("keep", KEEP), ("redraw", REDRAW), ("exam", (EXAM,)))
    if family in CAP_ALL and world in CAP_STREAM_WORLDS.get(family, ()):
        roles = tuple(cap_slots(family, world).items())
    for role, slots in roles:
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
        for g in range(generations(family, world))
        for role in ids(family, world, g).values()
        for pid in role
    ]


def items(pid):
    """The problem's items: (labelled word, context word, label bit), labelled word first in the text."""
    if parse(pid)[0] in CAP_ALL:
        return cap_items(cap_quad(pid))
    order, vocab = track(parse(pid)[1]), vocabulary()
    labelled, context = draw(pid)
    return tuple((vocab[order[p]], vocab[order[c]], p % 2) for p in labelled for c in context)


def text(item):
    return f"{item[0]} {item[1]}"


def label(item):
    return LABELS[item[2]]


def buckets(pid):
    """Every bucket the problem's texts touch."""
    if parse(pid)[0] in CAP_ALL:
        return frozenset(cap_quad(pid))
    order = track(parse(pid)[1])
    labelled, context = draw(pid)
    return frozenset(order[p] for p in labelled + context)


def problem(pid):
    """The `Problem` for a generated id."""
    from snn_data_lake.readout import taught_problems as tp

    draw(pid)
    return tp.Problem(pid, "gen")


def resolve(pid):
    """A registered problem by its id, or a generated one."""
    from snn_data_lake.readout import taught_problems as tp

    return tp.PROBLEMS[pid] if pid in tp.PROBLEMS else problem(pid)


def testbed_only(pid):
    """True for an id of a testbed-only family: never scored, never taught to a persistent home. Exported
    so a resolver can refuse it without a name list."""
    return is_generated(pid) and parse(pid)[0] == ALL_NEW


def scoreable(pid):
    """Refuse a testbed-only family: it is never sat under the sealed scorer, so it can carry no reading."""
    if testbed_only(pid):
        raise Refused(f"{pid}: {ALL_NEW} is testbed-only and is never scored")
    if is_generated(pid) and parse(pid)[0] in CAP_ALL:
        from snn_data_lake.readout import taught_problems as tp  # G2's file holds the switch

        if parse(pid)[0] not in tp.CAP_SCOREABLE:
            raise Refused(
                f"{pid}: the capacity family is outside the registered set until G2's dated line"
            )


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
        labelled, context = draw(pid)
        if parse(pid)[0] not in CAP_ALL:
            order = track(parse(pid)[1])
            labelled, context = [order[p] for p in labelled], [order[c] for c in context]
        as_label |= set(labelled)
        as_context |= set(context)
    return len(as_label & as_context)


# ---- the capacity family (`cap4r`, `cap4`; contract g10-capacity-family-contract-DRAFT-2026-12-06.md, r3 +
# dated amendments 1-2; A+B Dec 6 01:39Z) --------------------------------------------------------------------
# The draw stream, the XOR items and the id grammar live HERE (one mechanism). Which candidates are served is
# decided in instruments/capacity_family.py by the proof and the witness (engine side may not import them) and
# committed as GENERATED data in readout/capacity_table.json: resolve reads that table, refuses by name any world
# or index it does not hold, never computes one, and refuses the whole family when the table is stale (a source
# it was generated from has changed since).
CAPACITY = (
    "cap4r",
    "cap4",
)  # the signed families; instruments that loop over CAPACITY never see cap4d
DENSE = ("cap4d",)
CAP_ALL = CAPACITY + DENSE  # every capacity family readout resolves through the committed table
# `cap4d` (contract amendment 6, dated 2026-12-14; the owed "new family version" of the G10 pre-registration's
# freeze scope, for rungs 2-3): the same class, more problems per world. Codes cannot grow past the 44 the
# encoder serves (N_IN 52, buckets 8-51), so the version reuses codes densely instead: context codes are always
# codes of earlier problems, labelled codes may be any, a code may sit in any number of problems, and no
# unordered code pair (a text in either order) is met by two problems. TRAIN-only ids reach served positions
# 0-99 (the grammar's index); later positions are reachable only through a dated stream role map.
DENSE_DRAWS = 5000  # consecutive draws meeting a met pair that end a cap4d world's candidate stream
# The stream block rule (contract amendment 5, G10 pre-registration 8e E5.8; dated 2026-12-14): on a STREAM
# world an id is `i<10 x generation + slot>` with the slots below (K = 3 KEEP and 3 REDRAW per decision), and
# the served position each role id reads is looked up in the table's GENERATED `roles` map, never computed
# here. Every other world stays TRAIN only, index = 10 x position. Stream worlds 100-123 = the pilot block
# 53000-53023 (8e E1: world = 100 + the seed's position in the block). cap4d stream worlds 200-223 (G10
# pre-registration amendment N30 18d items 2 and 4, dated 2026-12-14): the same slots, a long-stream role map
# to each world's own end; world = 200 + the seed's position in the cap4d pilot's block; 300-307 the shift
# check's dev worlds.
# cap4d CLAIM worlds 400-423 (amendment N32, dated 2026-12-15): no REDRAW, CLAIM_K KEEP per decision in slots
# 1..CLAIM_K (the grammar holds K <= 8); CLAIM_K moves only by dated amendment (N32: K = 3 unless the pilot's
# E6.5' rules otherwise).
CAP_CLAIM_WORLDS = {"cap4d": range(400, 424)}
CLAIM_K = 3
CAP_STREAM_WORLDS = {
    "cap4r": range(100, 124),
    "cap4d": (*range(200, 224), *range(300, 308), *CAP_CLAIM_WORLDS["cap4d"]),
}
CAP_ROLES = {"train": (0,), "keep": (1, 2, 3), "redraw": (4, 5, 6), "exam": (9,)}
CAP_SLOTS = frozenset(s for slots in CAP_ROLES.values() for s in slots)


def claim_roles(k):
    """The claim stream's slot table: TRAIN 0, KEEP 1..k, no REDRAW, EXAM 9 (k <= 8, the grammar).
    Fitting the grammar is not being servable: N32 rules K = 8 unservable by count (262 ids > 236), and
    only CLAIM_K is served; another K is a dated amendment (N32 item 3)."""
    if not 1 <= k <= 8:
        raise Refused(f"K = {k} KEEP slots do not fit the id grammar (slots 1-8)")
    return {"train": (0,), "keep": tuple(range(1, k + 1)), "redraw": (), "exam": (9,)}


def cap_slots(family, world):
    """The role -> slots table of a capacity stream world."""
    if world in CAP_CLAIM_WORLDS.get(family, ()):
        return claim_roles(CLAIM_K)
    return CAP_ROLES


_XOR = ((0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0))  # (labelled index, context index, label bit)
_PKG = Path(__file__).resolve().parents[1]
CAP_TABLE_PATH = "readout/capacity_table.json"  # GENERATED data, never hand-edited
CAP_SOURCES = (  # the files the table is generated from; a changed blob makes the table stale
    "readout/problem_generator_pure.py",
    "instruments/capacity_family.py",
    "growth/capacity_certificate.py",
    "readout/interaction_learning.py",
)


def cap_stream_key(family, world):
    """A STRING key, so the draw stream can never equal an integer run seed."""
    return f"gen.{VERSION}.{family}.w{int(world)}"


def cap_stream(key):
    if type(key) is not str:
        raise Refused(f"the draw stream must be string-keyed, got {type(key).__name__}")
    return random.Random(key)


def cap_candidates(family, world):
    """The first-fit candidate stream: yields a quad (a, b, c, d) of buckets; send(True) commits it. cap4: four
    fresh codes. cap4r: problem 0 four fresh codes, then 2 fresh (labelled) + 2 reused (context) codes drawn
    from the codes in exactly one earlier problem."""
    rng = cap_stream(cap_stream_key(family, world))
    unused = rng.sample(range(MIN_BUCKET, N_IN), N_CODES)
    if family == "cap4d":
        yield from _dense_candidates(rng, unused)
        return
    pool, first = [], True
    while True:
        if first or family == "cap4":
            if len(unused) < 4:
                return
            quad = tuple(rng.sample(unused, 4))
            new = list(quad)
        else:
            if len(unused) < 2 or len(pool) < 2:
                return
            new = rng.sample(unused, 2)
            quad = (*new, *rng.sample(sorted(pool), 2))
        ok = yield quad
        if ok:
            for x in new:
                unused.remove(x)
            if family == "cap4r":
                pool = sorted((set(pool) - set(quad[2:])) | set(new)) if not first else list(quad)
            first = False


def cap_pairs(quad):
    """The four texts of a quad as unordered code pairs."""
    a, b, c, d = quad
    return [frozenset(p) for p in ((a, c), (a, d), (b, c), (b, d))]


def _dense_candidates(rng, unused):
    """Driven by send() only (layout): a plain next() counts as a refusal, so `seen` never fills.
    cap4d: problem 0 four fresh codes; then context (c, d) two codes already in a served problem and
    labelled (a, b) two other codes, redrawn until none of the four texts' unordered pairs is met; the stream
    ends after DENSE_DRAWS draws in a row meet a met pair."""
    codes, met, seen = list(range(MIN_BUCKET, N_IN)), set(), []
    quad = tuple(rng.sample(unused, 4))
    while True:
        ok = yield quad
        if ok:
            met.update(cap_pairs(quad))
            seen = sorted(set(seen) | set(quad))
        if not seen:  # no problem served yet: four fresh codes again
            quad = tuple(rng.sample(unused, 4))
            continue
        for _ in range(DENSE_DRAWS):
            c, d = rng.sample(seen, 2)
            a, b = rng.sample([x for x in codes if x not in (c, d)], 2)
            quad = (a, b, c, d)
            if not any(p in met for p in cap_pairs(quad)):
                break
        else:
            return


def cap_items(quad):
    """The XOR items of a quad as v1 items: (labelled word, context word, label bit)."""
    vocab = vocabulary()
    a, b, c, d = (vocab[x] for x in quad)
    return tuple(((a, b)[i], (c, d)[j], y) for i, j, y in _XOR)


def blob_sha(rel):
    """git's blob sha1 of a package file, line endings normalised to LF (a checkout's CRLF moves nothing)."""
    return _blob_sha(rel)


@functools.cache
def _blob_sha(rel):
    data = (_PKG / rel).read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


@functools.cache
def _table_json():
    return json.loads((_PKG / CAP_TABLE_PATH).read_text(encoding="ascii"))


def cap_table():
    """The committed served table {family: {world: (quad or None, ...)}}; refused whole when stale."""
    data = _table_json()
    stale = [
        rel for rel in CAP_SOURCES if data["provenance"]["source_blob"].get(rel) != blob_sha(rel)
    ]
    if stale:
        raise Refused(
            f"the capacity table is stale ({', '.join(stale)} changed): regenerate it by dated commit"
        )
    return {
        family: {int(w): tuple(tuple(q) if q else None for q in qs) for w, qs in worlds.items()}
        for family, worlds in data["table"].items()
    }


@functools.cache
def cap_roles():
    """The committed block-rule map {family: {world: {index: served position}}} (stream worlds only)."""
    cap_table()  # refuses the whole family when the table is stale
    return {
        family: {int(w): {int(i): int(p) for i, p in (m or {}).items()} for w, m in worlds.items()}
        for family, worlds in _table_json().get("roles", {}).items()
    }


def cap_quad(pid):
    """The served quad of a capacity id: its world and index must be in the committed table; on a stream
    world the index must be a role id of the committed block-rule map."""
    family, world, position, slot = parse(pid)
    worlds = cap_table()[family]
    if world not in worlds:
        raise Refused(f"{pid}: world {world} is not in the committed {family} table")
    if world in CAP_STREAM_WORLDS.get(family, ()):
        roles = cap_roles().get(family, {}).get(world, {})
        if 10 * position + slot not in roles:
            raise Refused(f"{pid}: index {10 * position + slot} is not a role id of the block rule")
        return worlds[world][roles[10 * position + slot]]
    problems = worlds[world]
    if position >= len(problems) or problems[position] is None:
        raise Refused(f"{pid}: index {10 * position} is not a served {family} id")
    return problems[position]
