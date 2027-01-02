r"""G2 / T110's problem contract (P2): the `Problem` record G3, G5, G6 and G9 import, its splits as episodes,
the learning-OFF read, the solved predicate and the growth-budget fields.

Pre-registration: specs/022-unified-brain-arc/evidence/g2-taught-problems.md (frozen at 5e3c2f6e; 2.6, 2.7,
2.15). The generators and their construction checks are `delayed_cue` (P1); the campaign is
`taught_campaign` (P3).

The contract (2.6):
  Problem.episodes(seed, split)    split in teach-epoch / validation / future (/ future_d for C1-d and A_c1d):
                                   a list of episodes, each a tuple of Turn(text, role, label); the episode
                                   is THE boundary unit; labels ride on probes only
  Problem.teach_epochs(seed, E)    E epochs from ONE `random.Random(seed)` stream (as (ii)'s `_schedule`)
  teaching_sequence(problem, seed, E)  the recorded per-episode (index, probe text, label) list an attempt
                                   teaches (G5's time-shifted control shifts it)
  solved(problem, split, reads)    every probe of the read answered correctly; the read must carry the split's
                                   full presentation count; an empty read raises (B9)
  budget(problem, spends)          52 for a first problem, else BETA x the median POSITIVE spend of solved
                                   problems (zero-spend solves never enter); B11 is a COST-BUDGET pacing floor
                                   (budget >= the teach-code count), never a sufficiency claim (2.15.6)

Splits (2.6, 2.15.1): validation and future are 4 passes over the items, ordered by `random.Random(seed +
7_777_777)` and `random.Random(seed + 8_888_888)` (future_d: + 9_999_999). For the same-items problems they
are never-taught PRESENTATIONS of the same items (a stateless reader's future read repeats its validation
read, disclosed); for C1-d and A_c1d they are disjoint distractor-combo sets (novel combinations).
**future_d is G6(d)'s untouched set**: `episodes(seed, "future_d")` raises unless the caller declares a
learner-free construction check (B13 / B14 only; Codex #1).

Learning OFF (B12): a read routes text through `route_text` only -- no `correct` / `learn_turn` / `interact`,
no `tick`; it freezes plasticity, never state (context turns arrive through reads).

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.readout.taught_problems

Deterministic; ASCII-only prints; builds no Brain, touches no lake.
"""

import functools
import itertools
import json
import random
import statistics
import zlib
from collections import namedtuple

from snn_data_lake.readout import inseparable_problem as im
from snn_data_lake.readout import problem_generator_pure as pg
from snn_data_lake.readout.inseparable_problem import GOAL, GREET

# distinct-from: instruments/inseparable_mapping.py -- (ii)'s generator and A1-A5, wrapped here as a Problem,
#   never copied; instruments/delayed_cue.py -- the generators this contract poses. Sites read 2026-10-04.

# ---- the problem vocabulary: moved BYTE-IDENTICAL from instruments/delayed_cue.py (GAP7 commit 6, owner D-654) ----
# Derived from the names this module and `Reader` reference, closed transitively inside delayed_cue.py. The
# witness / decoy / construction-check / LP half stays in instruments/delayed_cue.py and imports these by name.
LABELS = (GREET, GOAL)  # bit 0 -> GREET, bit 1 -> GOAL (2.2; the pair (ii) uses)

# ---- (i) the delayed-cue 2x2 (2.2) -------------------------------------------------------------------
CUE = ("jar", "pen")
FILLER = "box"
P_WORDS = ("oak", "elm")
Q_WORDS = ("fox", "owl")
ITEMS_I = tuple((c, p, q) for c in (0, 1) for p in (0, 1) for q in (0, 1))
CELLS = {
    "S0C0": lambda c, p, q: p,
    "S1C0": lambda c, p, q: c,
    "S0C1": lambda c, p, q: p ^ q,
    "S1C1": lambda c, p, q: c ^ p,
}
HISTORY_WINDOW = 3


def probe_text(item):
    _, p, q = item
    return f"{P_WORDS[p]} {Q_WORDS[q]}"


def episode_i(item):
    """The three turns of item (c, p, q): (text, role); the label rides on the probe only."""
    c, _, _ = item
    return ((CUE[c], "context"), (FILLER, "context"), (probe_text(item), "probe"))


def label_i(cell, item):
    return LABELS[CELLS[cell](*item)]


# ---- (i) with varied fillers (G2 2.21, PR 105 e2b94fe9b; ported for G5's live-pool row, T131 N8) ----
# F filler turns drawn per episode from FILLERS_V, keyed WITHOUT the cue, so the j-th episode of (0, p, q) and of
# (1, p, q) get the same fillers in every stream: cue-independence is exact (2.21.3).
# One word re-drawn, 2026-12-22 (T131 N8 r2, G5's suggestion via the coordinator): 2.21's "ash" encodes to bucket
# 10, which the frozen compose cue "rum" (2.19.8) already holds, so "auk" takes bucket 46, the last free one, and
# is no generator word. That is 2.21's own B1 (fillers outside every other family's words) applied to this
# registry; the draws are unchanged, so every stream is PR 25's copy with "ash" read as "auk".
FILLERS_V = (FILLER, "auk", "axe", "fun")


def filler_draw(delay, seed, stream, item, j):
    """The F fillers of the j-th episode of `item` in `stream` (teach:{k} / validation / future); no cue in the key."""
    _, p, q = item
    rng = random.Random(f"g2.if:{delay}:{seed}:{stream}:{p}{q}:{j}")
    return tuple(rng.choice(FILLERS_V) for _ in range(delay))


def episode_if(item, fillers):
    c, _, _ = item
    return ((CUE[c], "context"), *((w, "context") for w in fillers), (probe_text(item), "probe"))


# ---- i.S1C0.mixed: many filler words, lengths that vary (docs/handoff/g3-memory-plan-0102/PLAN-MEMORY.md) ----
# The texts are those of docs/handoff/d2/slow_quarter_1229/cue_texts.py.txt, which the plan's looks used.
MIXED_TAUGHT = 24  # filler words in the lessons
MIXED_NEW = 12  # filler words that only the last questions have


@functools.cache
def mixed_vocabulary():
    """MIXED_TAUGHT + MIXED_NEW filler words, the same for every seed, each on an input line of its own."""
    from snn_data_lake.readout.inseparable_problem import _bucket

    ends = "bcdfghklmnprst"
    words = [a + v + b for a in ends for v in "aeiou" for b in ends]
    random.Random("cue_texts").shuffle(words)
    used = {_bucket(w) for w in (*CUE, "cab", "cud", *P_WORDS, *Q_WORDS, *FILLERS_V)}
    out = []
    for w in words:
        if _bucket(w) not in used:
            used.add(_bucket(w))
            out.append(w)
    return tuple(out[: MIXED_TAUGHT + MIXED_NEW])


def mixed_block(seed, lengths, part, k):
    """The k-th set of eight of `part`: [(item, fillers)], every item once. The fillers don't look at the cue.
    Part "new" draws from the lessons' words and the new ones, every other part from the lessons' alone."""
    words = list(mixed_vocabulary())
    random.Random(f"cue_texts:{seed}").shuffle(words)
    pick = words if part == "new" else words[:MIXED_TAUGHT]
    key = f"cue_texts:{seed}:1:{lengths}:False:{part}:{k}"
    out = []
    for c, p, q in random.Random(key).sample(ITEMS_I, len(ITEMS_I)):
        rng = random.Random(f"{key}:{p}{q}")
        out.append(((c, p, q), tuple(rng.choice(pick) for _ in range(rng.randint(*lengths)))))
    return out


# ---- C1-d and A_c1d (2.15.1; rulings 12, 14, 15) ---------------------------------------------------------
# R0 2026-10-04 (dev, no learner): first fit over a fixed sorted list of three-letter words; every bucket
# distinct, >= 8, outside (i), (ii) and A_ii; firewall kind `reject` ("go home" reads `arm`).
COMBO_FAMILIES = {
    "c1d": {
        "P": ("awl", "bat"),
        "Q": ("bee", "bun"),
        "R1": ("cab", "car", "cog", "cud"),
        "R2": ("dip", "dot", "dub", "fir"),
        "label": lambda p, q: p ^ q,
    },
    "ac1d": {
        "P": ("fog", "gel"),
        "Q": ("gin", "gum"),
        "R1": ("hip", "ink", "jaw", "keg"),
        "R2": ("lop", "mob", "mod", "orb"),
        "label": lambda p, q: p,
    },
}
#: G3's growth confirmation (2026-12-23): c1d's words with two more, each set by the pair (R1, R2) as
#: an orthogonal Latin square over GF(4), so either one meets every R1 and every R2 word once. Kept
#: beside COMBO_FAMILIES, whose readers (delayed_cue) loop over the four-word families.
GROWTH_FAMILIES = {
    "m1x6": {
        **COMBO_FAMILIES["c1d"],
        "X1": ("ace", "act", "ale", "ant"),
        "X2": ("ape", "apt", "ash", "bed"),
    }
}
GF4_DOUBLE = (0, 2, 3, 1)
COMBOS = tuple((a, b) for a in range(4) for b in range(4))
PQ = ((0, 0), (0, 1), (1, 0), (1, 1))
SPLIT_SIZES = {
    "teach": 8,
    "validation": 2,
    "future": 3,
    "future_d": 3,
}  # ruling 12: counts only go up


