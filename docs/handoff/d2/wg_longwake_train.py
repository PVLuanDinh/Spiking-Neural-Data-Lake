"""Owed read 1b (WG-LONGWAKE-TRAIN-PREDATA-DRAFT-1221.md): owed read 4's long wake on the SHD TRAIN
split (CI1's memmap, unlabelled drive, played once in memmap order) through CI1's PROJ front end,
into TUNED and W1 at N 256 and N 2,048. Same blocks, probes, reds and lines as read 4; only the
source and the length change. Runs on Luan's machine only (the train split is not in the cloud).

  python wg_longwake_train.py <FRAMES_NPY> <OUT_DIR> <seed> [...]   # OUT_DIR/<seed>.jsonl (.part until done)
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[2] / "src"  # the src PINNED hashes; first on the path, so -I cannot pick another
sys.path.insert(0, str(SRC))
sys.path.insert(0, str(HERE))
import snn_data_lake  # noqa: E402
from snn_data_lake import _native  # noqa: E402

if Path(snn_data_lake.__file__).resolve().parent != SRC / "snn_data_lake":
    raise RuntimeError(f"RED: snn_data_lake imported from {snn_data_lake.__file__}, not {SRC}")
import wg_longwake as lw  # noqa: E402

MIN_REC = 8_000  # SHD train holds 8,156 recordings; fewer means the wrong file


def code_identity():
    """D (line 3 low) + C fold 1: the src tree hash (pinned by the reader), the commit, a clean
    tree, and the native module (its build file is gitignored, so the clean check passes it)."""
    git = lambda *a: subprocess.run(["git", "-C", str(SRC), *a], capture_output=True, text=True,  # noqa: E731
                                    check=True).stdout.strip()
    lw._check(git("status", "--porcelain", "--", ".") == "", "src has uncommitted changes")
    return {"git_commit": git("rev-parse", "HEAD"), "src_tree": git("rev-parse", "HEAD:src"),
            "native": str(Path(_native.__file__).resolve().relative_to(SRC)),
            "native_sha256": hashlib.sha256(Path(_native.__file__).read_bytes()).hexdigest()}


def source(path):
    """The train memmap, refused if its name says test (R-D1); checked for shape and counts."""
    ci1 = lw._ci1()
    X = np.load(ci1.refuse_test_split(str(path)), mmap_mode="r")  # labels are never opened
    lw._check(X.ndim == 3 and X.shape[1:] == (lw.FRAMES, 700), f"frames shape {X.shape}")
    lw._check(X.shape[0] >= MIN_REC, f"{X.shape[0]} recordings < {MIN_REC}")
    head = np.asarray(X[: lw.FIT_REC], np.float64)
    lw._check(bool((head >= 0).all() and (head == np.round(head)).all()), "frames are not event counts")
    sha = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 24), b""):
            sha.update(chunk)
    return X, sha.hexdigest()


def run_seed(seed, X, frames_sha, code, out, files):
    n_rec = X.shape[0]
    lw.BLOCK_REC = (n_rec - lw.FIT_REC) // lw.BLOCKS  # 580 at 8,156; read 4's run_arm/input_stats read it
    ci1 = lw._ci1()
    P = ci1.projection_matrix(seed)
    mean, sd, c, reached = ci1.fit_front_end(lambda r: np.asarray(X[r], np.float64), range(lw.FIT_REC), P)
    lw._check(reached == ci1.TARGET_NORM, "front-end target norm not reached")
    rows = [[float(v) for v in r] for r in P]
    mean, sd = mean.tolist(), sd.tolist()
    stop = lw.FIT_REC + lw.BLOCKS * lw.BLOCK_REC
    us = np.empty(((stop - lw.FIT_REC) * lw.FRAMES, 64))  # C fold 4: filled in place, no list copy
    for i, r in enumerate(range(lw.FIT_REC, stop)):
        for j, x in enumerate(np.asarray(X[r], np.float64)):
            us[i * lw.FRAMES + j] = lw.apply(rows, mean, sd, c, x)
    lw._check(lw._hash(lw.apply_ref_rows()) == lw.APPLY_RED, "apply rule != PR 14")  # on the pack, as read 4
    builders, ww = lw.pools(seed)
    ww.parity(seed)  # row (b)'s reds A-E
    stats = lw.input_stats(us)
    lw._check(stats["distinct_after_front_end"] >= stats["ticks"] // 10, "VOID: distinct inputs")
    two = us[: 2 * lw.BLOCK_REC * lw.FRAMES]  # probe red (D): block 2 identical with and without the probe
    a, _ = lw.run_arm(builders[("w1", 256)](), two, probes=(1,), blocks=2)
    b, _ = lw.run_arm(builders[("w1", 256)](), two, probes=(), blocks=2)
    lw._check(json.dumps(a[1]) == json.dumps(b[1]), "probe disturbed the stream")
    hs = {k: hashlib.sha256(v.read_bytes()).hexdigest()[:12] for k, v in files.items()}
    hs["train_frames"] = frames_sha[:12]
    src = {"recordings": n_rec, "block_rec": lw.BLOCK_REC, "unused_tail": n_rec - stop, "code": code}
    out.write(json.dumps({"seed": seed, "kind": "input", **stats, "c": c, "source": src, "hashes": hs}) + "\n")
    for (arm, n), build in builders.items():
        blocks, probe = lw.run_arm(build(), us)
        out.write(json.dumps({"seed": seed, "kind": "arm", "arm": arm, "n": n, "blocks": blocks,
                              "probes": {str(k): v for k, v in probe.items()}, "hashes": hs}) + "\n")
        out.flush()


def main(argv):
    if len(argv) < 3:
        raise SystemExit(__doc__)
    frames, out_dir, seeds = Path(argv[0]), Path(argv[1]), [int(s) for s in argv[2:]]
    lw._check(not any((p / ".git").exists() for p in out_dir.resolve().parents), "OUT_DIR lies in a git worktree")
    code = code_identity()
    X, frames_sha = source(frames)
    import wg_wide as ww

    files = {**ww.FILES, "wg_longwake": HERE / "wg_longwake.py", "wg_longwake_train": Path(__file__).resolve(),
             "ci1_stream_vendored": lw.VENDOR, "shd_pack": lw.PACK}
    out_dir.mkdir(parents=True, exist_ok=True)
    for seed in seeds:  # read 4's one-file-per-seed rule: a .part or a finished file is never re-run
        part, done = out_dir / f"{seed}.part", out_dir / f"{seed}.jsonl"
        if part.exists() or done.exists():
            raise SystemExit(f"REFUSED: seed {seed} already attempted ({part.name})")
        with part.open("w", newline="\n") as f:
            run_seed(seed, X, frames_sha, code, f, files)
        part.rename(done)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
