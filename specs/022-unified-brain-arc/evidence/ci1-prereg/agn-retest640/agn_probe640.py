"""CI-IN AGN r1 harness (frozen PREREG-CI-IN-AGN.r1-DRAFT.md, sha256 0b24d0d0...8d2c; FREEZE-CI-IN-AGN-r1.md).

Arms AGN / ENC / UNT / PROJ (D = 4 draws) / RAW through the brain's pool and r5.1's probe recipe; probe trained on the six LEARNER
speakers {0,1,2,3,7,8}, scored on VALIDATION speakers {6,9}; the SHD test split is never read (rows of split 1 are refused).
Runs from the build worktree (PYTHONPATH=<worktree>/src); imports the brain's trainer, pool and probe read-only.

  python agn.py pins                     -> norm_agn.npz + pins_agn.json (normaliser refit on learner speakers; planted check)
  python agn.py check                    -> checks_agn.json (R-L behavioural, R-T targets, R-E cosine/permutation/wrong-sign)
  python agn.py run --seed S --arm A [--draw D] [--out DIR]   -> DIR/S_A_dD.json
"""

import argparse
import hashlib
import json
import os
import sys
import time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import probe640_patch  # noqa: F401  TIMING ONLY
import conf_enc as ce  # noqa: E402  (class order, batched zbar read)
import conf_rs5 as rs  # noqa: E402  (data, sub-seeds, normaliser apply, c solve, projection, probe)

LEARN, SCORE = (0, 1, 2, 3, 7, 8), (6, 9)
EPOCHS, LR, BATCH, HIDDEN, K_AGN = 1, 2e-3, 64, 640, 21  # TIMING PROBE ONLY (640-unit retest), never a result
NORM = os.path.join(HERE, "norm_agn.npz")
PREREG = os.path.join(os.path.dirname(HERE), "PREREG-CI-IN-AGN.r1-DRAFT.md")
PREREG_SHA = "0b24d0d0b83bca5442cba35600358c0f66ca41edeccbc59b4bbe58452ff48d2c"


def splits(y, spk_split):
    spk, split = spk_split
    learn = np.where(np.isin(spk, LEARN) & (split == 0))[0]
    score = np.where(np.isin(spk, SCORE) & (split == 0))[0]
    assert not np.any(split[np.concatenate([learn, score])]), "REFUSED: a test-split row was selected"
    return learn, score


def frame_categories(frames):
    """G1C-NEW 1b's category per raw frame: argmax over 20 groups of 35 channels (remainder to the last), lowest on a tie, 20 if
    all-zero."""
    from snn_data_lake.instruments.ci_in_readout import frame_category

    return np.array([frame_category(f) for f in frames], dtype=np.int64)


def next_targets(frames):
    """AGN's label-free per-step target: step t predicts the category of frame t+1; the last step has none (-1)."""
    cats = frame_categories(frames)
    return np.concatenate([cats[1:], [-1]])


def fit_norm(X, idx):
    s1, s2, n = np.zeros(700), np.zeros(700), 0
    for i in range(0, len(idx), 256):
        b = np.asarray(X[idx[i : i + 256]], dtype=np.float64).reshape(-1, 700)
        s1 += b.sum(0)
        s2 += (b * b).sum(0)
        n += b.shape[0]
    mean = s1 / n
    return mean, np.sqrt(np.maximum(s2 / n - mean * mean, 0.0))


def load_norm():
    z = np.load(NORM)
    return z["mean"], z["sd"]


def task1_recs(seed, y, learn):
    task1 = ce.class_order(seed)[:2]
    return task1, np.array([r for r in learn if y[r] in task1])


