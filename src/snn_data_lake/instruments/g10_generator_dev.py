r"""The generator's dev read (G10 pre-registration DRAFT section 8d; generator contract r2 section 2a).

One read of the claimed dev block, on the bare incumbent learner in this process (no Brain, no lake, no
home): each dev seed walks its own world's stream under each fixed learning rate, as the campaign's harness
will (TRAIN taught to the carried learner; EXAM sat on a copy; KEEP and REDRAW sat on copies of a fork that
was first taught the next TRAIN problem), and sits every problem on a fresh learner as well. Cost is the
sealed scorer's: presentations taught when the stable run of solved reads began, an unsolved sitting
censored at the cap. The readings and their pass lines are the pre-registration's, written before the read.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.g10_generator_dev run OUT.jsonl SEED...
  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.g10_generator_dev crossed X.jsonl SEED
  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.g10_generator_dev read OUT.jsonl X.jsonl
  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.g10_generator_dev      (self-check, fixture)

Deterministic; ASCII-only prints.
"""

import copy
import json
import random
import statistics
import sys

from snn_data_lake.instruments import problem_generator as pg
from snn_data_lake.instruments import taught_campaign as tc
from snn_data_lake.readout import taught_problems as tp

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "_Rote.learn_turn": ("NOT_A_RULE", "a fixture: counts the teachings of a text in a dictionary"),
}

RATES = (0.02, 0.06, 0.20)  # the range's ends and the start value (pre-registration section 8a)
CAP = 320
LEVELS = ("sep3", "sep4")
SHIFTS = ("sep34", "sep43")
LATE = 12  # generations 12 to 16: the stream's last third
PASS_SHARE = 7 / 8
QUANTILE, PERMUTATIONS = 0.95, 2000
PLANTS = (1.25, 1.5, 2, 3)
PLANT = (0, 9)  # the planted block: world 0, block 9 (fixed before the read)


def sit(unit, pid, seed, cap=CAP, problem=None):
    """One sitting of `pid` on `unit` (which it teaches): the scorer's cost, and whether it is the minimum."""
    problem = pg.problem(pid) if problem is None else problem  # a testbed may hand its own copy
    items = problem.items(seed, "teach")
    n = len(items)
    truth = {pg.text(it): problem.label(seed, it) for it in items}
    right = {
        name: [] for name in set(truth.values())
    }  # per label: every probe right at each epoch end

    def per_label(_k, _reader, records):
        for name, flags in right.items():
            flags.append(all(a == truth[t] for _, t, a in records if truth[t] == name))

    out = tc.attempt(
        problem,
        tc.Reader(unit),
        seed,
        cap // n,
        judge_future=True,
        stop_when_stable=True,
        on_epoch_end=per_label,
    )
    solved = bool(out["stable"] and out["future_solved"])
    cost = (out["epochs_run"] - tp.STABLE + 1) * n if solved else cap
    by_label = {}
    for (
        name,
        flags,
    ) in right.items():  # presentations taught when the label's last unbroken right run began
        wrong = [k for k, ok in enumerate(flags) if not ok]
        onset = wrong[-1] + 1 if wrong else 0
        by_label[name] = (onset + 1) * n if solved and onset < len(flags) else cap
    return {"cost": cost, "solved": solved, "minimum": cost == n, "cost_by_label": by_label}


def walk(make_unit, seed, world, family, rate, generations=None):
    """The rows of one seed's stream under one fixed rate: the carried arm's sittings and a fresh learner's.
    `generations`: a stream shorter than the world holds (a cap4d stream world's prefix)."""
    rows, home = [], make_unit(seed, rate)

    def row(arm, role, pid, g, unit):
        block = pg.draw(pid)[0][0] // pg.BLOCK
        rows.append(
            dict(sit(unit, pid, seed), arm=arm, role=role, id=pid, generation=g, block=block)
        )

    last = (pg.generations(family, world) if generations is None else generations) - 1
    for g in range(last + 1):
        roles = pg.ids(family, world, g)
        row("carried", "train", roles["train"][0], g, home)
        row("carried", "exam", roles["exam"][0], g, copy.deepcopy(home))
        fork = copy.deepcopy(home)
        if g < last:  # the fork's mini-generation: the next TRAIN problem (decision 15 is the last)
            sit(fork, pg.ids(family, world, g + 1)["train"][0], seed)
        decided = roles if g < last else {**roles, "keep": [], "redraw": []}  # no last decision
        for role in ("keep", "redraw"):
            for pid in decided[role]:
                row("carried", role, pid, g, copy.deepcopy(fork))
        for role, pids in decided.items():
            for pid in pids:
                row("fresh", role, pid, g, make_unit(seed, rate))
    return [dict(r, seed=seed, world=world, family=family, rate=rate) for r in rows]


