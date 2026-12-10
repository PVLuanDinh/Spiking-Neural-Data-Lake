"""CI-IN commit 3 (BUILD-PLAN v7 sec. 1 item 3; R-IN-0, R-IN-1, R-IN-5): the arm's percept source.

With `percept_source` set, a step's percept IS the source's frame (700 wide on the CI1 brain), the
source is read ONCE per step even on a contact tick (where the amygdala pairing reads the pattern
too), and the learner is built at `learner_dim`. With it unset, the arm is the default arm.
"""

import random

from snn_data_lake.engine.autonomous_loop import AutonomousArm
from snn_data_lake.sensorimotor.multimodal_encoder import encode_multimodal

CTX = {"visual": 0.4, "temperature": 0.3, "audio": 0.2, "distance": 0.9}
CONTACT = dict(CTX, distance=0.0)  # a real contact: the amygdala pairing path reads the pattern


class _Source:
    def __init__(self, width=700, seed=0):
        self.rng, self.width, self.calls = random.Random(seed), width, 0

    def __call__(self):
        self.calls += 1
        return [self.rng.random() for _ in range(self.width)]


def test_default_arm_percept_is_the_multimodal_pattern():
    res = AutonomousArm(seed=0).step(**CTX)
    assert res["percept"] == list(encode_multimodal(0.4, 0.3, 0.2, [0.9]))


def test_source_frame_is_the_percept_and_the_learner_is_700_wide():
    src = _Source()
    arm = AutonomousArm(seed=0, percept_source=src, learner_dim=700)
    res = arm.step(**CTX)
    assert len(res["percept"]) == 700
    assert arm.learner.dim == 700


def test_source_is_read_once_per_step_including_a_contact_tick():
    src = _Source()
    arm = AutonomousArm(seed=0, percept_source=src, learner_dim=700, amygdala=True)
    arm.step(**CTX)
    arm.step(**CONTACT)
    assert src.calls == 2


def test_a_source_without_a_matching_learner_width_is_refused():
    # the planted red: a 700-wide source into the default 64-wide learner must not pass silently
    arm = AutonomousArm(seed=0, percept_source=_Source())
    try:
        arm.step(**CTX)
    except ValueError:
        return
    raise AssertionError("a 700-wide percept reached a 64-wide learner without a refusal")
