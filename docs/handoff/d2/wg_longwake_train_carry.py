"""Carry CI1's train memmap to the cloud for read 1b (WG-LONGWAKE-TRAIN-PREDATA-DRAFT-1221.md s10).
The frames are whole event counts, so uint8 holds them exactly; `unpack` accepts nothing but the
original file, byte for byte: its full sha256, given on the command line because the keeper sends
it apart from the file (B 1, C fold 1). A refused rebuild never holds the final name (C fold 2). Labels and speakers are never opened.

  python wg_longwake_train_carry.py pack <framesA_f32.npy> <OUT.npz>       # on the PC
  python wg_longwake_train_carry.py unpack <IN.npz> <framesA_f32.npy> <SHA256>   # in the cloud
"""

import hashlib
import os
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


def unpack(src, dst, want):
    with np.load(src) as z:
        u = z["frames"]
    tmp = str(dst) + ".unchecked"
    X = np.lib.format.open_memmap(tmp, "w+", np.float32, u.shape)
    for i in range(0, len(u), 512):
        X[i : i + 512] = u[i : i + 512]
    X.flush()
    del X
    got = sha(tmp)
    if got != want:
        raise SystemExit(f"REFUSED: rebuilt file {got} is not the PC's {want}")
    os.replace(tmp, dst)
    print(f"rebuilt {dst} sha256 {got}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["pack"] and len(args) == 3:
        pack(*args[1:])
    elif args[:1] == ["unpack"] and len(args) == 4:
        unpack(*args[1:])
    else:
        raise SystemExit(__doc__)
