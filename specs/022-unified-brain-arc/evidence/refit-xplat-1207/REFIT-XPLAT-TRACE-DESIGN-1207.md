# R2 seed 15000: cross-platform divergence trace, design r0 (2026-12-07)

Row: GROWER REFIT CROSS-PLATFORM DIVERGENCE (owed by A and B). Facts: PR 55 ff89c35d,
`evidence/r2-dev-1206/machine-15000-diff/BYTE-DIFF-1207.md`. Machine row: branch
`claude/r2-machine-15000-...` at 43ddfc0c (Windows 11, CPython 3.14.6t, numpy 2.5.1, scipy-openblas
0.3.33 at 24 threads, 28 CPUs). Cloud row: dev-1207-cloud-2 (Linux, numpy 2.5.5, OpenBLAS 0.3.34 at
4 threads, 4 CPUs; torch 2.15.0 with MKL 2024.2, AVX512, 4 threads). Both on tree a92ccd42.
Nothing live is touched.

## 0. A first finding, before any run (read from the two stored rows)

- The rows already show that the split comes BEFORE session 2's refit, not inside it.
- In `pre_K1g`, the buffer snapshot holds 35 rows, all of them session 2's own (observed 36).
- Row 0, the first percept of session 2, differs in ONE feature: feature 57 is
  2.7673050358505164e-12 on the machine and 2.767305035850517e-12 in the cloud, which is 1 ulp.
- From row 1 on, the percepts differ in 33 or more of 64 features, and the categories differ from
  buf_y[1].
- `pre_K1g0`'s record (session 1) is identical only because it stores no state of substance:
  chronology at construction and the flush step. Session 1's refit models and percepts were never
  compared.
- Reading: the divergence is born in session 1, or at session 2's restore, and is carried into
  session 2 through the lake (attention gains, prototypes, the grown model). The trace must therefore
  start at session 1's first tick. It must also cover the whole wake path (the percept is the arm
  loop's attention-gained context vector, numpy float64), not only the torch refit.

## 1. The instrument (`refit_xplat_trace.py`, sha in the run's platform.json)

- It runs the two processes the divergence sits in, exactly as the instrument runs them: `pre_K1g0`,
  then `pre_K1g` on a copy of its home. It uses the same child entry
  (`replay_hydration.main(["--proc", role, seed, home, out, "r2", nonce])`), the same env keys
  (NORD_HOME, PYTHONPATH, PYTHONUTF8) and the same home creation and copy. The only change is a hook
  in each child, set before `main` runs.
- Call trace (main thread): a `sys.setprofile` hook records, for every RETURN of a Python function
  defined under `snn_data_lake`, in call order: (seq, qualified name, digest of the returned value).
- Digests:
  - numpy arrays and torch tensors: sha256 over dtype, shape and raw bytes;
  - floats: `float.hex`;
  - containers: recursive, up to 4,096 leaves;
  - any other object: its type name only.
- Values are read, never written. Worker-thread work is seen at the main-thread call that receives
  its result (disclosed).
- Ledger: every percept handed to the grower (`Grower.observe`: exact float bits and category), and
  every refit's buffer digest, model digest (W, b, beta) and trajectory length.
- Platform key: torch version, threads, interop threads, CPU capability, `torch.__config__`, numpy
  and threadpoolctl BLAS info with thread counts, the OMP/MKL/OPENBLAS/MKL_CBWR env vars, and the
  tree commit plus a dirty check of src.
- Mechanics check, not a seed run: on a 60-tick standalone engine the hook records 1,945 returns,
  costs no measurable time, and leaves W byte-identical to an unhooked twin.

## 2. Criteria, fixed before either run

- C1 NON-PERTURBATION, per platform. Each traced arm record (`<role>.arm.json`) must equal that
  platform's untraced row for seed 15000, leaf for leaf: cloud dev-1207-cloud-2, machine 43ddfc0c's
  rows.jsonl. If not, that trace is VOID, and nothing is read from it.
- C2 LOCATE.
  - The first differing ledger record, in process order: the first percept or refit that differs,
    with the differing features in hex.
  - The first differing call record, in order. Either the same function returns a different digest,
    or the call sequences part (a different function at the same index). The earlier of the two is
    the divergence point.
  - FOUND: the function and the 12 calls before it are named, and the op inside it is read from the
    code.
  - NOT LOCATED: the first differing return comes from a function whose callees all returned equal
    values; the value then moved through state the hook does not see. The narrowest bracket is
    reported, and a pass 2 dumps the full arguments and values of that one call on both platforms.
    It would be the same command with one flag; that flag is not built yet.
- C3 CLASSIFY the source as one of:
  - (a) a BLAS/LAPACK reduction (numpy or torch matmul or solve), whose result depends on thread
    count or ISA;
  - (b) a libm or SIMD transcendental (math.exp, numpy.exp, tanh, pow): UCRT vs glibc, AVX2 vs
    AVX512;
  - (c) a summation order (Python `sum` over a set or dict order, numpy pairwise sums);
  - (d) something else, named.
- C4 DECIDE, with A and B.
  - Pin when one candidate makes the source op bit-identical on both platforms, tested on its saved
    inputs (pass 3, small). Candidates: fixed threads, `torch.use_deterministic_algorithms`, float64,
    MKL_CBWR=COMPATIBLE, a fixed-order Python reduction, `math.fsum`.
  - A pin also needs a full traced re-run on both platforms with zero differing ledger records
    through session 2's first refit. If the first divergence moves to another op, that op goes
    through the same loop.
  - Otherwise, and always for class (b) unless a portable-math rewrite is chosen (its cost named):
    the scope line "R2-c7 replay equality is same-platform only", which the port-golden pin rule
    already records for replay-equals-live.
- Expected, as a guess with no evidence: class (a) or (b) in the wake path during session 1.
  NumPy's OpenBLAS (0.3.33 vs 0.3.34, 24 vs 4 threads) and its SIMD exp are the first suspects; the
  torch refit comes second.

## 3. Commands

- Cloud (run here): a detached worktree of a92ccd42 with the built `_native` copied in, then:
  `PYTHONPATH=<wt>/src python refit_xplat_trace.py <OUT> --seed 15000`
- Machine (the device thread, same tree): from a fresh detached worktree of a92ccd42
  (core.autocrlf=false), with the `_native` .pyd built for 43ddfc0c's run (native 4e4763cb616e)
  placed in src/snn_data_lake, the same command with the tracer copied from project files.
  - The run must check that `snn_data_lake.__file__` is under that worktree. Under `python -I` on
    that machine, the stale installed checkout shadows src (recorded lesson).
  - Upload OUT (about 10-50 MB gz, to be measured in the cloud) to project files.
- Compare: `python refit_xplat_trace.py --compare <CLOUD_OUT> <MACHINE_OUT>`
- Seed 15000 is a spent dev seed. This is a diagnostic trace: nothing in it is a counted result.
