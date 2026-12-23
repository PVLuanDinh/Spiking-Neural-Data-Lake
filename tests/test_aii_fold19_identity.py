"""A_ii stack-repair prereg Fold 19 (reviewer A's change 1): the merge with main moves no number
the block reads.

Every arm the block reads through `aii_stage_a.run` (the 9 stage-A subsets and the six Addendum
0 r2 candidate / sham patches on the full stack, read uninstrumented through
`taught_campaign.attempt`) on the exposed dev seeds 8000-8003, at 5 and 40 epochs, must give the
same final weight hash and run-record hash as the pre-merge tree `e7ca0b123` (Fold 17's
interaction_learning blob f75fd677ca89). GOLDEN was printed on that tree by this file's own
generator:

    git worktree add /tmp/old e7ca0b123
    NORD_ALLOW_GIL=1 SNDL_LIVE_HOME_GUARD=1 NORD_HOME=<scratch> \
        python tests/test_aii_fold19_identity.py /tmp/old

(the old tree's aii_stage_a imports taught_problems from instruments/; the generator imports
only `aii_stage_a`, `taught_campaign` and the learner class, so it runs unchanged on both
trees). Hashes only: no share, V(S), pick or coordinate is printed. Any difference keeps the
block VOID under Fold 17 (Fold 19). K-HS is struck (Fold 9) and is not read. Retires with the
pre-registration (dormancy EXEMPT aii_stage_a)."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PATCH_DIR = "specs/022-unified-brain-arc/evidence/aii-addendum0"
SEEDS = (8000, 8001, 8002, 8003)
EPOCHS = (5, 40)
SUBSETS = {
    "full": "full",
    "bare": "bare",
    "three_off": [],
    "ei": ["ei"],
    "bf": ["bf"],
    "scaling": ["scaling"],
    "ei+bf": ["ei", "bf"],
    "ei+scaling": ["ei", "scaling"],
    "bf+scaling": ["bf", "scaling"],
}
PATCHES = ("K-EI", "K-EI-sham", "K-BF", "K-BF-sham", "K-COMP", "K-COMP-sham")

_CHILD = r"""
import hashlib, json, sys
from unittest import mock
from snn_data_lake.instruments import aii_stage_a as A
from snn_data_lake.instruments import taught_campaign as tc
from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner as L

subset = json.loads(sys.argv[1])
subset = subset if isinstance(subset, str) else tuple(subset)
out = {}
calls = {"hydrate": 0, "load_state_dict": 0}
def counted(name):
    orig = getattr(L, name)
    def w(*a, **k):
        calls[name] += 1
        return orig(*a, **k)
    return mock.patch.object(L, name, w)
try:
    from snn_data_lake.readout import taught_problems as tp
except ImportError:  # the pre-merge tree (GAP7 commit 6 moved it to readout/ on main)
    from snn_data_lake.instruments import taught_problems as tp
from snn_data_lake.substrate.home import throwaway_home


def plain(seed, epochs):
    # a patched arm is read uninstrumented (the stage-A capture wraps the unpatched stages)
    with throwaway_home():
        reader = A.make_reader(seed, "full")
        result = tc.attempt(tp.PROBLEMS["aii"], reader, seed, epochs)
        return dict(result=result, final_weights=reader.unit.weights())


for seed in json.loads(sys.argv[2]):
    for epochs in json.loads(sys.argv[3]):
        with counted("hydrate"), counted("load_state_dict"):
            rec = plain(seed, epochs) if subset == "plain" else A.run(seed, subset, epochs=epochs)
        w = repr([[x.hex() for x in row] for row in rec["final_weights"]])
        out[f"{seed}/{epochs}"] = [
            hashlib.sha256(w.encode()).hexdigest()[:16],
            hashlib.sha256(repr(rec).encode()).hexdigest()[:16],
        ]
out["calls"] = calls
print("RESULT " + json.dumps(out, sort_keys=True))
"""


def _src_for(tree, patch):
    """The src root an arm imports: the tree's own, or a scratch copy with one r2 patch applied."""
    if patch is None:
        return tree / "src", None
    tmp = Path(tempfile.mkdtemp(prefix="aii_f19_"))
    shutil.copytree(
        tree / "src", tmp / "src", ignore=shutil.ignore_patterns("__pycache__", "*.pyc")
    )
    pfile = (
        ROOT / PATCH_DIR / f"{patch}.r2.patch"
    )  # the patches are read from THIS tree (frozen, Addendum 0 r2)
    subprocess.run(["git", "apply", str(pfile)], cwd=tmp, check=True)
    return tmp / "src", tmp


