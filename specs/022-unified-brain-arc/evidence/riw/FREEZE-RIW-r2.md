# FREEZE: PREREG-RIW r2 (closed-form ridge instrument)

Frozen 2026-12-13 by the thread "Widen the reservoir input" as its own act, before any pilot seed, under Luan's
research-and-debate rule (reviewers A and B ruled the instrument and every amendment, s0-s8). Not an owner freeze.

| item | value |
|---|---|
| pre-registration | PREREG-RIW.r2-DRAFT.md, sha256 69446a0930a2b75435cbc7dc920dd2b1a48a69211032b2ab87ceff14d9e8e8a1 |
| code | branch claude/riw-r2-315, 043413709eb4e20dce277622a33909a48dc3f101 (main c25b0747a + pool parameters) |
| interpreter | D:\AI-project\venvs\.venv-lake-315t (Python 3.15t) |
| harness | pilot/riw_r2.py sha256 a6eae1e2a9c931d046f0c0e4ab27f6731d5fad870a23afae48ab7827e5ef554a (imports frozen riw.py 32b3d3df448a) |
| pilot launcher | pilot/run_pilot_r2.sh sha256 ec251466910704c62d0fbc3993985a787dbfcddf15a1d17dc300f432b13ab718 |
| sample-size sim | pilot/sim_riw_r2.py sha256 f1c79b9ac2e9b3801f242bdce9aa10f97fdc9496c27e4ec278f5283009fc2621 |
| leak q picks | pilot/leak_q_r2.txt sha256 4ecb4c38a9f8da8f732282d9fb0c986ee9f1f38742f0ef3d8255a499ac48deaa (q 0.3 every cell) |
| seeds | dev 9599; pilot 52000-52009; confirmatory 52010-52099; sim 52100 (SEEDS.md line 153, ac9eac5) |
| calibration record | out_r2_315 (cal 1), out_r2_315b (cal 2 + 3); agreement 4.1e-10; determinism byte-equal; mutant caught; no lambda edge |
| cost | arms about 5,600 CPU-s per seed; 10-seed pilot about 1.5 wall-h at 12 workers |
| disclosed | r1 pilot (9600-9604) stopped by s5; r1 arm means never read; r2 written after r1's IDENTITY failure |
