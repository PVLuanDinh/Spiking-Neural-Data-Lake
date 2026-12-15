"""Brain.close releases the nightly skills' scratch store (2026-12-15).

The persisting brain's sleep builds NightlySkills lazily, and its scratch index
(<home>/skills.spkl) opens a LakeMemory over a StreamingHub append handle. Brain._close_rest never
closed it, so on win32 a fork copy's rmtree(ignore_errors=True) left the copy behind
(g10_engine_binder's and engine_generation's keep-fork reds). RED: drop the skills close from
Brain._close_rest and the hub's handle stays open after close()."""

from snn_data_lake.engine import brain as B
from snn_data_lake.sleep.nightly_skills import NightlySkills
from snn_data_lake.substrate import home


def test_close_releases_the_skills_scratch_store_once_and_idempotently():
    with home.throwaway_home():
        b = B.make_brain(seed=0, persist=True)
        try:
            # the lazy build the night block makes (enter_skills), and the store it opens
            b._skills = NightlySkills(seed=b._seed)
            handle = b._skills._ensure_lake().hub._f
            assert not handle.closed
        finally:
            b.close()
        assert handle.closed, "Brain.close left the skills store's append handle open"
        assert b._skills._lake is None
        b.close()  # idempotent: a second close is a no-op
        assert handle.closed
