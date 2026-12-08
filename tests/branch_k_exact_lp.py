"""DEV TOOL path kept as a THIN IMPORT (exact design r1 sec 7.3, A+B 2026-12-07 09:57Z): the exact
rational LP moved into src (`snn_data_lake.growth.capacity_certificate`, one module, P2) and is the
one decision path of `cone_core`. Earlier records cite this file by path, so it stays and re-exports
the src names; it carries no implementation of its own (red R-CALLERS-IMPORT-SRC).

Disclosed: tests/branch_k_exact_read.py counted pivots by patching this module's `_pivot`; it now
patches the src module's `_pivot` (spent reads' rows stay as recorded).
"""

from snn_data_lake.growth.capacity_certificate import (  # noqa: F401
    _STATS,
    _canonical,
    _dual_simplex,
    _finish,
    _full_band_rows,
    _highs_hint,
    _pivot,
    _simplex,
    _warm_start,
    check_primal,
    exact_cone_read,
    exact_lp_max,
)
