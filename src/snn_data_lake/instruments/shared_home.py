"""Several five-word problems in one brain (specs/022-unified-brain-arc/evidence/
g3-five-word-shared-home-DESIGN-1223.md r3, signed by A and B). Throwaway homes only, off by default.
Built so far: the ledger marker of amendment (p). No seed is claimed here."""

import os


def mark(ledger):
    """G3 amendment (p): every `gs.` problem on `ledger` opens at the first budget. The marker's one writer."""
    from snn_data_lake.substrate.home import assert_not_live_home

    assert_not_live_home(os.path.dirname(os.path.realpath(ledger._store._bin.path)))
    ledger.mark_flat_shared()
