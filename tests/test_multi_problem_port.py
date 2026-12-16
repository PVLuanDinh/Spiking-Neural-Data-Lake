"""Multi-problem posed port, build step 1 (design: multi-problem-port-design-1205.md on PR 30,
confirmed by reviewers A and B at b86631ef; build record multi-problem-port-build-1205.md).
R-SINGLE-IDENTICAL first: one problem, default wiring, the actor's answers and full state are
byte-identical to the single-actor build before the port existed. The golden digest below was
recorded before any port code by `_trace` itself (see GOLDEN)."""

import hashlib
import json

import pytest
from test_g9_posed_actor import _admit, _bind, _episode, _teach
from test_r2_replay_hydration import _private_brain

#: sha256 of `_trace` (source receipts dropped), recorded 2026-12-05 on 7d25db27 (after the PR 48
#: merge, before any port code); equal on 71b99aeb, so the retire fix changed nothing on this path
#: (merge invariance is NOT shown: both commits sit on merge cb5c50db). The first golden
#: (c4987487...) hashed source receipts and went red on the retire fix alone.
#: A cloud value: re-check it on Luan's machine before relying on it there.
#: RE-PINNED 2026-12-06 for the PR 36 density adoption (1.1e5 per mm^2 replaces the 2.7e4 fixture,
#: merged at 1c1a0ef5): the ONLY differing values in the trace are the birth rows' x_um / y_um (56
#: values, factor 0.495); with the fixture density put back the trace hashes to the old golden
#: 30ebdfec exactly (red below), so the identity claim is unchanged; each moved value follows the
#: density law (red below). A CLOUD value: re-check on Luan's machine (owed in BATTERY-OWED-PR23,
#: before the final battery and before anything heads for main).
#: RE-PINNED 2026-12-06 for ruling H (PR 48 a5d75483, merged into PR 23 at b79cb56f): the read
#: in the trace is now a cold judged read (read_v 2): it leaves the port and actor clock as found.
#: Every answer is unchanged; the only moved values are the read step's port clock, pending, post,
#: last_event_id (and the actor clock), carried into the later steps (24, 24 and 39 values; float
#: rounding on two eligibility entries at teach3). With the pre-H read put back the trace hashes to
#: the pre-H goldens exactly (red below). A CLOUD value: re-check on Luan's machine (owed).
#: PIN RULE (A+B 2026-12-06 05:34Z, adopted): the byte pins are values of ONE platform, keyed
#: by `trace_compare.platform_key()` (OS + native sha256 prefix + BLAS); Luan's machine is the
#: authority; an unknown key FAILS. They are a per-platform regression tripwire; the identity
#: claims ("moved only by H", "moved only by density", "flag on equals flag off") are the RELATIVE
#: reds below, which need no pin. Cloud vs Luan's Windows (2f14d64e, signed 05:36Z): no
#: structural or discrete leaf differs; 20 float leaves differ in the last bit (one decayed
#: eligibility entry, input 156).
#: The Windows key is added when the steps 6-8 owner records it with its full env on the machine.
PINS = {
    "linux|native:62bb43d42ca5|blas:scipy-openblas 0.3.34.237.2": {  # the cloud key
        "GOLDEN_AT_FIXTURE_DENSITY_PRE_H": (
            "30ebdfec041cde8d71e58c29b7e0fd64501ebadd91ac2252d5ceb9672f4969f0"
        ),
        "GOLDEN_PRE_H": "5ed887d42c952f29429aca2dc1340e1b40ae6003d905520624a74c558f5a6809",
        "GOLDEN_AT_FIXTURE_DENSITY": (
            "e37c29f35ada16316b7dcacc39d071af42915be6308fc61a4d5b306645c5dfb2"
        ),
        "GOLDEN_PRE_TRACE": "0aa08f9436c4bfdc2ef8895f7f037ee58d42a85eef1242a5b62fce238f38c2e9",
        # eligibility row r1 re-pin (2026-12-06, A+B 21:42Z): the marker field + one trace per event
        "GOLDEN": "24269d38a791cd416cdf96cd49ec698901e937995cb63dd52219b9071413d762",
    },
    # Luan's Windows machine (the authority), recorded 2026-12-06 at 33f259db, .venv-lake:
    # CPython 3.14.6 free-threading, torch 2.11.0+cu128, NORD_GPU unset; relative reds green
    "win32|native:918dabe93a8c|blas:scipy-openblas 0.3.33.112.0": {
        "GOLDEN_AT_FIXTURE_DENSITY_PRE_H": (
            "96a87b02246822bd2d78f713fbc89c14bbac2c31861081f3868ecf4fd1b73a6c"
        ),
        "GOLDEN_PRE_H": "ef9ed198b43be879a99e7cdabf9dda46e20e7e9aac5795ff005fdb7db2ec6f5b",
        "GOLDEN_AT_FIXTURE_DENSITY": (
            "92c2416b5eb06652402dcd62b454066ff02d7fcf5985f997b46c820a0d859139"
        ),
        "GOLDEN_PRE_TRACE": "c430008153598f76ffd7fadb273022060452497813859a94d3e470c2d0984d20",
        # eligibility row r1 value, measured on Luan's machine 2026-12-11 (land-g3-fixes-1211)
        "GOLDEN": "07d2eee392405392ce60d8c1c1c6b2e75692c2e68db51eda4c76b1ed4c9501fc",
    },
    # Luan's Windows machine, recorded 2026-12-11 on land-g3-fixes-1211 (.venv-lake, CPython 3.14.6
    # free-threading, torch 2.11.0+cu128): native 0eeb272decfa is the battery's rebuild of the same
    # native/ source as 918dabe93a8c at the land-g3-1210 path; every pre-existing value reproduced
    "win32|native:0eeb272decfa|blas:scipy-openblas 0.3.33.112.0": {
        "GOLDEN_AT_FIXTURE_DENSITY_PRE_H": (
            "96a87b02246822bd2d78f713fbc89c14bbac2c31861081f3868ecf4fd1b73a6c"
        ),
        "GOLDEN_PRE_H": "ef9ed198b43be879a99e7cdabf9dda46e20e7e9aac5795ff005fdb7db2ec6f5b",
        "GOLDEN_AT_FIXTURE_DENSITY": (
            "92c2416b5eb06652402dcd62b454066ff02d7fcf5985f997b46c820a0d859139"
        ),
        "GOLDEN_PRE_TRACE": "c430008153598f76ffd7fadb273022060452497813859a94d3e470c2d0984d20",
        # eligibility row r1 value, measured on Luan's machine 2026-12-11 (land-g3-fixes-1211)
        "GOLDEN": "07d2eee392405392ce60d8c1c1c6b2e75692c2e68db51eda4c76b1ed4c9501fc",
    },
    # re-pinned 2026-12-16 win32 build key 9928c813e5e4 on bf01e2b4f (ORACLE ROUTE R3): the
    # capture (tests/capture_win32_pins_1215.py, both PC lanes byte-identical) equals the
    # 23899e6d3eb6 values below on all five.
    "win32|build:9928c813e5e4|blas:scipy-openblas 0.3.34.237.2": {
        "GOLDEN_AT_FIXTURE_DENSITY_PRE_H": (
            "96a87b02246822bd2d78f713fbc89c14bbac2c31861081f3868ecf4fd1b73a6c"
        ),
        "GOLDEN_PRE_H": "ef9ed198b43be879a99e7cdabf9dda46e20e7e9aac5795ff005fdb7db2ec6f5b",
        "GOLDEN_AT_FIXTURE_DENSITY": (
            "92c2416b5eb06652402dcd62b454066ff02d7fcf5985f997b46c820a0d859139"
        ),
        "GOLDEN_PRE_TRACE": "c430008153598f76ffd7fadb273022060452497813859a94d3e470c2d0984d20",
        "GOLDEN": "07d2eee392405392ce60d8c1c1c6b2e75692c2e68db51eda4c76b1ed4c9501fc",
    },
    # Luan's Windows machine, re-pinned 2026-12-15 win32 key 23899e6d3eb6 on fd7255c2a (refit_seed,
    # oracle fix row step 3): CPython 3.15.3 free-threading, lane pyd reused (native/ unchanged);
    # tests/capture_win32_pins_1215.py on f0ea04b7; every value equals the earlier win32 keys'
    "win32|native:23899e6d3eb6|blas:scipy-openblas 0.3.34.237.2": {
        "GOLDEN_AT_FIXTURE_DENSITY_PRE_H": (
            "96a87b02246822bd2d78f713fbc89c14bbac2c31861081f3868ecf4fd1b73a6c"
        ),
        "GOLDEN_PRE_H": "ef9ed198b43be879a99e7cdabf9dda46e20e7e9aac5795ff005fdb7db2ec6f5b",
        "GOLDEN_AT_FIXTURE_DENSITY": (
            "92c2416b5eb06652402dcd62b454066ff02d7fcf5985f997b46c820a0d859139"
        ),
        "GOLDEN_PRE_TRACE": "c430008153598f76ffd7fadb273022060452497813859a94d3e470c2d0984d20",
        "GOLDEN": "07d2eee392405392ce60d8c1c1c6b2e75692c2e68db51eda4c76b1ed4c9501fc",
    },
}


