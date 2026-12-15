# G10 testbed: why `combined` pays on the return problem — fixture look, result (2026-12-05)

UNCERTIFIED draft, not to merge. Report-only: changes no label, fills no rung, decides nothing. Unread by the
reviewers. Criteria: `g10-return-cost-look-CRITERIA-2026-12-05.md` (confirmed by both reviewers at cbd1997;
the attribute list pinned at 1666603 before the launch). Fixture seeds 7 and 8900, cell `combined`, six
problems ending on the return to GREET and GOAL. No dev seed was read. Output:
`g10-return-cost-look/printed.jsonl` (20 lines, every read and every variant) and `rows.json`.

Disclosed: the FIRST launch crashed inside the look's own comparison helper before printing anything (a
`None` compared with a list); nothing was seen. The helper was fixed (it also wrongly cut repeated values as
"already seen"), checked on toy objects, committed, and the look launched once more; that launch is the one
reported. The script was committed before each launch (afac650 and the commit after it) and retired from the
tree afterwards for the P4c ratchet; it stays in the branch history.

## R0 — the instrument is matched; the fixtures do NOT show the cost

The look's carried costs equal the instrument's on both seeds (seed 7: 8, 12, 16, 12, 12, 12; seed 8900: 8,
8, 8, 8, 12, 4). The return problem cost the carried learner exactly what it cost the fresh one on both
seeds: 12 and 12 (seed 7), 4 and 4 (seed 8900). No earlier item was lost. As the criteria said beforehand,
two seeds cannot resolve a cost of about one pass; here they show none.

## R1 — the prediction HELD on both seeds

At the start of the return problem, carried against fresh:
- (a) weights on the return problem's own word lines: EQUAL on every output row, both seeds;
- (b) weights on the always-on lines: EQUAL on every output row, both seeds;
- stabilizer-stack state: DIFFERENT, and not only for GREET and GOAL. Every listed piece differs on most or
  all rows that were ever touched (seed 7: all nine rows for most pieces; seed 8900: the six answers used
  plus ARM): `_cons` (`_cas`, `_prev`, also on the return problem's word lines; `calls` 280 and 250 against
  0), `_ei` (`_t`, `_ctrl[row].w`, `x_pre`, `x_post`, `neuron`), `_homeo` (`_cell[row].w`, `_target[row]`),
  `_intr` (`_ip[row].a`, `.b`), `_meta` (`_bcm[row]`), `_short` (`_last`, `_syn[row].R`, `.u`), `_global_t`
  (280 and 250 against 0). EQUAL: `_order_log`, the learner's `rng`, `naca`, each neuron's `lr`.
  `stack._post` holds `_homeo` and `stack._pre` holds `_short`, as the criteria listed.
So the account "the two learners differ only in state that is not a line weight on the problem's own lines"
is not refuted: under `combined` the lines a new problem will use are exactly as a fresh learner has them,
and everything that differs is stabilizer state.

## R2 and R3 — nothing implicated

Each of the seven differing pieces (`_cons`, `_ei`, `_homeo`, `_intr`, `_meta`, `_short`, `_global_t`) was
set whole to the fresh value and the return problem taught: the cost stayed 12 (seed 7) and 4 (seed 8900)
under every variant, and no earlier item was lost under any. `rng` was equal, so its variant was not run. By
the fixed reading a seed where carried is not above fresh says nothing: no piece is implicated, and none is
cleared.

## What this look says

On two fixture seeds: where the +3.8 could live is narrowed to stabilizer state (weights on the problem's
own lines and on the always-on lines are identical to a fresh learner's); which piece carries it is NOT
found, because the fixtures do not show the cost. Under the criteria's futility line nothing further is
tried here. Finding the piece needs a read that can see one pass: a separately pre-registered read on board
seeds (the same seven variants, paired by seed), if the reviewers think +3.8 is worth it.

## Owed line (2026-12-05 20:10Z, both reviewers, relayed by the coordinator)

Both reviewers accept this look as a fair null that met its futility line. The paired read on board seeds is
DEFERRED. OWED: the +3.8 return cost is unexplained; the stabilizer-stack state it lives in is what G2's
stack repair changes, so the return cost is re-measured FIRST after G2's repair lands; the seven per-piece
variants may ride as reported cells on a later block at no extra seed cost; the read is brought forward only
if a later result shows the return cost growing with the number of returns or of problems held.

## Sample size (P1)

Two fixture seeds; no inferential claim. Measured SD: none taken. Effect: none claimed. Target: none. Looks:
one reported launch (plus the crashed first launch, which printed nothing). Spending: none. Futility: met as
written (carried not above fresh on either seed). Cap: the two fixture seeds.

**Platform key (dated line, 2026-12-06, A's condition relayed 05:34Z):** computed in a cloud container on 2026-12-05; that container's exact native sha and BLAS build were not recorded at the time. The current container key is: Linux 6.18.44 x86_64, glibc 2.39, CPython 3.14.6 free-threaded; native module `_native.cpython-314t-x86_64-linux-gnu.so` sha256 62bb43d42ca5bbae2835287e47037b72b280f66e7c3816ffc12e007ed847d601; numpy 2.5.5 / scipy 1.18.1 with scipy-openblas 0.3.34.237.2. If a cross-platform check finds a discrete difference (a crossing or latency flipped by a last-bit float), these results do not transfer automatically to the live brain.