def combo_text(family, item):
    if family in (C1DW, GF):
        p, q, a, b, c = item
        f = C1DW_WORDS
        return f"{f['P'][p]} {f['Q'][q]} {f['R1'][a]} {f['R2'][b]} {f['R3'][c]}"
    if family == GS:
        return " ".join(GS_WORDS[k][w] for k, w in zip(GS_WORDS, item, strict=True))
    p, q, a, b = item
    f = COMBO_FAMILIES[family] if family in COMBO_FAMILIES else GROWTH_FAMILIES[family]
    text = f"{f['P'][p]} {f['Q'][q]} {f['R1'][a]} {f['R2'][b]}"
    if family in GROWTH_FAMILIES:
        text += f" {f['X1'][a ^ b]} {f['X2'][a ^ GF4_DOUBLE[b]]}"
    return text


def combo_label(family, item):
    p, q = item[:2]
    if family == C1DW:
        return LABELS[p ^ q]  # C1-d's frozen label
    return LABELS[COMBO_FAMILIES[family]["label"](p, q)]


def combo_items(combos):
    return tuple((p, q, *combo) for combo in combos for (p, q) in PQ)


def _covers_teach(teach):
    return {a for a, _ in teach} == set(range(4)) and {b for _, b in teach} == set(range(4))


def _covers_added(family, teach):
    """A growth family's two added words are all taught too (True for a four-word family)."""
    return family not in GROWTH_FAMILIES or (
        len({a ^ b for a, b in teach}) == 4 and len({a ^ GF4_DOUBLE[b] for a, b in teach}) == 4
    )


def combo_partition(family, seed, sizes=SPLIT_SIZES):
    """The per-seed partition of the 16 distractor combos (2.15.1): `random.Random(f"g2.{family}-split:{seed}")`
    shuffles them; a draw whose teach split misses a distractor word is REJECTED and redrawn from the same
    stream, so no read ever drives an untaught synapse. Returns ({split: combos}, draws used)."""
    if sum(sizes.values()) > len(COMBOS):
        raise ValueError(f"split sizes {sizes} exceed {len(COMBOS)} combos")
    # a growth family draws c1d's own stream (it is c1d's words and more)
    stream = "c1d" if family in GROWTH_FAMILIES else family
    rng = random.Random(f"g2.{stream}-split:{seed}")
    for draws in range(1, 10_001):
        order = rng.sample(COMBOS, len(COMBOS))
        parts, start = {}, 0
        for name, size in sizes.items():
            parts[name] = tuple(order[start : start + size])
            start += size
        if _covers_teach(parts["teach"]) and _covers_added(family, parts["teach"]):
            return parts, draws
    raise RuntimeError("no admissible partition in 10,000 draws")


# ---- c1dw: C1-d wide, 256 / 512 teach items per id (design g10-large-item-kind-DESIGN-1221.md r1) -------
# A G4-DEV kind (r1 fold 1): its ids live in DEV_PROBLEMS, never in PROBLEMS, B11, the digest,
# CANONICAL_PROBLEMS or CAP_SCOREABLE. Solo-home (r1 fold 2): `solo_home` refuses it beside any other id.
C1DW = "c1dw"
#: first fit over `pg.WORDS` (r1 sec 3 + fold 9): slots P 2, Q 2, R1 8, R2 8, R3 3 filled in that order; a word
#: is taken iff its bucket is >= 8, unused by an earlier c1dw slot, and its firewall kind is `reject`; a Q word
#: is also skipped if the Q pair's bucket interval would interleave the P pair's (a P bucket strictly between the
#: Q buckets or the reverse), because the absent-bucket ranks then break B2(b)'s exact rank additivity (the
#: build's finding, 2026-12-21: plain first fit gave P {50, 36}, Q {11, 42}, rank deviation 2; c1d's own words
#: have disjoint P/Q intervals). Pinned literally; a red re-derives it by the rule (no data picks words).
C1DW_SLOTS = (("P", 2), ("Q", 2), ("R1", 8), ("R2", 8), ("R3", 3))
C1DW_WORDS = {
    "P": ("ace", "act"),
    "Q": ("add", "ape"),
    "R1": ("arc", "ark", "art", "ash", "axe", "bag", "bar", "bed"),
    "R2": ("beg", "bet", "big", "bin", "bit", "bow", "bud", "cub"),
    "R3": ("cue", "dam", "den"),
}
C1DW_COMBOS = tuple((a, b, c) for a in range(8) for b in range(8) for c in range(3))
#: r1 fold 6: shuffled order is validation, future, future_d, then teach; t64's teach is a prefix of t128's
C1DW_HELD = {"validation": 16, "future": 24, "future_d": 24}
C1DW_TEACH = {"c1dw.t64": 64, "c1dw.t128": 128}


def _covers_teach_c1dw(teach):
    return all({combo[k] for combo in teach} == set(range(n)) for k, n in enumerate((8, 8, 3)))


def c1dw_partition(seed, teach_combos):
    """One stream per seed, `random.Random(f"g2.c1dw-split:{seed}")`, shared by every c1dw id: the shuffled
    192 combos give validation, future, future_d (identical across ids), then teach = the next `teach_combos`
    combos. A draw whose SMALLEST teach split (t64's) misses a distractor word is rejected and redrawn, so
    every id's teach covers every word and t64's teach is a prefix of t128's. -> ({split: combos}, draws)."""
    held = sum(C1DW_HELD.values())
    if teach_combos not in C1DW_TEACH.values() or held + teach_combos > len(C1DW_COMBOS):
        raise ValueError(f"teach_combos {teach_combos} is not a c1dw id's size")
    rng = random.Random(f"g2.c1dw-split:{seed}")
    for draws in range(1, 10_001):
        order = rng.sample(C1DW_COMBOS, len(C1DW_COMBOS))
        parts, start = {}, 0
        for name, size in C1DW_HELD.items():
            parts[name] = tuple(order[start : start + size])
            start += size
        if _covers_teach_c1dw(order[start : start + min(C1DW_TEACH.values())]):
            parts["teach"] = tuple(order[start : start + teach_combos])
            return parts, draws
    raise RuntimeError("no admissible c1dw partition in 10,000 draws")


# ---- gf: c1dw's texts for the grow-on-failure test (g3-grow-on-failure-ROW-1223.md r3, A and B) ----------
GF = "gf"
#: word groups (four texts each) per split. Its own stream, and NO future_d
GF_HELD = {
    "validation": 32,
    "future": 24,
}  # the exam: 64 texts passed readers still wrong (row section 9)
GF_TEACH_SIZES = (16, 32, 64)
#: The practice's choice (2026-12-23, seeds 9900-9907): at the attempt that decides, the easy problem is all
#: right on 7 of 8 seeds at 16 groups and on 8 of 8 at 32
GF_TEACH = 32


def gf_partition(seed, teach_combos):
    """One stream per seed, `random.Random(f"g3.gf-split-128:{seed}")`, shared by the three gf problems: the
    shuffled 192 combos give validation, future, then teach. A draw whose first 16 taught combos miss a
    word is redrawn, so the exam holds no untaught word at any size and the sizes nest. -> {split: combos}"""
    if teach_combos not in GF_TEACH_SIZES:
        raise ValueError(f"teach_combos {teach_combos} is not one of {GF_TEACH_SIZES}")
    exam, held = GF_HELD["validation"], sum(GF_HELD.values())
    order, _ = _gf_draw(seed)
    return {
        "validation": order[:exam],
        "future": order[exam:held],
        "teach": order[held : held + teach_combos],
    }


def _gf_draw(seed):
    """-> (the shuffled combos, how many draws before it were redrawn)."""
    rng, held = random.Random(f"g3.gf-split-128:{seed}"), sum(GF_HELD.values())
    for redraws in range(10_000):
        order = tuple(rng.sample(C1DW_COMBOS, len(C1DW_COMBOS)))
        if _covers_teach_c1dw(order[held : held + min(GF_TEACH_SIZES)]):
            return order, redraws
    raise RuntimeError("no admissible gf partition in 10,000 draws")


# ---- gs: several five-word problems in one brain (g3-five-word-shared-home-DESIGN-1223.md r3, A and B) -----
GS = "gs"
GS_WORDS = {
    "P": ("ace", "act"),
    "Q": ("add", "ape"),
    "R1": ("arc", "ark", "art", "ash", "axe", "bag"),
    "R2": ("beg", "bet", "big", "bin", "bit", "bow"),
    "R3": ("cue", "dam", "den", "dig", "doe", "dry"),
}
GS_COMBOS = tuple(itertools.product(range(6), repeat=3))  # 216 word groups, four texts each
GS_EXAM, GS_HELD, GS_TEACH, GS_SHARED = 32, 24, 32, 72  # groups
GS_TRIES = 30  # earlier problems a home can hold, each with a taught block of its own; ten until 2026-12-28
GS_NEW = "q"  # the new problem's slot
GS_OWN = "own"  # gs.<slot>.own: a problem whose rule the owner says (`readout/own_lessons.py`)
#: own problem -> (weak references to the brains that hold its lines, {text: 0 or 1}); one list for a process
OWN_ANSWERS = {}
#: amendment (p) 7: a reader's 64 attempts of 25 epochs each, every one a new fit; 4 + 15 batches x 4
GS_ATTEMPTS, GS_FIT_EPOCHS = 64, 25
#: the ten even splits of a place's six words, each and its opposite once: the three "odd" ones
GS_SPLITS = tuple((0, *rest) for rest in itertools.combinations(range(1, 6), 2))


def _gs_counts(groups):
    return [[sum(g[k] == w for g in groups) for w in range(6)] for k in range(3)]


