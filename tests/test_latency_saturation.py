"""encode_latency saturates a feature above 1 at the earliest step (found by the CI0 build thread:
SHD stretch frames are spike COUNTS, up to 6, and a value > 1 gave a negative step and an IndexError
in fear_conditioning._by_step inside Brain.tick). Values in [0, 1] are unchanged. RED FIRST."""

from snn_data_lake.faculties import fear_conditioning
from snn_data_lake.sensorimotor.spike_preprocessing import T, encode_latency


def test_a_count_above_one_spikes_at_step_zero_and_never_negative():
    out = encode_latency([0.05, 0.5, 1.0, 3.0, 6.0])
    assert all(0 <= t < T for t, _ in out)
    assert dict((i, t) for t, i in out)[3] == 0 and dict((i, t) for t, i in out)[4] == 0


def test_values_in_the_unit_interval_are_unchanged():
    vec = [0.1, 0.25, 0.5, 0.99, 1.0]
    want = sorted((int(round((1.0 - v) * (T - 1))), i) for i, v in enumerate(vec))
    assert encode_latency(vec) == want


def test_the_fear_faculty_takes_a_spike_count_pattern():
    by, active = fear_conditioning._by_step([0.0, 2.0, 6.0, 0.4])
    assert len(by) == T and active == [1, 2, 3] and 1 in by[0] and 2 in by[0]