def train(seed, arm, X, y, learn, mean, sd, *, permute_labels=False, epochs=EPOCHS):
    """AGN (per-step next-category targets, labels never read), ENC (task-1 labels) or UNT (initial weights). Task-1
    recordings of the learner speakers only; s_enc seeds weights and data order (r5.1 0c)."""
    from snn_data_lake.sensorimotor.eprop_shd import EpropAudioNet, _apply_grads, eprop_grads

    s_enc = rs.sub("s_enc", seed) % 1_000_000
    task1, recs = task1_recs(seed, y, learn)
    lab = {task1[0]: 0, task1[1]: 1}
    labels = np.array([lab[int(y[r])] for r in recs])
    if permute_labels:  # R-L: permute the labels AMONG the selected recordings (membership unchanged)
        labels = np.random.default_rng(np.random.SeedSequence([9395, 11])).permutation(labels)
    torch.manual_seed(s_enc)
    net = EpropAudioNet(channels=700, num_classes=K_AGN if arm == "AGN" else 2, hidden=HIDDEN, seed=s_enc)
    if arm == "UNT":
        return net, task1, recs
    opt = torch.optim.Adam(net.parameters(), lr=LR, betas=(0.9, 0.999))
    rng = np.random.default_rng(s_enc)
    pos = {int(r): i for i, r in enumerate(recs)}
    for _ in range(epochs):
        order = rng.permutation(recs)
        for i in range(0, len(order), BATCH):
            b = order[i : i + BATCH]
            raw = [np.asarray(X[r], np.float64) for r in b]
            xb = torch.as_tensor(np.stack([rs.norm_apply(f, mean, sd) for f in raw])).float()
            if arm == "AGN":
                yb = torch.as_tensor(np.stack([next_targets(f) for f in raw]))  # from the frames only
            else:
                yb = torch.as_tensor([int(labels[pos[int(r)]]) for r in b])
            grads, _, _ = eprop_grads(net, xb, yb)
            _apply_grads(net, grads, opt)
    return net, task1, recs


def weights_sha(net):
    h = hashlib.sha256()
    for k, v in sorted(net.state_dict().items()):
        h.update(k.encode())
        h.update(v.detach().cpu().numpy().astype("<f4").tobytes())
    return h.hexdigest()


def features_from_traces(Zc, idx, c, pool_seed):
    return ce.features_enc(Zc, idx, c, pool_seed)


def cmd_pins():
    X, y, spk = rs.load()
    learn, score = splits(y, spk)
    mean, sd = fit_norm(X, learn)
    planted_mean, _ = fit_norm(X, np.concatenate([learn, score[:50]]))
    assert not np.array_equal(planted_mean, mean), "REFUSED: the leakage check cannot see a planted speaker-6/9 inclusion"
    np.savez(NORM, mean=mean, sd=sd)
    pins = {"n_learn": int(len(learn)), "n_score": int(len(score)), "learn_speakers": LEARN, "score_speakers": SCORE,
            "speaker_6_9_in_norm": int(np.isin(spk[0][learn], SCORE).sum()), "zero_sd_channels": int((sd == 0).sum()),
            "norm_agn_sha256": rs.sha_file(NORM), "frames_sha": rs.sha_file(os.path.join(rs.MEM, "framesA_f32.npy")),
            "prereg_sha256": rs.sha_file(PREREG)}
    assert pins["prereg_sha256"] == PREREG_SHA, "REFUSED: the pre-registration differs from its freeze"
    assert pins["speaker_6_9_in_norm"] == 0
    json.dump(pins, open(os.path.join(HERE, "pins_agn.json"), "w"), indent=1)
    print(json.dumps(pins))


def cmd_check():
    from snn_data_lake.plasticity.eprop_kernel import _cosine, bptt_grads
    from snn_data_lake.sensorimotor.eprop_shd import EpropAudioNet, eprop_grads

    X, y, spk = rs.load()
    learn, _ = splits(y, spk)
    mean, sd = load_norm()
    out = {}
    # R-T: per-step targets equal an independent recomputation on 3 fixed recordings
    for r in learn[:3]:
        f = np.asarray(X[r], np.float64)
        size = 700 // 20
        indep = []
        for t in range(1, 100):
            g = [f[t, k * size : (k + 1) * size].sum() for k in range(19)] + [f[t, 19 * size :].sum()]
            indep.append(20 if max(g) == 0 else int(np.argmax(g)))
        assert list(next_targets(f)[:99]) == indep and next_targets(f)[99] == -1
    out["R-T"] = "3/3 recordings equal"
    # R-E on the pinned real fixture: first 8 task-1 recordings of seed 9395, at init and on trained weights
    _, recs = task1_recs(9395, y, learn)
    raw = [np.asarray(X[r], np.float64) for r in recs[:8]]
    xb = torch.as_tensor(np.stack([rs.norm_apply(f, mean, sd) for f in raw])).float()
    yb = torch.as_tensor(np.stack([next_targets(f) for f in raw]))
    perm = torch.as_tensor(np.random.default_rng(np.random.SeedSequence([9395, 7])).permutation(100))
    trained, _, _ = train(9395, "AGN", X, y, learn, mean, sd)
    for name, net in (("init", EpropAudioNet(channels=700, num_classes=K_AGN, hidden=HIDDEN, seed=rs.sub("s_enc", 9395) % 1_000_000)),
                      ("trained", trained)):
        e = eprop_grads(net, xb, yb)[0]
        t = bptt_grads(net, xb, yb)
        tp = bptt_grads(net, xb, yb[:, perm])
        row = {k: {"cos": _cosine(e[k], t[k]), "perm_null": _cosine(e[k], tp[k]), "wrong_sign": _cosine(-e[k], t[k])}
               for k in ("W_in", "W_rec")}
        row["product"] = row["W_in"]["cos"] * row["W_rec"]["cos"]
        out[f"R-E {name}"] = row
    # R-L behavioural: AGN ignores labels (same sha under a label permutation); ENC does not (positive control)
    a1 = weights_sha(train(9395, "AGN", X, y, learn, mean, sd, epochs=1)[0])
    a2 = weights_sha(train(9395, "AGN", X, y, learn, mean, sd, epochs=1, permute_labels=True)[0])
    e1 = weights_sha(train(9395, "ENC", X, y, learn, mean, sd, epochs=1)[0])
    e2 = weights_sha(train(9395, "ENC", X, y, learn, mean, sd, epochs=1, permute_labels=True)[0])
    out["R-L"] = {"agn_equal": a1 == a2, "enc_differs": e1 != e2, "epochs": 1}
    json.dump(out, open(os.path.join(HERE, "checks_agn.json"), "w"), indent=1, default=float)
    print(json.dumps(out, default=float))