def _gs_block(rng, pool):
    """GS_TEACH groups of `pool`, single groups swapped at random until each many-place word is in 5 or 6."""

    def off(groups):
        return sum(max(0, 5 - n) + max(0, n - 6) for place in _gs_counts(groups) for n in place)

    block = rng.sample(pool, GS_TEACH)
    rest = [g for g in pool if g not in set(block)]
    cost = off(block)
    for _ in range(20_000):
        if not cost:
            return tuple(block)
        i, j = rng.randrange(len(block)), rng.randrange(len(rest))
        block[i], rest[j] = rest[j], block[i]
        now = off(block)
        if now <= cost:
            cost = now
        else:
            block[i], rest[j] = rest[j], block[i]
    raise RuntimeError("GS_DEAL: no even taught block in 20,000 swaps: stop and report it")


@functools.cache
def gs_deal(seed):
    """-> ({slot: {split: word groups}}, redraws). One shuffle per seed on `g3.gs-split:{seed}`: the new
    problem's exam, held-out and taught groups, then the earlier problems' one shared exam and held-out set
    and the 72 groups their taught blocks are drawn from. A shuffle is redrawn when a many-place word is in
    fewer than 5 of those 72. No future_d."""
    rng = random.Random(f"g3.gs-split:{seed}")
    for redraws in range(10_000):  # noqa: B007 (read after the loop)
        order = rng.sample(GS_COMBOS, len(GS_COMBOS))
        tests, rest = order[: GS_EXAM + GS_HELD], order[GS_EXAM + GS_HELD :]
        taught = _gs_block(rng, rest)
        left = rng.sample([g for g in rest if g not in set(taught)], len(rest) - GS_TEACH)
        shared = left[GS_EXAM + GS_HELD :]
        if min(n for place in _gs_counts(shared) for n in place) >= 5:
            break
    else:
        raise RuntimeError("no admissible gs deal in 10,000 draws")

    def parts(tested, teach):
        return {
            "validation": tuple(tested[:GS_EXAM]),
            "future": tuple(tested[GS_EXAM : GS_EXAM + GS_HELD]),
            "teach": teach,
        }

    deal = {GS_NEW: parts(tests, taught)}
    deal |= {f"t{k}": parts(left, _gs_block(rng, shared)) for k in range(GS_TRIES)}
    return deal, redraws


def gs_spare(seed, slot):
    """The word groups in no part of an earlier problem's slot and in no part of the new problem's: 40,
    so 160 texts more for exam.v2 (amendment (p) 11). The new problem has none."""
    slots, _ = gs_deal(seed)
    if slot == GS_NEW:
        return ()
    used = {g for s in (slot, GS_NEW) for part in slots[s].values() for g in part}
    return tuple(g for g in GS_COMBOS if g not in used)


def exam_items(problem, seed, check):
    """The texts one exam reads: the validation split and, under exam.v2, the spare ones after it."""
    items = tuple(problem.items(seed, "validation"))
    if check != "exam.v2":
        return items
    return items + combo_items(gs_spare(seed, problem.id.split(".")[1]))


def _gs_home(history, pid, marked=()):
    """A gs id shares a home with gs ids only: one new problem, and one problem for each taught block.
    The new problem is the last one, unless it is in `marked` (groups that hold their solved mark and
    are solved on the ledger: each later trial checks their answers)."""
    if pid in history:  # it lives here already: a restart poses it again
        return None
    slot = pid.split(".")[1]
    for old in history:
        last = (slot,) if old in marked else (slot, GS_NEW)
        if not str(old).startswith(f"{GS}.") or str(old).split(".")[1] in last:
            return f"SOLO_HOME: {pid!r} after {old!r}: a gs home holds gs ids, one for each slot, the new one last"
    return None


def solo_home(history, pid, marked=()):
    """r1 fold 2: a c1dw id never shares a home with any other problem id (c1dw is B1-checked against itself
    only, so its buckets overlap the other families'); nor does a gf id, on the same words. Returns the
    refusal, or None."""
    if str(pid).startswith(f"{GS}."):
        return _gs_home(history, pid, marked)
    solo = (f"{C1DW}.", f"{GF}.", f"{GS}.", "say.")
    for old in history:
        if old != pid and (str(old).startswith(solo) or str(pid).startswith(solo)):
            return f"SOLO_HOME: {pid!r} and {old!r}: a c1dw, gf, gs or say id never shares a home with another problem"
    return None


# ---- A_ii (2.2): task A for B = (ii) -------------------------------------------------------------------
TEXTS_AII = {  # u = "cup precedes ram", v = "cod precedes emu" -- (ii)'s construction on disjoint words
    (0, 0): "ram cup emu cod",
    (0, 1): "ram cup cod emu",
    (1, 0): "cup ram emu cod",
    (1, 1): "cup ram cod emu",
}


def label_aii(u, v):
    """A_ii is labelled separably: GREET iff "ram" precedes "cup" (u == 0)."""
    return LABELS[u]


# ---- say.back (G9 A4, docs: DESIGN-1228-r4.md, A+B 2026-12-28): the second text asks for the first answer ----------
TEXTS_BACK = {
    0: "same word now say",
    1: "other way now say",
}  # 0: the first answer again, 1: the other one


# ---- U and U_S (2.15.6) ---------------------------------------------------------------------------------
def u_label(seed, index, pass_k):
    """U: item `index` at pass `pass_k` is labelled h(seed, index) XOR (pass_k mod 2) -- opposite labels on
    consecutive passes, so a stateless reader is wrong on exactly half of every item's passes."""
    h = zlib.crc32(f"{seed}:{index}".encode("ascii")) & 1
    return LABELS[h ^ (pass_k % 2)]


def us_labels(seed, split, read_index, n):
    """U_S: one fair bit per presentation from the stream of this (seed, split, read_index) alone."""
    rng = random.Random(f"g2.US:{seed}:{split}:{read_index}")
    return [LABELS[rng.getrandbits(1)] for _ in range(n)]


# ---- compose (2.19, 2.20): cq.and, cq.null and the 2.20 controls, posed ONLY as a composite over their parts (G10's alpha-route door) ----
CQ_CUE = "rum ten"  # 2.19.7 item 1: buckets 10 and 39; in no registered text and not in pg.WORDS
CQ_PARTS = ("ii.xor", "ii.twin")
CQ_PAIRS = tuple(
    (x, t) for x in im.UV for t in im.UV
)  # the 16-pair universe, never presented whole


def cq_cell(pair):
    """The cell of (x, t), named by the parts' LABELS (truth, never learner answers): GG, GR, RG or RR."""
    x, t = pair
    return ("G" if im.label_xor(*x) == GOAL else "R") + ("G" if im.label_twin(*t) == GOAL else "R")


@functools.cache
def cq_teach_pairs(seed):
    """2.19.7 item 5 / 2.19.8 item 5: the 4 GG pairs in UV-product order, then `rng.sample(GR, 2)`, then
    `rng.sample(RG, 2)` from `random.Random(f"g2.cq-split:{seed}")`; a draw leaving a part item untaught is
    redrawn (16 of 36 admissible). Returns (pairs, draws used)."""
    cells = {c: [p for p in CQ_PAIRS if cq_cell(p) == c] for c in ("GG", "GR", "RG")}
    rng = random.Random(f"g2.cq-split:{seed}")
    for draws in range(1, 10_001):
        pairs = (
            tuple(cells["GG"])
            + tuple(rng.sample(cells["GR"], 2))
            + tuple(rng.sample(cells["RG"], 2))
        )
        if {x for x, _ in pairs} == {t for _, t in pairs} == set(im.UV):
            return pairs, draws
    raise RuntimeError("no admissible cq teach set in 10,000 draws")


def label_cq_and(seed, pair):
    """cq.and: GOAL iff both parts' LABELS are GOAL."""
    return GOAL if cq_cell(pair) == "GG" else GREET


def label_cq_projx(seed, pair):
    """cq.projx (G2 2.20, G5 7p control block): ii.xor's LABEL (GG and GR GOAL, RG and RR GREET)."""
    return GOAL if cq_cell(pair)[0] == "G" else GREET


def label_cq_projt(seed, pair):
    """cq.projt (G2 2.20): ii.twin's LABEL (GG and RG GOAL, GR and RR GREET)."""
    return GOAL if cq_cell(pair)[1] == "G" else GREET


def label_cq_nand(seed, pair):
    """cq.nand (G2 2.20): NOT cq.and (GG GREET; GR and RG GOAL)."""
    return GREET if cq_cell(pair) == "GG" else GOAL


def cq_null_labels(seed):
    """cq.null (2.19.8 item 5): ONE `random.Random(f"g2.cq.null-label:{seed}")` over the cells GG, GR, RG; in
    each, a fixed balanced list shuffled and dealt to the cell's pairs in `items` order, so cell and label
    share zero information. A fresh dict each call (the deal is cached as a tuple)."""
    return dict(_cq_null_deal(seed))


@functools.cache
def _cq_null_deal(seed):
    pairs, _ = cq_teach_pairs(seed)
    rng, labels = random.Random(f"g2.cq.null-label:{seed}"), {}
    for cell, fixed in (
        ("GG", [GOAL, GOAL, GREET, GREET]),
        ("GR", [GOAL, GREET]),
        ("RG", [GOAL, GREET]),
    ):
        rng.shuffle(fixed)
        labels.update(zip([p for p in pairs if cq_cell(p) == cell], fixed, strict=True))
    return tuple(labels.items())


def label_cq_null(seed, pair):
    """Defined on the 8 teach pairs only (the only pairs ever presented); KeyError elsewhere."""
    return dict(_cq_null_deal(seed))[pair]


