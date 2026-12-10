"""Red for conftest._restore_torch_threads (owed item 23): a thread count one test sets does not
reach the next test. One xdist group keeps the two tests on one worker, in file order."""

import pytest
import torch

pytestmark = pytest.mark.xdist_group("torch_threads_restored")
_START = torch.get_num_threads()


def test_a_sets_another_thread_count():
    torch.set_num_threads(_START + 1)
    assert torch.get_num_threads() == _START + 1


def test_b_sees_the_count_from_before_test_a():
    assert torch.get_num_threads() == _START
