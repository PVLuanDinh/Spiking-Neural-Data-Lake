<!-- Debate round 1 on the connection-picking question. Reviewer: independent position (egm design, read-only).
     It was NOT shown join-connection-picking-research-1210.md and was told never to open it or the debate/ folder.
     It was given the evidence pack (EXCERPTS-join-picking-1210.md), docs/POLICIES.md and the saved round-4 source
     pages, and asked for its own position on: the three picks a join makes (the new unit's row, which old entries
     now point at it, the weights), what never-forget needs measured, cost per join, whether the drawing law holds
     under the 8-to-1 mix, whether P4d's anatomical rule can be computed, three objections to the coin with replies,
     and what only the owner can decide. Findings with file-and-line evidence only; at most 1,100 words.
     Returned 2026-12-10 about 5:00 PM CST. Saved verbatim below; nothing edited (the harness's two-space indent is
     removed). -->

Paths: EX = D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\EXCERPTS-join-picking-1210.md (its own line numbers); POL = D:\AI-project\spiking-neural-data-lake\docs\POLICIES.md; SRC = D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\sources\. [R]: a record says; [I]: my inference. Long sources read by passage.

1. POSITIONS

(a) Row N: KEEP. [R] k sources uniform on [0,N] (EX 539-542). It costs O(k), edits no old row, keeps per-unit input variance independent of N (EX 169), and composes existing units. Dale et al. find quality improves as topology constraints relax, yet cite structured reservoirs helping some tasks (SRC r4-dale-topology-springer.md 808-810, 767; tanh, 400 nodes at most).

(b) The coin: CHANGE. [R] By its docstring it is the join's only edit to old rows (EX 543-546, 560-564); the report and advocate 2 say it does not preserve function (EX 168, 392-394). [I] With an empty retarget list no join can alter an old unit's recurrent input, yet unit N still gains out-edges as later joiners draw it ([R] about 5.5 by N=512, EX 90-91). That is not A3 as judged: A3 waited for plasticity to grow outputs (EX 744), and a static read found none (EX 167). BRSCN adds blocks with no coupling to old ones (SRC r4-brscn-2411.11303.md 175); progressive networks are "immune to forgetting" via lateral connections (SRC r4-progressive-1606.04671-abs.md 73). Simplest change: the default join re-points nothing and the coin becomes a contrast arm. Costs: the pool leaves the ensemble TUNED was selected under (EX 377-379); [I] grown units form no new loops. Which arm reuses better: cannot say.

(c) Weights: KEEP. [R] Retargeted entries keep their weights (EX 528-529); signed sources give s_pre·|u| (EX 542), moving the mean by (w/2)(frac_exc−frac_inh) (EX 102). [I] From the row rule, not the coin: at 8:1 late rows tend to 0.097, above the 0.051 threshold (EX 653), and the predicted outlier k<J> (EX 181-182) to 0.78, above the 0.61 detector (EX 110-111). Pool-wide the mean is about 0.015 at 512, crossing near N=1,500, so the measured points (EX 601) cannot see it.

2. NEVER-FORGET

Changes a saved answer [R]: the coin's re-pointed entries (EX 543-546); retiring the unit's feed column, a separate change to old units' drive (EX 51, 871); a leave restoring sources (EX 970-972).

Guards on paper [R, reviewer-level]: a transaction copy, committed only if the solved predicate and retention bound hold, plus a same-process re-read (EX 974-977, 928-930).

Run [R]: of the join's guards, only the leave reds, on a draft branch (EX 1012-1023). No retention run (EX 453-466, 1059); no join on a live brain (EX 973, 996); tests B3, B5, B6: no outputs recorded.

Deciding measurement: paired twins, coin on versus off, everything else (row N, encoder, feed) identical; saved problems' held-out accuracy re-read after the joins, learning off, against a pre-set margin. Not pre-registered in that form. Nearest [R]: D-86's "zero-init vs A4" retention twin (EX 82-86): it reopens only if B3 reads "trainable" (EX 587-588), [I] the wrong trigger for a join that trains nothing, and is unsized and unrun (EX 96-99, 462-463). The integrator's own test is A4 versus a feed-kept twin (EX 70-73), also unsized; C7 is an unfrozen draft whose arms mix coin, row, encoder and feed (EX 1059, 1076-1081).