# ---- hx.draw (G10 held-out exam rung X1, design g10-heldout-exam-DESIGN-1215 sec 3.1, 11-13) ---------------
# ONE opaque id. Its rule is drawn by the scorer only (instruments/hx_exam.py); the registered labelling RAISES,
# so no importer of this module can recover the rule (sec 12 A-1, 13 B-2). Demos (teach and validation) and the
# held-out pairs (future) are disjoint (sec 12 B-3).
HX_ID = "hx.draw"


@functools.cache
def hx_split(seed):
    """Sec 11 B-L2: `random.Random(f"g2.hx-split:{seed}")` draws 2 pairs per cell (GG, GR, RG, RR, each
    `rng.sample(cell, 2)` in CQ_PAIRS order); a draw leaving any part item out of either position is redrawn
    (1016 of 1296 admissible). Returns (demos, held_out, draws); held_out is the other 8 pairs in CQ_PAIRS order."""
    cells = {c: [p for p in CQ_PAIRS if cq_cell(p) == c] for c in ("GG", "GR", "RG", "RR")}
    rng = random.Random(f"g2.hx-split:{seed}")
    for draws in range(1, 10_001):
        demos = tuple(p for c in ("GG", "GR", "RG", "RR") for p in rng.sample(cells[c], 2))
        if {x for x, _ in demos} == {t for _, t in demos} == set(im.UV):
            return demos, tuple(p for p in CQ_PAIRS if p not in demos), draws
    raise RuntimeError("no admissible hx demo set in 10,000 draws")


def label_hx_sealed(seed, pair):
    """The registered hx.draw labelling: refuses. The label lives only in the scorer's copy (sec 13 B-2)."""
    raise PermissionError(
        "HX_SEALED: hx.draw's label lives only in the scorer's copy of the problem"
    )


Turn = namedtuple("Turn", "text role label")
PASSES = 4
STABLE = im.STABLE  # A4's stability: `solved` at each of the last 10 epoch-end reads
SPLIT_OFFSETS = {"validation": 7_777_777, "future": 8_888_888, "future_d": 9_999_999}
#: the declared purposes that may read future_d: a check with no learner in it, and G6(d)'s one re-solve
FUTURE_D_PURPOSES = ("construction_check", "g6d_resolve")
FIRST_BUDGET = im.N_IN  # 52 grown units: the frozen code's width (2.7, G3's value adopted)
BETA_UNSET = "BETA is unset until the dated pre-data amendment enters G3's value"
BETA = None  # [PROJECTION 2]: set from G3's dev seeds by the dated pre-data amendment, never here by hand
#: (h) draft r3 sec 13 (G3 (h) 11): the dated record of the check on the Brain's posed path, before BETA is
#: used there; a static red refuses a source that sets BETA while this is None
POSED_PATH_CHECK = None
RETRY_K = 3  # fresh budgets per problem lifetime, from new teaching only, never from sleep (2.7)


def label_gc_m1(p, q, a, b):
    """The confirmation's main problem: (p and q) xor (the third word is an odd one)."""
    return (p & q) ^ (a & 1)


def label_gc_u(p, q, a, b):
    """Its reserve: p xor q xor (the fourth word is an odd one)."""
    return p ^ q ^ (b & 1)


def label_gc_easy(p, q, a, b):
    """The first word alone: solved without growth."""
    return p


def label_gf_easy(p, q, a, b, c):
    """The grow-on-failure test's easy problem: the first word alone."""
    return p


def label_gf_hard(p, q, a, b, c):
    """Its hard one: (p and q) xor (the third word is an odd one: ark, ash, bag or bed)."""
    return (p & q) ^ (a & 1)


def label_gf_mid(p, q, a, b, c):
    """Its in-between one: p xor q."""
    return p ^ q


def check_folds(problem, seed):
    """The four-refit check's folds (G3 growth fix 4): the taught (R1, R2) cells, sorted, shuffled on
    the stream "cv:<seed>" and dealt round four hands; each fold is its cells' taught texts."""
    cells = sorted({(a, b) for _, _, a, b in problem.items(seed, "teach")})
    random.Random(f"cv:{seed}").shuffle(cells)
    return [
        frozenset(combo_text(problem.family, (p, q, *c)) for c in cells[k::4] for p, q in PQ)
        for k in range(4)
    ]


