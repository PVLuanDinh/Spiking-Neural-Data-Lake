"""D12 P3 brain check (PREREG section d + A4 C1), pattern of SHOWCASE-EXP\\brain\\brain_run.py. Harness, NOT SNDL source.

A throwaway brain (never the live lake) loads the converted A8-BASE_s6 ear and a pack of 200 dev recordings perturbed by the
instrument; its per-tick answers must equal the instrument's batched predictions frame for frame.
  python brain_check.py del0.5   -> out/brain_del0.5.json (equivalence on a perturbed pack)
  python brain_check.py del1     -> out/brain_del1.json   (known positive: every answer = argmax(b_out))
Hard pass conditions: perceiving_audio, encoder state equal, each index once, audio_seen == 200 (else VOID), answers_differ 0.
"""

import json
import os
import sys

import numpy as np
import torch

import shd_robustness as R

HERE = os.path.dirname(os.path.abspath(__file__))
N = 200
TICK_CAP = 20_000  # = brain_run.TICK_CAP
WORKTREE = os.path.normcase(r"D:\AI-project\lanes\d12-1106\src")


def build_pack(tag, ids, recs):
    level = {"del0.5": 0.5, "del1": 1.0}[tag]
    fr, _ = R.level_frames(recs, ids, R.AX_DEL, R.DEL_P.index(level), level, 0)
    labels = R.DEV_LABELS.copy()
    R.assert_pack(fr, labels)  # A4 C1, at build
    clean, _ = R.level_frames(recs, ids, R.AX_DEL, 0, 0.0, 0)
    path = os.path.join(HERE, "out", "packs", f"pack_{tag}.npz")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.savez(path, frames=fr, labels=labels, ids=np.asarray(ids, np.int64))
    return path, R.sha(fr) != R.sha(clean)


def run(tag):
    import snn_data_lake
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate.home import throwaway_home

    assert os.path.normcase(snn_data_lake.__file__).startswith(WORKTREE), snn_data_lake.__file__
    torch.set_num_threads(R.THREADS)
    ids, recs = R.load_dev(limit=N)
    enc = R.load_e2_encoder("A8-BASE_s6")
    ckpt = os.path.join(HERE, "out", "ckpt", "A8-BASE_s6.pt")
    pack, perturbed = build_pack(tag, ids, recs)
    z = np.load(pack)
    frames, labels = z["frames"], z["labels"]
    R.assert_pack(frames, labels)  # A4 C1, at load
    ref = R.make_predict(enc)(frames)
    want = R.state_sha(enc.net.state_dict())
    os.environ["SNN_EPROP_AUDIO_CKPT"] = ckpt
    os.environ["SNN_SHD_PACK"] = pack
    row = {"tag": tag, "pack_sha": R.sha_file(pack), "ckpt_sha": R.sha_file(ckpt), "pkg": snn_data_lake.__file__,
           "pack_differs_from_clean": perturbed}
    seen = []
    with throwaway_home() as h:
        row["home"] = str(h) if h is not None else os.environ.get("NORD_HOME")
        brain = make_brain(seed=0, persist=False)
        try:
            row["perceiving_audio"] = bool(brain._perceiving_audio)
            row["enc_state_equal"] = brain._audio_enc is not None and R.state_sha(brain._audio_enc.net.state_dict()) == want
            ticks, last = 0, 0
            while brain._audio_ptr < N and ticks < TICK_CAP:
                brain.tick()
                ticks += 1
                if brain._audio_seen > last:
                    last = brain._audio_seen
                    seen.append([(brain._audio_ptr - 1) % N, int(brain._perceived_word)])
            row.update({"ticks": ticks, "audio_ptr": int(brain._audio_ptr), "audio_seen": int(brain._audio_seen),
                        "audio_perception_acc": brain.state()["audio_perception_acc"]})
        finally:
            brain.close()
    got = dict(seen)
    row["each_index_once"] = sorted(i for i, _ in seen) == list(range(N))
    row["answers_differ"] = int(sum(got.get(i) != int(ref[i]) for i in range(N)))
    row["ref_hits"] = int((ref == labels).sum())
    row["acc_equal_ref"] = row["audio_perception_acc"] == round(row["ref_hits"] / N, 4)
    cond = {"perceiving_audio": row["perceiving_audio"], "enc_state_equal": row["enc_state_equal"],
            "each_index_once": row["each_index_once"], "answers_differ_0": row["answers_differ"] == 0,
            "acc_equal_ref": row["acc_equal_ref"], "pack_differs_from_clean": perturbed}
    if tag == "del1":
        cls = R.b_out_argmax(enc)
        share = round(float((labels == cls).mean()), 4)
        cond["all_answers_argmax_b_out"] = all(got.get(i) == cls for i in range(N))
        cond["acc_equals_class_share"] = row["audio_perception_acc"] == share
        row.update({"argmax_b_out": cls, "class_share_200": share})
    row["VOID"] = row["audio_seen"] != N  # A4 C1 hard condition
    row["conditions"] = cond
    row["PASS"] = (not row["VOID"]) and all(cond.values())
    with open(os.path.join(HERE, "out", f"brain_{tag}.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"row": row, "seen": seen, "ref": ref.tolist()}, fh)
    print(json.dumps(row))
    return row


if __name__ == "__main__":
    run(sys.argv[1])
