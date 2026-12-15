"""Never-forget reds on REAL posed problems for the incumbent label learner (2026-12-11, T131 thread, from G5's
fixture finding on PR 25 35d8a7a3). Teach P1 to a stable solve through the taught-problem Reader, then teach
another problem P2 for 1,200 events; P1's validation split must still be solved.

Measured on fixture seeds 8000 and 8900 (docs/handoff/readout-encoding/NEVER-FORGET-POSED-STACK-1211.md):
- same labels (GOAL/GREET), live default stack (canonical_incumbent): P1 lost on 30 of 30 clean pairs;
  the stack's E/I trim alone loses it; with no stack it is kept 30 of 30.
- P2 answers mapped to new intents (INTEROCEPT/MEMORY), no stack: P1 lost on 22 of 30; with the stack kept 30 of 30.
Both are forgetting in effect (G-R9 (v)); strict xfail until a fix lands. Pairs are chosen so P2's teaching shares
no probe text with P1's validation split (a shared text with another label is a correction, not forgetting)."""

import pytest

from snn_data_lake.readout import taught_problems as tp

SEED = 8000
NEW = {"GREET": "INTEROCEPT", "GOAL": "MEMORY"}


def _p1_kept(p1_id, p2_id, *, stack, mapped, n_later=1200):
    unit = tp.canonical_incumbent(SEED)
    if not stack:
        unit.stack = None
    reader = tp.Reader(unit)
    p1, p2 = tp.PROBLEMS[p1_id], tp.PROBLEMS[p2_id]
    run = 0
    for epoch in p1.teach_epochs(SEED, 40):
        for ep in epoch:
            reader.teach(ep, ep[-1].label)
        ok = tp.solved(p1, SEED, "validation", tp.read_split(p1, SEED, "validation", reader.route))
        run = run + 1 if ok else 0
        if run >= tp.STABLE:
            break
    assert run >= tp.STABLE, "setup: P1 must be solved before P2 is taught"
    n = 0
    while n < n_later:
        for epoch in p2.teach_epochs(SEED, 200):
            for ep in epoch:
                reader.teach(ep, NEW[ep[-1].label] if mapped else ep[-1].label)
                n += 1
                if n >= n_later:
                    break
            if n >= n_later:
                break
    return tp.solved(p1, SEED, "validation", tp.read_split(p1, SEED, "validation", reader.route))


def test_no_stack_same_labels_keeps_the_solved_problem():
    assert _p1_kept("ac1d", "c1d", stack=False, mapped=False)


@pytest.mark.xfail(strict=True, reason="finding 2026-12-11: the live default stack loses a solved posed problem "
                   "when another problem with the same labels is taught (E/I trim; 30 of 30 clean pairs)")
def test_default_stack_same_labels_keeps_the_solved_problem():
    assert _p1_kept("ac1d", "c1d", stack=True, mapped=False)


@pytest.mark.xfail(strict=True, reason="finding 2026-12-11: with no stack, teaching new labels on shared lines "
                   "loses a solved posed problem (22 of 30 clean pairs by 1,200 events)")
def test_no_stack_new_labels_keeps_the_solved_problem():
    assert _p1_kept("ac1d", "c1d", stack=False, mapped=True)


def test_default_stack_new_labels_keeps_the_solved_problem():
    assert _p1_kept("ac1d", "c1d", stack=True, mapped=True)
