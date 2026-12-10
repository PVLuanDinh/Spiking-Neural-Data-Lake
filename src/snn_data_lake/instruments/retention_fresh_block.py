# ruff: noqa: E501
"""The retention fresh-block plan's driver (g3-retention-fresh-block-PLAN-DRAFT-1205.md r2, confirmed by
reviewers A and B; one-grower-t6-fold-1205.md sections 24 to 30). PRE-DATA: written and pushed before any
row. It REFUSES to run the block without the written go (`growth_campaign.preflight`), and the plan's
blocking list (G2's repaired stack, the C16 re-run on it) is not checked by code: the go is given only
when that list is clear.

One row per (seed, cell), appended to OUT.jsonl; a (seed, cell) already in the file is skipped, so a run
cut short is finished by running the same command again (never a retry of a finished row). A (seed, cell)
whose run RAISES gets a crashed row (plan 8a (h)): unread for that seed, never run again, never replaced.

Cells, in the plan's running order:
  C0  c1d alone on a fresh learner (run_arm TARGETED). The positive control.
  C1  i.S0C0 held, c1d grown, no candidate rule.
  F   the own-lines readout switch + the admission assertion over the plain source.
  a   F with the source trained under a fixed input mask on the held texts' silent tie (filler) lines.
  P   cell a on the posed door's stack-free class at 52 lines. Report only.
  b   F with the held texts as label-free negatives in the source. Report only; runs after P.
  L   the own-lines readout switch + units confined to c1d's own word lines. Report only.
  T   C1 on a reader in which silent lines are not read at all. Report only.
  C0s c1d alone on a fresh learner with the own-lines readout switch ON (C0 has it off). Report only:
      it shows whether the switch alone moves c1d's learning; it decides nothing.

Fixture-side switches (nothing in the incumbent learner changes; each puts a subclass on ONE learner
object, never on the base class, so the trial fork's copy carries it; dated 2026-12-05, A+B 18:08Z):
  own_lines(learner)      the paired form: after the whole deposit (stabilizers included) every line whose
                          feature was zero in the taught stimulus is put back on the deposited neuron, with
                          its consolidation cascade and reference weight. Switched on AFTER the held problem
                          is solved, as in the fixture's cell e.active.
  silent_unread(learner)  cell T: a line whose feature is zero gets a rank past every read window (n_in), so
                          neither a label neuron (t_post 6) nor a grown unit (window 12) reads it. On from
                          the learner's construction: the held problem is solved on this reader too.

The admission is the one fixture placement the tests use (site (0.5/14, 1.5/4), the fixture density): map
positions are provisional and have no consumer (one-grower-t2t3-admission-1205.md).

Usage:
  python -m snn_data_lake.instruments.retention_fresh_block OUT.jsonl --go "<the written go>"  9440-9447
  python -m snn_data_lake.instruments.retention_fresh_block --smoke SEED CELL [EPOCHS]  9900-9999 only;
        does it run; prints the row, writes nothing
"""

import copy
import json
import sys
import tempfile
import weakref
from pathlib import Path

from snn_data_lake.growth import grower
from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp

HELD, GROWN = tp.PROBLEMS["i.S0C0"], tp.PROBLEMS["c1d"]
CELLS = ("C0", "C1", "F", "a", "P", "b", "L", "T", "C0s")  # the plan's running order
PREFLIGHT = (
    9950,
    "a",
    3,
)  # (seed outside the block, cell, epochs): the machine check before the block
AMENDMENT_I_BUILT = "5df1e388"  # the commit that built g3-growth-loop.md amendment (i) r2


def _switch(learner, **methods):
    """Put a subclass on THIS ONE learner object (never on the base class: that would switch every
    learner in the process). The trial fork's copy keeps the object's class, so the switch is on the
    trial exactly as on the committed learner; the codec names the class by the base's own name."""
    base = type(learner)
    names = {"__module__": base.__module__, "__qualname__": base.__qualname__}
    learner.__class__ = type(base.__name__, (base,), {**methods, **names})


_ACTIVE = (
    weakref.WeakKeyDictionary()
)  # per learner object: the taught stimulus's word lines, one turn