def _pin(name):
    from trace_compare import keyed_pin

    return keyed_pin(PINS, name)


def _pre_h_read(monkeypatch):
    """Put back the pre-H read: the Brain's read without read_v, and the live door's check off (a
    pre-H writer), so the read runs with carried semantics as it did before b79cb56f."""
    from snn_data_lake.engine.brain import Brain
    from snn_data_lake.readout import posed_problem

    real = Brain.read_part_d_episode

    def read(self, *a, **k):
        apply = self._g9_apply_source
        self._g9_apply_source = lambda value, **kw: apply(
            {key: v for key, v in value.items() if key != "read_v"}, **kw
        )
        try:
            return real(self, *a, **k)
        finally:
            del self._g9_apply_source

    monkeypatch.setattr(Brain, "read_part_d_episode", read)
    monkeypatch.setattr(posed_problem, "live_read_ok", lambda value: True)


def _pre_trace(monkeypatch):
    """Put back the pre-marker port rule (eligibility row r1): no marker on binds, no refusal of a
    pre-marker teach, so the port decays by the clock gap as before."""
    from snn_data_lake.engine.brain import Brain
    from snn_data_lake.readout.posed_problem import PosedActor

    monkeypatch.setattr(Brain, "_g9_trace_marker", lambda self, value, mode: value)
    monkeypatch.setattr(PosedActor, "stale_trace_learner", lambda self: False)


