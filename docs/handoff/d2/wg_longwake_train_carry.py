"""Carry CI1's train memmap to the cloud for read 1b (WG-LONGWAKE-TRAIN-PREDATA-DRAFT-1221.md s10).
The frames are whole event counts, so uint8 holds them exactly; `unpack` accepts nothing but the
original file, byte for byte (its full sha256). Labels and speakers are never opened.

  python wg_longwake_train_carry.py pack <framesA_f32.npy> <OUT.npz>       # on the PC
  python wg_longwake_train_carry.py unpack <IN.npz> <framesA_f32.npy>      # in the cloud
"""

import hashlib
import sys

import numpy as np


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()


def pack(src, dst):
    X = np.load(src, mmap_mode="r")
    if X.ndim != 3 or X.shape[1:] != (100, 700) or X.shape[0] < 8_000 or X.dtype != np.float32:
        raise SystemExit(f"REFUSED: not the train frames ({X.shape} {X.dtype})")
    u = np.empty(X.shape, np.uint8)
    for i in range(0, len(X), 512):
        x = np.asarray(X[i : i + 512])
        if not ((x >= 0) & (x <= 255) & (x == np.floor(x))).all():
            raise SystemExit(f"REFUSED: recordings {i}+ are not whole counts in 0..255")
        u[i : i + 512] = x.astype(np.uint8)
    digest = sha(src)
    np.savez_compressed(dst, frames=u, sha256=np.array(digest))
    print(f"{X.shape} source sha256 {digest}\n{dst} sha256 {sha(dst)}")


def unpack(src, dst):
    with np.load(src) as z:
        u, want = z["frames"], str(z["sha256"])
    X = np.lib.format.open_memmap(dst, "w+", np.float32, u.shape)
    for i in range(0, len(u), 512):
        X[i : i + 512] = u[i : i + 512]
    X.flush()
    del X
    got = sha(dst)
    if got != want:
        raise SystemExit(f"REFUSED: rebuilt file {got} is not the PC's {want}")
    print(f"rebuilt {dst} sha256 {got}")


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("pack", "unpack"):
        raise SystemExit(__doc__)
    {"pack": pack, "unpack": unpack}[sys.argv[1]](sys.argv[2], sys.argv[3])
