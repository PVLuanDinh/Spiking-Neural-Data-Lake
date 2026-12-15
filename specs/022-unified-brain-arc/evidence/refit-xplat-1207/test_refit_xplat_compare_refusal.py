"""Red: the trace comparison refuses rows whose perception assets differ or are unnamed (A+B C4)."""

import importlib.util
import json
from pathlib import Path

import pytest

_spec = importlib.util.spec_from_file_location(
    "refit_xplat_trace", Path(__file__).with_name("refit_xplat_trace.py")
)
rxt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rxt)


def _dir(tmp, name, shas):
    d = tmp / name
    d.mkdir()
    key = {} if shas is None else {"assets": {k: {"sha": v} for k, v in shas.items()}}
    (d / "platform.json").write_text(json.dumps(key))
    return d


STD = {"SNN_EPROP_CKPT": None, "SNN_PERCEPTION_PACK": "9863a50ead6190ae"}
REAL = {"SNN_EPROP_CKPT": "0123456789abcdef", "SNN_PERCEPTION_PACK": "9863a50ead6190ae"}


def test_unequal_assets_refuse(tmp_path):
    with pytest.raises(SystemExit, match="REFUSED unequal"):
        rxt.compare_dir(_dir(tmp_path, "a", STD), _dir(tmp_path, "b", REAL))


def test_unnamed_assets_refuse(tmp_path):
    with pytest.raises(SystemExit, match="REFUSED unequal"):
        rxt.compare_dir(_dir(tmp_path, "a", STD), _dir(tmp_path, "b", None))


def test_equal_assets_compare(tmp_path):
    report = rxt.compare_dir(_dir(tmp_path, "a", STD), _dir(tmp_path, "b", STD))
    assert set(report) == {"pre_K1g0", "pre_K1g"}