def _no_receipt(value):
    """Drop every ``source_receipt`` (a hash of the source files): the red pins behaviour and
    state, and must not turn red on a source edit that changes neither."""
    if isinstance(value, dict):
        return {k: _no_receipt(v) for k, v in value.items() if k != "source_receipt"}
    if isinstance(value, (list, tuple)):
        return [_no_receipt(v) for v in value]
    return value


def _trace(private=None):
    """Bind ii.xor (2 born units), teach twice, read once with learning off, admit one unit, teach
    again: every answer and the actor's full state_dict after each step, as one canonical string."""
    from snn_data_lake.readout.taught_problems import Turn

    out = []
    with (private or _private_brain)() as (brain, _):
        ledger, _factory, actor = _bind(brain)

        def snap(tag, answer=None):
            out.append([tag, answer, _no_receipt(actor.state_dict())])

        snap("bind")
        snap("teach1", _teach(brain, actor))
        snap("teach2", _teach(brain, actor))
        episode = tuple(Turn(t.text, t.role, None) for t in _episode())
        answer = brain.read_part_d_episode(
            actor.factory["problem_id"],
            episode,
            neuron_mask=[False] * len(actor.reader.learner.neurons),
            return_mask=[False] * len(actor.port.rows),
            return_neutered=False,
        )
        snap("read", answer)
        _admit(brain, ledger, actor)
        actor = brain._g9_actors[actor.factory["problem_id"]]
        snap("admit")
        snap("teach3", _teach(brain, actor))
    return json.dumps(out, sort_keys=True, default=repr)