def arm_hashes(tree, arm):
    """{seed/epochs: [weights hash, record hash], 'calls': {...}} for one arm on one tree."""
    patch = arm if arm in PATCHES else None
    subset = "plain" if patch else SUBSETS[arm]
    src, tmp = _src_for(Path(tree), patch)
    env = dict(os.environ, PYTHONPATH=str(src), NORD_ALLOW_GIL="1", SNDL_LIVE_HOME_GUARD="1")
    env["NORD_HOME"] = env.get("NORD_HOME") or tempfile.mkdtemp(prefix="aii_f19_home_")
    try:
        p = subprocess.run(
            [
                sys.executable,
                "-I",
                "-c",
                f"import sys; sys.path.insert(0, {str(src)!r})\n" + _CHILD,
                json.dumps(subset),
                json.dumps(SEEDS),
                json.dumps(EPOCHS),
            ],
            env=env,
            capture_output=True,
            text=True,
            check=False,
            cwd=tempfile.gettempdir(),
        )
    finally:
        if tmp is not None:
            shutil.rmtree(tmp, ignore_errors=True)
    line = [x for x in p.stdout.splitlines() if x.startswith("RESULT ")]
    if p.returncode or not line:
        raise RuntimeError(f"arm {arm} failed: {p.stderr[-2000:]}")
    return json.loads(line[-1][len("RESULT ") :])


ARMS = tuple(SUBSETS) + PATCHES