def _share(rows, key):
    return sum(bool(r[key]) for r in rows) / len(rows) if rows else None


def _pick(rows, **want):
    return [r for r in rows if all(r[k] in v for k, v in want.items())]


def positive_control(rows, family, roles, generations=None, rate=None):
    """Share of the carried arm's sittings solved inside the cap, per rate; pass at the best single rate
    (highest solved share, then lowest mean cost, then the start value), or at `rate` when given."""
    chosen = _pick(rows, arm=("carried",), family=(family,), role=roles)
    if generations is not None:
        chosen = [r for r in chosen if r["generation"] >= generations]
    by_rate = {r: [x for x in chosen if x["rate"] == r] for r in RATES}
    shares = {r: _share(by_rate[r], "solved") for r in RATES}

    def order(r):
        return (-shares[r], statistics.fmean(x["cost"] for x in by_rate[r]), r != RATES[1])

    best = min(RATES, key=order) if rate is None else rate
    at = by_rate[best]
    return {
        "shares": shares,
        "rate": best,
        "ok": shares[best] >= PASS_SHARE,
        # report only: a pooled share can hide one seed, or one generation, at zero
        "solved_share_by_seed": {
            seed: round(_share([r for r in at if r["seed"] == seed], "solved"), 3)
            for seed in sorted({r["seed"] for r in at})
        },
        "solved_share_by_generation": {
            g: round(_share([r for r in at if r["generation"] == g], "solved"), 3)
            for g in sorted({r["generation"] for r in at})
        },
    }


def not_free(rows, family, roles, rate, arm, generations=None):
    """Fewer than half of the sittings begin their stable run at the first read."""
    chosen = _pick(rows, arm=(arm,), family=(family,), role=roles, rate=(rate,))
    if generations is not None:
        chosen = [r for r in chosen if r["generation"] >= generations]
    share = _share(chosen, "minimum")
    return {"at_minimum": share, "n": len(chosen), "ok": share < 0.5}


def carried_against_fresh(rows, family, rate):
    """Report only: mean cost of the carried arm minus a fresh learner's on the same ids, per role and per
    label. A positive value is the named floor negative: the stream's met context words interfere."""
    out = {}
    for role in ("train", "keep", "exam"):
        chosen = {
            arm: _pick(rows, arm=(arm,), family=(family,), rate=(rate,), role=(role,))
            for arm in ("carried", "fresh")
        }
        entry = {
            "cost": round(
                statistics.fmean(r["cost"] for r in chosen["carried"])
                - statistics.fmean(r["cost"] for r in chosen["fresh"]),
                2,
            )
        }
        for name in sorted({k for r in chosen["carried"] for k in r["cost_by_label"]}):
            entry[name] = round(
                statistics.fmean(r["cost_by_label"][name] for r in chosen["carried"])
                - statistics.fmean(r["cost_by_label"][name] for r in chosen["fresh"]),
                2,
            )
        out[role] = entry
    return out


def gap(rows, family, rate):
    """Report only: mean KEEP cost minus mean EXAM cost, by generation, carried arm."""
    out = {}
    for g in range(pg.generations(family)):
        here = [
            r
            for r in _pick(rows, arm=("carried",), family=(family,), rate=(rate,))
            if r["generation"] == g
        ]
        keep = [r["cost"] for r in here if r["role"] == "keep"]
        exam = [r["cost"] for r in here if r["role"] == "exam"]
        if keep:  # the last generation takes no decision
            out[g] = round(statistics.fmean(keep) - statistics.fmean(exam), 2)
    return out


def _between(groups):
    """Between-group sum of squares of cost."""
    values = [v for g in groups for v in g]
    grand = statistics.fmean(values)
    return sum(len(g) * (statistics.fmean(g) - grand) ** 2 for g in groups)