def own_lines(learner):
    base = type(learner)

    def encode(self, stimulus):
        _ACTIVE[self] = [x != 0 for x in stimulus]
        return base.encode(self, stimulus)

    def _deposit(self, li, code, d):
        cons = None if self.stack is None else self.stack._cons
        neuron = self.neurons[li]
        idle = [k for k, on in enumerate(_ACTIVE[self]) if not on]
        w = list(neuron.w)
        cas = None if cons is None or cons._cas[li] is None else copy.deepcopy(cons._cas[li])
        out = base._deposit(self, li, code, d)
        for k in idle:
            neuron.w[k] = w[k]
            if cons is not None:
                cons._prev[li][k] = w[k]
                if cas is not None:
                    cons._cas[li][k] = cas[k]
        return out

    # the runner refuses F, a, b and L without the attribute
    _switch(learner, encode=encode, _deposit=_deposit, **{gc.OWN_LINES_ATTR: True})


def silent_unread(learner):
    base = type(learner)

    def encode(self, stimulus):
        return [
            self.n_in if x == 0 else r
            for x, r in zip(stimulus, base.encode(self, stimulus), strict=True)
        ]

    _switch(learner, encode=encode)


def build(seed, cell):
    if cell == "P":
        from snn_data_lake.instruments.g5_part_d_cells import _learner
        from snn_data_lake.readout import _IXN_INTENTS
        from snn_data_lake.readout import inseparable_problem as ip

        return _learner(_IXN_INTENTS, ip.N_IN, seed)
    learner = tp.canonical_incumbent(seed)
    if cell == "T":
        silent_unread(learner)
    return learner


def _ledger_counts(ledger, pid):
    rows = [r for r in ledger.rows() if r.get("problem_id") == pid]
    trials = [r for r in rows if r.get("kind") == grower.TRIAL_KIND]
    spends = [r for r in rows if r.get("op") == "spend"]
    return {
        "units_born": sum(r.get("kind") == "unit" for r in rows),
        "units_retired": sum(r.get("kind") == "unit_retire" for r in rows),
        "trials_refused_retention": sum(str(r["reason"]).startswith("retention") for r in trials),
        "commits": [r["report"] for r in rows if r.get("kind") == grower.COMMIT_KIND],
        "blocked_rows": [
            {k: r[k] for k in ("refused_trials", "budget_unspent")}
            for r in rows
            if r.get("kind") == grower.BLOCKED_KIND
        ],
        "draws": [
            {
                k: r[k]
                for k in ("draws", "candidates", "refused", "excitatory", "inhibitory", "short")
                if k in r
            }
            for r in spends
            if "draws" in r
        ],
    }


def run(seed, cell, *, epochs=gc.EPOCHS, claimed=False):
    admission = gl.make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=seed,
    )
    learner = build(seed, cell)
    row = {
        "seed": seed,
        "cell": cell,
        "epochs_per_attempt": epochs,
        "stack": learner.stack is not None,
        "placement": "PROVISIONAL fixture map positions (site 0.5/14, 1.5/4; fixture density), no consumer",
    }
    with tempfile.TemporaryDirectory() as home:
        ledger = gl.Ledger(Path(home) / "l.bin", gl.BudgetValues(first=tp.FIRST_BUDGET, beta=None))
        if cell in ("C0", "C0s"):
            if cell == "C0s":
                own_lines(learner)
            arm = gc.ArmLearner(learner, GROWN, seed)
            out = gc.run_arm("TARGETED", arm, ledger, admission=admission, epochs=epochs)
        else:
            first = gc.ArmLearner(learner, HELD, seed)
            row["held_solved"] = bool(first.attempt(400))
            if row["held_solved"]:  # A+B 2026-12-06: the held baseline is written AT the solve,
                # before any other step (record section 38a; the plan's attempt(400) is unchanged)
                grower.Grower.over_ledger(ledger).snapshot_off_loop_solve(first, HELD.id)
            base = first.held_read()
            row["held_right_at_pose"] = sum(base)
            if not row["held_solved"]:
                return {**row, "unread": "the held problem was not solved on this cell's learner"}
            if cell in ("F", "a", "P", "b", "L"):
                own_lines(learner)
            arm = gc.ArmLearner(learner, GROWN, seed)
            wrong, reading = [], arm._validation_solved

            def epoch_end():  # report only: held items read wrong at every epoch end inside a trial
                now = first.held_read(arm.learner)  # the trial's state while one is open
                wrong.append(sum(was and not is_ for was, is_ in zip(base, now, strict=True)))
                return reading()

            arm._validation_solved = epoch_end
            kind = {"T": "C1", "P": "a"}.get(cell, cell)
            out = gc.run_held_arm(
                kind, arm, ledger, [first], admission=admission, epochs=epochs, claimed=claimed
            )
            row["held_wrong_by_epoch"] = wrong
            row["held_wrong_worst_inside_a_trial"] = max(wrong, default=0)
        return {
            **row,
            **out,
            **_ledger_counts(ledger, GROWN.id),
            "units_kept": len(arm.segment),
            "epochs_taught": arm.epochs_taught,
            "c1d_right_of_32": arm.retention_read(),
        }


