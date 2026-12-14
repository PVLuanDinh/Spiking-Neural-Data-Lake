# D14 KP1 re-count on main 6380fd80: result (one counted run), 2026-12-14

Pre-data: A-REPIN-MAIN-1210.md sections 1-8 (C+D confirmed 8526ac13; C confirmed the v4.1 hashes
at 10168d8a). Run on Luan's PC under HEAVY-RUN.lock (pid 26992, 20:00:41-20:04:56 CST Dec 13),
leak guard GREEN, worktree D:\AI-project\lanes\d14-repin-main at 6380fd80 (porcelain src 0, pyd
sha12 f2eb32470c11), interpreter .venv-lake CPython 3.14.6 free-threaded (GIL off). The counted
command ran once and was not re-run.

## Steps

- test_d14_reach.py (v4.1, e552030c): 42 passed, exit 0.
- test_d14_reach_reds.py (v4.1, 0486cbe4): 6 passed (the 800-tick control + five planted reds),
  176.6 s, exit 0.
- Counted: `d14_reach.py --tree <W> --role d14 --pool-attr reservoir --expect-head
  6380fd8078e44599109345bc46aa370f76065e17` (script_sha12 6ec7f0a66128): exit 0.

## Record (verbatim)

```
{"args": {"expect_head": "6380fd8078e44599109345bc46aa370f76065e17", "pool_attr": "reservoir", "red": null, "ticks": 800}, "env": [["NORD_HOME", "C:\\Users\\vinhl\\AppData\\Local\\Temp\\d14_reach_home_0ngnbt80"], ["NORD_PERSIST", "0"]], "files": {"engine.brain": "D:\\AI-project\\lanes\\d14-repin-main\\src\\snn_data_lake\\engine\\brain.py", "kernel_tick": "D:\\AI-project\\lanes\\d14-repin-main\\src\\snn_data_lake\\reservoir\\kernel_tick.py", "recurrent_pool": "D:\\AI-project\\lanes\\d14-repin-main\\src\\snn_data_lake\\reservoir\\recurrent_pool.py", "snn_data_lake": "D:\\AI-project\\lanes\\d14-repin-main\\src\\snn_data_lake\\__init__.py"}, "gil": false, "head": "6380fd8078e44599109345bc46aa370f76065e17", "kind": "header", "nord_home": "C:\\Users\\vinhl\\AppData\\Local\\Temp\\d14_reach_home_0ngnbt80", "porcelain_src": 0, "pyd_sha12": "f2eb32470c11", "python": "3.14.6", "role": "d14", "script": "D:\\AI-project\\lanes\\d14-repin-driver\\d14_reach.py", "script_sha12": "6ec7f0a66128", "threads": ["MainThread"], "tree": "D:\\AI-project\\lanes\\d14-repin-main"}
D14REACH {"A_loop": 3616, "before": {"A": 1595, "KT": 1, "OBS": 0, "P": 0}, "counts": {"A": 5211, "B": 1, "KT": 394, "P": 393, "TI": 393, "d": 64, "obs": 393, "obs_read": 393, "obs_widths": [64], "refusals": 0, "res_refusals": 0, "same_pool": true, "ticks_done": 800}, "obs": 393, "obs_widths": [64], "planted": false, "red": null, "red_expected": null, "reservoir_ticks": 393, "role": "d14", "scope": "KP1 on main carries the kernel-reach clause only; the observe() width rule checks that the grower sees a percept as wide as the pool's input, not that the grower reads the pool. Any 'grower/learner reads the reservoir' claim stays NOT MEASURED.", "threads_end": ["MainThread"], "tick_kinds": {"asleep": 407, "awake": 393}, "verdict": "PASS", "wall_s": 72.3, "why": "D14: KT - 1 == 1 x P == 393, TI == KT - 1"}
```

## Reading

PASS, as predicted in section 4: KT - 1 == TI == P == 393, B 1, A_loop 3616, no feed or drive
refused, every observe() width 64, same pool at the end. KP1 is CARRIED to main for the
kernel-reach clause only: the brain's one reservoir kernel is reached on the default loop, one
tick per awake percept. The observe() width rule shows the grower sees a percept as wide as the
pool's input, not that the grower reads the pool; any "grower/learner reads the reservoir" claim
stays NOT MEASURED. v3's d + 256 clause is NOT ON MAIN.

Note: P 393 and A 5211 equal v3's counts on e0958ec3 (P 393, A 5211); v3 read KT 3145 = 8 x 393 + 1
on its k32 pool, main reads KT 394 = 1 x 393 + 1 on TUNED T_in 1.

Deviations from the brief, both before any reading: the PATH `python` was not free-threaded, so
.venv-lake (matching the cp314t pyd) was used; a first launch died on shell quoting before taking
the lock or running anything. Full log on the PC:
C:\Users\vinhl\AppData\Local\Temp\claude\s\311197555916\scratchpad\d14-kp1.log

Owed separately (unchanged): D5-TRACE and D6 same-session int64 train comparisons.
Not yet: the restatements' line 3 ("KP1 re-count on main OWED") is updated only after C+D sign this.

## Record items added after C+D signed, 2026-12-14 (append-only; no reading changes)

- C: numpy in .venv-lake (the run's interpreter) = 2.5.1; sys.version "3.14.6 free-threading build
  (main, Jun 11 2026, 04:06:03) [MSC v.1944 64 bit (AMD64)]".
- D: the full run log, copied read-only from the PC temp scratchpad via gzip+base64, is committed
  byte-exact at kp1-main-run/d14-kp1.log (3,054 B, CRLF kept, sha256
  bb10af83f45689df05204a611a738d70127c197d61a3dc6f4f0f87d526746765, kp1-main-run/SHA256SUMS).
