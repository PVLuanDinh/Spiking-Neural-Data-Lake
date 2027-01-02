# The provisional place of percept neurons: the row that expires on 2027-01-31 (r2, 2026-12-31)

**Decided:** the row moves to 2027-02-28, its second and last move, with both endings fixed now (section 3). Reviewers A and B said yes
to r1 (sha256 1881917bae9e) on 2026-12-31 00:04Z; r2 holds the lines they asked for.
Row: `gates/unit_label_gate.py::KNOWN_PROVISIONAL`, `label_percept`, owner "G4 Part B" until now. Read on main 1124af875. No learner run, no seed.

## 1. What the row holds today
- `label_percept` puts every percept neuron at one site, `(0.5/14, 1.5/4)`, and one centre, `(0, 0)`: the G7 D6 fixture cell. Only
  that is still provisional. The density was adopted on 2026-12-05 (1.1e5 per mm^2, assumed, not measured).
- No code may read these positions (lock 3, `label_reader_findings`). That red has no date and stays whatever happens to this row.
- Past its date the row stops no growth. It turns the gate, and so every test run, red.
- It was set to 2026-12-31 first and moved to 2027-01-31 on 2026-12-05, "renewed once", because G4 Part B ended REFUSED.

## 2. Why the date can't be met, and what is new since then
- Part B-L has since measured a wiring kernel and a density in H01 (PR 123). It gives no site for a neuron of ours: the brain has
  no areas, so no measurement settles which site is right.
- T2's text (T2-DESIGN-r3.md, on main with PR 307) shows that growth on the taught path has the same fault: one centre for everything, so a
  position carries nothing about what a neuron is for, and no growth reads one.
- A and B parked T2 until 2027-02-28. On that day either a placement rule with a use of its own exists, or the map part goes for want of
  a caller (P3). **That decision answers this row too.** Answering it a month earlier would decide half of T2's question here.

## 3. The new date and the two endings
| | Now | New |
|---|---|---|
| Date | 2027-01-31 | 2027-02-28, second and last move |
| Owner | G4 Part B (finished) | the G4 thread, which also owns T2's parking row |
| Reason | the site's source is to be settled | decided together with T2's parking row, one of two endings |

The two endings, fixed now:
1. **The map part goes.** Then the site and centre are written down as a convention without meaning (one cell for all), the row is
   removed, and lock 3 stays without a date. **Ending 1 removes the row, not the label:** a percept neuron still needs its position, layer,
   sign and region to be admitted, and a restart reads the depth from it. Birth rows already written are not touched, and
   `PLACEMENT_SOURCE` keeps its text ("provisional: ...") with one comment beside it, so no birth row, digest or frozen test moves.
2. **A placement rule with a use of its own exists.** Then percept neurons use it, or the text says why not, and the row is removed.

**The row doesn't travel with T2.** If T2's parking is moved, or nothing is decided by 2027-02-28, ending 1 is carried out for this row.
There is no third move. The G4 thread brings its text to A and B by 2027-02-18, so that the change is on main by 2027-02-28.

**Not chosen: ending the row now with ending 1.** Against it: the row is the only thing that turns
red on this question, since T2's parking row is prose. Without it a forgotten review in February would go unnoticed.

## 4. The change
- This row's owner, text and date in `unit_label_gate.py`, and a dated line in `RECORD-partb-closing-1205.md`.
- One pull request with the migration row beside it (2027-03-31, the brain-copy thread), as A and B asked. That thread rewrote the two tests:
  each row must turn red on the day after its own date, and not before.
- No engine behaviour changes, no birth row changes, nothing in the living lake is touched.

## 5. The old name `DENSITY_FIXTURE_PER_MM2`
41 test files still name it, none under `src` but its own definition. Owner: the G4 thread. The rename comes with the end of this row, 2027-02-28
(A; B allowed until 2027-03-31). If open pull requests still stand in the way then, the removal line goes and the name stays for tests. Prose only.

**2027-01-02, ending 1 carried out** (A 08:03Z, B 08:02Z, on FEB-REVIEW-G4-r1.md, sha256 f7bf5f8164e1): the review was held early. No placement
rule has a use of its own, so the row is out of `KNOWN_PROVISIONAL`, the site and centre are a convention without meaning, and the comment above
`PLACEMENT_SOURCE` says so. The label, every birth row and the lock on readers stay; the lock has no date any more.
