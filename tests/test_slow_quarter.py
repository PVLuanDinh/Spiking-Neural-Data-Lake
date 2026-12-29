"""The slow quarter's switch (`make_brain(slow_quarter=True)`), off by default: what it refuses
(rows 1 and 2 of docs/handoff/G5-LEAK-MASK-OWED-1224.md, and the three limits of the signed read,
PR 311). Scratch homes only."""

import pytest
from test_g9_posed_actor import _bind, _episode, _teach

from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.substrate import home

pytestmark = pytest.mark.pool
VRLS = {"reader_code": pp.READER_CODE_VRLS, "arm": "RSTDP_D"}


def _brain(**kwargs):
    from snn_data_lake.engine.brain import make_brain

    return make_brain(seed=0, persist=True, **kwargs)


def _bind_as(brain, monkeypatch, **extra):
    real = brain.bind_part_d_reader
    with monkeypatch.context() as m:
        m.setattr(brain, "bind_part_d_reader", lambda f: real({**f, **extra}))
        return _bind(brain)


def _pool(brain):
    return brain.reservoir.slow_record()


def test_a_new_home_keeps_its_slow_quarter_over_a_restart_and_is_refused_without_it():
    with home.throwaway_home():
        brain = _brain(slow_quarter=True)
        slow = _pool(brain)
        assert (slow["frac"], slow["decay"]) == (0.25, 0.99)
        # marked at birth: a brain killed before its first save still finds its own kind of pool
        assert home.load_state("slow_quarter.json") == {"frac": 0.25, "decay": 0.99}
        assert home.load_state("reservoir_pool.json", default=None) is None
        brain.close()
        again = _brain(slow_quarter=True)
        assert _pool(again) == slow and again.state()["reservoir_restore"] is None
        again.close()
        with pytest.raises(RuntimeError, match="SLOW_QUARTER_HOME"):
            _brain()


@pytest.mark.parametrize("bad", [b"{broken", b'{"slow": 1}'])
def test_a_slow_home_that_lost_its_reservoir_record_is_still_a_slow_home(monkeypatch, bad):
    """Reviewer D (PR 313): a taught reader must never be taken up on the plain pool."""
    with home.throwaway_home():
        brain = _brain(slow_quarter=True)
        slow = _pool(brain)
        _, _, actor = _bind_as(brain, monkeypatch, **VRLS)
        _teach(brain, actor)
        brain.close()
        assert home.save_named_state("reservoir_pool.json", bad)
        with pytest.raises(RuntimeError, match="SLOW_QUARTER_HOME"):
            _brain()
        again = _brain(slow_quarter=True)  # the same pool, from the seed; the loss is named
        assert _pool(again) == slow and again.state()["reservoir_restore"] is not None
        assert list(again._g9_actors) == ["ii.xor"] and again._r2_fault is None
        again.close()


def test_a_slow_home_whose_mark_is_damaged_is_refused_without_the_setting(monkeypatch):
    """Reviewer F (PR 313): the lake skips a record it can't read; the pool's still says slow."""
    with home.throwaway_home():
        brain = _brain(slow_quarter=True)
        _, _, actor = _bind_as(brain, monkeypatch, **VRLS)
        _teach(brain, actor)
        brain.close()
        path = home.knowledge_path()
        with open(path, "rb") as f:
            raw = bytearray(f.read())
        assert raw.count(b"slow_quarter.json") == 1
        raw[raw.find(b"slow_quarter.json")] ^= 1
        with open(path, "wb") as f:
            f.write(raw)
        home._LOG_CACHE.clear()
        assert home.load_named_state("slow_quarter.json") is None
        with pytest.raises(RuntimeError, match="SLOW_QUARTER_HOME"):
            _brain()