def test_r_single_identical_one_problem_default_wiring():
    digest = hashlib.sha256(_trace().encode()).hexdigest()
    assert digest == _pin("GOLDEN"), digest


def test_the_golden_moved_only_by_the_density_adoption(monkeypatch):
    """The re-pin is the density's doing alone: at the old 2.7e4 fixture density the trace is the
    golden recorded before the adoption, byte for byte."""
    import test_g9_posed_actor

    monkeypatch.setattr(test_g9_posed_actor, "DENSITY_FIXTURE_PER_MM2", 2.7e4)
    _pre_trace(monkeypatch)  # recorded before the eligibility row
    assert hashlib.sha256(_trace().encode()).hexdigest() == _pin("GOLDEN_AT_FIXTURE_DENSITY")
    _pre_h_read(monkeypatch)  # and with the pre-H read too: the golden recorded before both
    assert hashlib.sha256(_trace().encode()).hexdigest() == _pin("GOLDEN_AT_FIXTURE_DENSITY_PRE_H")


def test_the_golden_moved_only_by_ruling_h(monkeypatch):
    """The H re-pin is the cold read's doing alone: with the pre-H read put back, the trace is the
    golden pinned before the H merge, byte for byte."""
    _pre_trace(monkeypatch)  # recorded before the eligibility row
    _pre_h_read(monkeypatch)
    assert hashlib.sha256(_trace().encode()).hexdigest() == _pin("GOLDEN_PRE_H")


def test_the_golden_moved_only_by_the_eligibility_row(monkeypatch):
    """The r1 re-pin is the eligibility row's doing alone: with the pre-marker rule put back, the
    trace is the golden pinned before it, byte for byte (put-back red, A+B 21:42Z)."""
    _pre_trace(monkeypatch)
    assert hashlib.sha256(_trace().encode()).hexdigest() == _pin("GOLDEN_PRE_TRACE")


#: ruling H's differing leaves (port trace steps: 0 bind, 1 teach1, 2 teach2, 3 read, 4 admit, 5
#: teach3; the trace ENDS at teach3, so nothing carries forward past it), recorded in the cloud and
#: re-run on Luan's machine. WHY teach3's two eligibility entries and the two weights their reward
#: step deposits move: the pre-H read was WARM and left its spike-time records behind (port `pre` /
#: `post`: rows 2-3 last pre spike 770 instead of 513, output post times, and 6 pending arrivals
#: instead of 4); teach3's R-STDP pairs its spikes with those records, each term decayed over the
#: ~257-step gap, so rows 6-7 gain a ~4e-15 eligibility term (measured 4.1e-15) and the weights
#: ~2.5e-16. The cold read (H) clears pre, post and pending, so the pairing is absent. Nothing else
#: moves: every other weight and eligibility leaf is bit-equal (A+B 05:40Z).
H_MOVES = {
    3: {"clock", "port.clock", "port.last_event_id", "port.pending", "port.pre", "port.post"},
    4: {"clock", "port.clock", "port.last_event_id", "port.pending", "port.pre", "port.post"},
    5: {
        "clock",
        "port.clock",
        "port.pending",
        "port.pre",
        "port.post",
        "port.eligibility",
        "port.weights",
    },
}
#: the exact rows allowed to move in the two float classes, at teach3 only, with the absolute bound
H_ROWS, H_BOUND = {"port.eligibility": {6, 7}, "port.weights": {6, 7}}, 1e-13


def _field(path):
    """'[k][2]/clock' -> 'clock'; '[k][2]/port/tree/attrs/pre[3]' -> 'port.pre'."""
    rest = path.split("]", 2)[2].lstrip("/")
    head = rest.split("/")[0].split("[")[0]
    if head == "port":
        return "port." + rest.split("/")[3].split("[")[0]
    return head


