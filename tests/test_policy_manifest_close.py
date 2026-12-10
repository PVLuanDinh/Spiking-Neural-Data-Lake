"""Condition 1 (reviewers A and B, 2026-12-10): a certification close built only on a selected
battery is refused; a full one passes (the control). Records go to tmp, never the tracked file."""

import json

from snn_data_lake.gates import policy_manifest as pm


def _certify(monkeypatch, tmp_path, mode):
    monkeypatch.setattr(pm, "CERTIFICATION_JSON", tmp_path / "cert.json")
    monkeypatch.setattr(
        pm,
        "census",
        lambda policies: {
            "unclaimed_gates": [],
            "not_in_ci": [],
            "self_disposition": pm.SELF_DISPOSITION,
        },
    )
    if mode is None:
        monkeypatch.delenv("BATTERY_MODE", raising=False)
    else:
        monkeypatch.setenv("BATTERY_MODE", mode)
    assert pm.certify([pm.Policy(id="PR", title="fixture", kind="review-only")], full=False) == 0
    return json.loads((tmp_path / "cert.json").read_text(encoding="utf-8"))


def test_a_close_on_a_selected_battery_is_refused(monkeypatch, tmp_path, capsys):
    record = _certify(monkeypatch, tmp_path, "selected")
    assert record["certified"] is True and record["battery_mode"] == "selected"
    assert pm.main(["--close"]) == 1
    assert "CLOSE REFUSED" in capsys.readouterr().out


def test_the_control_a_close_on_a_full_battery_passes(monkeypatch, tmp_path):
    record = _certify(monkeypatch, tmp_path, "full")
    assert record["battery_mode"] == "full" and pm.main(["--close"]) == 0
    assert _certify(monkeypatch, tmp_path, None)["battery_mode"] == "full"  # the default battery


def test_an_unstamped_or_uncertified_record_never_closes(monkeypatch, tmp_path):
    assert pm.close_refusal({"certified": True}) is not None  # written before the stamp
    assert pm.close_refusal({"certified": False, "battery_mode": "full"}) is not None
    monkeypatch.setattr(pm, "CERTIFICATION_JSON", tmp_path / "missing.json")
    assert pm.main(["--close"]) == 1
