"""The real perception tier without its trained checkpoints (batch 1 PC reds, 2026-12-22). The
checkpoints are not tracked, so a checkout without them boots the stdlib tier: no real vision or
audio learner ever recruits, and a test that assumes none passes there and fails on a machine that
has them. These are UNTRAINED encoders with the default (64 wide) shape over the tracked frame
packs: real recruits, real widths, the same on every machine. Never a claim about perception."""

from pathlib import Path

MODELS = Path(__file__).resolve().parents[1] / "models"


def synthetic_assets(dest, vision_hidden=None):
    """Write the two checkpoints under `dest`; return the env that boots a brain on them."""
    import torch

    from snn_data_lake.sensorimotor.eprop_nmnist import EpropNet
    from snn_data_lake.sensorimotor.eprop_shd import EpropAudioNet

    dest = Path(dest)
    vision = EpropNet(seed=0, **({"hidden": vision_hidden} if vision_hidden else {}))
    env = {
        "SNN_PERCEPTION_PACK": str(MODELS / "nmnist_pack.npz"),
        "SNN_SHD_PACK": str(MODELS / "shd_pack.npz"),
    }
    for var, net in (("SNN_EPROP_CKPT", vision), ("SNN_EPROP_AUDIO_CKPT", EpropAudioNet(seed=0))):
        path = dest / f"{var}.pt"
        torch.save({"model": net.state_dict(), "config": net.config()}, path)
        env[var] = str(path)
    return env