# printed on e7ca0b123 by this file's generator (see the module docstring); 2026-12-17
GOLDEN = {
    "K-BF": {
        "8000/40": ["146c77e822415cef", "c010c0212f0046bd"],
        "8000/5": ["dc0c4451d46a6b69", "bef22efdf8a01b96"],
        "8001/40": ["04d4f081d18da2b0", "0bc72d6f8a5506e2"],
        "8001/5": ["d0d290f1c11c2d10", "f124a0632bf46321"],
        "8002/40": ["fd02a1b2350900ed", "2ddc49928acda652"],
        "8002/5": ["210f7520b17a0fba", "acada0205103afc6"],
        "8003/40": ["82d4dbc8c0f2d53b", "77b15d73d12bb45a"],
        "8003/5": ["7ad896dc1b8a8e76", "c515d260166f120c"],
        "calls": {"hydrate": 0, "load_state_dict": 0},
    },
    "K-BF-sham": {
        "8000/40": ["676435e3d3059ff2", "2f8d0eec18363b8a"],
        "8000/5": ["a02fdf34f1b8a7d9", "f3c7e9e916aa9314"],
        "8001/40": ["1633df0c63d40a8e", "f4c96f8aeb79be80"],
        "8001/5": ["0f47082e0b48e792", "167ecc754ec53070"],
        "8002/40": ["9588902b418fe05a", "2ec9f6eb48b88d69"],
        "8002/5": ["16fa27270e9563ab", "3a6f0c807fe4c43f"],
        "8003/40": ["27f9050f1817420b", "d3a7a5b78556351a"],
        "8003/5": ["084b9868ef4b2630", "029d8960afc54ae0"],
        "calls": {"hydrate": 0, "load_state_dict": 0},
    },
    "K-COMP": {
        "8000/40": ["d0b7ca02c6efa53d", "87fb296e5aa53b72"],
        "8000/5": ["d1669446791fdbb0", "641e52576ce8573b"],
        "8001/40": ["d0f0e977c86dd82a", "12a2698d7dbf5fba"],
        "8001/5": ["e815594c54986798", "48a6c261f07a4cf7"],
        "8002/40": ["35d2752b38b73061", "fe4509ee4d91626a"],
        "8002/5": ["c223e0f9f4c9dc81", "c89cd5edf925564e"],
        "8003/40": ["20f6afd5ca394c17", "654b5b8ee31366ad"],
        "8003/5": ["a539da09b5b59a40", "7fd01a34e74d146a"],
        "calls": {"hydrate": 0, "load_state_dict": 0},
    },
    "K-COMP-sham": {
        "8000/40": ["676435e3d3059ff2", "2f8d0eec18363b8a"],
        "8000/5": ["a02fdf34f1b8a7d9", "f3c7e9e916aa9314"],
        "8001/40": ["1633df0c63d40a8e", "f4c96f8aeb79be80"],
        "8001/5": ["0f47082e0b48e792", "167ecc754ec53070"],
        "8002/40": ["9588902b418fe05a", "2ec9f6eb48b88d69"],
        "8002/5": ["16fa27270e9563ab", "3a6f0c807fe4c43f"],
        "8003/40": ["27f9050f1817420b", "d3a7a5b78556351a"],
        "8003/5": ["084b9868ef4b2630", "029d8960afc54ae0"],
        "calls": {"hydrate": 0, "load_state_dict": 0},
    },
    "K-EI": {
        "8000/40": ["28b6d3bab936ce1f", "a3dada9777f93b8f"],
        "8000/5": ["2d29fc0d6d3f3b34", "7759dd76748b40e9"],
        "8001/40": ["89a168982efa16a1", "bb22904a7ae4f28b"],
        "8001/5": ["9114ae4651968248", "43794b26a128a956"],
        "8002/40": ["2f93bdc1173eac5a", "b426bb64ff40bb0b"],
        "8002/5": ["8ca4711850d9e486", "d5d448b9de2174ed"],
        "8003/40": ["49208faa88735f2e", "900601bd9bf80f6c"],
        "8003/5": ["7447e5cc2e27dd6d", "23a46241077ef080"],
        "calls": {"hydrate": 0, "load_state_dict": 0},
    },
    "K-EI-sham": {
        "8000/40": ["676435e3d3059ff2", "2f8d0eec18363b8a"],
        "8000/5": ["a02fdf34f1b8a7d9", "f3c7e9e916aa9314"],
        "8001/40": ["1633df0c63d40a8e", "f4c96f8aeb79be80"],
        "8001/5": ["0f47082e0b48e792", "167ecc754ec53070"],
        "8002/40": ["9588902b418fe05a", "2ec9f6eb48b88d69"],
        "8002/5": ["16fa27270e9563ab", "3a6f0c807fe4c43f"],
        "8003/40": ["27f9050f1817420b", "d3a7a5b78556351a"],
        "8003/5": ["084b9868ef4b2630", "029d8960afc54ae0"],
        "calls": {"hydrate": 0, "load_state_dict": 0},
    },
    "bare": {
        "8000/40": ["44cc61c68b1a047d", "f523e2683d6daf40"],
        "8000/5": ["1b1d6c433d4520db", "42c72d9a6b972e36"],
        "8001/40": ["8a5f6d185a77f22f", "f050c7b5bef0e581"],
        "8001/5": ["e4c94c11056c5932", "c98cdff47def6018"],
        "8002/40": ["aaabe5974f34b307", "8ed955b3034dab0b"],
        "8002/5": ["106a39450627bfb0", "fe96624d077a8e0b"],
        "8003/40": ["073cf77dcd6bcc5d", "107ac69b119f4719"],
        "8003/5": ["01590f453fdd9428", "69c86af133a278ba"],
        "calls": {"hydrate": 0, "load_state_dict": 0},
    },
    "bf": {
        "8000/40": ["d637be29df2646f6", "a8f0a7a79c3a8156"],
        "8000/5": ["b18f20006a4ffd75", "c36816e596060f86"],
        "8001/40": ["aca059ff952b3b64", "d26b5a8dac4b89a7"],
        "8001/5": ["f1251c5359509f37", "b3d76e15ee2aa2ca"],
        "8002/40": ["89ce02c991f99544", "d5d4ed40413ba49f"],
        "8002/5": ["5003e3d45ac8619f", "9e69df0dab27daf7"],
        "8003/40": ["e69ef4bf5c3c94c7", "0a4de74d93595305"],
        "8003/5": ["67ce74773ca980ad", "d3ebf831b7318018"],
        "calls": {"hydrate": 0, "load_state_dict": 0},
    },
    "bf+scaling": {
        "8000/40": ["d637be29df2646f6", "922de40f10596b40"],
        "8000/5": ["b18f20006a4ffd75", "01e34087100517ec"],
        "8001/40": ["aca059ff952b3b64", "4e38905fe5c7f23c"],
        "8001/5": ["f1251c5359509f37", "b8a25d2987bd2bad"],
        "8002/40": ["89ce02c991f99544", "5e9aff36b2e3fa1d"],
        "8002/5": ["5003e3d45ac8619f", "20f86eaaf37e8892"],
        "8003/40": ["e69ef4bf5c3c94c7", "07bc870d3bdfc544"],
        "8003/5": ["67ce74773ca980ad", "4bc54fc424c5d5bb"],
        "calls": {"hydrate": 0, "load_state_dict": 0},
    },
    "ei": {
        "8000/40": ["5dd45cd0d9efe3fb", "a28793523671ce06"],
        "8000/5": ["58ceefe343bbc6d7", "0abd76d640556f20"],
        "8001/40": ["264a73034b967cf7", "26348726c4a65109"],
        "8001/5": ["e3aa7ea1a18fbff4", "3e57fd8435f4efec"],
        "8002/40": ["546bee99017726cf", "9ac6cf7ec5ae7803"],
        "8002/5": ["c170c4ffca2bb55d", "c12a73cd882ff55d"],
        "8003/40": ["4eb2ae68f4267a57", "2d60f85c131842c7"],
        "8003/5": ["056de7ff0c431d7e", "897950be6455b88f"],
        "calls": {"hydrate": 0, "load_state_dict": 0},
    },
    "ei+bf": {
        "8000/40": ["676435e3d3059ff2", "4c84f36a36185ac1"],
        "8000/5": ["a02fdf34f1b8a7d9", "a625f15461039b5f"],
        "8001/40": ["1633df0c63d40a8e", "994b8e80bee290f2"],
        "8001/5": ["0f47082e0b48e792", "c7dff74e2ea6785f"],
        "8002/40": ["9588902b418fe05a", "322c1042297b8ad8"],
        "8002/5": ["16fa27270e9563ab", "40335c529fc72a0d"],
        "8003/40": ["27f9050f1817420b", "aabfbea56162430b"],
        "8003/5": ["084b9868ef4b2630", "c11a2653c90b9174"],
        "calls": {"hydrate": 0, "load_state_dict": 0},
    },
    "ei+scaling": {
        "8000/40": ["5dd45cd0d9efe3fb", "833ddb87fc3b9f96"],
        "8000/5": ["58ceefe343bbc6d7", "15054a0bdbf83895"],
        "8001/40": ["264a73034b967cf7", "c428edc0a2eb7a2f"],
        "8001/5": ["e3aa7ea1a18fbff4", "bb36f2b5a27bbf6d"],
        "8002/40": ["546bee99017726cf", "85fd148aea23e386"],
        "8002/5": ["c170c4ffca2bb55d", "92a73365aa09fda7"],
        "8003/40": ["4eb2ae68f4267a57", "84bc8c5bfa31358a"],
        "8003/5": ["056de7ff0c431d7e", "09af5ae9c92ea824"],
        "calls": {"hydrate": 0, "load_state_dict": 0},
    },
    "full": {
        "8000/40": ["676435e3d3059ff2", "6fc5f3e6b60fe139"],
        "8000/5": ["a02fdf34f1b8a7d9", "6da7e2124f73edca"],
        "8001/40": ["1633df0c63d40a8e", "8cd32a2849cacc4c"],
        "8001/5": ["0f47082e0b48e792", "9f5a379778b181b6"],
        "8002/40": ["9588902b418fe05a", "313c64446d6a19e4"],
        "8002/5": ["16fa27270e9563ab", "8320e188ac2642e4"],
        "8003/40": ["27f9050f1817420b", "d72cd66b2c8bf0af"],
        "8003/5": ["084b9868ef4b2630", "e43d3cca3cb7bb82"],
        "calls": {"hydrate": 0, "load_state_dict": 0},
    },
    "scaling": {
        "8000/40": ["cb09c088f1e1bbe0", "27e29e4257a4ec82"],
        "8000/5": ["5f4cade1f10d9716", "3363294638b18c69"],
        "8001/40": ["e0893454cc42e9e1", "557b9818511d8e39"],
        "8001/5": ["4d246e016bbe140f", "ba64a01b559ab3a0"],
        "8002/40": ["506bf8c609ce29bd", "bbfb16859d5d2848"],
        "8002/5": ["6a7c9ede4aa12f95", "db28f3865ea80747"],
        "8003/40": ["58107904c4fe6615", "771901000e986b72"],
        "8003/5": ["23fa1e1ac231306f", "ce11381e9da980c5"],
        "calls": {"hydrate": 0, "load_state_dict": 0},
    },
    "three_off": {
        "8000/40": ["1510dcdb4b3f89de", "c32bb23e732b1fe4"],
        "8000/5": ["5f4cade1f10d9716", "2c69ccaa79c7408b"],
        "8001/40": ["69d06c9ae19b67b1", "c6dacf37c1d3c58b"],
        "8001/5": ["4d246e016bbe140f", "b43244c94d1b0fa8"],
        "8002/40": ["506bf8c609ce29bd", "68533446be60ae04"],
        "8002/5": ["6a7c9ede4aa12f95", "6b3d6dc9ed437a17"],
        "8003/40": ["7b2db17a3c3b8d6a", "84b128f852fadfc8"],
        "8003/5": ["23fa1e1ac231306f", "4ea726a130bdf971"],
        "calls": {"hydrate": 0, "load_state_dict": 0},
    },
}


@pytest.mark.parametrize("arm", ARMS)
def test_fold19_merged_tree_reads_the_same_numbers(arm):
    got = arm_hashes(ROOT, arm)
    assert got["calls"] == {"hydrate": 0, "load_state_dict": 0}
    assert got == GOLDEN[arm], (
        f"Fold 19: arm {arm} differs from the pre-merge tree; the block stays VOID"
    )


if __name__ == "__main__":
    tree = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT
    print(json.dumps({arm: arm_hashes(tree, arm) for arm in ARMS}, indent=1, sort_keys=True))
