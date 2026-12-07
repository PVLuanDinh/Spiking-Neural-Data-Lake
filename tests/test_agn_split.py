"""The AGN split (reviewers C and D, 2026-12-07, option B): the per-step e-prop option, its test
and the AGN null record left this branch for claude/agn-perstep-640, which lands only with its
640-unit RETEST-RECORD.

Two reds: (1) one [B]-label step gives the SAME grads as before the split (digests measured on
97e62bc4, the pre-split head, with the per-step option present); (2) nothing on this branch imports
or names the per-step option or the AGN harness."""

import hashlib
import pathlib
import re

import torch

from snn_data_lake.plasticity.eprop_kernel import bptt_grads
from snn_data_lake.sensorimotor.eprop_shd import EpropAudioNet, eprop_grads

ROOT = pathlib.Path(__file__).resolve().parents[1]
PRE_SPLIT = {  # measured on 97e62bc4 (per-step option present), [B] label, seed 3, hidden 64
    "eprop": "23100ec32bf5585468017bf1a4e12194713102ebcb4559cf2d62ab5906fe6889",
    "bptt": "e374615471a9239af1780aa5dc13bb73a52f89abe9d50133d6b8cdb1deb13eb5",
}


def _digest(grads):
    h = hashlib.sha256()
    for k in sorted(grads):
        h.update(k.encode())
        h.update(grads[k].detach().contiguous().double().numpy().tobytes())
    return h.hexdigest()


def test_a_label_step_gives_the_pre_split_grads():
    g = torch.Generator().manual_seed(3)
    x = (torch.rand(4, 30, 700, generator=g) < 0.05).float()
    y = torch.tensor([1, 5, 0, 20])
    net = EpropAudioNet(channels=700, num_classes=21, hidden=64, seed=0)
    assert _digest(eprop_grads(net, x, y)[0]) == PRE_SPLIT["eprop"]
    assert _digest(bptt_grads(net, x, y)) == PRE_SPLIT["bptt"]


_SPLIT_NAMES = re.compile(
    r"\bstep_targets\b|\bagn640\b|\bagn_probe6\d\b|\bagn_target_check\b|\btest_eprop_perstep\b"
)


def _hits(text):
    return [m.group(0) for m in _SPLIT_NAMES.finditer(text)]


def test_nothing_landed_names_the_per_step_option_or_the_agn_harness():
    me = pathlib.Path(__file__).resolve()
    hits = {
        str(p.relative_to(ROOT)): _hits(p.read_text(encoding="utf-8", errors="replace"))
        for d in ("src", "tests")
        for p in (ROOT / d).rglob("*.py")
        if p.resolve() != me
    }
    assert {k: v for k, v in hits.items() if v} == {}


def test_the_static_red_fires_on_a_planted_import():
    assert _hits("from snn_data_lake.plasticity.eprop_kernel import step_targets") == [
        "step_targets"
    ]
    assert _hits("import agn640") == ["agn640"]