class Problem:
    """One G2 problem. `kind` selects the generator; `cell` the labelling for (i); `family` for C1-d / A_c1d."""

    def __init__(
        self,
        pid,
        kind,
        *,
        cell=None,
        family=None,
        labelling=None,
        delay_turns=0,
        parts=None,
        teach_combos=None,
        lessons=None,
        lengths=None,
    ):
        self.id, self.kind, self.cell, self.family = pid, kind, cell, family
        self.parts = parts
        if (
            teach_combos is not None
        ):  # c1dw and gf only (an attribute absent elsewhere keeps vars() unchanged)
            self.teach_combos = int(teach_combos)
        if lessons is not None:  # "stated" only: (text, "yes" or "no", "yes" or "no", label) each
            self.lessons = tuple(tuple(lesson) for lesson in lessons)
        if lengths is not None:  # "if" only: from lengths[0] to lengths[1] fillers, `mixed_block`'s
            self.lengths = tuple(lengths)
        self.labelling = labelling
        self.intents = LABELS
        self.delay_turns = int(delay_turns)

    # ---- items and turns --------------------------------------------------------------------------------
    def items(self, seed, split):
        """The split's items for LEARNER-facing callers; future_d is refused (cp1 #11)."""
        if split == "future_d":
            raise PermissionError(
                "future_d is G6(d)'s untouched set: learner-free construction checks only"
            )
        return self._items(seed, split)

    def _items(self, seed, split, purpose=None):
        if self.kind == "gen":
            return pg.items(self.id)
        if self.kind == "combo":
            if self.family == C1DW:
                parts, _ = c1dw_partition(seed, self.teach_combos)
            elif self.family == GF:
                parts = gf_partition(seed, self.teach_combos)
            elif self.family == GS:
                parts = gs_deal(seed)[0][self.id.split(".")[1]]
            else:
                parts, _ = combo_partition(self.family, seed)
            chosen = parts[split]
            if split == "future_d" and purpose not in FUTURE_D_PURPOSES:
                raise PermissionError(
                    f"future_d is G6(d)'s untouched set: declare one of {FUTURE_D_PURPOSES}, "
                    f"not {purpose!r}"
                )
            return combo_items(chosen)
        if self.kind in ("i", "u", "us", "if"):
            return ITEMS_I
        if self.kind == "two":
            items = two_deal(seed)[split]
            return items[:TWO_LESSONS] if split == "teach" else items
        if self.kind == "stated":
            return self.lessons
        if self.kind == "back":  # the 8 pairs: (first text, 0 = say it again, 1 = say the other)
            return [(uv, flip) for uv in im.UV for flip in TEXTS_BACK]
        if self.id == HX_ID:  # sec 12 B-3: teach and validation -> demos, future -> held-out
            demos, held_out, _ = hx_split(seed)
            return held_out if split == "future" else demos
        if self.kind == "compose":
            return cq_teach_pairs(seed)[0]  # every split: the 8 teach pairs (2.19.7 item 5)
        return im.UV  # (ii) and A_ii

    def _episode(self, item, label, fillers=()):
        if self.kind == "if":  # 2.21.2: CUE, F fillers (given by the caller's stream), the probe
            *context, probe = episode_if(item, fillers)
            return tuple(Turn(t, r, None) for t, r in context) + (Turn(probe[0], "probe", label),)
        if self.kind == "gen":
            return (Turn(pg.text(item), "probe", label),)
        if self.kind in ("i", "u", "us"):
            *context, probe = episode_i(item)
            return tuple(Turn(t, r, None) for t, r in context) + (Turn(probe[0], "probe", label),)
        if self.kind == "combo":
            return (Turn(combo_text(self.family, item), "probe", label),)
        if self.kind == "stated":
            return (Turn(item[0], "probe", label),)
        if self.kind == "compose":
            return (Turn(CQ_CUE, "probe", label),)  # constant: Q's text never carries its label
        if self.kind == "two":
            return (Turn(combo_text(GS, item[0]), "probe", label),)
        texts = TEXTS_AII if self.kind == "aii" else im.TEXTS
        return (Turn(texts[item], "probe", label),)

    def pair(self, item):
        """kind "back" only: the pair's two single-turn episodes, each posed alone, with their right answers."""
        uv, flip = item
        first = label_aii(*uv)
        second = LABELS[LABELS.index(first) ^ flip]
        return (
            (Turn(TEXTS_AII[uv], "probe", first),),
            (Turn(TEXTS_BACK[flip], "probe", second),),
        )

    def label(self, seed, item, pass_k=0, split="teach", read_index=0):
        if self.kind == "gen":
            return pg.label(item)
        if self.kind in ("i", "if"):
            return label_i(self.cell, item)
        if self.kind == "combo":
            if self.labelling is not None:  # G3's growth confirmation: a rule over all four words
                return LABELS[self.labelling(*item)]
            return combo_label(self.family, item)
        if self.kind == "u":
            return u_label(seed, ITEMS_I.index(item), pass_k)
        if self.kind == "aii":
            return label_aii(*item)
        if self.kind == "compose":
            return self.labelling(seed, item)
        if self.kind == "stated":
            return item[3]
        if self.kind == "two":
            return LABELS[self.labelling(*(LABELS.index(y) for y in self.part_labels(seed, item)))]
        return self.labelling(*item)

    # ---- compose only (2.19.1, 2.19.7 item 5): how a driver pairs a Q episode with its part episodes ---------
    def part_items(self, item):
        """((part_1, x), (part_2, t)) for a compose item (x, t)."""
        if self.kind != "compose":
            raise ValueError(f"{self.id} is not a compose problem")
        return tuple(zip(self.parts, item, strict=True))

    # ---- two only: a question of two kinds, and what each of its parts is asked -------------------------
    def part_labels(self, seed, item):
        """The true answers of the two parts, in the parts' order."""
        sentence, asked = item[0], item[1]
        memory, rule = self.parts
        return PROBLEMS[memory].label(seed, asked), EXAM_PROBLEMS[rule].label(seed, sentence)

    def part_episodes(self, seed, text):
        """The label-free episode of each part for the question whose sentence is `text`: a conversation with a
        cue for the memory problem, the sentence itself for the word rule."""
        sentence, asked, stream, j = two_by_text(seed)[text]
        memory, rule = (resolve(p) for p in self.parts)
        fillers = filler_draw(memory.delay_turns, seed, stream, asked, j)
        return memory._episode(asked, None, fillers), rule._episode(sentence, None)

    def items_in_order(self, seed, split, epochs=None):
        """The items in the exact order `teach_epochs(seed, epochs)` (split "teach") or `episodes(seed, split)`
        presents them, from the same streams; every Q episode has the same text, so this is the only pairing.
        A "stated" problem (a group that hears looked-up facts) has it too: its items hold the facts."""
        if self.kind not in ("compose", "stated"):
            raise ValueError(f"{self.id} is not a compose problem")
        items = self.items(seed, "teach")
        if split == "teach":
            if epochs is None:
                raise ValueError(f"{self.id}: items_in_order(teach) needs the epoch count")
            rng = random.Random(seed)
            return [it for _ in range(int(epochs)) for it in rng.sample(items, len(items))]
        if split not in ("validation", "future"):
            raise ValueError(f"{self.id} has no split {split!r}")
        if self.id == HX_ID:
            items = self.items(seed, split)
        rng = random.Random(seed + SPLIT_OFFSETS[split])
        return [it for _ in range(PASSES) for it in rng.sample(items, len(items))]

    # ---- splits -----------------------------------------------------------------------------------------
    def teach_epochs(self, seed, epochs):
        """E epochs, each the teach items once in `random.Random(seed).sample` order (one stream)."""
        rng = random.Random(seed)
        items = self.items(seed, "teach")
        # U_S teaches from its OWN stream, independent of every read's stream (2.15.6; cp1 #8)
        us_teach = random.Random(f"g2.US-teach:{seed}") if self.kind == "us" else None
        for k in range(int(epochs)):
            order = rng.sample(items, len(items))
            if us_teach is not None:
                yield [self._episode(it, LABELS[us_teach.getrandbits(1)]) for it in order]
            elif self.kind == "back":  # first text, then second, never apart
                yield [episode for it in order for episode in self.pair(it)]
            elif hasattr(self, "lengths"):
                yield self._mixed(seed, "lessons", (k,))
            elif self.kind == "if":
                yield self._if_stream(seed, f"teach:{k}", order, [k] * len(order))
            else:
                yield [self._episode(it, self.label(seed, it, pass_k=k)) for it in order]

    # learner-facing held-out read (PASSES passes, offset-stream order); future_d refused, cp1 #11
    def episodes(self, seed, split, *, read_index=0):
        if split == "future_d":
            raise PermissionError(
                "future_d is G6(d)'s untouched set: learner-free construction checks only"
            )
        return self._episodes(seed, split, read_index)

    # the ONLY future_d path: learner-free construction checks and G6(d)'s own re-solve; read_split never uses it.
    # future_d needs a declared `purpose` (one of FUTURE_D_PURPOSES), checked in `_items`, so no private route skips it
    def construction_episodes(self, seed, split, *, purpose=None):
        return self._episodes(seed, split, 0, purpose)

    def _episodes(self, seed, split, read_index, purpose=None):
        if split not in SPLIT_OFFSETS:
            raise ValueError(f"split {split!r}: teaching goes through teach_epochs")
        if (
            self.kind == "back"
        ):  # one text alone has no right answer: posed_problem.pair_reads judges it
            raise ValueError(f"{self.id} is read in pairs, never as single episodes")
        if self.kind != "combo" and split == "future_d":
            raise ValueError(f"{self.id} has no future_d split")
        rng = random.Random(seed + SPLIT_OFFSETS[split])
        own = split if self.kind in ("combo", "two") or self.id == HX_ID else "teach"
        items = self._items(seed, own, purpose)
        out, presentation = [], 0
        us = us_labels(seed, split, read_index, PASSES * len(items)) if self.kind == "us" else None
        if hasattr(self, "lengths"):
            # the exam, or 64 questions and then 64 that hold new words too
            if split == "validation":
                return self._mixed(seed, "exam", range(PASSES))
            sets = range(2 * PASSES)
            return self._mixed(seed, "questions", sets) + self._mixed(seed, "new", sets)
        if self.kind == "if":
            order = [it for _ in range(PASSES) for it in rng.sample(items, len(items))]
            passes = [k for k in range(PASSES) for _ in items]
            return self._if_stream(seed, split, order, passes)
        for k in range(PASSES):
            for it in rng.sample(items, len(items)):
                label = us[presentation] if us else self.label(seed, it, pass_k=k)
                out.append(self._episode(it, label))
                presentation += 1
        return out

    def _mixed(self, seed, part, sets):
        blocks = (mixed_block(seed, self.lengths, part, k) for k in sets)
        return [self._episode(it, label_i(self.cell, it), f) for block in blocks for it, f in block]

    def _if_stream(self, seed, stream, order, passes):
        """One stream's `if` episodes: the j-th episode of an item draws filler_draw(F, seed, stream, item, j)."""
        seen, out = {}, []
        for it, k in zip(order, passes, strict=True):
            j = seen.get(it, 0)
            seen[it] = j + 1
            fillers = filler_draw(self.delay_turns, seed, stream, it, j)
            out.append(self._episode(it, self.label(seed, it, pass_k=k), fillers))
        return out

    def presentations(self, seed, split):
        if hasattr(self, "lengths"):
            return len(ITEMS_I) * PASSES * (1 if split == "validation" else 4)
        own = self.kind in ("combo", "two") or self.id == HX_ID
        # a count only: no item leaves this method
        return PASSES * len(self._items(seed, split if own else "teach", "construction_check"))

    # ---- budget fields (2.7, 2.15.6) -----------------------------------------------------------------
    def n_teach_codes(self, seed=8000):
        if self.kind == "back":  # distinct texts, not lessons: each stands in several pairs
            return len(TEXTS_AII) + len(TEXTS_BACK)
        return len(self.items(seed, "teach"))

    def n_union_codes(self):
        if self.kind == "combo":
            if self.family == GS:
                return len(combo_items(GS_COMBOS))
            return len(combo_items(C1DW_COMBOS if self.family in (C1DW, GF) else COMBOS))
        return len(self.items(8000, "teach"))


#: The capacity families the sealed scorer may score (`problem_generator.scoreable`), PER FAMILY. Moved by
#: G2's author's dated line on PR 19 only (section 8, 2026-12-15, for cap4d). Kept here, out of the capacity
#: table's source files, so a line moves no table provenance. Not "registered" in G3's sense: PROBLEMS, its
#: digest and CANONICAL_PROBLEMS are unchanged by it.
#: G2 section 8 SHA_FLIP (2026-12-15); held until the line merges.
CAP_SCOREABLE = frozenset({"cap4d"})

PROBLEMS = {
    **{f"i.{cell}": Problem(f"i.{cell}", "i", cell=cell, delay_turns=1) for cell in CELLS},
    "c1d": Problem("c1d", "combo", family="c1d"),
    "ac1d": Problem("ac1d", "combo", family="ac1d"),
    "ii.xor": Problem("ii.xor", "ii", labelling=im.label_xor),
    "ii.twin": Problem("ii.twin", "ii", labelling=im.label_twin),
    "aii": Problem("aii", "aii"),
    # G2 2.21 (PR 105): only the two cells G5's live-pool row runs (PR 25 1960a5d2 sec 6; T131 N8, 2026-12-21)
    **{f"i.S1C0.f{f}": Problem(f"i.S1C0.f{f}", "if", cell="S1C0", delay_turns=f) for f in (16, 64)},
    "U": Problem("U", "u", delay_turns=1),
    "U_S": Problem("U_S", "us", delay_turns=1),
    "cq.and": Problem("cq.and", "compose", labelling=label_cq_and, parts=CQ_PARTS),
    "cq.null": Problem("cq.null", "compose", labelling=label_cq_null, parts=CQ_PARTS),
    # G2 2.20 (2026-12-15): G5's control block (design 7p); same parts, pairs, split and streams as cq.and
    "cq.projx": Problem("cq.projx", "compose", labelling=label_cq_projx, parts=CQ_PARTS),
    "cq.projt": Problem("cq.projt", "compose", labelling=label_cq_projt, parts=CQ_PARTS),
    "cq.nand": Problem("cq.nand", "compose", labelling=label_cq_nand, parts=CQ_PARTS),
    # G10 held-out exam X1 (design sec 12 B-5, 13 B-2): the rule is the scorer's; this labelling refuses
    HX_ID: Problem(HX_ID, "compose", labelling=label_hx_sealed, parts=CQ_PARTS),
    # G3 growth confirmation (2026-12-23, reviewers A and B): new rules on c1d's texts and split
    "gc.m1": Problem("gc.m1", "combo", family="c1d", labelling=label_gc_m1),
    "gc.u": Problem("gc.u", "combo", family="c1d", labelling=label_gc_u),
    "gc.easy": Problem("gc.easy", "combo", family="c1d", labelling=label_gc_easy),
    "gc.m1x6": Problem("gc.m1x6", "combo", family="m1x6", labelling=label_gc_m1),
}

