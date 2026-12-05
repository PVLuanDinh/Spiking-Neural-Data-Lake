"""Bounded boot (lanes/tickets/BOUNDED-BOOT-1204/DESIGN.md r2): the strict boot read streams the
lake in two passes and keeps chains, not lists. What this pins, each with the mutant that reds it:

- a refused boot changes NOTHING: a critical record planted last, or a checkpoint digest mismatch,
  leaves a staged learner byte-equal to its pre-boot state (RED: move the receipt/digest checks
  after the apply walk);
- the learner's processed chain is its OWN: an event source whose apply walk skips an event is
  refused (RED, mutant (d): compare the receipt's chain with itself, not the applied ids' chain);
- the checkpoint is checked from pass 1's receipt: a receipt taken at another cursor is refused
  (RED: drop the receipt-cursor comparison in `hydrate`);
- a re-walk reads only the verified prefix: a writer appending after pass 1 is harmless, a lake
  rewritten after pass 1 makes the walk raise (RED: drop the prefix check in
  `home.strict_episode_replay`).
"""

import json

import pytest

from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner as Learner
from snn_data_lake.substrate import home
from snn_data_lake.substrate.learner_events import KIND_SPECS, prefix_digest, scan_learner_events


def _turn(seq, **kw):
    e = {"kind": "turn", "event_id": f"1-{seq}", "stream": "chat", "session": "1", "seq": str(seq),
         "schema": "r2.v1", "valid": "1", "split": "train", "source": f"hello {seq % 3}",
         "target": "GREET", "provenance": "self", "encoder": "text_features n_in=52"}  # fmt: skip
    e.update(kw)
    return e


def _learner():
    return Learner(["GREET", "GOAL", "MEMORY"], 52, seed=15000)


def _state(learner):
    return json.dumps(learner.state_dict(), sort_keys=True, default=repr)


def _scan(cursor=None):
    return scan_learner_events(tuple(KIND_SPECS), strict=True, return_receipt=True, cursor=cursor)


def _hydrate(learner, events, receipt, **kw):
    return learner.hydrate(
        events, receipt=receipt, sleep_step={"rewirer": None, "step": None}, **kw
    )


def test_refused_boot_leaves_the_learner_untouched():
    with home.throwaway_home():
        for seq in range(1, 6):
            home.save_episode(_turn(seq))
        events, _, _, receipt = _scan((1, 3))  # the boot scans at the checkpoint's cursor
        ev = list(events)
        bad = _learner()
        bad._cursor = (1, 3)
        before = _state(bad)
        with pytest.raises(ValueError, match="prefix digest mismatch"):
            _hydrate(bad, events, receipt, checkpoint_prefix_digest="0" * 64)
        assert _state(bad) == before
        good = _learner()
        good._cursor = (1, 3)
        _hydrate(good, events, receipt, checkpoint_prefix_digest=prefix_digest(ev, (1, 3)))
        assert good._cursor == (1, 5)
        home.save_episode(_turn(6, encoder="other"))  # critical, and LAST
        events, _, _, receipt = _scan()
        assert json.loads(receipt)["complete"] is False
        late = _learner()
        before = _state(late)
        with pytest.raises(ValueError, match="incomplete or mismatched"):
            _hydrate(late, events, receipt)
        assert _state(late) == before


def test_checkpoint_is_checked_against_the_scans_own_cursor_digest():
    """Walk cut (c): the checkpoint cursor and its digest are checked from pass 1's receipt. RED:
    drop the receipt-cursor comparison (a receipt taken at another cursor passes), or record the
    digest at every eligible event rather than at the cursor (an honest checkpoint is refused)."""
    with home.throwaway_home():
        for seq in range(1, 6):
            home.save_episode(_turn(seq))
        events, _, _, other = _scan((1, 2))
        ev = list(events)
        learner = _learner()
        learner._cursor = (1, 3)
        before = _state(learner)
        with pytest.raises(ValueError, match="not taken at the checkpoint cursor"):
            _hydrate(learner, events, other, checkpoint_prefix_digest=prefix_digest(ev, (1, 3)))
        assert _state(learner) == before
        _, _, _, missing = _scan((1, 9))
        assert json.loads(missing)["cursor_prefix_digest"] is None
        with pytest.raises(ValueError, match="not in the eligible prefix"):
            _hydrate(_learner_at((1, 9)), events, missing, checkpoint_prefix_digest="0" * 64)


def _learner_at(cursor):
    learner = _learner()
    learner._cursor = cursor
    return learner


class _SkipsOnApply:
    """Drops one event from the walk it is given (the learner now walks once)."""

    def __init__(self, events):
        self.events, self.walks = events, 0

    def __iter__(self):
        self.walks += 1
        return iter(self.events[:2] + self.events[3:])


def test_processed_chain_is_the_learners_own():
    with home.throwaway_home():
        for seq in range(1, 6):
            home.save_episode(_turn(seq))
        events, _, _, receipt = _scan()
        source = _SkipsOnApply(list(events))
    with pytest.raises(ValueError, match="incomplete final cursor|incomplete or mismatched"):
        _hydrate(_learner(), source, receipt)
    assert source.walks == 1  # one apply walk, refused at its end (a staged learner is discarded)


def test_rewalk_reads_only_the_verified_prefix():
    with home.throwaway_home():
        for seq in range(1, 4):
            home.save_episode(_turn(seq))
        events, _, _, receipt = _scan()
        home.save_episode(_turn(4))  # a writer after pass 1: not part of this boot
        assert [e["event_id"] for e in events] == ["1-1", "1-2", "1-3"]
        _hydrate(_learner(), events, receipt)
        log = home._log()
        kept = list(log.replay())
        log.rewrite(kept[1:])  # the verified prefix no longer exists
        with pytest.raises(ValueError, match="prefix changed"):
            list(events)


def test_rewalk_refuses_a_resplit_prefix_with_the_same_count_and_bytes():
    """Review fold (A4/B3): the prefix digest frames each record by its length. RED: hash the
    payloads unframed and this re-split (same record count, same joined bytes) passes."""
    with home.throwaway_home():
        home.save_episode(_turn(1))
        log = home._log()
        log.append(b"\xfeAB")
        log.append(b"\xfeCD")
        events, _, _, receipt = _scan()
        assert [e["event_id"] for e in events] == ["1-1"]
        first = list(log.replay())[0]
        log.rewrite([first, b"\xfeA", b"B\xfeCD"])
        with pytest.raises(ValueError, match="prefix changed"):
            list(events)
