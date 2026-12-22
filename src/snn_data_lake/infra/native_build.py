"""Build `snn_data_lake._native` (the binding crate native/sndl-python) and place it in the package: the ONE
mechanism for a developer, a lane and CI (never `maturin develop`, which adds an editable `.pth` into the
shared venv pointing at whichever worktree ran it).

`maturin build --release` makes a real wheel; its filename TAG is asserted to be the free-threaded,
version-specific `cp3XY-cp3XYt-*` (Phase 0 item 8a: asking for abi3 on 3.14t does NOT fail, maturin silently
builds cp314t, and an abi3 wheel built elsewhere cannot load on a free-threaded interpreter, so the tag is the
gate, not a build error). The extension file is then extracted from that wheel into `src/snn_data_lake/`
(polars places `polars/_polars.abi3.so` inside its package the same way), because `.venv-lake` imports
`snn_data_lake` from `src/` (editable `.pth` + every lane's `PYTHONPATH=src`): a `pip install` of the wheel
would land `snn_data_lake/_native.pyd` in a site-packages directory that `src/snn_data_lake` shadows.
(maturin 1.15 lays the wheel out as `_native/_native<EXT_SUFFIX>`; only the file name is relied on.)

usage: python -m snn_data_lake.infra.native_build [--maturin PATH] [--python PATH] [--out DIR]
(lives in the governed package, not tools/: P4c, every build is governed; the p4c_ratchet tools zone is
closed to new files.)

This file is ALSO the hatch build hook (`[tool.hatch.build.targets.wheel.hooks.custom] path` names it;
hatchling calls `get_build_hook`), so `pip install .`, `pip install -e .`, `pip install --target` and
`python -m build --wheel` run the same `main` on EVERY build (a present extension may be stale), and the wheel
ships it tagged for this interpreter (Codex B2 integrator MAJOR 1: the PFC made `_native` a hard runtime
dependency that no install path built). No `hatch_build.py` at the repo root: a root `.py` is an
ungoverned build under P4c (p4c_ratchet's `<repo root>` zone may only fall), and the hook belongs to the
one governed build module anyway.
"""

import argparse
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import sysconfig
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[3]  # src/snn_data_lake/infra/<this> -> repo root
PKG = ROOT / "src" / "snn_data_lake"
MANIFEST = ROOT / "native" / "sndl-python" / "Cargo.toml"
SIDECAR = PKG / "_native.build.json"  # gitignored with the extension (`_native.*`)


def _label(f):
    try:
        return f.relative_to(ROOT).as_posix()
    except ValueError:  # a cargo home config file: named by its place, not by its path
        return "CARGO_HOME/" + f.name


