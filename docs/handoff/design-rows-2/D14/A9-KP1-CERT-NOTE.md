# A9 KP1 structural-certificate note (for builder-1 to fold into D14 A9 v3)

Drafted by g5-reviewer, 2026-11-07, at the orchestrator's 18:09 ask, from my kernel GO on A9-CARRIED-DRAFT v2
(2350160d1145). TEXT ONLY: nothing run. Every cite was read with `git.exe show` at int3
`53895374385604266f384f5d2215a1f4fbf28472`. The build re-derives each line at its base: K changes kernel_tick.py
and recurrent_pool.py line numbers, not the logic below.

## 1. The two counters (defined by symbol)
- **KT**: the number of calls to `KernelTick.tick` (`reservoir/kernel_tick.py:282`, class `KernelTick` :179) seen by the
  reach probe's profiler in the run's process. It is matched by code object (`frame.f_code is KernelTick.tick.__code__`),
  never by name, per REACH-PROBE-PLAN ead3c5b30865 s3. It counts EVERY KernelTick instance's ticks, including planted
  positive B's single tick on its own throwaway KernelTick.
- **TI**: `brain_pool._kt.tick_index`, read once at the end of the run. It is the kernel's OWN counter: set to 0 when a
  KernelTick is constructed (`kernel_tick.py:192`) and incremented once per `tick` (`:306`). It belongs to ONE KernelTick
  object, the pool's current one.

## 2. The certificate
**TI == KT - 1** (the "- 1" is planted positive B, which ticks a DIFFERENT KernelTick).
The pool reaches the kernel through one call site: `KernelLsmPool.step` -> `self._kt.tick(...)` (`recurrent_pool.py:689`).
The pool's KernelTick is (re)built in exactly one place, `_start` (`:624`, `self._kt = KernelTick(...)` at :629). `_start` is
reached from `reset_carriers` (:682-685), `apply_join` (:829) and `__deepcopy__` (`dup._start()` :907); construction
calls `reset_carriers` once (:507).

So TI == KT - 1 holds if and only if every pool tick in the run landed on ONE KernelTick object, i.e. the pool's
KernelTick was NOT rebuilt after its first tick, and no other KernelTick (besides B) ticked in the process. (D14's base
KP1 = 0 proves no other KernelTick ticks on the default loop.) The construction-time rebuild (:507) happens before any
tick, so it does not break the equality.
**What a pass certifies, STRUCTURALLY:** the default-path pool ran in the CARRIED form (no per-percept reset), was not
re-joined and was not swapped for a copy during the counted window.

## 3. Why a Settled (or Reset) form, or any rebuild, breaks it
`percept_drive` (`recurrent_pool.py:458-471`), with window 0 (D14 C1; the window-0 boundary is taken at construction, :508-511),
on every percept:
- **settled:** `reset_carriers()` (:463) -> `_start` -> a NEW KernelTick (tick_index 0), then `s_settle` = `S_SETTLE` = 64
  settle ticks (:464-465, :77), then `t_in` = 8 counted ticks (:467-468). Per percept: 64 + 8 = **72** `KernelTick.tick` calls
  vs 8 in the carried form (**9x** the kernel ticks), plus one KernelState + KernelTick construction per percept. At the
  end, TI = 72 (the last percept's ticks only), while KT - 1 = 72 x P. The equality FAILS for every P >= 2.
- **reset:** `reset_carriers()` (:463) with 0 settle ticks: TI = 8, KT - 1 = 8 x P. It FAILS for P >= 2.
- **carried:** no reset (:462 is false for "carried"): TI = KT - 1 = 8 x P. It HOLDS.
- **any mid-run rebuild** (a `reset_carriers` / `apply_join` call after the first tick): TI counts only the ticks since
  the last rebuild, so TI < KT - 1. It FAILS.
- **a second ticking KernelTick** (e.g. a `copy.deepcopy(pool)` whose dup is ticked): KT includes the dup's ticks, TI
  does not. It FAILS.

## 4. What it does NOT certify
- NOTHING about quality: it does not say that carrying the pool state helps any readout, and it does not rank carried vs
  settled. That question stays with the G1C (b) re-test (D-446, a NEW test on a stream with history); A9.1's G1(c) prior
  (D = -0.0074, stream-null) stands as the counter-prior.
- Nothing about the pool's internal dynamics (the carried state could be near-zero at every percept and the equality still
  holds); nothing about the grower's use of phi (that is the section-6 neuter-A/B's job).
- It is a per-PROCESS statement: a restart builds a new pool, and TI restarts with it. Multi-process runs (CI1) check it
  per process (CALIBRATION-EXPECTED 2.11).

## 5. Planted negatives (red-first, each in its own process, BEFORE the certificate is trusted)
- **N1 forced rebuild:** on the D14 tree, after at least 2 feed ticks, call `brain_pool.reset_carriers()` once (test-only).
  Expected: TI < KT - 1, so the probe reads VOID (by the frozen rule: "a disagreement is VOID", plan :33-34). It must not
  read PASS.
- **N2 settled form:** the same run with the brain pool built `form="settled"` (test-only patch of D14's C1 `make_pool`
  argument). Expected: TI = 72 at the end, KT - 1 = 72 x P, so FAIL/VOID. As a side reading, KT - 1 == 72 x P confirms the
  9x tick cost.
- **N3 second KernelTick:** tick a `copy.deepcopy(brain_pool)` once mid-run (test-only). Expected: KT - 1 exceeds TI by
  the dup's ticks, so VOID.
- **Control (must PASS):** the unmodified D14 carried run: TI == KT - 1 == 8 x P, P > 0.
If N1, N2 or N3 reads PASS, the certificate is blind and A9 may not state it.