def main(argv):
    if argv[:1] == ["--smoke"]:
        seed, cell = int(argv[1]), argv[2]
        if seed not in gc.RED_SEEDS:
            raise SystemExit(f"a smoke run takes a seed of 9900-9999 only, got {seed}")
        print(json.dumps(run(seed, cell, epochs=int(argv[3]) if argv[3:] else 5), sort_keys=True))
        return
    out, go = Path(argv[0]), argv[argv.index("--go") + 1] if "--go" in argv else None
    seeds = gc.RETENTION_SEEDS
    gc.preflight(seeds, go=go)  # the exact block and the written go, or PermissionError
    print(
        f"block {seeds[0]}-{seeds[-1]} (reserve {gc.RETENTION_RESERVE_SEEDS[0]}-{gc.RETENTION_RESERVE_SEEDS[-1]}), "
        f"board line {gc.RETENTION_BOARD_CLAIM['line']} sha256 {gc.RETENTION_BOARD_CLAIM['sha256']}; "
        f"amendment (i) built at {AMENDMENT_I_BUILT}; stop rule {grower.REFUSED_IN_A_ROW} in a row; "
        f"draw cap {gc.SILENT_DRAWS} x 9"
    )
    done = set()
    if out.exists():
        done = {(r["seed"], r["cell"]) for r in map(json.loads, out.read_text().splitlines())}
    # plan 8a (i) (A, 18:37Z): every exception in the block is a crashed row that is never replaced,
    # so ONE smoke run on a seed outside the block, on this machine, comes before any block seed.
    # A smoke that raises stops here: no block seed is run and no row is written
    try:
        run(*PREFLIGHT[:2], epochs=PREFLIGHT[2], claimed=True)  # the block path, snapshot required
    except Exception as exc:
        raise SystemExit(
            f"preflight smoke {PREFLIGHT} raised ({type(exc).__name__}: {exc}); no block seed was run"
        ) from exc
    for cell in CELLS:
        for seed in seeds:
            if (seed, cell) not in done:
                try:
                    row = run(seed, cell, claimed=True)  # block seeds: snapshot required
                except Exception as exc:  # plan 8a (h): a CRASHED row; this (seed, cell) is never
                    # run again (the resume keys on written rows) and never replaced
                    row = {
                        "seed": seed,
                        "cell": cell,
                        "crashed": True,
                        "unread": "crashed row (plan 8a (h)): the cell is unread for this seed",
                        "reason": f"{type(exc).__name__}: {exc}",
                    }
                with out.open("a", encoding="utf-8") as fh:
                    fh.write(json.dumps(row, sort_keys=True) + "\n")


def _selfcheck():
    """Bare invocation (promoted 2026-12-10 from specs/022 evidence, P4c; the copy the plan froze is
    pinned at f517a617fbc7): the block refuses without the written go, and the switch goes on ONE
    learner object, never on its class."""
    try:
        gc.preflight(gc.RETENTION_SEEDS, go=None)
    except PermissionError:
        pass
    else:
        raise AssertionError("the block ran without the written go")
    learner = build(min(gc.RED_SEEDS), "C0")
    base = type(learner)
    own_lines(learner)
    assert type(learner) is not base and not hasattr(base, gc.OWN_LINES_ATTR)
    print("retention_fresh_block self-check OK")


if __name__ == "__main__":
    main(sys.argv[1:]) if sys.argv[1:] else _selfcheck()