#: r1 fold 1: G4-dev ids, resolved by `resolve`, never registered (not in PROBLEMS, B11, the digest,
#: CANONICAL_PROBLEMS or CAP_SCOREABLE); the G4 arm sets its own budget
#: P3 ROW OF 2026-12-23 MET 2026-12-28: instruments/g4_t2_cascade.py (`WIDE`) poses c1dw.t64 under its O2 readout
#: (g4-t2-cascade/o2-c1dw-1228/RUN-10410.md). c1dw.t128 is posed by no source caller and that arm refuses it; it stays
#: as the nested larger size (g10-large-item-kind-DESIGN-1221.md section 2). sealed_exam reads the table to refuse both.
DEV_PROBLEMS = {
    pid: Problem(pid, "combo", family=C1DW, teach_combos=n) for pid, n in C1DW_TEACH.items()
}


#: The grow-on-failure test's three ids, for that test only: a CLOSED list that may be posed for growth and
#: is NOT registered (PROBLEMS, its digest, B11 and CANONICAL_PROBLEMS do not move): 64 or more taught texts
#: are above FIRST_BUDGET, which B11 refuses for a registered problem
GF_PROBLEMS = {
    pid: Problem(pid, "combo", family=GF, labelling=rule, teach_combos=GF_TEACH)
    for pid, rule in (
        ("gf.easy", label_gf_easy),
        ("gf.hard", label_gf_hard),
        ("gf.mid", label_gf_mid),
    )
}


def _gs_label(kind, place, split):
    """p, q or (kind "x", the new problem only) p xor q; xor: the word at `place` is one of the split's three."""

    def label(p, q, *groups):
        return {"p": p, "q": q, "x": p ^ q}[kind] ^ (groups[place] in GS_SPLITS[split])

    return label


def _own_label(pid):
    def label(*item):
        if pid not in OWN_ANSWERS:
            raise KeyError(f"OWN_UNSAID: no brain of this process holds the answers of {pid}")
        return OWN_ANSWERS[pid][1][item]

    return label


#: `gs.<slot>.<kind><place 3-5>.<split>`: a CLOSED list like GF_PROBLEMS, posed on a (p)-marked ledger only.
#: Slots t0-t29 are the earlier problems, in p and q kinds; slot q is the new one, which may also be p xor q.
#: Beside them one `own` name for each of the 30 slots, dated 2026-12-29 (A + B).
GS_PROBLEMS = {
    pid: Problem(pid, "combo", family=GS, labelling=_gs_label(kind, place, split))
    for slot in (*(f"t{k}" for k in range(GS_TRIES)), GS_NEW)
    for kind in ("pqx" if slot == GS_NEW else "pq")
    for place in range(3)
    for split in range(len(GS_SPLITS))
    for pid in (f"{GS}.{slot}.{kind}{place + 3}.{split}",)
} | {
    pid: Problem(pid, "combo", family=GS, labelling=_own_label(pid))
    for pid in (f"{GS}.t{k}.{GS_OWN}" for k in range(GS_TRIES))
}
#: G3 memory units (docs/handoff/g3-memory-units-1228/DESIGN-1228.md, A+B 2026-12-28): a CLOSED list beside
#: the registry, posed with a memory source only (growth_loop.MEMORY_GROWTH_PROBLEMS). At 256 fillers the
#: plain pool has lost the cue. P3 DISPOSITION: no live caller. Kept to 2027-04-30 (A+B, 2027-01-01): the counted run of 2026-12-29 passed and the next one,
#: in the engine with a shuffled twin, needs them; by then in a signed run, or in a signed plan with a start date
#: in it, or deleted.
#: `mixed` (the memory plan of 2027-01-02, A+B): one cue, 16 to 64 of 24 filler words. P3 DISPOSITION: no live
#: caller; owner: the memory units thread; kept to 2027-06-30 (A+B, 2027-01-02, RESULT-COUNT.md) with the alif units of that plan.
MEMORY_PROBLEMS = {
    "i.S1C0.f256": Problem("i.S1C0.f256", "if", cell="S1C0", delay_turns=256),
    "i.S1C0.mixed": Problem("i.S1C0.mixed", "if", cell="S1C0", lengths=(16, 64)),
}
#: G9's return arms (A4, A4-shuf; /mnt/project-files/g9/return-problem-1228/DESIGN-1228-r4.md, A+B 2026-12-28):
#: a CLOSED list beside the registry, for a throwaway home that holds nothing else. It is built so that
#: growth can find it. P3 DISPOSITION: no live caller; owner: the G10 problem set thread; expires
#: 2027-04-30 (was 2027-02-28; A+B 2027-01-01) unless a counted run keeps it; no counted run has used it yet. Its only
#: users are G9's arms A4 and A4-shuf, whose campaign waits for the growth verdict, then a screen and a pilot. It goes
#: at once if G9 drops A4. If the verdict keeps the screen closed, A and B decide together with the next step for growth.
BACK_PROBLEMS = {"say.back": Problem("say.back", "back")}
#: One problem that needs two kinds of old answers (amendment (r), its line of 2027-01-02): "exactly one" and
#: "both" of a memory problem's answer and a word rule's. A CLOSED list beside the registry; each binds only as a
#: group that hears those two parts (`posed_problem.compose_bind_check`). P3 DISPOSITION: no live caller; owner:
#: the thread "Combine different kinds of old answers". Kept to 2027-04-30; by then in a signed plan with a start
#: date in it, or deleted.
TWO_PARTS = ("i.S1C0.f64", "gs.t0.p3.0")
TWO_PROBLEMS = {
    "two.xor": Problem("two.xor", "two", labelling=lambda a, b: a ^ b, parts=TWO_PARTS),
    "two.and": Problem("two.and", "two", labelling=lambda a, b: a & b, parts=TWO_PARTS),
}
TWO_LESSONS = 32  # the first of the 128 dealt: eight for each case


@functools.cache
def two_deal(seed):
    """{split: questions (sentence item, memory item, filler stream, its place there)}. The sentences are the new
    `gs.` problem's own, in no part of an earlier slot. In each block of eight word groups the cue says yes for
    half of the sentences of either answer, so every case comes up eight times."""
    rule, deal = GS_PROBLEMS[TWO_PARTS[1]], gs_deal(seed)[0][GS_NEW]
    rng, out = random.Random(f"g3.two-split:{seed}"), {}
    for split, groups in deal.items():
        sentences, questions = combo_items(groups), []
        for start in range(0, len(sentences), 32):
            block = sentences[start : start + 32]
            cues = {y: rng.sample([0, 1] * 8, 16) for y in LABELS}
            for sentence in block:
                asked = (cues[rule.label(seed, sentence)].pop(), rng.randrange(2), rng.randrange(2))
                questions.append((sentence, asked, f"two:{split}", len(questions)))
        out[split] = tuple(questions)
    return out


@functools.cache
def two_by_text(seed):
    return {combo_text(GS, q[0]): q for questions in two_deal(seed).values() for q in questions}


#: the ids posed for growth beside the registered ones, under exam.v1 only
EXAM_PROBLEMS = {**GF_PROBLEMS, **GS_PROBLEMS}
#: every closed list whose ids may be posed
LISTED = (PROBLEMS, EXAM_PROBLEMS, MEMORY_PROBLEMS, BACK_PROBLEMS, TWO_PROBLEMS)


def resolve(pid):
    """A registered problem, else a gf, gs or G4-dev one (c1dw). KeyError otherwise."""
    if pid in PROBLEMS:
        return PROBLEMS[pid]
    if pid in EXAM_PROBLEMS:
        return EXAM_PROBLEMS[pid]
    if pid in MEMORY_PROBLEMS:
        return MEMORY_PROBLEMS[pid]
    if pid in BACK_PROBLEMS:
        return BACK_PROBLEMS[pid]
    if pid in TWO_PROBLEMS:
        return TWO_PROBLEMS[pid]
    return DEV_PROBLEMS[pid]


# ---- G3 amendment (l), 2026-12-15 (A+B): generated capacity ids posed for growth ------------------------------
#: the generated families whose served ids may be posed for growth: a CLOSED list beside growth_loop's
#: CANONICAL_PROBLEMS (unchanged); never "any Problem"
GENERATED_GROWTH_FAMILIES = ("cap4d",)
#: family -> {"table": sha256 of the committed capacity table, "record": the C16g record} -- written ONLY by the
#: dated line that records the family's C16g PASS on every cell (amendment (l) 4, L1, L5); empty until then
C16G_PASSED = {}


@functools.cache
def capacity_table_digest():
    """sha256 of the committed capacity table's bytes, CRLF read as LF (a checkout's line endings move
    nothing, as pg._blob_sha); once per process (amendment (l) L5: a regenerated table re-runs C16g)."""
    import hashlib

    data = (pg._PKG / pg.CAP_TABLE_PATH).read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def growth_refusal(pid):
    """None if `pid` may be posed for growth, else why not: a registered problem, or a generated id of an (l)
    family that is served in the committed table, scoreable (CAP_IN_SET, G2's own line), and whose family's
    C16g PASS names this table's digest. An id is a plain `str` (no subclass: its `__eq__`/`__hash__` would
    answer the membership tests)."""
    if type(pid) is not str:
        return f"a problem id is a plain str, got {type(pid).__name__}"
    if any(pid in ids for ids in LISTED):
        return None
    if not pg.is_generated(pid):
        return f"{pid!r} is neither registered nor generated"
    try:
        family = pg.parse(pid)[0]
    except pg.Refused as exc:
        return str(exc)
    if family not in GENERATED_GROWTH_FAMILIES:
        return f"{pid!r}: family {family} is not in GENERATED_GROWTH_FAMILIES {GENERATED_GROWTH_FAMILIES}"
    try:
        pg.cap_quad(pid)
        pg.scoreable(pid)
    except pg.Refused as exc:
        return str(exc)
    passed = C16G_PASSED.get(family)
    if passed is None:
        return f"{pid!r}: no C16g PASS is recorded for {family} (amendment (l) 4)"
    if passed.get("table") != capacity_table_digest():
        return (
            f"{pid!r}: the C16g PASS names another capacity table (amendment (l) L5: re-run C16g)"
        )
    return None


