# Debate round 1 on design d1: fold ledger (2026-12-10)

Docs only. UNCERTIFIED. One row per finding of the four round-1 reports, which are saved verbatim beside this file
(`d1-round1-scope.md`, `d1-round1-accuracy.md`, `d1-round1-independent.md`, `d1-round1-design-critic.md`).
A fifth launch (the first design critic) was stopped by the model's safeguards because its brief asked for unedited
notes; it returned nothing and is not counted.

"Checked against" is what this thread re-read to test the finding. "Holds" is this thread's reading after that check,
not a signature. "Where d2 handles it" names a section of `engine-design-2026-12-10.md` at draft d2.

Blocking findings: eight (S-B1, S-B2, A1, A2, A5, C-b1, C-d1, C-e1). All eight hold.

## Scope reviewer (S), never shown any other report

| Id | Finding, in short | Checked against | Holds | Where d2 handles it |
|---|---|---|---|---|
| S-B1 | Rule 1 of section 0 fails for 12 of 18 parts and for every knot: parts with no tag (P15, P17), parts with several tags (P6, P7, P13, P14), parts that name no record (P7, P11, P14), open items with no candidates, no read or no readings | d1 itself | yes | Section 0 adds a fourth state and stops this design from writing readings for reads it does not own. Section 3 splits every part into rows with one tag each, and each row names its record or says what is owed and by whom. |
| S-B2 | Rule B states one option of Luan's open decision 2 as a rule; "refused if it moves them" has no scope; section 7 calls the other option "reopened" | d1; review section 7 | yes | Section 1: never-forget across problems is OPEN. Decision 2 stays a branch (section 5). The section 7 sentence is cut. |
| S-M1 | Rule C, part P3 and life step 4 say growth is "not by a count of failed attempts". That picks the certificate-gated loop, while the plan keeps the literal loop, "the owner's rule", as an arm | plan row G3, "The loop"; G3 pre-registration 2.6 | yes | Section 3: first growth is FIXED (row P3a); the repeat rule is OPEN with two arms (row P3b). |
| S-M2 | K1's three outcomes replace the reader thread's own pre-written readings and contradict its required result wording | growth draft, dated line g1-1 | yes | Section 4, K1 quotes the thread's readings, its result wording and its re-read sentence. d1's outcomes are cut (section 8). |
| S-M3 | K2 and decision 1 disagree with the records on what a tie with a presized network deletes | plan reds G-R3 and G-R9; the plan's G9 retention note; P4d | yes | Section 4, K2 points at those lines and adds nothing. d1's tie sentences are cut. |
| S-M4 | K4's "a computed gate, not a trained one" is argued from papers and ignores the plan's incumbent, the learned chat route of row G0 | plan row G0 and its dated note | yes | Section 4, K4 names the incumbent and designs nothing. |
| S-M5 | K1 has no plan row: T131, E.S1 and label_margin do not appear in the plan, and T131 is a task id used on branches only | text search of the plan (0 matches); tasks.md row T141 | yes | Section 4, K1 says so. Section 7. |
| S-M6 | Missing: one table of open items; which live path needs one reader over several label sets; connection 5 (the tuning port); row G5's arms; G7's label gate; P4d's gate specification; which growth form and which reader survive under P2; "first live use is Luan's" | plan rows G5, G7; P4d; growth draft item O1; filtered-births r2 | yes | Section 3 rows P9c, P9d, P9e, P14e, P19. Section 4, K1 lists the label-set question as owed. Section 5. |
| S-M7 | Section 8 is not candid: R1.17, R1.21, R1.22, G3's frozen design, T129 and the install design's section 5 are cited but were neither in the pack nor read | pack listing | yes | Seven excerpts are added to `pack/EXCERPTS-other-branches-1210.md`. Section 7 lists what stays unread. |
| S-m1 | Move the mean reader's table and its 3x2 check out of the design | - | accepted | Section 8. One short note to the reader thread carries the one idea kept. |
| S-m2 | A prototype reader exists in `reasoning/pragmatics.py`; equivalence unverified | not checked | moot | The mean reader is withdrawn. |
| S-m3 | K4 to two lines | - | accepted | Section 4, K4. |
| S-m4 | K5 without the paper source | - | accepted | Section 4, K5. |
| S-m5 | Cut sections 6 and 9 | - | in part | Research is one pointer paragraph. The ambition record stays, short, because an owner rule asks for it. |

## Accuracy reviewer (A)

