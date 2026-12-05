r"""The generator's dev read (G10 pre-registration DRAFT section 8d; generator contract r2 section 2a).

One read of the claimed dev block, on the bare incumbent learner in this process (no Brain, no lake, no
home): each dev seed walks its own world's stream under each fixed learning rate, as the campaign's harness
will (TRAIN taught to the carried learner; EXAM sat on a copy; KEEP and REDRAW sat on copies of a fork that
was first taught the next TRAIN problem), and sits every problem on a fresh learner as well. Cost is the
sealed scorer's: presentations taught when the stable run of solved reads began, an unsolved sitting
censored at the cap. The readings and their pass lines are the pre-registration's, written before the read.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.g10_generator_dev run OUT.jsonl SEED...
  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.g10_generator_dev read OUT.jsonl
  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.g10_generator_dev      (self-check, fixture)

Deterministic; ASCII-only prints.
"""

import copy
import json
import statistics
import sys

from snn_data_lake.instruments import problem_generator as pg
from snn_data_lake.instruments import taught_campaign as tc
from snn_data_lake.instruments import taught_problems as tp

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
F_CRITICAL = 0.95


def sit(unit, pid, seed, cap=CAP):
    """One sitting of `pid` on `unit` (which it teaches): the scorer's cost, and whether it is the minimum."""
    problem = pg.problem(pid)
    items = problem.items(seed, "teach")
    n = len(items)
    truth = {pg.text(it): pg.label(it) for it in items}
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


def walk(make_unit, seed, world, family, rate):
    """The rows of one seed's stream under one fixed rate: the carried arm's sittings and a fresh learner's."""
    rows, home = [], make_unit(seed, rate)

    def row(arm, role, pid, g, unit):
        block = pg.draw(pid)[0][0] // pg.BLOCK
        rows.append(
            dict(sit(unit, pid, seed), arm=arm, role=role, id=pid, generation=g, block=block)
        )

    last = pg.generations(family) - 1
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


def positive_control(rows, family, roles):
    """Share of the carried arm's sittings solved inside the cap, per rate; pass at the best single rate."""
    shares = {
        rate: _share(
            _pick(rows, arm=("carried",), family=(family,), role=roles, rate=(rate,)), "solved"
        )
        for rate in RATES
    }
    best = max(RATES, key=lambda rate: (shares[rate], -rate))
    chosen = _pick(rows, arm=("carried",), family=(family,), role=roles, rate=(best,))
    per_seed = {  # report only: a pooled share can hide one seed at zero
        seed: round(_share([r for r in chosen if r["seed"] == seed], "solved"), 3)
        for seed in sorted({r["seed"] for r in chosen})
    }
    return {
        "shares": shares,
        "rate": best,
        "ok": shares[best] >= PASS_SHARE,
        "solved_share_by_seed": per_seed,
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


def exchangeability(rows, family, rate, plant=None):
    """Does a fresh learner's cost depend on WHICH unmet codes a problem uses? One-way layout over
    (world, labelled block) on the sat slots; pass when F is below the 0.95 quantile. `plant` = (world,
    block): that block's sittings are set to the cap first (the red)."""
    from scipy.stats import f as f_dist

    groups = {}
    for r in _pick(rows, arm=("fresh",), family=(family,), rate=(rate,), role=("keep", "exam")):
        key = (r["world"], r["block"])
        groups.setdefault(key, []).append(CAP if key == plant else r["cost"])
    values = [v for g in groups.values() for v in g]
    grand = statistics.fmean(values)
    between = sum(len(g) * (statistics.fmean(g) - grand) ** 2 for g in groups.values())
    within = sum((v - statistics.fmean(g)) ** 2 for g in groups.values() for v in g)
    df_b, df_w = len(groups) - 1, len(values) - len(groups)
    if within == 0:
        return {"f": None, "ok": between == 0, "groups": len(groups)}
    f = (between / df_b) / (within / df_w)
    critical = float(f_dist.ppf(F_CRITICAL, df_b, df_w))
    return {
        "f": round(f, 3),
        "critical": round(critical, 3),
        "ok": f < critical,
        "groups": len(groups),
    }


def crossover(rows, family):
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
            and (r["generation"] >= pg.SHIFT_AT) == late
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
        "comparisons": {"rate_pairs": 3, "phases": 2, "families_read": len(SHIFTS)},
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


def reading(rows):
    """Every reading of section 8d, in its written order."""
    out = {"levels": {}, "shift": {}}
    sat, train = ("keep", "exam"), ("train",)
    for family in LEVELS:
        control = positive_control(rows, family, sat)
        rate = control["rate"]
        out["levels"][family] = {
            "positive_control_sat": control,
            "positive_control_train": positive_control(rows, family, train),
            "floor_sat": not_free(rows, family, sat, rate, "fresh"),
            "floor_train": not_free(rows, family, train, rate, "fresh"),
            "late_cost_to_lose": not_free(rows, family, sat, rate, "carried", generations=LATE),
            "exchangeable": exchangeability(rows, family, rate),
            "keep_minus_exam_by_generation": gap(rows, family, rate),
            "carried_minus_fresh": carried_against_fresh(rows, family, rate),
        }
    for family in SHIFTS:
        out["shift"][family] = crossover(rows, family)
    # the claim stream's shift: the family with the larger crossover against across-seed noise, tie sep34
    crossing = [f for f in SHIFTS if out["shift"][f]["ok"]]
    out["claim_shift"] = (
        max(crossing, key=lambda f: min(abs(t) for t in out["shift"][f]["t"].values()))
        if crossing
        else None
    )
    return out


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
    if argv[:1] == ["read"]:
        print(json.dumps(reading(load(argv[1])), indent=1, sort_keys=True))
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
        assert level["positive_control_sat"]["ok"] and level["positive_control_train"]["ok"]
        assert (
            level["floor_sat"]["ok"] and level["late_cost_to_lose"]["ok"]
        )  # three teachings: not free
        assert level["exchangeable"]["ok"], level["exchangeable"]
        planted = exchangeability(rows, family, RATES[0], plant=(0, 9))
        assert not planted["ok"], planted
    free = []
    for family in LEVELS:
        free += walk(lambda seed, rate: _Rote(), 0, 0, family, RATES[0])
    assert not not_free(free, "sep4", ("keep", "exam"), RATES[0], "fresh")[
        "ok"
    ]  # red: a free level
    assert not any(
        result["shift"][family]["ok"] for family in SHIFTS
    )  # a rote learner has no best rate
    print(
        f"self-check OK: fixture walk of {len(rows)} sittings; positive control, floor and late-cost "
        "readings pass on a three-teaching rote learner and the floor reds on a one-teaching one; "
        "the planted non-exchangeable block is caught; no crossover on a learner with no rate"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