def test_relative_ruling_h_moved_only_the_named_leaves(monkeypatch):
    """The identity claim for H, RELATIVE on one machine (no pin): the trace against the same trace
    with the pre-H read put back differs only in `H_MOVES`; every answer is equal; the read step
    moved its clocks (H did something); the teach3 eligibility/weight entries differ only in float
    rounding."""
    from trace_compare import leaf_diff

    new = json.loads(_trace())
    _pre_h_read(monkeypatch)
    old = json.loads(_trace())
    diffs = leaf_diff(new, old)
    assert [s[:2] for s in new] == [s[:2] for s in old]  # step tags and every answer
    assert len(new) == 6 and new[-1][0] == "teach3"  # the trace ends at teach3: no carry-forward
    seen, rows = {}, {}
    for path, a, b in diffs:
        step = int(path[1 : path.index("]")])
        field = _field(path)
        assert field in H_MOVES.get(step, ()), (path, a, b)
        seen.setdefault(step, set()).add(field)
        if field in H_ROWS:  # exact rows, teach3 only, absolute bound; every other row bit-equal
            row = int(path[path.rindex("[") + 1 : -1])
            assert step == 5 and row in H_ROWS[field], (path, a, b)
            assert abs(a - b) <= H_BOUND, (path, a, b)
            rows.setdefault(field, set()).add(row)
    assert {"clock", "port.clock"} <= seen.get(3, set())
    # B: a weight moves only where its eligibility moved
    assert rows.get("port.weights", set()) <= rows.get("port.eligibility", set()), rows


def test_every_moved_value_follows_the_density_law(monkeypatch):
    """C (2026-12-06): each birth-row x_um / y_um in the trace equals the value at the old fixture
    density times sqrt(2.7e4 / 1.1e5) (0.4954), within float rounding, and nothing else moved."""
    import math

    import test_g9_posed_actor

    from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2

    new = json.loads(_trace())
    monkeypatch.setattr(test_g9_posed_actor, "DENSITY_FIXTURE_PER_MM2", 2.7e4)
    old = json.loads(_trace())
    ratio, moved, other = math.sqrt(2.7e4 / DENSITY_ASSUMED_PER_MM2), [], []

    def walk(a, b, path):
        if isinstance(a, dict):
            assert set(a) == set(b), path
            for k in a:
                walk(a[k], b[k], f"{path}/{k}")
        elif isinstance(a, list):
            assert len(a) == len(b), path
            for i, (x, y) in enumerate(zip(a, b, strict=True)):
                walk(x, y, f"{path}[{i}]")
        elif a != b:
            (moved if path.endswith(("position[2]", "position[3]")) else other).append((path, a, b))

    walk(old, new, "")
    assert not other and len(moved) == 56
    for path, a, b in moved:
        assert math.isclose(b, a * ratio, rel_tol=1e-12, abs_tol=1e-12), (path, a, b)


def _always(source, unit):
    return True


def _also_always(source, unit):
    return True


def _never(source, unit):
    return False


def _kw_defaulted(source, unit, *, thr=0.3):
    return thr > 0


