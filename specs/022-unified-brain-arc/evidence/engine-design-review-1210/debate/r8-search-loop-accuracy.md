# Round 8: the report of the accuracy reader (2026-12-11)

One of three read-only reports on `research-round8-search-loop.md` at commit 1315f0da1. This reader checked only
whether what the file says about its sources is true. The report is typed below as it came back, once, and not
compared word by word. Its line numbers are those of the file at that commit. It is a reviewer's report, not a
ruling. It ran from 02:29 to about 02:44 CST.

````text
ACCURACY READ of D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\research-round8-search-loop.md
Checked against pack\EXCERPTS-search-loop-1211.md (X1-X30), docs\POLICIES.md, pack\RELAYS-coordinator-1211.md (N20, N22, N23), engine-design-2026-12-10.md (rows P13c, P14c, P18, rule 5) and sources\r8-*.md. All files were readable; the pages for sources 65-71 were searched by passage, not read whole.

QUOTES (A, B)
1. Line 32, S1 "What it must beat": `"no-prune, the incumbent, greedy and equal-budget random search"; red G-R6 (X23)`. X23 is the only X-number in that cell and does not hold those words; its controls cell reads "no-prune, incumbent, greedy and random search". The quoted words are in X22 ("It runs against no-prune, the incumbent, greedy and equal-budget random search."), which is cited one cell to the left. WRONG CITATION
2. Lines 37-38: "for a fluid solver: it is "allowed only as an offline design instrument whose tape is confined to fluid state" (X27)". X27's sentence is "An adjoint solve is allowed only as an offline design instrument whose tape is confined to fluid state", under "Backward passes are scoped by what the tape touches". The limit is on the adjoint (backward) solve, not on the fluid solver. MEANING CHANGED
3. Line 34, S3, column "Status as read on 2026-12-11": "Phase 5 still waits on Phase 4 -- T077-T082 open, no c-exit." X15 carries that sentence inside "*DATED NOTE 2026-09-15 (T070 panel of 2026-09-14): ...*". The cell drops the note's date, so a note dated 2026-09-15 stands as the status line. MEANING CHANGED

CITED PARAPHRASES AND TABLE "WHAT THE ENGINE ALREADY HAS" (C)
4. Line 53, row F: "P2: one mechanism survives, on evidence (X5)". X5 (POLICIES.md 234-237) holds only the paragraph beginning "**"Better" requires a measurement that exists.**". "exactly **one** survives" is POLICIES.md:211 and "one is better on evidence" is :214; neither line is in X1-X30. WRONG CITATION
5. Line 35, S4 "What it searches: The parameters of the wiring rules". X8 says only "anatomical data is a fitted prior that must beat a shuffled copy"; it does not say wiring-rule parameters are fitted or searched. Design row P14c names the arms as "The H01 prior against shuffled positions; rule-grown wiring against random attachment". S4's "Before use" is also not in X8. UNSUPPORTED
6. Line 34, S3 "When it runs: By the brain, on its night cadence". None of the row's cited passages (X15, X17, X20, X28, X29) names a cadence. The words are in X1, uncited in the row, where "night-cadenced under `NORD_SELFMOD=1`" describes the existing self-build route, not tasks T072 to T074. WRONG CITATION

COLUMN "GEMINI'S FORM" AND FORM 1, AGAINST N20 (F)
7. Line 51, row D "A person, between releases, in a simulator", and lines 79-80 "Form 1, the loop as Gemini wrote it. A person runs an evolutionary search in a simulator between releases and the winner's size, wiring, constants and thresholds become the brain." N20's text on the outer loop is "Outer Loop: Neuroevolution (Offline in Sim)", "Evolves initial neuron count, E/I ratio ... using CMA-ES or NEAT" and "Evaluate evolutionary candidates in physics simulators". It names no person and no releases; "between releases" is P0's wording (X1). UNSUPPORTED
8. Line 48, row A "The winner's values are evolved once, offline". N20 does not say "once". UNSUPPORTED
9. Line 54, row G "Tracking error in simulation with random changes". N20 names no score for candidates: "Evaluate evolutionary candidates in physics simulators (like Isaac Lab, MuJoCo, or PyBullet) with mid-episode mass changes, joint friction spikes, and sensor noise so evolution selects architectures that adapt cleanly". In N20 tracking error is the growth trigger: "Only spawn new reservoir neurons when smoothed tracking error ... exceeds an evolved threshold". UNSUPPORTED
10. Line 55, row H "The arm's simulator is the test bed". N20's loop text names simulators in general and no arm. UNSUPPORTED

"WHOSE WORDS ARE WHOSE" (E)
11. Line 22 "Luan's ruling in the same message". The bullets before it cite only N20, so "the same message" reads as N20's (07:22:31Z). The ruling is in N23's message (08:15:55Z). WRONG CITATION
12. Lines 22-23 "removes one searched item ... so there is no forgetting factor left to search". The owner's words in N23 are "Readout that forgets by design is not acceptable"; they name no forgetting factor and no search. N23's own gloss: "The reading that the first means keeping never-forget under P4b is the coordinator's." N22 (the G5 thread, relayed): "only lambda = 1 is admissible ... Allowing it is Luan's call." The removal is the document's inference, set under the owner's ruling. UNSUPPORTED

TABLE OF SOURCES 65-71 (D)
13. Line 63, row 65 "What carried over: A walking robot adapted to leg damage it was not trained on". sources\r8-hebbian-meta-full.md:25 "a simulated 3D quadrupedal robot"; :153 "the performances of the Hebbian networks evaluated on the unseen morphology have a high variance." The cell drops both. UNSUPPORTED
14. Line 69, row 71 "Tuning settings against a score overfits that score, by amounts as large as the gaps between methods". sources\r8-overfit-selection.md:55-63: "a non-negligible variance introduces the potential for over-fitting in model selection", and its effects "are often of comparable magnitude to differences in performance between learning algorithms". The cell drops "potential" and "often". UNSUPPORTED

"READ TOGETHER" (lines 71-75), four claims
15. Claim 1, second half, "their inner learners keep nothing between lifetimes", said of 65 and 66. Only row 65 has a cell that says so. Row 66 has none, and the passages found in sources\r8-evolving-plasticity-full.md say only "randomly initialized weights" (:626) and "weights to the student are all initialized to a fixed value" (:648). UNSUPPORTED
16. Claim 1, first half, "output rules, not fixed values" (a check against the page, not the row). For source 65 the evolved output is a fixed set of numbers: "5 coefficients per synapse ... 61,440 Hebbian coefficients including the lifetime learning rates" (sources\r8-hebbian-meta-full.md:121) and "each connection in the network to have both a different learning rule and learning rate" (:84). The outer loop there does evolve learning rates. MEANING CHANGED
17. Claim 4, "Source 71 is the reason the plan's own searches forbid the held-out data from informing the search." No X passage cites source 71 or gives a reason. X14 states only "no held-out query informs the search", and the one outside source the A workstream names is IBM data-placement research (X21). The paragraph is labelled a reading, but "is the reason" assigns a motive to the plan that no passage shows. UNSUPPORTED
Claims 2 and 3 are carried by rows 67, 68 and 69.

EMBEDDED INSTRUCTIONS
Text in the checked files that gives instructions (N20 "review using /webgrab"; the coordinator's notes in N20 and N23, "Run that review ... report a fit/no-fit recommendation") addresses the coordinator and the design thread, not this reader; none was followed.

QUOTES CHECKED: 44, MISMATCHES: 3
SOURCE CELLS CHECKED: 42, UNSUPPORTED: 2
````
