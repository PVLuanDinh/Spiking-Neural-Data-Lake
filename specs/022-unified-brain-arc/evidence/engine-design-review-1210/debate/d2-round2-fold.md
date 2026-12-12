# Debate round 2 on design d2.1 and note r2.1: fold ledger (2026-12-10)

Docs only. UNCERTIFIED. One row per finding of the three round-2 reports, which are saved verbatim beside this file
(`d2-round2-register-critic.md`, `d2-round2-independent.md`, `join-round2-note-critic.md`). A fourth part lists what
this thread found wrong in its own drafts while round 2 ran and after it.

"Checked against" is what this thread re-read to test the finding. "Holds" is this thread's reading after that check,
not a signature. "What d2.2 does" names a row or section of `engine-design-2026-12-10.md` at draft d2.2, or of
`join-connection-picking-research-1210.md` at revision r2.2. "Y" and "Z" are blocks of
`pack/EXCERPTS-after-d21-1210.md` and `pack/EXCERPTS-sweep-1210.md`. "N1" to "N4" are the coordinator's notes in
`pack/RELAYS-coordinator-1211.md`.

Blocking findings: three (R1, R2, N1). All three hold. One tag disagreement with the independent analyst (I9) also
holds.

## The limit of this round, and of any round

Round 2's reviewers could read the draft, this folder's copies of the records, the policies and the plan. They could
not read another thread's branch. The register critic marked the join rows sound, and they were not: this folder's
copy of the join records was an old snapshot from a third branch. A quote that matches this folder's copy proves
nothing about whether the copy matches its owner's record.

So d2.2 changes what a status line may say (its section 0, rule 5). It names the pull request, the commit and the time
it was read at, who signed the sentence, and whether the record is on `main`. It never says that a record or a run does
not exist. The owning thread confirms a status line. A debate round cannot.

## Register critic (R): draft d2.1 against its sources

| Id | Finding, in short | Checked against | Holds | What d2.2 does |
|---|---|---|---|---|
| R1 | BLOCKER. Row P11b names no owner, which section 0 calls a blocker | Section 0; the census of 12-06 | yes | N3, route 2(a): the row is "PARKED by the coordinator until a G5 return-path owner is started". Row P11b says so. It stays OWED. |
| R2 | BLOCKER. Row P14c tags T3 OPEN, but T3 ran. T2 is not run and its positive control is refused | `g4-wiring-prior.md` on `main`, the T3 campaign record (Z28); G4 Part D dated line (first pack, D7) | yes | T3 becomes its own DECIDED row (P14f) in its record's words. P14c keeps T2 and T4's wiring half, with "T2 stays NOT RUN" and the refused control quoted. |
| R3 | Row P6d drops "This thread reads it as"; treats as lifted a hold the plan and the policy table still print; leaves out the determinism red; the rest of decision 5 has no row | Plan row G3 and the owner-reserved list; policy table; Y1, Y2; pull request 66 (Z26, Z27) | yes | P6d is rewritten from the two owner records and from pull request 66 as read. It says the plan and the policy table on `main` still print the old sentence. It quotes "The determinism red applies at EVERY tested N (C15)". What neither owner sentence states is listed and not asked (N3: decision 5 "comes off Luan's list"). |
| R4 | Section 1 leaves out three open items its sources name: earlier readers on a grown pool; the copy-form transport that overwrites a joined row; G10's owed return-weights retention line | Join design r3, item 3 and "Blockers named"; plan row G11; growth draft, g1 item 1; G10 composition design, section 6 | yes | Section 1 gains one item for each, in the record's words. Rows P6b and P8b carry the transport blocker. |
| R5 | Row P10 says decision 6 was asked and not answered. The review says the reviewers owe its options first | Review, section 7 | yes | The options now exist (N4, relayed; no signed file read). Row P10, section 5 and the review's decision 6 carry them with the recommendation, as relayed. |
| R6 | Row P15 is DECIDED on a README summary of a ruling this thread did not read, and its title is wider than the quote | README on `main` (Z29) | yes | P15 moves to FIXED by the README's deciding path, which section 0 already treats like the plan. Its title becomes the README's own words. The ruling's record stays listed as not read. |
| R7 | Row P17 says "no record", but plan row G10 names a decided design and a campaign draft that this thread did not read | Plan row G10 | yes | P17 says what was read (the index and the composition design) and what was not (the campaign draft r22). "Not read" replaces "no record". |
| R8 | Row P6f: decision 7's first slice is the review's step 4, which this design does not keep; "The reservoir needs no position" is omitted; "Accepted by the launcher" drops "with one condition" | Review, steps and decision 7; G7 record (first pack, D1); lane ruling, D-86 | yes | P6f is rewritten with all three. |
| R9 | Rows P9c, P9d, P11c and section 6 name the G5 thread as owner. The census lists that work under no running owner ("G5 thread finished") | Census of 12-06, item 7 | yes | The owner cells say what the census says, with its date. N3 parks the unnamed-input row until "a G5 return-path owner is started", so no running owner is on record for these rows. |
| R10 | Row P6a quotes r4's last sentence without the two before it: the feed runs "on F32's reset fork" and "No wake-tick feed is invented" | Join design r4 | yes | P6a is rewritten with r4's three sentences and with item 3 of the 11:33Z decision (Y21). |
| R11 | Section 0's count of decisions does not match section 5 | d2.1 | yes | Recounted after the rewrite. |
| R12 | Attribution: the words quoted as Luan's at K3 are the record's "Read as"; K1's third bullet is g1 item 5; P7b omits the 01:19Z ruling | Reservoir ruling research; growth draft; ruling note | yes | Each is re-attributed. P7b gains the 01:19Z ruling. |
| R13 | Readings written as settled: "The coordinator assigns it"; P20c's "after Luan's decision 2"; a re-read assigned to C and D that no record states; life step 6's unconditional "A kept unit joins" | Review section 7; the records | yes | Each is cut or made conditional. The K3 paragraph is deleted (see X3). |
| R14 | Scope and staleness: P13b's title is wider than its record and a plan line should be FIXED; P18 carries a reviewers' hold inside a FIXED row; "Run" for a block the pack calls "1,104 of 1,240 done"; P5b omits "report-only" | Plan row G6; G9 re-cut R1.21; block 50070 result; filter design r2 | yes | P13b moves to FIXED with a narrower title. P18 keeps the order as FIXED and gives the two pauses as status, each with its source. Section 6 quotes the block's status as read. P5b adds "report-only". |

