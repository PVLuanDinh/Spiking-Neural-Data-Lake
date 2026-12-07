# R2 seed 15000: cross-platform divergence trace, design r1 (2026-12-07; r0 + A and B folds + cloud results)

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

## 4. r1 folds (A CONFIRM WITH CHANGES, B CONFIRMED FOR RUN; both 2026-12-07)

- B pass 0 first: `--pass0 N` runs without the profile hook, with OMP/OPENBLAS/MKL/NUMEXPR threads
  and `torch.set_num_threads` at N; run at 4 and 1. The ledger (percepts into the grower, refits) is
  kept in every pass.
- B MEDIUM a: `--compare` gives a per-name view (k-th return of each qualname, the earliest
  differing (name, k) in process order) beside the sequence view; `views_agree` is reported and the
  per-name view decides when they disagree.
- B MEDIUM b: on returns of methods in engine.autonomous_loop, faculties.learned_attention,
  growth.grower, growth.neurogenesis_engine, growth.ng_snn and growth.growing_learner, the record
  also carries a digest of self's ndarray, tensor and float attributes.
- A 1: pass 2 is built: `--dump ROLE:NAME:K` pickles the frame locals and the return of that one
  call (arrays and floats exact). `--all --against OTHER_OUT` runs it at the decided bracket.
- A 2: a truncated digest (over 4,096 leaves) is flagged U and compares as UNKNOWN, never equal.
- A 3: an object-only return (flag O) is not evidence; a bracket comes only from value-carrying
  (V) records or self-state digests.
- A 4: C3 also classifies the fan-out: chaotic amplification, or a threshold or argmax flip. A flip
  caused by a 1-ulp input means "same platform only", whatever the pin.
- A 5: a pin that changes live behaviour may be tested in the trace, but switching it on live goes
  into the restart ask (Luan's yes).
- Added after the cloud results (section 5): `--no-assets` sets every brain model-asset override
  (`SNN_EPROP_CKPT`, `SNN_PERCEPTION_PACK`, `SNN_EPROP_AUDIO_CKPT`, `SNN_SHD_PACK`, `SNN_PC_CKPT`)
  to empty, which `brain._model_asset` reads as "no asset". platform.json now records each asset's
  resolved path and sha. A diagnostic `--cr-exp site|global` swaps `math.exp` for a correctly rounded
  exp (mpmath, 120 bits) in the population encoder only, or everywhere. It is never a result.

## 5. Cloud results (2026-12-07 ~23:00Z, tracer r1, tree a92ccd42, OUT /home/claude/xpo)

- C1 holds in the cloud. pass0-t4, pass0-t1 and pass1 each give pre_K1g0 and pre_K1g arm records
  byte-equal to dev-1207-cloud-2's stored row for seed 15000. t4 and t1 are equal to each other, so
  thread count does not move the cloud result.
- Session 1 hands the grower ONE percept (its first wake tick). That percept is the 64-wide
  multimodal pattern, gained by covert attention (gain 0.5 on band 3). Feature 57 is
  `0.5 * math.exp(-((0.12 - 9/15)**2) / s2)`, from `PopulationEncoder.activations`
  (sensorimotor/population_encoding.py:40), distance 0.12.
  - The argument -0x1.9eb851eb851ebp+4 is the same on both platforms (basic IEEE ops only).
  - The true exp lies 0.498 ulp above 0x1.8576abe296a36p-38 and 0.502 ulp below ...a37p-38: a
    near-halfway case. glibc returns ...a37 (error 0.502 ulp, inside glibc's stated bound but not
    correctly rounded); the machine (UCRT) returns ...a36, the correctly rounded value. This is
    exactly the stored 1-ulp difference (2.767305035850517e-12 vs 2.7673050358505164e-12).
  - Class (b), libm. Thread count plays no part.
- With `--cr-exp site` (or global) the cloud's pre_K1g0 arm record equals the MACHINE's stored
  record, and pre_K1g's buffer row 0 equals the machine's too. Rows 1 onward still differ, and not by
  rounding. The machine's visual and audio bands in session 2 are averages of many receptive-field
  responses (real-frame latents); the cloud's are single synthetic stimuli (0.1, 0.9). Session 2's
  categories differ from its second percept on (machine 1,1,1,1,1,1,2,...; cloud 1,2,0,1,2,0,3,...).
- Reading, to be tested on the machine: the brain loads the vision and audio e-prop encoders when
  their gitignored checkpoints exist (`models/eprop_nmnist.pt`, `models/eprop_shd.pt`, or the
  `SNN_*` env overrides). With an encoder loaded, every wake tick after the first perceives a real
  frame (`_real_percept`, brain.py:2807). The cloud has no checkpoint (perception tier "stdlib").
  The machine's worktree was fresh, so its checkpoints, if any, came through `SNN_*` env variables.
  This would be an ENVIRONMENT difference (which assets the brain finds), not arithmetic.
- So two sources, both upstream of any refit: (1) one glibc-vs-UCRT exp rounding in session 1's only
  percept; (2) (to be confirmed) perception assets present on the machine only. The refit itself is
  not implicated.

## 6. Machine command (r1) and prediction

From a fresh detached worktree of a92ccd42 (core.autocrlf=false) with the 43ddfc0c `_native` .pyd in
src/snn_data_lake, the tracer copied from project files, after HEAVY-RUN.lock frees:
`PYTHONPATH=<wt>/src python refit_xplat_trace.py <OUT> --all`
(pass0-t4 and pass0-t1 with assets as found, pass0-t4-noassets, pass1 with no assets). Upload OUT.

Predictions, fixed now:
- P-a: the machine's pass0-t4 platform.json shows at least one encoder checkpoint found, and its
  arm records equal the machine's stored row (C1 on the machine).
- P-b: pass0-t4 equals pass0-t1 on the machine (no thread effect).
- P-c: the machine's pass0-t4-noassets arm records are byte-equal to the cloud's
  `--pass0 4 --no-assets --cr-exp site` records (/home/claude/xpo/diag-crexp-site-noassets).
  If P-c holds, the two sources above are the whole divergence for seed 15000.
- If P-c fails, compare the machine's no-assets pass1 with the cloud's pass1 (both asset-less);
  the per-name view names the next op, and pass 2 dumps it.

Proposal for C4, if P-c holds (for A and B):
- (2) assets: R2 evidence rows record the perception tier and asset shas, and a cross-platform
  equality claim requires equal assets. This is a record line, not a pin.
- (1) exp: same-platform scope for R2-c7, with platforms named (libm: glibc 2.39 vs UCRT). A
  portable pin would mean a correctly rounded exp (for example CORE-MATH, or the native crate) at
  every transcendental on the wake path, not just this one site. That is a live-behaviour change and
  would go into the restart ask.