3. SCALE

[R] Per join: array passes over N×k, then one Python list cell and one `rng.random()` per sign-matched entry (EX 543-546, 555), about f·N·k draws (f=matched share, 1/2 when born) to select about 2f·k entries. Θ(N·k) per join, Θ(N²·k) to grow ("out of reach", EX 813-816); [I] order 10^12 draws to reach 10^6 units at k=8.

Cheaper: yes in law, not in bytes [I]. Draw the count, then that many cells from an index of matched cells, which only appends because nothing rewrites `w` (EX 282): expected O(k). The Batagelj-Brandes abstract claims only linear-time generators (SRC r4-s2-batagelj-brandes.json 1). C4's bit-identical index (EX 850-853) still draws once per matched entry [I].

Also growing with N [R]: a recompile per join and per replayed row at boot (EX 813-815). [I] The readout, one weight per unit (EX 975-976), and the re-read of every saved problem per join (EX 974-975).

4. DRAWING LAW

[R] The coin is 2/(N+1) on entries whose weight sign equals the joiner's (EX 515-517, 543-546), so P(entry moves to N) = 2f/(N+1); the law's 1/(N+1) needs f=1/2.

Holds at any mix [R]: fan-in k, old rows' weights, Dale sign, row N's uniform sources (EX 528-529, 539-546). Holds for one join from the born pool: the marginal 1/(N+1), all B6 tests (sign +1, EX 691-705).

Does not hold [I]:
- Source and weight sign are dependent from the first join, so advocate 2's induction, which needs coins independent of weights (EX 351-352), does not transfer.
- A row drawn at pool size m is positive with share [128+E(m)]/m (EX 542; E: excitatory joiners so far). With E share e=8/9 (EX 612-617), an E joiner's f = [128+e(N−256)−(256e−128)·ln(N/256)]/N = [128+227.6−99.6×0.693]/512 = 0.56 at 512. Expected take: E joiner 2×0.56×8×512/513 = 8.9; I joiner 7.0; law 7.98. As f tends to e: 2ke=14.2 and 2k(1−e)=1.8.
- A positive entry is at risk only at E joins: it keeps its source from 256 to 512 with probability 2^(−2e)=0.29, a negative one 2^(−2(1−e))=0.86; the law gives 0.5.

5. ANATOMICAL RULE

No. [R] The kernel needs a Part B record ("a record is required", EX 1206-1208) and Part B ended REFUSED (EX 1229-1232). Positions are provisional; the measured-source set is empty and bars the assumed density (EX 1248-1249, 1266-1271). The reservoir "needs no position" (EX 1183) and the join draw has "no layer" (EX 1046-1048). Beta is inert (EX 1317-1319).

6. OBJECTIONS

- It rewires circuits behind saved answers: [R] any law-keeping option leaves half the original entries on grown units by 512 (EX 393-394), and raising neurogenesis after learning induced forgetting in mice (SRC r4-pubmed-akers-2014.txt 17-21). Reply: the transaction refuses any join that breaks a saved problem (EX 974-977), and adult neurogenesis does redistribute synapses (SRC r4-pubmed-adlaf-2017.txt 24-26).
- Θ(N·k) per join. Reply: a sampler defect, fixable before any live join exists (EX 973).
- Its justification, law kept and debt small (EX 60-61), fails at the real mix. Reply [I]: divide by the measured matched share, restoring a take of k; exposure stays sign-dependent.

7. OWNER ONLY

Decision 2. [I] The readout weighs every unit (EX 792, 975-976), so under (a) every row present at a save is protected and the coin has almost nothing to act on. Decision 7 (POL 559-566; EX 1046-1049); it cannot be met today (item 5). Dale versus zero mean if drift harms (EX 405). Whether a join that re-points nothing counts as joining.