def _port_args():
    """GrownReturnPort arguments from a real bound ii.xor actor (fixture units)."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        f = actor.port.factory
        return (
            actor.units,
            dict(f["birth_rows"]),
            tuple(f["sources"]),
            dict(f["signs"]),
            f["attachments"],
            f["rule"],
        )


def test_r_wiring_default_none_and_always_true_build_the_same_rows():
    """R-WIRING-DEFAULT (design r2 item 2). wiring=None adds nothing to the port's state (the None
    path is the R-SINGLE-IDENTICAL path). An always-true predicate keeps every row: state equal to
    None's except the two keys r2 requires it to record (its identity, the rows it refused = []).
    An always-false predicate yields no return rows and says so."""
    from snn_data_lake.growth.grown_code import GrownReturnPort

    args = _port_args()
    plain = GrownReturnPort(*args)
    default = GrownReturnPort(*args, wiring=None)
    wired = GrownReturnPort(*args, wiring=_always)
    assert default.state_dict() == plain.state_dict() and "wiring" not in plain.factory
    assert (
        wired.factory["wiring"] == f"{__name__}:_always" and wired.factory["wiring_refused"] == []
    )
    # every state key except the two recorded identity keys is byte-identical (A+B fold 1)
    rest = {k: v for k, v in wired.factory.items() if k not in ("wiring", "wiring_refused")}
    assert json.dumps(rest, sort_keys=True) == json.dumps(plain.factory, sort_keys=True)
    from snn_data_lake.growth.grown_code import PORT_STATE_KEYS

    keys = PORT_STATE_KEYS
    assert sorted(vars(wired)) == sorted(vars(plain))

    def bytes_of(port):  # the dense saved form (episode vectors are sparse since 2d-i)
        flat = port._flat().__dict__
        return json.dumps({k: flat[k] for k in keys if k != "factory"})

    assert bytes_of(wired) == bytes_of(plain)
    # and every read output: the context read at the same start, neutered and not
    for neutered in (False, True):
        a = plain.context(args[0], 0.0, neutered=neutered)
        assert json.dumps(wired.context(args[0], 0.0, neutered=neutered)) == json.dumps(a)
    with pytest.raises(ValueError, match="wiring refused every return row"):
        GrownReturnPort(*args, wiring=_never)


def test_r_wiring_identity_restore_with_another_predicate_is_refused():
    """R-WIRING-IDENTITY (design r2): restore refuses a carrier saved under a different predicate,
    in both directions, and accepts its own."""
    from snn_data_lake.growth.grown_code import GrownReturnPort

    args = _port_args()
    wired = GrownReturnPort(*args, wiring=_always)
    GrownReturnPort(*args, wiring=_always).load_state_dict(wired.state_dict())  # control
    for other in (GrownReturnPort(*args), GrownReturnPort(*args, wiring=_also_always)):
        with pytest.raises(ValueError, match="provenance changed"):
            other.load_state_dict(wired.state_dict())


def test_r_wiring_refuses_a_predicate_its_name_does_not_identify():
    """A's pin (2026-12-05): a lambda, a partial, a closure, a nested function or one with a
    default carries parameters `module:qualname` does not record, so each is refused."""
    import functools

    from snn_data_lake.growth.grown_code import GrownReturnPort

    args = _port_args()

    def nested(source, unit):
        return True

    flag = True

    def closure(source, unit):
        return flag

    def defaulted(source, unit, keep=True):
        return keep

    class Callable:
        def __call__(self, source, unit):
            return True

    for bad in (
        lambda source, unit: True,
        functools.partial(_also_always),
        nested,
        closure,
        defaulted,
        _kw_defaulted,
        Callable(),
    ):
        with pytest.raises(ValueError, match="plain module-level function"):
            GrownReturnPort(*args, wiring=bad)
    GrownReturnPort(*args, wiring=_always)  # control


# ---- step 2a: the return port's learned half and the actor's episode view (A+B 21:22Z) ----------
def test_2a_the_episode_view_holds_no_learned_value():
    """B: static red on the view's fields; the learned half holds only learned fields, and it is
    the population's (one object, not a copy)."""
    from snn_data_lake.growth.grown_code import PORT_EPISODE_KEYS, PORT_LEARNED_KEYS

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        port = actor.port
        assert set(vars(port)) == {"_learned", *PORT_EPISODE_KEYS}
        assert set(vars(port._learned)) == set(PORT_LEARNED_KEYS)
        assert actor.population.learned is port._learned
        assert actor.reader.return_port is port


def test_2a_the_saved_port_is_the_pre_split_carrier_key_for_key():
    """A: view state + learned state = the old port's carrier, keys listed in the pre-split order
    (the bytes are pinned by R-SINGLE-IDENTICAL, whose golden predates the split)."""
    from snn_data_lake.growth.grown_code import PORT_STATE_KEYS

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        tree = actor.port.state_dict()["tree"]
        assert tree["__cls__"] == "snn_data_lake.growth.grown_code.GrownReturnPort"
        assert list(tree["attrs"]) == list(PORT_STATE_KEYS)
        assert PORT_STATE_KEYS == (
            "factory",
            "rows",
            "weights",
            "eligibility",
            "pre",
            "post",
            "pending",
            "clock",
            "last_event_id",
            "reset_count",
        )