def cmd_run(seed, arm, draw=1, outdir=None):
    X, y, spk = rs.load()
    learn, score = splits(y, spk)
    assert rs.sha_file(PREREG) == PREREG_SHA, "REFUSED: the pre-registration differs from its freeze"
    pins = json.load(open(os.path.join(HERE, "pins_agn.json")))
    assert rs.sha_file(NORM) == pins["norm_agn_sha256"], "REFUSED: norm_agn.npz differs from its pin"
    mean, sd = load_norm()
    t0 = time.time()
    order = np.random.default_rng(rs.sub("s_order", seed)).permutation(learn)
    pool_seed = rs.sub("s_pool", seed) % 1_000_000
    res = {"seed": seed, "arm": arm, "draw": draw}
    if arm in ("AGN", "ENC", "UNT"):
        net, task1, recs = train(seed, arm, X, y, learn, mean, sd)
        res.update(task1=task1, n_train=int(len(recs)), weights_sha256=weights_sha(net))
        assert not set(recs.tolist()) & set(score.tolist()), "REFUSED: a scoring recording trained the encoder"
        Zc = ce.zbar_all(net, X, np.concatenate([learn, score]), mean, sd)
        c, reached = ce.solve_c_enc(Zc, learn)  # the 1.73 rule on the learner pass, r5.1's fallback included
        res.update(c=c, mean_norm_reached=reached)
        Ftr, rid_tr = features_from_traces(Zc, order, c, pool_seed)
        Fsc, rid_sc = features_from_traces(Zc, score, c, pool_seed)
    elif arm in ("PROJ", "RAW"):
        cc = rs.fit_c(arm, seed, X, learn, mean, sd, draw=draw)
        res["c"] = list(cc.values())[0] if cc else None
        Ftr, rid_tr = rs.features(arm, seed, X, order, mean, sd, cc, draw=draw)
        Fsc, rid_sc = rs.features(arm, seed, X, score, mean, sd, cc, draw=draw)
    else:
        sys.exit(f"REFUSED: unknown arm {arm}")
    acc, nrec = rs.probe_score(Ftr, y[rid_tr], Fsc, rid_sc, y, seed)
    res.update(rs=acc, n_score_recordings=nrec, seconds=round(time.time() - t0, 1), prereg_sha256=PREREG_SHA,
               norm_agn_sha256=pins["norm_agn_sha256"])
    outdir = outdir or os.path.join(HERE, "out_agn")
    os.makedirs(outdir, exist_ok=True)
    json.dump(res, open(os.path.join(outdir, f"{seed}_{arm}_d{draw}.json"), "w"))
    print(json.dumps(res))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("pins", "check", "run"))
    ap.add_argument("--seed", type=int)
    ap.add_argument("--arm")
    ap.add_argument("--draw", type=int, default=1)
    ap.add_argument("--out")
    a = ap.parse_args()
    {"pins": cmd_pins, "check": cmd_check}.get(a.cmd, lambda: cmd_run(a.seed, a.arm, a.draw, a.out))()