def test_a_slow_home_whose_mark_can_not_be_read_is_refused_without_the_setting(monkeypatch):
    """Reviewer E (PR 313): one failed read of the mark leaves the reservoir's own record."""
    real = home.load_named_state

    def fails(name, *args):
        if name == "slow_quarter.json":
            raise OSError("planted")
        return real(name, *args)

    with home.throwaway_home():
        brain = _brain(slow_quarter=True)
        _, _, actor = _bind_as(brain, monkeypatch, **VRLS)
        _teach(brain, actor)
        brain.close()
        monkeypatch.setattr(home, "load_named_state", fails)
        with pytest.raises(RuntimeError, match="SLOW_QUARTER_HOME"):
            _brain()


def test_no_unit_joins_it():
    with home.throwaway_home():
        brain = _brain(slow_quarter=True)
        with pytest.raises(RuntimeError, match="SLOW_QUARTER_JOIN"):
            brain.change_reservoir(lambda pool, ledger: pytest.fail("called"))
        assert brain._r2_fault is None
        brain.close()


def test_a_home_made_without_it_is_refused_with_it():
    with home.throwaway_home():
        brain = _brain()
        assert _pool(brain) is None
        brain.close()
        with pytest.raises(RuntimeError, match="SLOW_QUARTER_HOME"):
            _brain(slow_quarter=True)


def test_a_home_that_holds_anything_but_no_pool_record_is_refused_with_it():
    with home.throwaway_home():
        home.KnowledgeLog().append({"subj": "a", "rel": "is", "obj": "b"})
        with pytest.raises(RuntimeError, match="SLOW_QUARTER_HOME"):
            _brain(slow_quarter=True)


def test_the_live_home_refuses_it(monkeypatch):
    from snn_data_lake.engine.brain import Brain

    monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: True)
    with home.throwaway_home(), pytest.raises(RuntimeError, match="SLOW_QUARTER_LIVE"):
        _brain(slow_quarter=True)


@pytest.mark.parametrize("code", [None, *sorted(set(pp.READER_CODES) - {pp.READER_CODE_VRLS})])
def test_only_the_reader_with_its_own_no_harm_pass_is_bound(monkeypatch, code):
    """Every code a bind row may carry (None: the rank reader) but one, a later code too."""
    extra = {} if code is None else {"reader_code": code}
    with home.throwaway_home():
        brain = _brain(slow_quarter=True)
        rows = len(brain._g9_store.events())
        with pytest.raises(pp.PosedRefused, match="SLOW_QUARTER_READER"):
            _bind_as(brain, monkeypatch, **extra)
        binds = [e for e in brain._g9_store.events()[rows:] if '"op":"bind"' in str(e)]
        assert binds == [] and not brain._g9_actors and brain._r2_fault is None
        brain.close()


def test_an_event_past_80_turns_is_refused_before_anything_is_written(monkeypatch):
    """One turn is one step of the pool. 80 turns are taught; 81 are refused at the door."""
    with home.throwaway_home():
        brain = _brain(slow_quarter=True)
        _, _, actor = _bind_as(brain, monkeypatch, **VRLS)
        probe = _episode()[-1]
        filler = probe._replace(role="context", label=None)
        # the lake's own count: `_g9_store.events()` does not move on a teach (reviewer E)
        before = home.KnowledgeLog()._bin.count()
        _teach(brain, actor, [filler] * 79 + [probe])
        rows, taught = home.KnowledgeLog()._bin.count(), actor.teaches
        assert rows > before
        with pytest.raises(pp.PosedRefused, match="SLOW_QUARTER_EVENT"):
            _teach(brain, actor, [filler] * 80 + [probe])
        assert (home.KnowledgeLog()._bin.count(), actor.teaches) == (rows, taught) and taught == 1
        assert brain._r2_fault is None
        _teach(brain, actor)
        assert actor.teaches == 2
        brain.close()


def test_grids_are_not_read_on_it():
    from snn_data_lake.readout.grid_answer import GridRefused

    with home.throwaway_home():
        brain = _brain(slow_quarter=True)
        with pytest.raises(GridRefused, match="SLOW_QUARTER_READER"):
            brain.answer_grid_task([([[1]], [[1]])], [[[1]]])
        brain.close()
