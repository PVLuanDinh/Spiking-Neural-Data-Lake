---
name: snn-kernel-profiling
description: Profile the SNDL spiking-neural-data-lake stack — GeNN/pygenn CUDA kernels, torch NORD_GPU paths, and the live brain daemon — to find where time actually goes. Use when something in SNDL is slow, when a GPU is suspected of being idle or underused, before claiming any speedup, when a battery or tick rate regresses, or on queries about py-spy, pygenn timing, NORD_GPU, nsys, ncu, or "is the GPU being used".
---

# SNN kernel profiling (SNDL)

Repo: `D:\AI-project\spiking-neural-data-lake`. Gate env: `.venv-lake` (free-threaded 3.14,
torch 2.11.0+cu128, pygenn 5.4.0). GPU: RTX 5070, Blackwell `sm_120`.

Ladder below is **cheapest-first, and each rung is gated by the one above it**. Do not capture
more than the current question needs; a deeper capture on an un-diagnosed workload produces a
number nobody can act on.

## Rung 0 — is the work happening at all, and does removing it move the number?

Run this *before* any profiler. Two SNDL-specific failure modes live here and no profiler
catches either.

1. **Count the work.** Ticks, spikes, batches — whatever the unit is. A loop that isn't running
   profiles as "fast". A weight that moves is not a weight that fired.
2. **Neuter and measure.** Stub out the suspected hot path and re-time. If total time barely
   moves, the profiler's attribution was wrong and optimising there is wasted. **Profiler
   attribution is not time.** This step, not the flame graph, is what licenses an optimisation.

Only when the count is non-zero and neutering moves the number do you go to rung 1.

## Rung 1 — is the GPU busy?

Nothing in `src/` reads GPU utilisation: there is no `nvidia-smi`, `nsys`, `ncu`, or `pynvml`
call anywhere in the tree (verified by word-boundary grep with a positive control — a plain
substring grep false-positives on `\nsys` inside `'import sys\nsys.path...'`). So this rung is a
manual `nvidia-smi` in a second shell while the workload runs.

```powershell
nvidia-smi --query-gpu=utilization.gpu,utilization.memory,clocks_throttle_reasons.active --format=csv -l 1
```

- **Low utilisation while the workload runs → stop. The bottleneck is host-side.** Go back to
  rung 0 and profile the CPU. A kernel trace tells you nothing a busy GPU wouldn't.
- **Throttle reasons present** → clock-limited; no number taken now is representative.
- Measure **per process**, not per machine. Another process on the card makes the reading a lie.

Device selection is `src/snn_data_lake/infra/device.py` (`NORD_GPU=1` / `NORD_DEVICE=cuda`,
CPU fallback with a message). Note `docs/PERFORMANCE.md` still cites
`reasoning/torch_device.py::resolve_device()` — that path does not exist; the module moved.
Confirm the run actually resolved to CUDA before believing a GPU number.

Typical run shape:

```powershell
$env:NORD_GPU=1; $env:PYTHONPATH="src"; .venv-lake\Scripts\python.exe -m snn_data_lake.instruments.deep_stdp
```

## Rung 2 — where does the time go?

**CPU side.** py-spy is **not installed** (not on PATH, not in `.venv-lake`), so the py-spy
figures in `docs/PERFORMANCE.md` cannot be reproduced as the repo stands. Install into the gate
env before quoting anything new:

```powershell
.venv-lake\Scripts\python.exe -m pip install py-spy
.venv-lake\Scripts\py-spy.exe record -o profile.svg --rate 200 --pid <PID>
```

Sample the **live daemon** by pid where the question is about the running brain — an offline
re-run is a different workload with different cache behaviour.

**GPU side (GeNN).** pygenn compiles a CUDA backend; the kernel time is inside generated code, so
Python-level profilers show a single opaque call. Time the phases separately —
codegen/build vs. simulate — because a cold build dominates a short run and is not steady-state
cost. Never include a build or a warm-up in a steady-state figure.

## Rung 3 — why is *this* kernel slow?

Only after rung 2 names one dominant kernel.

Nsight IS installed (it ships with the CUDA toolkit) but is **not on PATH** and **not in
`CUDA\v13.3\bin`**, so `Get-Command nsys` reports nothing and reads as "missing". Verified paths:

```
C:\Program Files\NVIDIA Corporation\Nsight Compute 2026.2.1\target\windows-desktop-win7-x64\ncu.exe
C:\Program Files\NVIDIA Corporation\Nsight Systems 2026.1.3\target-windows-x64\nsys.exe
```

