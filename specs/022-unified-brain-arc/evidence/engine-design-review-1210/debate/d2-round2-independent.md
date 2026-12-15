<!-- Debate round 2 on engine-design-2026-12-10.md (d2.1, commit b6137fa12). Reviewer: independent analyst
     (egm codebase-details, read-only). It never saw the draft. It answered 13 questions from the records alone: the
     pack files of that commit, the policies and the plan. It did not see pack/EXCERPTS-after-d21-1210.md, which was
     built while it was reading, and it could not read other branches.
     Returned 2026-12-10 18:42 CST. Saved verbatim below; nothing edited. -->

All sources opened, the plan included. Split questions: the tag goes to the least-closed part, and the decided part is named first. Any absence means "not in my sources".

Paths. P = D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack. JP: P\EXCERPTS-join-picking-1210.md. OB: P\EXCERPTS-other-branches-1210.md. FB: P\g3-filtered-births-DESIGN-1208.md. A9: P\A-sign-pool-births-counted-1209.md. A10: P\A-sign-filtered-guard-counted-1210.md. UB: P\REVIEWER-B-UNIT-SOURCE-COUNTED-1208.md. RR: P\reservoir-ruling-research-2026-12-05.md. T5: P\T131-TAIL-FIX-BLOCK50070-RESULT-1210.md. TG: P\T131-GROWTH-ROW-PREDATA-DRAFT-1206.md. POL: D:\AI-project\spiking-neural-data-lake\docs\POLICIES.md. PLAN: C:\Users\vinhl\AppData\Local\Temp\claude\s\499733311260\scratchpad\step5\PLAN.md.

