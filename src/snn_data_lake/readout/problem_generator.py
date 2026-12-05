r"""The many-problem generator, its PURE half (ids, tracks, draws, items, refusals), its PURE half (ids, tracks, draws, items, refusals) (G10 / T128; contract g10-generator-contract-DRAFT-2026-12-05.md, r2).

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

import random
import re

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
    if slot not in (TRAIN, *KEEP, *REDRAW, EXAM):
        raise Refused(f"{pid}: slot {slot} is not defined")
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
    return LABELS[item[2]]


def buckets(pid):
    """Every bucket the problem's texts touch."""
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
