"""The AGN split (reviewers C and D, 2026-12-07, option B): the per-step e-prop option, its test
and the AGN null record left this branch for claude/agn-perstep-640, which lands only with its
640-unit RETEST-RECORD.

Two reds: (1) one [B]-label step gives the SAME grads as before the split (digests measured on
97e62bc4, the pre-split head, with the per-step option present); (2) nothing on this branch imports
or names the per-step option or the AGN harness."""

import hashlib
import pathlib
import re
import sys

import torch

from snn_data_lake.plasticity.eprop_kernel import bptt_grads
from snn_data_lake.sensorimotor.eprop_shd import EpropAudioNet, eprop_grads

ROOT = pathlib.Path(__file__).resolve().parents[1]
# Port-golden pin rule: keyed by platform, the owner's machine is the authority, an unknown key
# fails. Pinned at ONE torch thread: the CPU reduction order (so the last float bits) moves with
# torch.get_num_threads() -- measured on 97e62bc4 and on this branch, win32 torch 2.11.0+cu128:
# 20 threads gives eprop 23100ec3 / bptt e3746154, 1 thread gives the pins below, on BOTH heads.
# A test elsewhere in a pytest worker leaving set_num_threads(1) made the 2026-12-07 battery red.
PRE_SPLIT = {  # measured on 97e62bc4 (per-step option present), [B] label, seed 3, hidden 64
    "win32": {
        "eprop": "0b80c94cf7c4d56d108ea3fa333c2019cba757c0bfaa205f3981b468bca8de50",
        "bptt": "4b4f50ebfaa15a82435f259f19d91aafbf6224b0f4d997f552c4f10603982b31",
    },
    # cloud-measured: linux torch 2.11.0 (4 cores), 1 thread: equal on 97e62bc4 and on main 6380fd8
    # re-measured 2026-12-13 (reviewer A): linux, Python 3.15.3t, torch 2.15.0+cu132, 1 thread,
    # on the combined landing over main c25b0747: both digests unchanged
    "linux": {
        "eprop": "06931ff46f7b646c5c0edab3215ca7aa734b7368a1d7a5e5a0169def75ff2c77",
        "bptt": "07d30b21251357bc67fab2328baf4145d40dbbc5be7123d7015ebe598de0aad5",
    },
}


def _digest(grads):
    h = hashlib.sha256()
    for k in sorted(grads):
        h.update(k.encode())
        h.update(grads[k].detach().contiguous().double().numpy().tobytes())
    return h.hexdigest()


def test_a_label_step_gives_the_pre_split_grads():
    assert sys.platform in PRE_SPLIT, f"no pre-split pin for platform {sys.platform!r}"
    pin = PRE_SPLIT[sys.platform]
    threads = torch.get_num_threads()
    torch.set_num_threads(1)
    try:
        g = torch.Generator().manual_seed(3)
        x = (torch.rand(4, 30, 700, generator=g) < 0.05).float()
        y = torch.tensor([1, 5, 0, 20])
        net = EpropAudioNet(channels=700, num_classes=21, hidden=64, seed=0)
        assert _digest(eprop_grads(net, x, y)[0]) == pin["eprop"]
        assert _digest(bptt_grads(net, x, y)) == pin["bptt"]
    finally:
        torch.set_num_threads(threads)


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