def _permutation(strata, stream):
    """`strata`: a list of {label: [costs]}. The summed between-label sum of squares, against labels
    permuted inside each stratum. Passes when the observed value is at or below the 0.95 quantile."""
    rng = random.Random(stream)
    observed = sum(_between(list(s.values())) for s in strata)
    null = []
    for _ in range(PERMUTATIONS):
        total = 0.0
        for s in strata:
            values = [v for g in s.values() for v in g]
            rng.shuffle(values)
            cut, groups = 0, []
            for g in s.values():
                groups.append(values[cut : cut + len(g)])
                cut += len(g)
            total += _between(groups)
        null.append(total)
    line = sorted(null)[int(QUANTILE * PERMUTATIONS) - 1]
    return {"statistic": round(observed, 2), "line": round(line, 2), "ok": observed <= line}


def exchangeability(rows, family, rate, plant=None, factor=None):
    """P4: does a fresh learner's cost depend on WHICH unmet codes a problem uses? The block effect inside
    each world, by permutation. `plant` = (world, block): that block's sittings are set to the cap, or
    multiplied by `factor`, first (the reds)."""
    worlds = {}
    for r in _pick(rows, arm=("fresh",), family=(family,), rate=(rate,), role=("keep", "exam")):
        cost = r["cost"]
        if (r["world"], r["block"]) == plant:
            cost = CAP if factor is None else min(CAP, cost * factor)
        worlds.setdefault(r["world"], {}).setdefault(r["block"], []).append(cost)
    return _permutation(list(worlds.values()), f"g10.dev.P4.{family}")


def across_worlds(rows, family, rate):
    """P4b: one learner seed, fresh, on every world's sat problems: the world effect, by permutation."""
    worlds = {}
    for r in _pick(rows, arm=("fresh",), family=(family,), rate=(rate,), role=("keep", "exam")):
        worlds.setdefault(r["world"], []).append(r["cost"])
    return _permutation([worlds], f"g10.dev.P4b.{family}")


def sensitivity(rows, family, rate, plant):
    """The plants on P4's rows: the cap plant must be caught; the smallest multiplier caught is reported."""
    caught = [f for f in PLANTS if not exchangeability(rows, family, rate, plant, f)["ok"]]
    return {
        "cap_plant_caught": not exchangeability(rows, family, rate, plant)["ok"],
        "smallest_multiplier_caught": min(caught) if caught else None,
    }


def crossover(rows, family, shift_at=pg.SHIFT_AT, families_read=2):
    """The planted shift: the best rate (lowest mean EXAM cost of the carried arm) before and from the
    shift, and the paired difference between those two rates in each phase, in units of its standard error
    across seeds. A crossover needs different best rates and opposite differences beyond two SE in both."""
    exams = _pick(rows, arm=("carried",), family=(family,), role=("exam",))
    seeds = sorted({r["seed"] for r in exams})

    def mean_cost(rate, late, seed=None):
        chosen = [
            r["cost"]
            for r in exams
            if r["rate"] == rate
            and (r["generation"] >= shift_at) == late
            and seed in (None, r["seed"])
        ]
        return statistics.fmean(chosen)

    best = {
        late: min(RATES, key=lambda rate: (mean_cost(rate, late), rate)) for late in (False, True)
    }
    out = {
        "best_before": best[False],
        "best_after": best[True],
        "t": {},
        # report only: rate pairs compared per phase, phases, and families read (two chances)
        "comparisons": {"rate_pairs": 3, "phases": 2, "families_read": families_read},
    }
    for late in (False, True):
        d = [mean_cost(best[False], late, s) - mean_cost(best[True], late, s) for s in seeds]
        se = statistics.stdev(d) / len(d) ** 0.5 if len(d) > 1 else 0.0
        out["t"]["after" if late else "before"] = round(statistics.fmean(d) / se, 2) if se else None
    before, after = out["t"]["before"], out["t"]["after"]
    out["ok"] = (
        best[False] != best[True]
        and before is not None
        and after is not None
        and before < -2
        and after > 2
    )
    return out