The critic's "sound" list included rows P6b and P6c. Those verdicts are set aside: they were checked against the stale
copy.

## Independent analyst (I): thirteen questions answered from the records, never shown the draft

Twelve of its thirteen tags match d2.1's.

| Id | Its answer | d2.1 | Holds | What d2.2 does |
|---|---|---|---|---|
| I9 | The reader's rule on shared lines is OWED, not OPEN. The next read (growth block g1) cannot close it: "Dev reads choose; any claim needs a sized part B on fresh seeds" | OPEN (row P9b) | yes | P9b moves to OWED. K1 says which read would close it and that no record this thread read names it. |
| I4 | Join form is OPEN, on "Nothing is frozen and nothing has run" | OPEN (row P6c) | tag yes, status no | The status came from the stale copy. The contrast was frozen on 2026-12-05 and is on hold (Y18 to Y22). P6c is rewritten. |
| I12 | T3 ran; T2 is not run; its positive control is refused | OPEN (row P14c) | yes | As R2. |
| I10 | The install design says not built, and a later record reports installs run as dormant code; "the later record stands" | LUAN (row P13d) | yes | As X6. |
| I1, I2, I3, I5 to I8, I11, I13 | Same tags as d2.1 | | | No change of tag. I8 notes that the content of Luan's 04:56Z ruling is "the coordinator's reading"; row P7b says so. |

## Note critic (N): the parts of note r2.1 written after round 1

The join thread had already taken up proposals R5 (a), (b) and (c) of the note and written its own signed texts for
them (Y27, Y28). This thread does not redesign them. Where a finding is answered by those texts, the row says
"overtaken".

| Id | Finding, in short | Holds | What r2.2 does |
|---|---|---|---|
| N1 | BLOCKER. R5 (a)'s "no change to project source" holds for two tables only | yes | Withdrawn. Overtaken: the join thread's text builds "a dose driver" in `feed_readout` and keeps "the PLANT-FLIP subclass in tests only" (Y27, section 7). |
| N2 | R5 (b): with the readout masked, the arm that re-points nothing equals the fed arm; the plant must sit where the comparison is read | yes | Overtaken by Y28, sections 4 and 5: a red read at zero weight on a problem labelled REACHES, a gated secondary, and "INCONCLUSIVE BY CONSTRUCTION" where no problem reaches. |
| N3 | R2's null cannot be recorded as written: no bar, no named axis, and the gate is per module | yes | Overtaken by Y28, section 5 ("Re-pointing NULL"), which names the power, the scale and the tenfold re-test. The per-module point goes to the coordinator, unsigned. |
| N4 | The retention branches omit P8's "A measured harm ... is deleted without a re-test", and a gain with a failed guard already reads NOT MET | yes | r2.2 states both. The signed texts send any HARM to decision 2 as "Luan's trade", and the dose read then read HARM (Z1). Whether P8's harm clause applies to the coin is asked of reviewers C and D through the coordinator. This thread takes no position. |
| N5 | The records name two retention comparisons; "a different twin" is wrong | yes | r2.2 names both, from the lane ruling's Amendment 1 and D-86, and cites the arms the join thread chose. |
| N6 | Section 5.4: later joiners' edges come from the ruled row; 5.5 is the first joiner's count; D-86 weighed "the only function-preserving option" | yes | Section 5.4 is corrected against the replica and the ruling. |
| N7 | Decision 7 concerns the first slice; cite r3 item 6 for the dev contrast | yes | Corrected in sections 9 and 11. |
| N8 | P4d's clause on drawn connections may answer the question sent to the owner | open | Cited beside the owner-drawn clause. The question stays with its owner. |
| N9 | No mark says where the planted harm must fire; one reference must be named | yes | Overtaken by Y27, section 3 ("Plant fires": 512 units, against NOCOIN) and by the later lines (Z5, Z7). |
| N10 | The conditions listed at R5 are necessary, not sufficient | yes | Overtaken by Y28, section 3 (the exact-zero premises). |
| N11 | D2 and R2 disagree on whose call the draw is | yes | Both now quote r6: "changing it needs its own debated design". |
| N12 | The mean line is crossed with the coin off too | yes | Section 10 corrected. |
| N13 | The rise needs re-pointing and a one-sided mix | yes | Corrected. |
| N14 | A source label slip; an analogy stretched; a dilution figure's scope | yes | Corrected or cut. |
| N15 | The transaction "refuses and repairs nothing"; option (a) does not list the join | yes | Both sentences are marked as the note's reading. |
| N16 | Four counting slips | yes | Corrected. |

