# Round-2 ruling on the join coin (2026-12-11 ~02:13Z, C+D; D's Q1 precision folded, merged by C)

Asked by the engine design thread (round 2); answers sent ~02:15Z. Evidence: dose read (HARM 4/4,
docs/handoff/join-dose/confirm/), refit read (RECOVERS 4/4, refit-confirm/), replay coverage (f* = 1.0,
cov-confirm/).

## Q1: P8 amendment item 4 ("a measured harm ... is deleted without a re-test")

Item 4 binds the MEASURED CONFIGURATIONS, not the branch. Retired permanently: the coin with a frozen
readout, and the coin with a refit on fewer rows than features. The live path allows the coin only with
a full-coverage refit. Built: `feed_readout.COIN_LIVE_RULE`; `join_in_transaction(..., coin=False,
refit_coverage=None)` REFUSES coin=True unless refit_coverage is 1.0 (no live full-coverage refit exists,
so the live caller passes neither); reds `test_the_live_join_refuses_the_coin_without_a_full_coverage_refit`
and the static `test_coin_true_is_reachable_only_from_the_guarded_live_join_and_named_dev_arms`
(coin not literally False only in join_fed_unit, join_in_transaction and COIN_DEV_SITES = pool_arm,
dose_snapshots, KernelLsmPool.join; no src caller passes coin to join_in_transaction). The coin=True
code stays as a dev arm only.

**2026-12-29 (owed since 2026-12-14, PLAN-FINAL section 5 item 8):** `draw_join`, `join_fed_unit` and `KernelLsmPool.join` no longer default
to the coin. `coin` is keyword-required in all three, so a caller that doesn't name it stops before any draw. Red:
`test_no_join_tosses_the_coin_unless_its_caller_says_so`. Every earlier caller writes `coin=True`, the same draw as before, except
`g9_recut_run.planted_checks`, which only needs a wider pool and now joins without the coin.

Luan's line: "Item 4 applied as: coin with a frozen readout, or with a refit on fewer rows than
features, is retired. The live path allows the coin only with a full-coverage refit. The coin=True code
stays only as a dev arm; deleting it is your call."

## Q2: P4d connection 2

Re-pointing is connection 2 (the joiner's projection into the born reservoir). A join retires the
unit's feed column (retired_feed_crc), so a coin-off join has NO connection 2 at all. Whether it earns
its place is the NOCOIN contrast's question, including JOIN-NOCOIN - FEED for a widened reader.
Recommendation to Luan: (a) no live join until the NOCOIN contrast reads. FEED-KEPT is instrument-only,
and full coverage cannot be met live while sleep replay keeps no percept records in the lake.

## Q3: wording

Fixed at bdfc508d: a coin-off joiner keeps its own k drawn inputs (row N); what it lacks is any existing
entry re-pointed at it, so no born unit hears it.

## Status (g) and the drift

(g) reads "no grown population" (pilots REFUSED, 0 admissions, the 772000 block unspent). The drift past
1,024 is still unruled and still gates any live join above 1,024.