Q1: DECIDED
Owner sentence (task-quoted; in no file): "The reservoir may grow past its current 256 units when new neurons join it". It answers PLAN:1871-1873 (unamended): "waits for the owner to ratify a growth target inside the reservoir".
decided by: the owner; scope is permission, growth by joining.
not stated: a size or cap ("No cap anywhere" is the lane integrator's, JP:57); scratch or live (the first live run "stays Luan's own yes", JP:996); units born inside the reservoir without a join; wiring. POLICIES' growth-coverage row: unread.

Q2: LUAN
Standing meanwhile (lane integrator, launcher-accepted; on main): output edges by "a criterion-free coin over EXISTING entries" (JP:36); input row "pre = randrange(N+1)" (JP:44); encoder row "drawn by w_in's law" (JP:46), whose target reviewers C and D changed to "the unit's own trained input row" (JP:980, conditional).
JP:1048-1049: the design "does not meet that owner decision... The coordinator reports the gap to Luan."
decided by: nobody at owner level.
not stated: an owner answer to that gap or to Decision 7; that r3 overrides the ruling's item 3 (my reading: later, caller-specific).

Q3: DECIDED
JP:968 "A fed unit joins at the first sleep review that keeps it." JP:970 "An append-only "leave" row applies a reversible mask." JP:1033-1034 "No path reverses a leave yet."
decided by: reviewers C and D, "(reported to Luan after)" (JP:965).
Rounds: the lane ruling had the join follow "from GrowthLoop's admission" (JP:56). No record says r3 overrides it; I read r3 as standing: later, caller-specific, and OB:321 calls the timing "settled".
not stated: the tasks.md:258 amendment landing; any re-join design.

Q4: OPEN
Not live: joins are off (TG:25, 12-06). Read named (JP:984-985): "a named, pre-registered dev-seed contrast (joined vs kept feed-only, plus a same-process re-read). If the join shows nothing, it is not built into the live path". Draft arms and build rule: FEED, JOIN, JOIN-RAND (JP:1076-1081, JP:1103-1106). "Nothing is frozen and nothing has run" (JP:1059).
decided by: reviewers C and D (the read; r3 supersedes r2's J2-versus-J3, JP:966); the arms and rule are an unfrozen draft.
not stated: values V-A to V-W; how candidates ii.twin and ii.xor (JP:1085-1089) fit OB:383, which labels both "BLIND" to recurrent wiring.

Q5: OPEN
On paper: the join "commits only if the solved predicate and the retention bound on earlier problems hold" (JP:974-975); retention_ok per join "can stop a join; it decides nothing" (JP:461); a draft retention guard (JP:1095-1098).
Nothing run: "Pre-registered measurements (NOT run" (JP:453); the two deciding comparisons "are not yet decisions" and owe P1 sizing (JP:96-99).
decided by: reviewers C and D (transaction); lane integrator (retention_ok); a draft (guard).
not stated: the margin (open, JP:1133); any retention run on a real join.

Q6: DECIDED
TEXT "retires as the default draw" (A9:18); "the adopted form carries the pair filter" (A9:16). Evidence: random-feedback births 23 of 24 against 0 of 24 (A9:9-12); filtered form 24 of 24 (A10:7).
decided by: reviewers A and B, signed counted rows (B's signature: P\g3-learnability-look-1208.md:500-503).
Scope: "one fixture (i.S1C0, cold-key teaching, no nights in the teach phase, dev brain seed 0)".
Earlier 8-seed warm-key read: INCONCLUSIVE (UB:6); the later cold-key rows stand.
not stated: a gain over one random birth (SHAM equal both times); another fixture, scale or live use (two rows owed first, A10:17); the single-draw amendment FB:91-92 anticipated.

Q7: OWED
Decided part, inside one problem: "Clause 2: no other conflicting pair in P falls below its no-candidate |dphi|" (FB:30), carried after harm on 9 of 24 seeds (A9:15); "a pre-stated safety trigger, not a measured gain" (FB:95).
Across problems (FB:114-116): "the scoped door read is the guard; the unscoped bound must not gate... Owed before any live use...: the breadth-vs-held-silence scale signal is unmeasured".
decided by: reviewers A and B.
not stated: what the owed fixture's outcomes would mean; any cross-problem guard result.

Q8: DECIDED
JP:785-786 "THE reservoir is Brain.reservoir... The posed-problem paths read from that pool." RR:118 "posed problems run on a per-episode copy.deepcopy(brain.reservoir) with the live pool and the lake unchanged".
decided by: the owner, twice on 2026-12-05 (JP:781; RR:118 "I approve all 3 as recommended"); the content is the coordinator's reading.
not stated: the build: "It builds nothing and retires nothing by itself" (JP:799); "still missing is F32 landing and the posed-door pools retiring" (JP:1001-1002; later state unseen); the keep-state-versus-reset result.

Q9: OWED
Decided part is negative (dev seeds): FkK64 fails the three-task cell 0 of 20 and "is not a never-forget mechanism on shared output lines" (T5:105-109).
The next read (growth row g1) cannot close it: "Dev reads choose; any claim needs a sized part B on fresh seeds" (TG:139-140); "adoption waits for joins being on" (TG:136-137).
decided by: reviewers C and D; g1 is a pre-data draft.
not stated: g1's result; a size or outcome meanings for part B and the live re-read.

Q10: LUAN
OB:416-418 "Turning it on is Luan's choice, put to Luan as a choice: the brain may install what its certificate proves, labelled "not learned", or keep only learned solutions."
decided by: nobody; design r0 from the G3 thread, recorded by reviewer B "as the losing option" (OB:196).
Rounds: the design says NOT BUILT (12-07); UB:11 and UB:25-26 (12-08) report installs run as "dormant code"; the later record stands.
not stated: the owner's choice.

Q11: LUAN
No record seen chooses (a), (b) or (c).
Fixed around it: "every plastic circuit is eligible... judged by held-out retention and cost" (POL:587-588, "a session call"); "a mask that unsolves the problem is infeasible" (PLAN:1950-1951); G-R9 (v) "an earlier solved problem regresses past its bound" (PLAN:2393); forgetting is measured "on the brain as built before G9 runs" (PLAN:2074-2075).
decided by: nobody; put to the owner on 2026-12-10.
not stated: the owner's answer; any rule barring feeding, sleep plasticity or pruning from units a saved answer reads.

Q12: OPEN
The plan names the reads and reds (PLAN:1890-1897, PLAN:2388).
T3 ran: "planted stage holds, H01 reads RED-exp, K = mixture" (JP:1217, head line only).
T2: "T2 stays NOT RUN" (JP:1346-1347); its positive control "stays REFUSED (insensitive instrument)" (JP:1390).
T4 wiring half: no run seen; the kernel's Part B record ended "REFUSED. This is a blind instrument, not a null" (JP:1231).
decided by: reviewers A and B; T3 is a campaign record.
not stated: what followed T3's red; when T2's learner configuration is final (JP:1365).

Q13: LUAN
The records do not squarely meet.
"wiring follows rules (layer target × distance kernel × shared-partner bonus)" is said of grown neurons; the reservoir is not named (POL:560-562).
JP:1183: "The reservoir needs no position" (G7 record; said of the feed, not of a joined unit). PLAN:2388: "the wired grown population, not a pool".
JP:1047, reviewer C: draw_join "draws a uniform random row with a sign and no layer".
decided by: nobody; the gap is reported to the owner (JP:1049) and Decision 7 asks it.
not stated: an owner answer.