| Id | Finding, in short | Checked against | Holds | Where d2 handles it |
|---|---|---|---|---|
| A1 | "Posed problems are one turn long" is wrong. The `i.*` and U families are three turns, and the counted growth fixture i.S1C0 is the state problem | G9 re-cut R1.17 and R1.22; generator contract; learnability look | yes | Section 4, K3 is rewritten from R1.17 and R1.22. Section 4, K2 names the fixture's kind. |
| A2 | The reservoir-removed and feed-neutered arms stay readable on one-turn problems. Only arms whose contrast is recurrence, a join or carried state need a problem labelled REACHES ANSWERS | R1.17, last bullet of "What changes"; R1.22 fold 1 | yes | Section 4, K3. |
| A3 | Life step 5's "silent on the held texts of other solved problems" is wrong. The door judges a problem-scoped birth on that problem only; the unscoped bound refused every birth and must not gate; its row is owed | filtered-births r2; learnability look, "Held silence" | yes | Section 1. Section 3 row P5b. |
| A4 | "Harm 0" is zero by construction, inside one problem. It is not never-forget evidence | filtered-births r3, fold 4 | yes | Section 1. Section 3 row P5a. |
| A5 | K1's "read that picks" is wrong. The `threew` lines carried task C's planted block and the cell is report-only; the pinned reader's pairing "would fail dose by construction"; the thread's own readings and wording are not cited | growth draft, section 0, g1 item 2, g1-1 | yes | Section 4, K1. |
| A6 | "P4d then deletes that part of decision C" is overstated | plan red G-R3; P4d; the plan's G9 retention note | yes | Section 4, K2. |
| A7 | The G2 presized control stayed at or below 0.5 on S1C0 plain and "must NOT solve" it. The uncentred failure is one seed | pack excerpts of the G2 record | yes | Section 4, K2. |
| A8 | "A single random unit is enough" is overstated. The sham is one birth per draw and report-only | filtered-births r1; reviewer A's signed sentences | yes | Section 3 row P4 carries the signed sentences only. |
| A9 | Rule E's single tag is overstated: join timing was decided by reviewers C and D; the install is an author's first draft, recorded as the losing option, and goes to Luan; pruning is P4d. "Built, off" is not what the cited design says | join design r3; install design header; reviewer B's note | yes | Section 2 splits rule E. Section 3 rows P6b, P13a, P13d. |
| A10 | Rule C and part P3 are tagged DECIDED too strongly | same as S-M1 | yes | As S-M1. |
| A11 | The band-edge story, "only when the margin is wide" and "broad units are the learnable ones" are hypotheses (one withdrawn for warm keys; the reviewers signed "no TEXT diagnosis"; three runs, "not a claim"). "Separate one item" is wrong | learnability look; reviewer B's dated line | yes | Cut. Section 3 row P4 and section 4, K1 carry signed sentences only. |
| A12 | "D near -0.006" is read too strongly, and K3 omits the keep-state-against-reset measurement Luan approved on 12-05 | plan row G1, dated notes; README step 3; ruling of 12-05, item 3 | yes | Section 4, K3. |
| A13 | "0.465 after" is one smoke seed. The signed 20-seed value is 0.502 | tail-fix draft, d0-4 and block 50050 | yes | Section 4, K1 uses the signed sentence. |
| A14 | "Sources 1 and 2 say the trade is expected" is overstated | not re-checked | moot | The sentence is cut (section 8). |
| A15 | K1 leaves out reviewer D's note that the tail win is modest | block 50070 result | yes | Not carried. K1 quotes the signed wording and points at the file. |
| A16 | Could not check: G3's frozen design, G3's open-values list, "18:43Z", the CI-IN ridge readout, "asked 12-10", join design r3 beyond item 2, the two-branch sweep, the install design's section 5 | - | - | G3 2.4 and 2.6 and install sections 5 to 7 are now excerpted. The rest are cut or listed in section 7. |
| A17 | The claim that no tested arm is a target-only mean is supported, with two caveats | tail-fix draft | moot | The mean reader is withdrawn. |

## Independent analyst (I), never shown the design

| Id | Finding, in short | Checked against | Holds | Where d2 handles it |
|---|---|---|---|---|
| I1 | Below-chance accuracy on old tasks does not tell "old weights overwritten" from "old labels out-voted". A read with the answer restricted to the old labels' neurons, on spent seeds, tells them apart at about a minute per run | tail-fix draft; block 50070 signed wording | plausible; nothing was run | The one idea this design passes on: `note-reader-thread-restricted-read-1210.md`. Section 4, K1 has one line. |
| I2 | A new reader arm, "Fc": the Fb deposit with a baseline-subtracted read, with predictions | - | not checked | Not adopted. The reader thread's stop rule and its "no combinations without a dated line" rule make a new reader arm that thread's call. It stays in the report. |
| I3 | Growth against a network built at full size is not shown: no arm held the final unit count from the first presentation. A settling comparison is named (the same births admitted before teaching) | counted rows; plan reds G-R3 and G-R9 (i) | yes | Section 4, K2, under "not measured". The comparison stays in the report for the G3 thread. |

