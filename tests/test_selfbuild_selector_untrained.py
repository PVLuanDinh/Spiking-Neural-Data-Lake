"""G10 owed check (amendment r3, F1 condition 2): is the UNTRAINED selector a uniform random picker?

It is not. With every weight at its initial value and no learning, `propose` is a pure function of
the selector's seed and the menu: it returns the SAME candidate on every call. Both reviewers then
ruled (r3.3) that SHAM-SELECT is this selector with learning off; the last test is its check.
A characterization of the selector as it stands; it changes no behaviour.
"""

from snn_data_lake.infra.brain_native_selfbuild import BrainNativeSelfBuildProposer, SelfBuildSource

IDS = tuple(f"setting-{i}" for i in range(6))


class _Menu(SelfBuildSource):
    name = "fixture-menu"

    def candidates(self, repo):
        return [
            {
                "id": i,
                "source": self.name,
                "target": "src/snn_data_lake/sleep/fixture_target.py",
                "kind": "fixture",
                "rationale": "",
                "edit_fn": lambda root: None,
                "is_applied": lambda repo: False,
            }
            for i in IDS
        ]


def _selector(tmp_path, seed):
    return BrainNativeSelfBuildProposer(
        seed=seed,
        repo=str(tmp_path),
        sources=[_Menu()],
        lake_path=str(tmp_path / f"s{seed}.bin"),
        ids=IDS,
    )


def _pick(sel):
    (c,) = sel.propose(budget=1)
    return c["id"]


def test_untrained_selector_repeats_one_pick_it_is_not_uniform(tmp_path):
    sel = _selector(tmp_path, 0)
    picks = [_pick(sel) for _ in range(12)]
    assert len(set(picks)) == 1  # a uniform picker over 6 would repeat 12 times with p = 6 ** -11


def test_the_fixed_pick_depends_on_the_seed_only(tmp_path):
    firsts = {seed: _pick(_selector(tmp_path, seed)) for seed in range(24)}
    assert len(set(firsts.values())) > 1  # the tie-break is a hash of (seed, id): fixed per seed
    again = tmp_path / "again"
    again.mkdir()
    assert _pick(_selector(again, 0)) == firsts[0]


def test_only_an_outcome_moves_the_pick(tmp_path):
    sel = _selector(tmp_path, 0)
    first = _pick(sel)
    sel.observe([{"id": first, "status": "rolled_back"}])
    assert _pick(sel) != first


def test_learning_off_moves_no_weight(tmp_path):
    """The real selector, never fed an outcome: proposing alone moves no weight."""
    sel = _selector(tmp_path, 0)
    before = dict(sel.weights())
    for _ in range(12):
        sel.propose(budget=3)
    assert dict(sel.weights()) == before and len(set(before.values())) == 1
