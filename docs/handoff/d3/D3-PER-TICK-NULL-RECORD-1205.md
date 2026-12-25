# NULL-RECORD: D3's per-tick adaptive threshold with the recurrent-charge term (2026-12-05)

Written on reviewers C and D's E1 reading (A14, DECIDED 11:15Z), before E2 and before the long wake read.

- **What failed:** the method as briefed, `thr_q = max(1, (S * c_q) // (live << 16))` with `S = sum |acc + ext_q|`
  (recurrent charge plus external drive), c_q 98484 (k 0.66545, posed stream, twelve seeds).
- **The test:** PREREG section 4 + A3 C4 + A8, E1 confirmatory, 106 seeds (212-227, 47100-47189), rule file
  seq_design r3 (edb169deba08), records `e1_confirm.jsonl.gz`, read `e1_read.out`.
- **The verdict:** its family F_M fails on C4 (method minus the ext-only twin): FUTILITY STOP on both streams
  (rank-1 look 2, n 9, mean -0.068, detectable effect 0.096 against delta 0.10; multi look 2, n 10, mean -0.025,
  detectable effect 0.079 against delta 0.10). A8 named NULL as the cap outcome; reading this powered futility stop
  as A8's NULL is a reading made after the data (reviewers C and D, 11:15Z). Over all 106 seeds (report only) the twin
  is ahead: rank-1 -0.072 (lower bound -0.086), multi -0.019.
- **Scale and setting:** 256 units, PD_POOL_CONFIG, T_in 1, 600 ticks, gains 0.1-10, frac_bits 12, P 1, single-thread
  BLAS, cloud x86_64, CPython 3.14.6 free-threaded.
- **Consequence:** the per-tick method does not ship, whatever E2 shows. Its code stays only as a report-only arm until
  E2 and the long wake read are done, then is removed in its own commit citing this record. The ext-only twin
  (`S = sum |ext_q|`, its own constant C_Q_EXT 99416) is the only candidate and ships only if its E2 members also pass.
  The constant 1.0 stays until then.
- **Re-test axis (A8 C3):** the recurrent share rho = 1 - k_ext / k, today 1 - 0.65921 / 0.66545 = 0.0094; the 10x
  re-test runs at rho >= 0.094 by an in-grid setting (T_in 8 or a no-reset stream), rho measured first.