def growth_problem(pid):
    """The Problem a growth or posed site reads for `pid`: the registered object, or an (l)-admitted generated
    one. Raises KeyError naming the refusal otherwise (the sites' old `PROBLEMS[pid]`)."""
    why = growth_refusal(pid)
    if why is not None:
        raise KeyError(why)
    listed = any(pid in ids for ids in LISTED)
    return resolve(pid) if listed else pg.problem(pid)


def is_growth_problem(problem):
    """A registered problem by IDENTITY, or a generated one admitted by id (amendment (l) L6: `pg.problem`
    builds a new object per call, so a generated problem is compared by id, kind and every field, type-exact,
    against a fresh `pg.problem(id)`: an edited field, an always-equal subclass or an instance-level method
    override is refused; users of an admitted generated problem keep a fresh one, never the caller's)."""
    if (
        type(problem.id) is not str or type(problem.kind) is not str
    ):  # plain ids only (lens A round 4)
        return False
    if any(ids.get(problem.id) is problem for ids in LISTED):
        return True
    if problem.id in PROBLEMS:  # a registered id on any other object: a custom factory
        return False
    if (
        type(problem) is not Problem
        or problem.kind != "gen"
        or growth_refusal(problem.id) is not None
    ):
        return False
    return _same(
        vars(problem), vars(pg.problem(problem.id))
    )  # a doctored object is a custom factory


def _same(a, b):
    """Exact equality: same type at every level (no subclass, so no `__eq__` of the caller's)."""
    if type(a) is not type(b):
        return False
    if type(a) is dict:
        return a.keys() == b.keys() and all(_same(a[k], b[k]) for k in a)
    if type(a) in (tuple, list):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b, strict=True))
    return a == b


def part_episode(part_id, item):
    """The label-free episode of one part item, for a compose driver (2.19.7 item 5)."""
    return PROBLEMS[part_id]._episode(item, None)


# the dated line of 2.19.7 item 1 (g2-taught-problems.md, docs PR 92 bb85cc952), pinned here as a
# literal: the preflight binds CQ_CUE to this copy, and test_the_cue_is_pinned binds both to the text
CQ_CUE_LINE = "rum ten"


def compose_preflight():
    """2.19.7 item 1 + 2.19.8 item 1: every compose run (dev and fixture included) calls this first. It
    refuses (PermissionError COMPOSE_PREFLIGHT) unless CQ_CUE equals the pinned dated line and every
    composite-only guard refuses a real compose id: G3's ledger solo, over other parts and as a part
    (probed on a scratch ledger), the posed path's `compose_bind_check` solo, over other parts and as a
    part (PR 93), and `PosedActor.__init__` calls that check (a source check: wired, not only defined).
    Returns the checks passed. Its callers are the compose drivers (G5's), not this module."""
    import inspect
    import tempfile
    from pathlib import Path

    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, LedgerError
    from snn_data_lake.readout import posed_problem

    missing = [] if CQ_CUE == CQ_CUE_LINE else [f"cue {CQ_CUE!r} != dated line {CQ_CUE_LINE!r}"]
    bind = getattr(posed_problem, "compose_bind_check", None)
    as_part = {"problem_id": "c1d", "composite": {"parts": ["cq.and", "ii.twin"]}}
    other_parts = {"problem_id": "cq.and", "composite": {"parts": ["ii.twin", "ii.xor"]}}
    if "compose_bind_check(" not in inspect.getsource(posed_problem.PosedActor.__init__):
        missing.append("posed wired: PosedActor.__init__ does not call compose_bind_check")
    with tempfile.TemporaryDirectory() as tmp:
        ledger = Ledger(Path(tmp) / "lake.bin", BudgetValues(first=FIRST_BUDGET, beta=None))
        probes = (
            (
                "g3 open_problem",
                LedgerError,
                "COMPOSE_SOLO",
                lambda: ledger.open_problem("cq.and", 8),
            ),
            (
                "g3 other parts",
                LedgerError,
                "COMPOSE_PARTS",
                lambda: ledger.open_composite(
                    "cq.and", [("ii.twin", 4), ("ii.xor", 4), ("cq.and", 8)]
                ),
            ),
            (
                "g3 as part",
                LedgerError,
                "COMPOSE_AS_PART",
                lambda: ledger.open_composite("c1d", [("cq.and", 8), ("ii.twin", 4), ("c1d", 32)]),
            ),
            (
                "posed solo",
                ValueError,
                "COMPOSE_COMPOSITE_ONLY",
                lambda: bind({"problem_id": "cq.and"}),
            ),
            ("posed other parts", ValueError, "COMPOSE_COMPOSITE_ONLY", lambda: bind(other_parts)),
            ("posed as part", ValueError, "COMPOSE_NOT_A_PART", lambda: bind(as_part)),
        )
        # G2 2.20: every other compose id is probed solo on both guards too (they key on the kind)
        others = sorted(p for p in PROBLEMS if PROBLEMS[p].kind == "compose" and p != "cq.and")
        probes += tuple(
            probe
            for pid in others
            for probe in (
                (
                    f"g3 open_problem {pid}",
                    LedgerError,
                    "COMPOSE_SOLO",
                    lambda pid=pid: ledger.open_problem(pid, 8),
                ),
                (
                    f"posed solo {pid}",
                    ValueError,
                    "COMPOSE_COMPOSITE_ONLY",
                    lambda pid=pid: bind({"problem_id": pid}),
                ),
            )
        )
        for name, error, code, call in probes:
            if bind is None and name.startswith("posed"):
                missing.append(f"{name}: posed_problem.compose_bind_check not built")
                continue
            try:
                call()
                missing.append(f"{name} accepts a compose id")
            except error as e:
                if code not in str(e):
                    missing.append(f"{name} refused for another reason: {e}")
    if missing:
        raise PermissionError("COMPOSE_PREFLIGHT: " + "; ".join(missing))
    return ["cue", "posed wired", *(name for name, *_ in probes)]


def teaching_sequence(problem, seed, epochs):
    """The recorded per-episode (index, probe text, label) list an attempt teaches."""
    sequence = []
    for epoch in problem.teach_epochs(seed, epochs):
        for episode in epoch:
            probe = episode[-1]
            sequence.append((len(sequence), probe.text, probe.label))
    return sequence


# ---- the solved predicate (2.6; B9) -----------------------------------------------------------------------
def solved(problem, seed, split, reads):
    """True iff every probe of the read is answered correctly through the real read. `reads` is a list of
    (answer, label); it must carry the split's full presentation count; an empty read raises."""
    if not reads:
        raise ValueError("an empty read is refused")
    expected = problem.presentations(seed, split)
    if len(reads) != expected:
        raise ValueError(f"{problem.id} {split}: {len(reads)} presentations, expected {expected}")
    return all(answer == label for answer, label in reads)


def solves_stably(epoch_end_solved, stable=STABLE):
    """'Solves' in a control clause: `solved` at each of the last `stable` epoch-end reads."""
    return len(epoch_end_solved) >= stable and all(epoch_end_solved[-stable:])


def never_solves(epoch_end_solved):
    return not any(epoch_end_solved)


# distinct-from: readout/growable_readout.py -- a zero fan-out weight extension
# distinct-from: readout/laminar_local_readout.py -- an N-MNIST train/test loader
# distinct-from: readout/language_readout_slda.py -- a train/test split of language pairs. Sites read 2026-10-04.
def read_split(problem, seed, split, route, *, read_index=0, records=None):
    """One learning-OFF read: `route(turns_so_far)` answers each probe; context turns are routed too (a
    stateful reader steps its state on reads). The reader sees LABEL-FREE turns (cp1 #4): the targets stay
    here, in the judging instrument. Returns [(answer, label)] for the probes."""
    reads = []
    for episode in problem.episodes(seed, split, read_index=read_index):
        seen = []
        for turn in episode:
            seen.append(Turn(turn.text, turn.role, None))
            answer = route(tuple(seen))
            if turn.role == "probe":
                reads.append((answer, turn.label))
                if (
                    records is not None
                ):  # (context texts, probe text, answer) of the ACTUAL read (cp1 #10)
                    records.append((tuple(t.text for t in seen[:-1]), turn.text, answer))
    return reads


# distinct-from: faculties/reentrant_workspace.py -- a self-check specialist's argmax; this judges a reader.
# B3 on the actual validation stream (cp1 #10): one answer per probe text over every cue value and pass
def check_b3_stream(records):
    answers = {}
    for _context, probe, answer in records:
        answers.setdefault(probe, set()).add(answer)
    same = bool(records) and all(len(a) == 1 for a in answers.values())
    return {"ok": same, "conditions": {"same_answer_every_cue_and_pass": same}}


