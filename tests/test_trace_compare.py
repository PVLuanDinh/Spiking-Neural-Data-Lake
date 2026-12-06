"""The cross-platform trace compare and the platform-keyed pins (pin rule, A+B 2026-12-06 05:34Z):
structure and every discrete leaf exactly equal; floats at a relative tolerance; an unknown platform
key fails. Planted trees only."""

import pytest
from trace_compare import compare, keyed_pin, platform_key


def _tree():
    return {"answer": "GREET", "ids": [1, 2], "solved": True, "w": [0.25, 1e-13], "t": None}


def test_equal_trees_and_last_bit_floats_give_no_finding():
    a, b = _tree(), _tree()
    b["w"][1] = 1e-13 * (1 + 1.5e-16)
    found = compare(a, b)
    assert found["discrete"] == [] and found["float_over"] == []
    assert found["float_within"] == (0 if b["w"][1] == a["w"][1] else 1)


@pytest.mark.parametrize(
    "plant",
    [
        lambda t: t.update(answer="GOAL"),  # an answer
        lambda t: t["ids"].__setitem__(1, 3),  # a unit id
        lambda t: t.update(solved=1),  # same value, other type: discrete
        lambda t: t.update(t=0.0),  # None vs a value
        lambda t: t["ids"].append(4),  # structure (length)
        lambda t: t.update(extra=0),  # structure (keys)
    ],
)
def test_every_discrete_or_structural_difference_is_a_finding(plant):
    a, b = _tree(), _tree()
    plant(b)
    found = compare(a, b)
    assert len(found["discrete"]) == 1 and found["first"] is not None


def test_a_float_beyond_the_tolerance_is_a_finding_and_never_absorbed():
    a, b = _tree(), _tree()
    b["w"][0] = 0.25 * (1 + 1e-6)
    found = compare(a, b)
    assert found["discrete"] == [] and len(found["float_over"]) == 1


def test_an_unknown_platform_key_fails_and_names_the_key():
    with pytest.raises(AssertionError, match="record this platform's value"):
        keyed_pin({"other|native:0|blas:x": {"GOLDEN": "0"}}, "GOLDEN")
    key = platform_key()
    assert keyed_pin({key: {"GOLDEN": "abc"}}, "GOLDEN") == "abc"
    assert key.count("|") == 2 and "|native:" in key and "|blas:" in key
