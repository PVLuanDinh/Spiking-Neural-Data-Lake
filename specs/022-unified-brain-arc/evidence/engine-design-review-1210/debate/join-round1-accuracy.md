<!-- Debate round 1 on join-connection-picking-research-1210.md (draft r1, commit 365e49078). Reviewer: accuracy critic
     (egm codebase-details, read-only). It was given the note, the evidence pack (EXCERPTS-join-picking-1210.md), the
     replica file, docs/POLICIES.md, SOURCES.md round 4 with the saved pages, and section 5 of the design draft. It was
     told that a script had already matched every quoted passage word for word, and to check meaning. A blocker was
     defined as (a) a claim the cited record, code or arithmetic contradicts, (b) a recommendation that would break a
     stated project rule, or (c) a missing consideration that would change one of R1 to R6. Returned 2026-12-10 about
     4:55 PM CST. Saved verbatim below; nothing edited (the harness's two-space indent is removed). -->

BLOCKERS 5, NOTES 7

Files; bare line numbers refer to NOTE.
NOTE = D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\join-connection-picking-research-1210.md
EXC = D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\EXCERPTS-join-picking-1210.md
REP = D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\join-law-replica-1210.md
DES = D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\engine-design-2026-12-10.md
REV = D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\engine-design-review-2026-12-10.md
S30 = D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\sources\r4-brscn-2411.11303.md
S37 = D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\sources\r4-dale-topology-springer.md
POL = D:\AI-project\spiking-neural-data-lake\docs\POLICIES.md

1. BLOCKER (c). Section 9, R2(a) l.443-445, R5 l.453-457. Evidence: EXC l.71-73, A1's test is "measured per join on already-solved problems"; EXC l.1085-1099, the contrast reads only problem A (grown-for) and B (taught after). R2(a) treats the two as one comparison, so the gate can pass with never-forget on other saved problems unmeasured. R5's arm isolates re-pointing on the grown-for problem only. Fix: one extra read, no new arm: an earlier saved problem Z, re-read in FEED and JOIN right after the joins. FEED leaves Z's turns untouched (EXC l.1067-1068), so JOIN minus FEED on Z is the re-pointing cost alone. Optional: a JOIN arm with no re-points attributes the coin's share.

2. BLOCKER (a). Decision 7 (sections 0, 1, 4, R1): l.43, l.63-64, l.168-169, l.434-441. Evidence: DES l.170, l.326, "Must decision C's wiring rules hold in the first slice (decision 7)?"; REV l.307-309, "a waiver for the slice only". The note files a different question under that number and a [LUAN] tag: whether the rule binds inside the reservoir at all. R1's trigger waits for an answer the recorded question cannot give, and reverses the default: as recorded, plain units are the waiver. Fix: quote decision 7 as written, pose the scope question separately as new, and reword R1: a live uniform row needs Luan's waiver.

3. BLOCKER (a). Decision 2 (sections 0, 5.3, 5.4): l.44-46, l.219-221, l.242-243. Evidence: DES l.173, option (a) bars "feeding, sleep plasticity and pruning" from the units saved answers read; EXC l.273-274, one feed entry per pool unit; EXC l.835-836, every unit feeds before it joins. The note says (a) "leaves feed-only or the no-outputs form". As worded, (a) bars the feed first: feed-only outright, and the feeding that precedes every join. Those survive only if "disturbed" is read per turn (EXC l.1067-1068), a reading the note uses without stating. Fix: state the reading; say what (a) bars as worded; the choice is Luan's.

4. BLOCKER (c). Section 9 R4 l.451-452, R2(b) l.445; section 0 l.49-50; D4 l.313-314. Evidence: EXC l.559-561, live join and rebuild are one path, "and neither draws"; EXC l.53-54, the journal row stores the re-pointed list; EXC l.847, the scale work is owed "not before the first build"; the note's own l.310-312. A later sampler swap invalidates no stored join, so "cheapest to adopt before any live join exists" and R2(b) do not follow. What must precede the contrast is D2's rate question, which changes the law being measured. Fix: split R4: the rate question before the contrast freezes; the sampler on the scale clause's timing, as a replacement (POL l.214) gated on B6's law test.

5. BLOCKER (a), small; moves no number. Section 6, l.247-248, and REP l.13-15, against REP l.122, 139, 142, 145, 148, 151, 156: seven of the sixty printed comparisons (|mean weight| where the law is about 0) sit at 3 to 6 standard errors. Fix: "53 of 60 within 2.4; the other seven are the absolute-value floor".

6. NOTE (5.1, l.180-188). Properties 2 and 3 conflict by themselves: an output into a unit is a change to its input. Missed: (i) outputs into same-sleep peers that no saved answer reads yet: source 30's block form (S30 l.175), which has no row in 5.2; (ii) property 2 read per turn, for example reading a saved problem with later joiners masked, from the prior sources each join row already stores (EXC l.970-972, l.1022-1023). A new mechanism, not proposed. Fix: "cannot hold in one static table".

7. NOTE (section 9 R2, section 5.4). R2's fallback (l.446-447) follows A1 and skips the later EXC l.983-985 and l.1106-1107: a failed contrast means not wired live and seam deletion proposed. Section 5.4 reason 1 (l.229-232): A3 was rejected for edges that stay zero, yet EXC l.90-91 gives a coin-less joiner about 5.5 real output edges by 512.

8. NOTE (authority; sections 3, 6, 9, 10). l.110: "grows THIS pool" is the handoff's sentence (EXC l.791); Luan's own words are "I approve all as recommended" (EXC l.781), and DES l.326 still lists pool growth as Luan's. l.123: the 21:03Z owner quote has no cite label and is in no file I found under specs/022 or docs. l.449-450, l.466-467: "the records reserve" the Dale choice rests on advocate 2 (EXC l.405); the accepted D-89 says "never a reason to drop Dale's sign" (EXC l.106-107). l.267-268: "one property" overstates; A1 gives three reasons (EXC l.60-63).

9. NOTE (D2 point 1, l.274-278; my derivation, unreviewed). The 0.5 baseline is the unsigned draw. A fresh draw that respects Amendment 1's signs gives 0.64 for positive and 0.18 for negative entries at 512, against the coin's 0.71 and 0.14. Most of point 1 is the sign rule plus the mix; point 2 is the coin's own. D2's verdict stands. A project check exists: B6's test at a later join under _col_sign (predicted 10.5 against 8.0 at 1,024, outside its 1.41 tolerance).

10. NOTE (headlines; sections 0, 8). l.20-21: a project-wide negative tagged [RECORD] rests on four records, with three threads unread (l.479); write "no record read". l.38: the eigenvalue crossing rests on 0.624 against 0.612. l.47-50: "needs" is not shown: D3 compares nothing with the guard's re-read of every saved problem (l.208-209). l.410: "tested", but T2 "stays NOT RUN" (EXC l.1346-1347).

11. NOTE (sources; sections 5.4, 7, 9). l.363, l.226: "growing reservoirs" and "every" are one paper, which refits the readout on all data after each addition (S30 l.117-119), so it never holds a saved readout. l.390-394 is accurate but selective: S37 l.713 (fully connected highest at equal size), l.767 (two cited studies where small-world or scale-free topologies helped). R1's "nothing read today favours" (l.433-434) needs that qualifier.

12. NOTE (missing; sections 5.2, 6, 9). Leaves (EXC l.970-973) enter no number in section 6, and D4's precondition (l.306-307) cites only B2. The transaction (EXC l.974-975) makes the effective rule "a coin draw kept if the guard passes"; join_stream is keyed by n (EXC l.496-500), so a refused unit retrying at a larger N draws anew. Add to R6: are refused joins retried, and are refusals reported per size? A rising rate is a cap in effect (EXC l.57). l.200-201 holds for reset reads; keep-state against reset is an open read (DES l.348).

Verified:
- Replica against B2 (EXC l.535-546, REP l.58-63): same law. Row first over randrange(N+1) with self; sign forced by a signed source; coin 2/(N+1) over existing rows only; weight kept. Differences: own 32-bit stream, power-iteration eigenvalue, no leave, no transaction. None moves a section 6 number.
- D1: positive born share at 512 is (255 x 256)/(511 x 512) / 0.8600 = 0.2901.
- D5: mean line crossed at about 1,478 units; newest row 0.125 x 200/512 = 0.0488; all entries 0.0151.
- D3: the sum of 4n from 256 to 10^6 is 2.0 x 10^12.
- D2: positive share 0.560, 0.657, 0.797 (limit 8/9); joiner out-degrees 9.0 and 7.0 at 512 (limits 14.2 and 1.8). Confirmed.
- Sources 30 (S30 l.95-97, l.149-151, l.175, l.290-298), 31 to 35 and 38 say what the note attributes.

Not checked: the eigenvalue columns beyond my own three-population mean-field (0.49, 0.60, 0.67 at 1,024, 2,048, 4,096; replica 0.50, 0.62, 0.69), which cannot place the 2,048 crossing; whether any gate redraws from a journaled seed; whether a leave changes pool.w; entry 13 beyond its abstract; S30 past l.301 (searched, not read).