def check_b9(predicate=None):
    """B9: a planted all-right read is solved, one planted wrong answer is not, an empty read raises."""
    predicate = predicate or solved
    problem = PROBLEMS["i.S0C1"]
    n = problem.presentations(8000, "validation")
    right = [(GREET, GREET)] * n
    one_wrong = right[:-1] + [(GOAL, GREET)]
    try:
        predicate(problem, 8000, "validation", [])
        empty_raises = False
    except ValueError:
        empty_raises = True
    conditions = {
        "all_right_solved": predicate(problem, 8000, "validation", right) is True,
        "one_wrong_not_solved": predicate(problem, 8000, "validation", one_wrong) is False,
        "empty_read_raises": empty_raises,
    }
    return {"ok": all(conditions.values()), "conditions": conditions}


# ---- 2.21.6: B3 for the varied-filler problems ---------------------------------------------------------------
def _if_streams(problem, seed, epochs):
    yield from ((f"teach:{k}", e) for k, e in enumerate(problem.teach_epochs(seed, epochs)))
    for split in ("validation", "future"):
        yield split, problem.episodes(seed, split)


def check_b3_if(problem, seed, epochs=2):
    """In every stream the j-th episode of (0, p, q) and of (1, p, q) carry the same fillers (exact cue
    balance), no filler is a cue, P or Q word, and every episode is F + 2 turns."""
    fixed = {*CUE, *P_WORDS, *Q_WORDS}
    balanced = clean = length = True
    for _stream, episodes in _if_streams(problem, seed, epochs):
        by_cue = {}
        for ep in episodes:
            cue, probe = ep[0].text, ep[-1].text
            fillers = tuple(t.text for t in ep[1:-1])
            by_cue.setdefault((cue, probe), []).append(fillers)
            clean &= not set(fillers) & fixed and set(fillers) <= set(FILLERS_V)
            length &= len(ep) == problem.delay_turns + 2
        balanced &= all(by_cue.get((CUE[0], q)) == by_cue.get((CUE[1], q)) for _c, q in by_cue)
    conditions = {"cue_balanced": balanced, "fillers_clean": clean, "length_f_plus_2": length}
    return {"ok": all(conditions.values()), "conditions": conditions}


# ---- the budget (2.7, 2.15.6; B11) ------------------------------------------------------------------------
def budget(problem, solved_spends, beta=None):
    """FIRST_BUDGET while no POSITIVE-spend solve exists; else beta x the median positive spend. A zero-spend
    solve never enters the baseline (found in the debate: it would set every later budget to 0)."""
    positive = [s for s in solved_spends if s > 0]
    if not positive:
        return FIRST_BUDGET
    beta = BETA if beta is None else beta
    if beta is None:
        raise ValueError(BETA_UNSET)
    return beta * statistics.median(positive)


def _budget_unfixed(problem, solved_spends, beta=2):
    # the red: the debate's unfixed rule (median over EVERY solved spend, zeros included)
    if not solved_spends:
        return FIRST_BUDGET
    return beta * statistics.median(solved_spends)


# the budget a problem OPENS with (2.7; cp1 #12): the registered formula, refused below the teach-code floor
def open_budget(problem, solved_spends, beta=None, seed=8000):
    value = budget(problem, solved_spends, beta)
    floor = problem.n_teach_codes(seed)
    if value < floor:
        raise ValueError(
            f"{problem.id}: budget {value} below its cost floor {floor} (teach codes); refused"
        )
    return value


def check_b11(rule=None, opener=None):
    """B11, a COST-BUDGET pacing floor (2.15.6): every G2 problem opens at or above its teach-code count, a
    zero-spend solve does not enter the baseline, and an undersized positive-baseline budget is REFUSED at
    opening (cp1 #12: C1-d under [0, 0, 12] with beta 2 gives 24 < 32). No sufficiency is claimed."""
    rule, opener = rule or budget, opener or open_budget
    floors = {pid: p.n_teach_codes() for pid, p in PROBLEMS.items() if p.kind not in ("u", "us")}
    first = all(opener(PROBLEMS[pid], []) >= n for pid, n in floors.items())
    # two zero-spend solves and one of 12: the baseline must be 12 (positive spends only), never 0
    zero_excluded = rule(PROBLEMS["c1d"], [0, 0, 12], beta=2) == 2 * 12
    try:
        opener(PROBLEMS["c1d"], [0, 0, 12], beta=2)
        undersized_refused = False
    except ValueError:
        undersized_refused = True
    conditions = {
        "first_budget_at_least_teach_codes": first,
        "zero_spend_excluded": zero_excluded,
        "undersized_budget_refused": undersized_refused,
    }
    return {"ok": all(conditions.values()), "conditions": conditions, "floors": floors}


#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "learner_state": (
        "NOT_A_RULE",
        "serialises the learner's checkpoint tree and authority to bytes so B12 can compare before and "
        "after a read. A reader of state; it updates no weight",
    ),
}


# ---- learning OFF (B12) -------------------------------------------------------------------------------------
def learner_state(unit):
    """The learner's full state as bytes: its G0(c) checkpoint tree (weights, ring, stack, rng) plus
    `_authority`, which the checkpoint excludes by design."""
    return json.dumps(
        {"tree": unit.state_dict(), "authority": dict(unit._authority)}, sort_keys=True
    ).encode("ascii")


def check_b12(unit, problem, seed, read=None):
    """B12: a validation read leaves the learner's full state byte-identical. `read(unit)` builds the red."""
    before = learner_state(unit)
    if read is None:
        read_split(problem, seed, "validation", lambda turns: unit.route_text(turns[-1].text))
    else:
        read(unit)
    same = learner_state(unit) == before
    return {"ok": same, "conditions": {"state_byte_identical": same}}


def _fires(result, clause):
    return (not result["ok"]) and (not result["conditions"][clause])


def construction_reds(unit_factory):
    """P2's reds. `unit_factory(seed)` builds the canonical incumbent (taught_campaign's factory)."""
    problem = PROBLEMS["i.S0C1"]

    def skips_last(p, s, split, reads):
        if not reads:
            raise ValueError("empty")
        return all(a == b for a, b in reads[:-1])

    def correct_once(unit):
        unit.learn_turn(probe_text((0, 0, 1)), None, feedback=GOAL)

    try:
        problem.episodes(8900, "future_d")
        future_d_refused = False
    except (PermissionError, ValueError):
        future_d_refused = True
    c1d_future_d_refused = False
    try:
        PROBLEMS["c1d"].episodes(8900, "future_d")
    except PermissionError:
        c1d_future_d_refused = True
    fired = {
        "b9_reader_skipping_one_presentation": _fires(check_b9(skips_last), "one_wrong_not_solved"),
        "b11_unfixed_zero_spend_rule": _fires(check_b11(_budget_unfixed), "zero_spend_excluded"),
        "b11_opener_without_the_floor": _fires(
            check_b11(opener=lambda p, s, beta=None: budget(p, s, beta)),
            "undersized_budget_refused",
        ),
        "b12_validation_calls_correct": _fires(
            check_b12(unit_factory(8900), problem, 8900, read=correct_once), "state_byte_identical"
        ),
        "b15_learner_read_of_future_d": future_d_refused and c1d_future_d_refused,
    }
    return {"fired": fired, "all_fired": all(fired.values())}


# distinct-from: engine/live_brain.py -- _reasoning_reply, a fall-through to the reasoning brain; reasoning/
#   dishbrain_learning.py -- a Hebbian rally update; growth/brian2_backend.py -- a child-only Brian2 runner;
#   gates/replication_guard.py -- counts Brain / LiveBrain / AutonomousArm class definitions, none defined here.
#   Sites read 2026-10-04.
def canonical_incumbent(seed, n_in=im.N_IN, lr=None):
    """The incumbent learner as G2 teaches it (2.5): the class as the live brain builds it plus the stack
    `Brain.__init__` attaches (n_neurons 9, the brain's seed); taught_campaign's B8 twin proves it equal to the
    Brain's own learner. `n_in` serves the frozen front-ends (the same class over H inputs); `lr` the lr-0 red."""
    from snn_data_lake.plasticity.plasticity_rule_stack import PlasticityRuleStack
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    options = {} if lr is None else {"lr": lr}
    unit = SpikingInteractionLearner(
        list(im._IXN_INTENTS), n_in=n_in, seed=seed, t_post=im.T_POST, **options
    )
    unit.stack = PlasticityRuleStack(n_neurons=len(unit.responses), seed=seed)
    return unit


# ---- the readers (one interface: route(turns) -> answer; teach(turns, label)) -----------------------------
class Reader:
    """Reads the probe (or the explicit history) through `route_text`; teaches the probe through `learn_turn`."""

    def __init__(self, unit, history=False):
        self.unit, self.history = unit, history

    def text(self, turns):
        return " ".join(t.text for t in turns[-HISTORY_WINDOW:]) if self.history else turns[-1].text

    def route(self, turns):
        return self.unit.route_text(self.text(turns))

    def teach(self, turns, label):
        return self.unit.learn_turn(self.text(turns), None, feedback=label)


def main():
    """The fast self-check: B9, B11, B12 on dev seed 8000, every P2 red on exposed seed 8900, and the
    presentation counts of every problem."""
    assert check_b9()["ok"]
    assert check_b11()["ok"]
    assert check_b12(canonical_incumbent(8000), PROBLEMS["i.S0C1"], 8000)["ok"]
    reds = construction_reds(canonical_incumbent)
    assert reds["all_fired"], reds["fired"]
    counts = {pid: p.presentations(8000, "validation") for pid, p in PROBLEMS.items()}
    print(
        f"self-check OK: B9, B11, B12; {sum(reds['fired'].values())} of {len(reds['fired'])} reds fired; "
        f"validation presentations {counts}"
    )


if __name__ == "__main__":
    main()
