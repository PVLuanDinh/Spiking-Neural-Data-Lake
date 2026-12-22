"""CI1 PREREG v6 (frozen sha256 1ee6d48e...d408) s3.3 R-L5: the store-reader census holds on the
tree, a planted reader inside the wake tick reds it, and a removed reader reds it too."""

from snn_data_lake.instruments import ci1_census as cc


def test_the_census_holds_on_this_tree():
    assert cc.drift() == {}


def test_a_planted_reader_reds_the_census():
    src = cc.BRAIN_SRC.read_text(encoding="utf-8") + cc.PLANTED
    assert cc.drift(src) == {("Brain._wake_tick", "_episodic"): (0, 1)}


def test_a_removed_reader_reds_the_census():
    src = cc.BRAIN_SRC.read_text(encoding="utf-8").replace("self._episodic", "self._episodik", 1)
    assert cc.drift(src)
