"""Several five-word problems in one brain (specs/022-unified-brain-arc/evidence/
g3-five-word-shared-home-DESIGN-1223.md r3, signed by A and B). Throwaway homes only, off by default.
Built so far: the ledger marker of amendment (p). No seed is claimed here."""

import os

from snn_data_lake.growth.growth_loop import LedgerError
from snn_data_lake.instruments.growth_confirm import BUDGET_KIND


def mark(ledger):
    """G3 amendment (p): every `gs.` problem on `ledger` opens at the first budget. The marker's one writer."""
    from snn_data_lake.substrate.home import assert_not_live_home

    assert_not_live_home(os.path.dirname(os.path.realpath(ledger._store._bin.path)))
    if any(r.get("kind") == BUDGET_KIND for r in ledger.events()):
        raise LedgerError(
            "FLAT_FIRST_ORDER: this ledger is the growth confirmation's (amendment (o))"
        )
    ledger.mark_flat_shared()
