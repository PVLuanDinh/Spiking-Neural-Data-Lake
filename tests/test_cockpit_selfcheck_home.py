"""The cockpit self-check never writes to the home it was started under (2026-12-11).

`python -m snn_data_lake.infra.cockpit`, run by hand with NORD_HOME unset, built a brain on the
live home and appended coalition records to the operator's lake (persist=False does not stop
them). `main()` now runs under `throwaway_home()`, as `engine/brain.py::main` already did.
Red: the planted home below stands in for the live one and must stay empty.
"""

from snn_data_lake.infra import cockpit


def test_cockpit_selfcheck_leaves_the_starting_home_untouched(tmp_path, monkeypatch):
    live = tmp_path / "live_home"
    live.mkdir()
    monkeypatch.setenv("NORD_HOME", str(live))
    cockpit.main()
    assert list(live.iterdir()) == [], (
        f"the self-check wrote into its starting home: {list(live.iterdir())}"
    )