def test_2a_one_views_episode_does_not_reach_anothers_read():
    """B: a second view on the same learned half reads byte-identically whether or not the first
    view's episode state moved in between (planted arrival and trace on the first view; the
    two-actor form of this red comes with step 2b)."""
    args = _port_args()
    from snn_data_lake.growth.grown_code import PORT_EPISODE_KEYS, GrownReturnPort

    a = GrownReturnPort(*args)
    b = a.view()
    assert b._learned is a._learned
    assert all(
        getattr(a, k) is not getattr(b, k) for k in ("eligibility", "pre", "post", "pending")
    )
    units = args[0]
    before = json.dumps(b.context(units, 0.0))
    a.pending.append((0, 1.0))  # PLANTED: an arrival in A's episode
    a.eligibility[0] = 0.5
    a.clock = 3.0
    assert json.dumps(b.context(units, 0.0)) == before
    assert {k: getattr(b, k) for k in PORT_EPISODE_KEYS} != {
        k: getattr(a, k) for k in PORT_EPISODE_KEYS
    }


def test_2a_a_failed_apply_restores_the_learned_weights_in_place():
    """Found while planning 2d (2026-12-05): apply's rollback assigned `self.weights`, a read-only
    view since 2a, so a failing apply raised AttributeError instead of rolling back. Planted fault:
    the last-step validation raises after a deposit; the weights list (the SAME object the
    population holds) is back to its old values and the original error propagates."""
    from snn_data_lake.growth.grown_code import GrownReturnPort

    args = _port_args()
    port = GrownReturnPort(*args)
    weights = port._learned.weights
    before = list(weights)
    units = args[0]
    t0 = {u.unit_id: 1 for u in units}

    def boom():
        raise RuntimeError("planted")

    port._validate_state = boom
    with pytest.raises(RuntimeError, match="planted"):
        port.apply(
            event_id="e1",
            units=units,
            packet=(port.factory["sources"][0], 0.5),
            target_latencies=t0,
            start=0.0,
            end=20.0,
            reward=1.0,
            learn=True,
            eligible=(True,) * len(port.rows),
        )
    assert port._learned.weights is weights and weights == before


# ---- step 2d-i: sparse episode views (A+B 21:56Z) -----------------------------------------------
def test_2di_a_sparse_view_saves_the_dense_carrier_and_holds_only_active_rows():
    """A: the sparse view equals the dense all-rows form byte for byte (its saved carrier is the
    pre-split dense tree; R-SINGLE-IDENTICAL pins those bytes through a teach). B: no entry for a
    row with no activity this episode; reset clears every entry."""
    from snn_data_lake.growth.grown_code import SparseRows

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain, n=3)
        _teach(brain, actor)
        port = actor.port
        for name, default in (("eligibility", 0.0), ("pre", None), ("post", None)):
            vec = getattr(port, name)
            assert type(vec) is SparseRows and len(vec) == len(port.rows)
            dense = vec.dense()
            assert all(v != default or v is None and default is None for v in vec.items.values())
            assert all(dense[k] == default for k in range(len(dense)) if k not in vec.items)
            assert SparseRows.from_dense(dense, default).items == vec.items
        assert port.pre.items or port.post.items, "the fixture teach left no activity to check"
        port.reset_context()
        assert not port.eligibility.items and not port.pre.items and not port.post.items


def test_2di_sparse_rows_keep_a_negative_zero_and_drop_only_the_resting_value():
    from snn_data_lake.growth.grown_code import SparseRows

    v = SparseRows(3, 0.0)
    v[0], v[1], v[2] = 0.0, -0.0, 0.5
    assert v.items == {1: -0.0, 2: 0.5} and json.dumps(v.dense()) == "[0.0, -0.0, 0.5]"
    t = SparseRows(2, None)
    t[0] = 1.0
    t[0] = None
    assert t.items == {} and t.dense() == [None, None]
    with pytest.raises(IndexError):
        v[3] = 1.0
