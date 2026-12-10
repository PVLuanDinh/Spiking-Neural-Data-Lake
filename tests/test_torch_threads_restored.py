"""Red for conftest._restore_torch_threads (owed item 23), order- and dist-mode-free: the restore
generator is driven by hand, and the autouse fixture must be active on every test."""

import torch

from tests.conftest import torch_threads_kept


def test_the_restore_generator_puts_the_thread_count_back():
    start = torch.get_num_threads()
    gen = torch_threads_kept()
    next(gen)
    torch.set_num_threads(start + 1)
    assert torch.get_num_threads() == start + 1
    assert next(gen, None) is None
    assert torch.get_num_threads() == start


def test_the_restore_fixture_runs_on_every_test(request):
    assert "_restore_torch_threads" in request.fixturenames