def reading(rows, crossed=None):
    """Every reading of section 8d as amended, in its written order. `crossed`: P4b's rows."""
    out = {"levels": {}, "shift": {}}
    sat, train = ("keep", "exam"), ("train",)
    for family in LEVELS:
        control = positive_control(rows, family, sat)
        rate = control["rate"]
        p4 = exchangeability(rows, family, rate)
        plants = sensitivity(rows, family, rate, PLANT)
        p4b = across_worlds(crossed, family, rate) if crossed else None
        out["levels"][family] = {
            "P1_positive_control_sat": control,
            "P1_late_generations": positive_control(rows, family, sat, generations=LATE, rate=rate),
            "P1t_positive_control_train": positive_control(rows, family, train),
            "P2_floor_sat": not_free(rows, family, sat, rate, "fresh"),
            "P2t_floor_train": not_free(rows, family, train, rate, "fresh"),
            "P3_late_cost_to_lose": not_free(rows, family, sat, rate, "carried", generations=LATE),
            "P4_block_effect": dict(p4, void=not plants["cap_plant_caught"], plants=plants),
            "P4b_world_effect": p4b,
            "exchangeable": bool(
                p4["ok"] and plants["cap_plant_caught"] and p4b is not None and p4b["ok"]
            ),
            "R1_keep_minus_exam_by_generation": gap(rows, family, rate),
            "R2_carried_minus_fresh": carried_against_fresh(rows, family, rate),
        }
    for family in SHIFTS:
        out["shift"][family] = crossover(rows, family)
    # a CANDIDATE only: the family with the larger crossover against across-seed noise, tie sep34
    crossing = [f for f in SHIFTS if out["shift"][f]["ok"]]
    out["shift_candidate"] = (
        max(crossing, key=lambda f: min(abs(t) for t in out["shift"][f]["t"].values()))
        if crossing
        else None
    )
    return out


def crossed_run(out, seed, worlds, make_unit=None):
    """P4b's sittings: one learner seed, fresh, on the KEEP and EXAM problems of every listed world."""
    make_unit = make_unit or bare
    with open(out, "x", encoding="ascii") as f:
        for world in worlds:
            for family in LEVELS:
                for g in range(pg.generations(family)):
                    roles = pg.ids(family, world, g)
                    for role in ("keep", "exam"):
                        for pid in roles[role]:
                            for rate in RATES:
                                r = dict(
                                    sit(make_unit(seed, rate), pid, seed),
                                    arm="fresh",
                                    role=role,
                                    id=pid,
                                    generation=g,
                                    block=pg.draw(pid)[0][0] // pg.BLOCK,
                                    seed=seed,
                                    world=world,
                                    family=family,
                                    rate=rate,
                                )
                                f.write(json.dumps(r, sort_keys=True) + "\n")


def bare(seed, rate):
    return tp.canonical_incumbent(seed, lr=rate)


def run(out, seeds, make_unit=bare):
    """Walk every seed (world = its position in the block), every family and rate; one row per sitting."""
    with open(out, "x", encoding="ascii") as f:
        for world, seed in enumerate(seeds):
            for family in (*LEVELS, *SHIFTS):
                for rate in RATES:
                    for r in walk(make_unit, seed, world, family, rate):
                        f.write(json.dumps(r, sort_keys=True) + "\n")


# The shift check's dev worlds, named (design g10-cap4d-shift-DESIGN-1214 section 4): never a claim world.
CHECK_WORLDS = tuple(range(300, 308))


def cap_shift_run(out, seeds):
    """The cap4d shift check (G10 pre-registration amendment N30 18d item 4; design
    g10-cap4d-shift-DESIGN-1214): dev seed i walks cap4d stream world 300 + i for the pilot's DENSE_G
    generations under each fixed rate, as `run` does for v1."""
    from snn_data_lake.instruments import capacity_family as cf

    dev = CHECK_WORLDS
    if len(seeds) != len(dev):
        raise ValueError(f"{len(seeds)} seeds for {len(dev)} dev worlds: one seed per world")
    with open(out, "x", encoding="ascii") as f:
        for world, seed in zip(dev, seeds, strict=True):
            for rate in RATES:
                for r in walk(bare, seed, world, "cap4d", rate, generations=cf.DENSE_G):
                    f.write(json.dumps(r, sort_keys=True) + "\n")


