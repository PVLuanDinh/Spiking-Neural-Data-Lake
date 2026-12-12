# A restricted read for the three-task cell: an unsigned idea, passed on (2026-12-10)

For: the reader thread (task T131), reviewers C and D, to take or leave.

From: debate round 1 on the engine design draft (`engine-design-2026-12-10.md`, section 4, K1; ledger rows I1 and C-c
in `debate/d1-round1-fold.md`).

Status: docs only. UNCERTIFIED. Nothing was run. This is not a design, not a reader arm and not a request for a block.
Two reviewers, working apart on copies of your records, noticed the same gap. Their words are quoted. Sentences that
are this thread's own are marked.

## 1. The gap

The wording C and D signed for block 50070 says of the third task: "it loses A and B almost entirely and falls below
chance, which means the old labels are overwritten (0 of 20 seeds; drops 0.90 and 0.88; held-out A 1.0 to 0.02)"
(`pack/T131-TAIL-FIX-BLOCK50070-RESULT-1210.md`, lines 105 to 109).

The independent analyst saw nine pack files and never the design. It ranked two causes for losing A and B:

- "**Out-voting on shared lines** [inf; margin reading untested, TD:141]. Every deposit lands on shared pool lines
  (TD:10-12), so learning C raises C/D drive on old items until it beats a thin margin."
- "**Old weights truly overwritten.** Signed wording infers this from below-chance accuracy (TR:105-108); cause 1
  produces that too [inf]."

In that report "[inf]" marks the reviewer's own inference, TD is the tail-fix design draft and TR is the block 50070
result, both as copied into `pack/` on 2026-12-10.

This thread's sentence: accuracy over the full answer set cannot tell the two causes apart, because in both an old
item is answered with a new label.

## 2. The read the two reviewers named

Independent analyst (`debate/d1-round1-independent.md`, lines 24 to 28): "Re-run `three` (F2, FkK64, E0) and E0's
`inter` on a spent block with one added end-of-cell read: accuracy with the argmax restricted to the two old-label
neurons on A, B and held-out A items, and to the C/D neurons on C items (about a minute per run, TR:70)."

Its readings, in its words:

- "Old-neuron read near 1.0: weights intact, labels out-voted; test a read-side fix."
- "Near 0.5: weights destroyed; only weight protection or separate lines can help."
- "E0's C/D-only read high: C learned but drowned. Near 0.5: E.S1 cannot fit it."

Design critic, on the same gap (`debate/d1-round1-design-critic.md`, line 40): "re-run with snapshots under a dated
line (TF:98-103), then read one trained state four ways: old weights from before or after task 3, by new neurons in or
masked out."

## 3. Limits

1. Neither reviewer ran anything, and neither saw your branch. They read the pack copies.
2. The readings give no band for "near 1.0" or "Near 0.5", and no null. A value between them decides nothing as
   written.
3. It changes no count and no bar in block 50070. FkK64 still fails the three-task cell. At most it bears on one
   clause of the signed wording, "which means the old labels are overwritten".
4. This thread's sentence: a restricted argmax is not the reader the brain uses. A high restricted score would show
   that the old weights still order the old items. It would not show a reader that keeps A and B.
5. It is a dev read on spent seeds and adopts nothing. Your draft's rule "No combinations without a dated line (C)" is
   written for reader arms. Whether an added end-of-cell read needs a dated line is yours to say.
6. The analyst's other proposal, a reader arm it called Fc, is not passed on (ledger row I2). A new reader arm is your
   thread's call under your stop rule.
7. Design draft d1 proposed a mean reader for this cell. It is withdrawn (`engine-design-2026-12-10.md`, section 8).
   Nothing here revives it.
