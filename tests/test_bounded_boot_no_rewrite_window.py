"""Bounded boot (review B on PR 20): the grower re-reads the boot's verified lake prefix later,
in `_attach_percept_transitions`. A lake rewrite (sleep consolidation) between `_r2_boot` and that
attach would make the grower's walk refuse and latch the percept sink shut. This pins that
construction runs no rewrite in that window, so a future change that adds one fails here.
RED: call `home._log().rewrite(list(home._log().replay()))` anywhere between the two calls in
`Brain.__init__` (planted and seen red, 2026-12-05)."""

from snn_data_lake.engine import brain as B
from snn_data_lake.substrate import binlog, home


def test_no_lake_rewrite_between_boot_scan_and_grower_attach(monkeypatch):
    rewrites, window = [], {}
    real_rewrite = binlog.BinLog.rewrite
    real_boot, real_attach = B.Brain._r2_boot, B.Brain._attach_percept_transitions

    def rewrite(self, survivors):
        rewrites.append(window.get("open", False))
        return real_rewrite(self, survivors)

    def boot(self):
        out = real_boot(self)
        window["open"] = True
        return out

    def attach(self):
        window["open"] = False
        window["attached"] = True
        return real_attach(self)

    monkeypatch.setattr(binlog.BinLog, "rewrite", rewrite)
    monkeypatch.setattr(B.Brain, "_r2_boot", boot)
    monkeypatch.setattr(B.Brain, "_attach_percept_transitions", attach)
    with home.throwaway_home():
        for _ in range(2):  # a fresh lake, then a reopen of it
            window.clear()
            brain = B.make_brain(seed=0, persist=True)
            brain.close()
            assert window.get("attached"), "the grower attach must run after the boot scan"
    assert True not in rewrites, "a lake rewrite ran between the boot scan and the grower attach"
