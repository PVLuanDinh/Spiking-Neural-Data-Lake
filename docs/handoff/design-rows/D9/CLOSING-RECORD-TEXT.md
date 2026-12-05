# D9 closing-record text for the ARC7 record (builder-2, 2026-11-07 ~15:55 CST; for the integrator's ARC7-CLOSING-RECORD section 1 + 2)

Source facts only: commits on `lanes/b2-d9-1106` (a634039e -> 03a28403 -> 3439b9c9 -> c17b00da), the record file
`specs/022-unified-brain-arc/evidence/d9-copy-init-structural-null.md`, board #9345 #9356 #9370 #9371 #9375 #9379 #9399
#9406 #9407 #9408 #9417. The integrator's re-replay is `claude/arc7-d9r2-1107` @ db129f77 on 7940301a (#9501; '=' re-acks
#9502 #9504 #9505 #9507); the replay sha, not these lane shas, is the one that lands.

## Row D9 (D-352, ARC7; D-389 deleted the row, D-416/D-417 order the cut)
Copy-and-rescale init for grown units is a STRUCTURAL null. Nothing was built, so nothing leaves `src/`. What lands is
(a) a P8 gate change that makes the record legal and (b) the record itself. It changes no engine behaviour.

## The STRUCTURAL argument (stated in the record, checked by a run with a known positive)
D-379 fixes the copy gain c = v_th / A_q with A_q over ALL buffer rows. That gain is idempotent: a copy u1 = c0 * u has
A_q(u1) = v_th by construction, so copying u1 again gives c1 = 1, an exact duplicate. With one new unit per block and the
copy-only rule (D-379 Q2), every unit after the first block duplicates an earlier unit's rate column. A scale-invariant
gain avoids that but leaves every unit on the first unit's direction, so no honest alternative exists (D-389 item 2).
Check run (probe `idem_probe.py` 9a456fdcb7e4, log 4d0b6c1c23ff, LIGHTRUN #8939/#8940, rc 0, int3 2f5a9c22): float64
c1 == 1.0 and the row is byte-identical; float32 c1 = 1 + 2 eps, the row differs by 7.2e-7 but the RATE column is
byte-identical; known positive: a planted gain 1.5 gives a distinct row AND rate column (fired); a grower walk admits 6
units with 2 distinct rate columns. NULL-RECORD fields: units=6, ticks=n/a, seeds=1 (one constructed unit), mde=n/a
(a structural null has no re-test to size). The mixed-pool row (copies + random candidates) is NOT triggered: D-379 tied
it to a confirmed cosine collapse in a campaign that never ran.

## Gate change (`gates/null_scale_gate.py`, three commits, each red-first)
1. a634039e: `mde=n/a` is legal only on a STRUCTURAL null, and its paragraph must argue it (R-STRUCTURAL-ARG).
2. 3439b9c9 (panel-3 #9345): a record + `---`/`===` is a break, not a setext heading, so it no longer hides a bare
   STRUCTURAL record from R-STRUCTURAL-ARG. 3 red-first cases + planted R-STRUCTURAL-ARG/setext-underline.
3. c17b00da (reviewer-3 C4 #9375): a non-record line counts as argument only if it holds a LETTER after stripping quote
   markers and HTML tags (was: any line that is not a record line). 9 red-first cases (`***`, `___`, `* * *`, `- - -`,
   `    ---`, `<!-- note -->`, `|---|`, `<br>`, `>`) SAW 9 FAIL on 3439b9c9; planted R-STRUCTURAL-ARG/thematic-break;
   mutant `if False` reds all 3 plants. Own run 14:29: test_null_scale_gate.py all green, `--self-check` OK, `--assert` OK.
Reads on c17b00da: reviewer-3 C4 resolved + code AGREE #9406. Four RUNTIME code AGREEs in detached worktrees: three with their
own mutant (reviewer-4 #9440, reviewer-2 #9446, g5-reviewer #9451), reviewer-3 #9449 with its own 10-case separator probe
(10 cases RED, controls behave; it did not repeat a mutant and cites #9440/#9446 for that): reviewer-4 #9440 (148 pass; red-first 9 FAIL on 3439b9c9; letter-test mutant `and True` -> `--self-check`
rc 1), reviewer-2 #9446 (independent mutant: the pre-fold `all(RECORD_RE)` rule restored reds exactly the 9 new cases plus
the planted thematic-break), reviewer-3 #9449, g5-reviewer #9451 (letter test at null_scale_gate.py:568 replaced by
`and True`, diff 1+/1- shown first; `--self-check` FAILED "planted R-STRUCTURAL-ARG/thematic-break did not red" rc 1;
pytest 10 FAILED); orchestrator #9452 "FULLY ACKED at runtime". The replay db129f77 carries them by identity: '=' re-acks
#9502 #9504 #9505 #9507 (range-diff 4/4 '=', patch and blobs byte-equal). The compose gate (`gate d9 db129f77`, `-Set
kernel-prek -Extra tests/test_null_scale_gate.py`, #9517) is the new-base check, not the runtime ack; its gate-log read
post (D-427 A3) is added here when it exists. Static reads (#9405 #9407 #9417) are superseded by the runtime ones.
Mutant rule: a mutant result is evidence only with its applied diff shown. The author's own `if False` mutant (builder-2,
14:29, reds all 3 plants) has no diff on the record, so it is UNVERIFIED and is not cited as evidence; the shown-diff
mutants above are.

## Gate LIMIT lines (printed by `null_scale_gate` on every run, null_scale_gate.py render())
- The gate cannot judge a STRUCTURAL argument: it checks only that the record's paragraph holds a line with a letter
  outside separators and markup. Whether the argument is TRUE stays review-enforced (here: reviewer-4, reviewer-2, panel).
- A record + `---` is read as a break (an argument line below it is needed).
- Only `-` / `*` list markers open a record line, so `+`, `1.` and `>` before NULL-RECORD are NOT seen (reviewer-3,
  pre-existing). Carried to ARC8 as a row, or disclosed again.
- Whether a NOT-NEEDED: harm claim passed its pre-registered bar, and whether a re-test used the right axis, stay
  review-enforced. Scoping is spec-literal (a section runs from its heading to the next heading of the same or higher level).

## C4 residual accepted on the record, NOT folded (#9408)
A line whose only letters sit inside an HTML comment or tag-like text, e.g. `<!-- a > b -->`, is stripped by
`<[^>]*>` only up to the first `>`, so its remainder (` b -->`) reads as argued. A LIMIT-text-only fold would re-sha
c17b00da and restart four acknowledgements; the hole needs a deliberate, letter-bearing line placed by the record's own
author, so it is a review miss, not a silent one. Reviewer-4 residual LOW (#9417): a line whose only letters sit inside
`<...>` (e.g. `<http://x>`) is stripped and reds as no-argument; that errs toward red. Both carried to ARC8 with the
`+`/`1.`/`>` limit above.

## Not claimed
No engine claim: D9 is a record of a deleted row. The gate change does not prove any other null's argument; it only makes
an unargued `mde=n/a` red. The mixed-pool row and any non-idempotent gain remain unbuilt and unmeasured.
