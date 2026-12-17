# Order code event.v2/ticks2: fixture check through the posed path (Dec 15, exposed 9901-9903; dev, not counted)

Script exp2.py.txt (env CODE selects the code; modes rule = label_margin_v1 + band, rule-shuf = per-episode random
labels GREET/GOAL drawn afresh per teach episode); rows rows-posed.jsonl. Build: PR 93 working tree after c91acea56.
"distinct" / "min_hamming" = distinct held percepts the reader encoded and their least pairwise Hamming distance.

| code | part | 9901 | 9902 | 9903 | distinct / min Hamming |
|---|---|---|---|---|---|
| v2 rule, 60 ep | ii.xor | 1.0 | 1.0 | 1.0 | 4 / 9, 6, 6 |
| v2 rule, 60 ep | ii.twin | 1.0 | 1.0 | 1.0 | 4 / 9, 6, 6 |
| v2 rule-shuf, 60 ep | both | 0.5 | **0.75** | 0.5 | |
| v1 rule, 60 ep (plant) | ii.xor | 0.75 | 0.5 | 0.5 | 4 / 1, 1, 1 |

- ii.xor needs more than 15 epochs under v2 (constant at 15, 1.0 at 60); ii.twin is 1.0 by 15. Margin medians 4.2-7.4.
- The event.v1 percepts are distinct on the posed fork too, but only 1 line apart; v2's are 6-9 apart.
- FINDING for the bar: with 4 texts read 4 times each, a reader's accuracy on true labels moves in steps of 0.25; under
  random labels P(acc >= 0.75) = 5/16 per seed. Clause (c) "shuffled <= chance + 0.125 on every seed" therefore fails a
  working code about 31% of the time per seed (9902 here, both parts, the same texts), and almost surely somewhere on 8
  seeds. (c) needs a pooled form (lenses).