## Design critic (C)

| Id | Finding, in short | Checked against | Holds | Where d2 handles it |
|---|---|---|---|---|
| C-a | The mean reader differs as rule text, but it normalises by label count as F1 does and repeats the replay reader's outcome on the twin | tail-fix draft | yes | Section 8. |
| C-b1 | The ladder prediction is wrong. After t epochs of reversed labels the old lead shrinks by (60 - t)/(60 + t), so in 60 epochs the reversed labels are not learned, and a cell that is NOT READ is not a pass | re-derived by this thread (section 8); tail-fix draft, d0-4 | yes | Section 8: the mean reader is withdrawn. |
| C-b2 | `three` cannot fail once `inter` passes, because a mean ignores order | tail-fix draft, d0-2 | yes | Section 8. |
| C-b3 | A failed `inter` should read FAIL, not VOID | tail-fix table | moot | Section 8. |
| C-b4 | `threes` needs a VOID rule first | - | moot | - |
| C-b5 | "A grown pool equals a same-size pool" is false once lines are added | growth draft, section 4 | moot | Section 8. |
| C-b6 | A problem can be separable by some weights and not by means. The certificate then licenses no growth and the mean reader never learns it | G3 pre-registration 2.4; learnability look | yes | Section 8. |
| C-b7 | Inputs that break the mean reader | - | moot | - |
| C-c | The 3x2 check cannot tell its two factors apart. Reading one trained state with neurons masked can | - | accepted | Section 8. Same idea as I1: the note. |
| C-d1 | Rule B is not decided | same as S-B2, A3, A4 | yes | Section 1. |
| C-d2 | Writes with no guard: reader teaching on shared lines; joins, where the object judged is not the object saved; the retention read and the out-of-trial deposit guard, unbuilt on 12-06 | tail-fix draft, section 1; join design; census item 3 | yes | Section 1. |
| C-d3 | Held silence may refuse exactly the births that work | learnability look (three runs, "not a claim") | a hypothesis | Section 3 row P5b: the owed breadth row is the read; no reading is written yet. |
| C-d4 | A byte-equal guard is too strict (it refuses corrections and a platform change) and too weak (it covers taught items, not the rule) | install design 3 (b); block 50050 signed finding 1 | holds as a critique | Not adopted. It stays in the report for the G3 thread. |
| C-e1 | As d1 wrote it, test T1 cannot fail growth: a tie "deletes", a null "never deletes", and Luan decides "when the result is in" | d1 itself | yes | Section 4, K2. Section 5 puts to Luan the reviewer's point that the reading be fixed before data. |
| C-e2 | Economy, no advance size and selection are escape hatches as written | d1 | yes | Cut (section 8). |
| C-e3 | The strongest case for dropping growth | signed rows | noted | Section 4, K2 carries the "not shown" clauses. No position is taken on a part Luan drew. |
| C-e4 | The strongest case that the comparison is wrong: births are fitted on the problem's own texts, and the presized control must not solve S1C0 plain, which explicit history solves in one epoch | G2 record excerpts; reviewer A's signed sentence | yes | Section 4, K2. |
| C-f1 | "A g1 pass closes K1" and "a fail means growth does not rescue" are barred by the growth draft's own sentences | same as S-M2 | yes | Section 4, K1. |
| C-f2 | Section 7's "neither growth nor a rule change" is overstated; the replay reader passes that bar | tail-fix table | yes | Cut. |
| C-f3 | 0.465 against 0.502 | same as A13 | yes | As A13. |
| C-g | Suggested changes: closed-form cells; a correction path; the masked read; Luan fixes the tie reading before data; history-in-key and blind block growth as rivals; total cost; a sizing rule; separate fixtures | - | - | The masked read goes in the note. The tie reading goes to section 5. The rest stay in the report for the owning threads. |

## What round 1 changed in how this design is written

1. Three drafts in a row (review r0 and r1, design d1) were overturned on content this thread wrote itself. Draft d2 is
   therefore a subtraction: it carries signed sentences, policy lines and plan lines, and it writes no reading for a
   read another thread owns.
2. The lead finding is one three reviewers reached separately: never-forget across problems has no decided mechanism.
3. One idea is passed on, as a note and not as design: a restricted read that tells out-voting from overwriting.