Both run (`ncu` 2026.2.1.0, `nsys` 2026.1.3.425). Call them by full path, or add those dirs to
PATH for the session. A bare `which nsys` here is a **false negative** — the same
absent-detector-reads-as-absent-tool mistake this file warns about elsewhere.

For the mechanics (nsys timeline, ncu metric sets, roofline interpretation, occupancy limiters,
`ERR_NVGPUCTRPERM`), the generic reference is
`mohitmishra786/low-level-dev-skills@cuda-profiling` — read it there rather than restating it.
Match kernel **families**, not exact names: prefixes are arch-specific.

## GeNN: correctness gates before any perf claim

A faster wrong kernel is not a result. Both instruments must pass on the same tree that produced
the timing:

```powershell
.venv-lake\Scripts\python.exe tests\instruments\genn_smoke.py
.venv-lake\Scripts\python.exe tests\instruments\genn_equivalence.py
```

Trainer under test: `src/snn_data_lake/instruments/snn_mnist_stdp_genn.py`.
Toolchain gotcha: set PATH **before** invoking `vcvars64.bat`, or the GeNN build picks the wrong
compiler.

### The partial-CUDA failure (found 2026-08-29, FIXED 2026-08-30)

Symptom — `genn_smoke.py` failing during codegen on every kernel unit:

```
cuda_runtime.h(82): fatal error C1083: Cannot open include file: 'crt/host_config.h'
```

Cause was a **partial CUDA install** — not PATH/vcvars ordering, not a GeNN bug. `nvcc` 13.3.73
ran, `CUDA_PATH` was correct, and the sibling headers (`cuda_runtime.h`, `cuda.h`,
`device_launch_parameters.h`) all existed — but `include\crt\` was **absent entirely**, so every
nvcc compile died at `cuda_runtime.h:82`.

Fix was a forced reinstall of the *same* version, which re-laid the missing files:

```powershell
winget install --id Nvidia.CUDA --version 13.3 --force --accept-package-agreements --disable-interactivity
```

`include\crt\` came back with 26 files; the include dir went 88 → 155 entries. `genn_smoke.py`
then compiled, stepped on device, and recorded 4 spikes. **CUDA 13.3 + GeNN 5.4.0 works** — a 12.8
toolkit was NOT needed, despite torch being a `cu128` build.

Two durable lessons:

- **A green `torch.cuda.is_available()` says nothing about GeNN.** Torch ships its own runtime and
  needs no toolkit; GeNN shells out to `nvcc` and needs a complete one. Throughout the outage torch
  reported `2.11.0+cu128`, CUDA 12.8, `is_available()=True` while GeNN could not build. The torch
  check is not the GPU health check — run the smoke instrument.
- **The version-mismatch diagnosis was tempting and wrong.** "torch is cu128, toolkit is 13.3,
  therefore install 12.8" is plausible, costs a multi-GB download, and was refuted by repairing the
  install already present. Repair the measured defect before theorising about compatibility.

### `genn_equivalence.py` is currently BROKEN by a stale import (open, 2026-08-30)

The smoke instrument passes; the parity instrument does not reach the GPU at all:

```
from snn_data_lake.reasoning import snn_mnist_stdp as base
ImportError: cannot import name 'snn_mnist_stdp' from 'snn_data_lake.reasoning'
```

The module moved to `src/snn_data_lake/instruments/snn_mnist_stdp.py`; the oracle at
`instruments/snn_mnist_stdp_genn.py:128` still imports the old `reasoning/` path (only
`snn_mnist_stdp_fast` still lives there). So the GeNN **parity** gate has been unrunnable since
that move, independent of the toolkit. Until it is fixed, do not read its failure as a
correctness or performance signal — and note that the correctness gate below is only half
satisfiable.

## Rules that outrank any profiler output

- **Positive control in the same command.** Every measurement command carries a case known to
  produce a non-zero result. An empty profile and a dead harness look identical otherwise.
- **Never quote a CPU/GPU crossover from memory.** Measure it on this box, this env, this batch.
- **A saturated gauge is not a frozen one** — check whether the reading is pinned at a ceiling
  before calling it constant.
- **`docs/PERFORMANCE.md` is the numbers-of-record.** Add new measurements; never relabel an old
  one with an env it did not run under. A stale figure gets flagged in place, not rewritten.
- Speedups are claimed per-configuration, and any correctness failure zeroes the whole vector
  regardless of speed.

## Runnable check

Proves the GeNN path is alive before you profile it (should print a smoke result, not a traceback):

```powershell
cd D:\AI-project\spiking-neural-data-lake; .venv-lake\Scripts\python.exe -c "import pygenn; print('pygenn', pygenn.__version__)"; .venv-lake\Scripts\python.exe tests\instruments\genn_smoke.py
```