def build_fp(python, maturin):
    """The build's INPUTS, which a rebuild reproduces (2026-12-16, A+B on the landing batch: the
    extension's BYTES differ lane to lane from one source, so a byte-keyed pin could never match a
    fresh build): every native/ Cargo.toml, Cargo.lock, pyproject.toml and .rs (line endings folded),
    the pinned toolchain file, cargo config files (repo, native/, CARGO_HOME), `rustc -vV`,
    `maturin --version`, the release profile, the value-carrying cargo/rustc env and the target
    interpreter's version. sha256 hex."""
    h = hashlib.sha256()
    native = ROOT / "native"
    files = [
        f
        for f in native.rglob("*")
        if f.is_file()
        and "target" not in f.relative_to(native).parts
        and (f.suffix == ".rs" or f.name in ("Cargo.toml", "Cargo.lock", "pyproject.toml"))
    ]
    files.append(ROOT / "rust-toolchain.toml")
    cargo_home = pathlib.Path(os.environ.get("CARGO_HOME", pathlib.Path.home() / ".cargo"))
    for d in (ROOT, native, cargo_home):  # cargo config can carry rustflags past the env
        cfg = d if d == cargo_home else d / ".cargo"
        files += [cfg / n for n in ("config.toml", "config") if (cfg / n).is_file()]
    for f in sorted(set(files), key=_label):
        h.update(_label(f).encode() + b"\0")
        h.update(f.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    rustc = subprocess.run(["rustc", "-vV"], cwd=ROOT, check=True, capture_output=True, text=True)
    pyver = subprocess.run(
        [python, "-c", "import sys; print(sys.version)"], check=True, capture_output=True, text=True
    )
    mat = subprocess.run([maturin, "--version"], check=True, capture_output=True, text=True)
    # value-carrying build env (never path-valued ones such as CARGO_HOME / CARGO_TARGET_DIR, which
    # differ per lane): flags, profile overrides, target and a substituted compiler
    env = sorted(
        (k, v)
        for k, v in os.environ.items()
        if k in ("RUSTFLAGS", "CARGO_ENCODED_RUSTFLAGS", "RUSTC", "RUSTC_WRAPPER")
        or (k.startswith(("CARGO_PROFILE_", "CARGO_BUILD_")) and k != "CARGO_BUILD_TARGET_DIR")
        or (k.startswith("CARGO_TARGET_") and k.endswith("RUSTFLAGS"))
    )
    for part in (rustc.stdout, mat.stdout, "release", repr(env), pyver.stdout):
        h.update(part.replace("\r\n", "\n").encode() + b"\0")
    return h.hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    # PATH first, then the interpreter's own scripts dir: the [dev] extra installs maturin into the venv,
    # whose Scripts/ (bin/) is not on PATH when the venv python is called by absolute path.
    venv_maturin = shutil.which("maturin", path=str(pathlib.Path(sys.executable).parent))
    ap.add_argument(
        "--maturin", default=shutil.which("maturin") or venv_maturin, help="maturin executable"
    )
    ap.add_argument("--python", default=sys.executable, help="interpreter to build for")
    ap.add_argument("--out", default=ROOT / "native" / "target" / "wheels", help="wheel directory")
    a = ap.parse_args(argv)
    if not a.maturin:
        sys.exit("maturin not found on PATH: pass --maturin")
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("sndl_native-*.whl"):
        old.unlink()  # exactly one wheel is judged below
    fp = build_fp(a.python, a.maturin)
    cmd = [a.maturin, "build", "--release", "-m", str(MANIFEST), "-i", a.python, "-o", str(out)]
    subprocess.run(cmd, cwd=ROOT, check=True)  # cwd=ROOT: rust-toolchain.toml pins the compiler
    (wheel,) = out.glob("sndl_native-*.whl")
    tag = wheel.stem.split("-", 2)[2]  # <python>-<abi>-<platform>
    v = f"{sys.version_info.major}{sys.version_info.minor}"
    if not tag.startswith(f"cp{v}-cp{v}t-"):
        sys.exit(f"refusing {wheel.name}: tag {tag!r} is not the free-threaded cp{v}-cp{v}t build")
    suffix = sysconfig.get_config_var("EXT_SUFFIX")  # .cp314t-win_amd64.pyd / .cpython-314t-...so
    with zipfile.ZipFile(wheel) as z:
        (name,) = [n for n in z.namelist() if pathlib.PurePosixPath(n).name == "_native" + suffix]
        target = PKG / pathlib.PurePosixPath(name).name
        for stale in PKG.glob("_native.*"):
            if stale not in (target, SIDECAR):
                stale.unlink()  # one extension in the package, never two interpreters' worth
        data = z.read(name)
        # Identical bytes are left in place: Windows refuses to overwrite a LOADED .pyd, and a process that
        # already imported the extension (run_selfchecks in-process, a live daemon) rebuilds to the same bytes.
        if not (target.exists() and target.read_bytes() == data):
            target.write_bytes(data)
    # the fingerprint names THESE bytes: a pyd copied or rebuilt without it no longer matches
    side = {"build_fp": fp, "pyd": target.name, "pyd_sha256": hashlib.sha256(data).hexdigest()}
    SIDECAR.write_text(json.dumps(side, indent=1) + "\n", encoding="utf-8")
    print(f"native: {wheel.name} ({tag}) -> {target.relative_to(ROOT)}")
    return 0


# distinct-from: infra/brain_native_selfbuild.py -- DataIngestSource is a self-build PROPOSAL stub (learned
# changes from ingested data); nothing below proposes anything, it packages the compiled binding.
# distinct-from: reservoir/recurrent_pool.py, faculties/theta_gamma_code.py -- encoder transport and LIF
# population builders: "build" there is a network, here a wheel.
# distinct-from: reasoning/ar_spiking_lm_serve.py -- build_random_artifact writes a test serve artifact.
def hook_initialize(build_data, build=None):
    """The build hook's body: ALWAYS build+place the extension (an existing file proves nothing about
    the Rust source it came from -- Codex B2-fold MAJOR: a stale .pyd shipped; cargo no-ops when fresh
    and `main` leaves identical bytes in place), and stop the wheel claiming `py3-none-any` -- a .pyd in
    a pure wheel installs anywhere and imports nowhere else. `build` is injected by
    tests/test_hatch_build.py; the hook passes `main`."""
    (build or main)([])
    build_data["pure_python"] = False
    build_data["infer_tag"] = True


def get_build_hook():
    """hatchling's custom-hook finder. Imported lazily: hatchling lives in the isolated build env (with
    maturin, both in [build-system].requires), never in .venv-lake."""
    from hatchling.builders.hooks.plugin.interface import BuildHookInterface

    class NativeBuildHook(BuildHookInterface):
        def initialize(self, version, build_data):
            hook_initialize(build_data)

    return NativeBuildHook


if __name__ == "__main__":
    sys.exit(main())