def cap_shift_reading(rows):
    """The written pass lines (design g10-cap4d-shift-DESIGN-1214 r1, section 4): 8d's crossover with the
    shift at TRAIN s + 1 (generations 0..s before), one family read; 8c item 7's positive control with 8d
    amendment item 7's rate rule; and, per phase, 8d's floor (P2, fresh arm) and late cost to lose (P3,
    carried arm) at the control's rate, so a phase whose problems are free cannot carry a crossover."""
    from snn_data_lake.instruments import capacity_family as cf

    sat, s = ("keep", "exam"), cf.DENSE_SHIFT
    control = positive_control(rows, "cap4d", sat)
    phases = {
        "before": [r for r in rows if r["generation"] <= s],
        "after": [r for r in rows if r["generation"] > s],
    }
    return {
        "shift": crossover(rows, "cap4d", shift_at=s + 1, families_read=1),
        "positive_control": control,
        "P2_floor_sat": {
            k: not_free(v, "cap4d", sat, control["rate"], "fresh") for k, v in phases.items()
        },
        "P3_cost_to_lose": {
            k: not_free(v, "cap4d", sat, control["rate"], "carried") for k, v in phases.items()
        },
    }


def load(path):
    with open(path, encoding="ascii") as f:
        return [json.loads(line) for line in f]


class _Rote:
    """Fixture learner: answers what it was taught for a text; `slow` texts need that many teachings."""

    def __init__(self, slow=0):
        self.memory, self.slow = {}, slow

    def learn_turn(self, text, _, feedback=None):
        seen, _label = self.memory.get(text, (0, None))
        self.memory[text] = (seen + 1, feedback)

    def route_text(self, text):
        seen, label = self.memory.get(text, (0, None))
        return label if seen > self.slow else "no-such-answer"


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["run"]:
        run(argv[1], [int(s) for s in argv[2:]])
        return 0
    if argv[:1] == ["crossed"]:
        crossed_run(argv[1], int(argv[2]), range(8))
        return 0
    if argv[:1] == ["capshift"]:
        cap_shift_run(argv[1], [int(s) for s in argv[2:]])
        return 0
    if argv[:1] == ["readcapshift"]:
        print(json.dumps(cap_shift_reading(load(argv[1])), indent=1, sort_keys=True))
        return 0
    if argv[:1] == ["read"]:
        crossed = load(argv[2]) if len(argv) > 2 else None
        print(json.dumps(reading(load(argv[1]), crossed), indent=1, sort_keys=True))
        return 0
    # the fixture: a rote learner that needs three teachings per text; world 0, a seed outside every block
    rows = []
    for family in (*LEVELS, *SHIFTS):
        for rate in RATES[:1] if family in LEVELS else RATES:
            rows += walk(lambda seed, rate: _Rote(slow=2), 0, 0, family, rate)
    rows += [dict(r, rate=rate) for r in rows if r["family"] in LEVELS for rate in RATES[1:]]
    result = reading(rows)
    for family in LEVELS:
        level = result["levels"][family]
        assert level["P1_positive_control_sat"]["ok"] and level["P1t_positive_control_train"]["ok"]
        assert level["P1_late_generations"]["ok"]
        assert level["P2_floor_sat"]["ok"] and level["P3_late_cost_to_lose"]["ok"]  # not free
        assert level["P4_block_effect"]["ok"] and not level["P4_block_effect"]["void"], level
        assert level["P4_block_effect"]["plants"]["smallest_multiplier_caught"] is not None
        assert not level["exchangeable"]  # P4b's rows were not given
    free = []
    for family in LEVELS:
        free += walk(lambda seed, rate: _Rote(), 0, 0, family, RATES[0])
    assert not not_free(free, "sep4", ("keep", "exam"), RATES[0], "fresh")[
        "ok"
    ]  # red: a free level
    assert not any(
        result["shift"][family]["ok"] for family in SHIFTS
    )  # a rote learner has no best rate
    # P4b on planted rows: eight worlds with one cost, then one world made dearer
    flat = [
        dict(arm="fresh", family="sep4", rate=RATES[0], role="exam", world=w, cost=8 + (w + k) % 3)
        for w in range(8)
        for k in range(30)
    ]
    assert across_worlds(flat, "sep4", RATES[0])["ok"]
    dear = [dict(r, cost=r["cost"] * (2 if r["world"] == 3 else 1)) for r in flat]
    assert not across_worlds(dear, "sep4", RATES[0])["ok"]
    print(
        f"self-check OK: fixture walk of {len(rows)} sittings; positive control, floor and late-cost "
        "readings pass on a three-teaching rote learner and the floor reds on a one-teaching one; "
        "the planted block is caught by the within-world permutation and a dearer world by the across-world one; no crossover on a learner with no rate"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