Sound, by the critic's own check: every figure of D2 and D6 against the replica.

## Found by this thread, not by a reviewer (X)

| Id | What was wrong | How it was found | What changes |
|---|---|---|---|
| X1 | The review's decision 5 asked Luan whether the pool may grow past 256 units. The G3 pre-registration on `main` had recorded the owner's answer on 2026-10-29 | Reading that file's dated addenda (Y1, Y2) | Design row P6d and section 5; a dated correction in the review. The stale plan and policy lines are corrected by the battery-owed thread on pull request 66 (N3, route 1; Z26, Z27). This thread adds no plan note. |
| X2 | The join rows quoted a snapshot of the join design on a third branch. The join thread's own branch (pull request 31) held far more: a contrast frozen on 12-05 and on hold, the 11:33Z decision, three pool-level reads, the recurrence census, and on 12-11 a signed retention read | Reading pull request 31's commit list after its head moved | Section 1 item 3, rows P6a to P6f, K3, the note's sections 3 and 11 (Y18 to Y33; Z1 to Z9). |
| X3 | K3 said no record re-read the recurrence labels. The answers re-read ran on 12-05 to 12-07 and is signed: "all 11 problems answers NOT READ" | Searching commit messages of every ref for the draft's own "no record" sentences (`pack/freshness-sweep-1210.md`) | The K3 paragraph is deleted and the record is quoted (Z33). |
| X4 | K3 said keep-state against reset was "Not run, as far as this thread read". It was measured on 12-05: "DECISION RESET", for a stated scope. A second read, on read length and reset, was signed on 12-07 | The answers re-read result names those records | K3's list of reads (Z34 to Z37). |
| X5 | Row P11 called the return path "Unbuilt" and did not mention that a class `GrownReturnPort` is on `main`, or that reviewers A and B decided the episode-boundary rule of the posed path's return port on 12-06 | The same search | Row P11 quotes both. Whether that port is the plan's connection 6 goes under "Not reconciled", for its owner. |
| X6 | Row P13d and section 7 cited the install as "Design r0, NOT BUILT". It was built dormant on 12-07 with Luan's yes to the build, and its design has sections 9 to 15 | The freshness sweep (Z16 to Z18) | Row P13d and section 1 item 5. First live use stays Luan's. |
| X7 | Thirteen excerpt sources had a newer version on their owner's branch | The freshness sweep | `pack/EXCERPTS-sweep-1210.md`; each use is re-pinned in d2.2. |
| X8 | Working draft d2.2 said plan row G3 "now carries a dated note ... added on this thread's branch". It did not. The sentence was never pushed | Re-reading the working draft | Cut. Pull request 66 is cited as read. |
| X9 | The 18:58 message to Luan said no read separates what re-pointing costs. One had been signed three minutes earlier | Fetching pull request 31 again | Corrected to Luan at 19:04. |

## What arrived during round 2

- The coordinator's routes for five items (N3): the stale pointers go to the battery-owed thread; three rows are
  parked by the coordinator (P11b, P16, P9e); decision 6's options are the reviewers' to write.
- Decision 6's options, as relayed (N4), with the reviewers' recommendation.
- The join thread's confirmatory retention read (Z1), its refit pilot (Z6, never counted) and the line binding a
  56-seed refit read (Z7). That read was not published at pull request 31's head e8739c2e5 when fetched at 19:22 CST.

## What goes to other threads through the coordinator, unsigned

1. Each owning thread is asked to confirm or correct the status lines d2.2 prints for its rows.
2. From the note critic, for reviewers C and D: whether P8's harm clause applies to the coin now that the retention
   read is HARM (N4); and that P8's gate is per module while the coin is a branch of the pool's join (N3).
3. For the G5 row's owner and the G3 thread: whether the posed path's return port is the plan's connection 6 (X5).
