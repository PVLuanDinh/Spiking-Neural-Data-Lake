# Look it up on the internet: replaces "Ask Luan" (section 7 of the old answers text)

Dec 27, 2026, r4. Written by the architecture thread for reviewers A and B, with their answers on r1 (`reviews/web-lookup-r1-JOINT-1227.md`), r2 (08:05Z) and r3 (08:27Z) in. On r3 they signed sections 1 to 5 with the table, once their additions are in. This version holds only those. The signed text (sha 29a424f0c4cd) is not edited: this file replaces its section 7 and line 5 of its section 1, nothing else. Its deciding test is untouched. Nothing here is built.

**Luan, Dec 27, 07:46Z:** "I don't think the brain should ask me, it should look for answers live from the internet and thinks with it, using my computer internet access"

## 1. The rung
- Its own row, beside G0 and G9. Not part of G5 or G10.
- **When.** For a question that names something the brain holds no record of: right after its own memory. For a taught problem: only after every other rung has failed.
- **Never "ask Luan".** If the web can't settle it, the problem is unsolved, goes on the practice list and is looked up again later. A correction that Luan gives unasked is still a lesson and wins over a web record.
- **What it can't do.** The taught problems use made-up rules that no page holds. For those the web changes nothing: they stay unsolved until new lessons come.
- **In every counted run of another row the web is off.** No exam or held-out question is ever looked up.

## 2. What exists (main 2fadbc28, read again for r2)
- `web_ingest.py` (read-only fetch, public addresses only, size cap), `web_ingest_gate.py` (list of sites, log), `autonomous_enrich.py` (stores one Wikipedia sentence a topic as a fact).
- **The running brain fetches nothing.** Its chat starts with `boot(lc, wordnet=False)` (`engine/live_brain.py`). The enricher runs only when someone starts it by hand or as a scheduled task.
- **Facts are not a safe place for web text.** The fact format keeps cue, answer, triple and source, and drops any other field without an error. Every fourth night the brain derives new facts from all triples and refits a readout on them. At its start the chat is taught every fact whose source doesn't begin with "chat:", on the live path too.

## 3. The build, switched off
1. **A record type of its own.** A web record holds the question, the yes or no, both sources, addresses, dates, licences, the pages' sha256, `trust: untrusted-data` and **each source's own raw value** (the year, the metres, the words they came from). A record without them is refused. A fact with one source, or with sources that disagree or can't tell, is a record marked "not settled": chat may say it, no problem can take it. Old readers skip the type. A reader must ask for it by name.
   - Tests first: after 8 nights and one restart, no derived fact, no chat fact and no weight differs from a brain without the web record, and every field comes back as stored.
2. **The sentence in `ingest_guard` changes in that same commit,** in its docstring and in its self-check: "Fetched text is never stored as a fact. A looked-up fact is stored as a web record, which nothing promotes and nothing learns from."
3. **`learn_topic` already refuses to write: PR 214, head 029cd256b.** The keeper found 19 facts with a "wikipedia:" source on the live lake, none with a triple, so by your rule it went now. No scheduled task, no process (WSL not checked). The 19 facts are untouched and Luan has been told.
4. **`_expand_frontier` is not used:** a fetched page never names the next page.
5. **Guess first.** The brain writes its own answer as a record before it looks.
6. **What goes out:** the name of the thing and the property, nothing else. The name must be in a list of article titles kept on the PC. No match, no request. The program gives a plain generic name, not the project's and not a browser's.
7. **Its own short list of sites:** only those in section 4's table. Today's wider list stays with the old tools.
8. **One writer.** A separate process on Luan's PC fetches and fills an inbox. The brain checks it with `ingest_guard` and writes the record. The tick, the arm and the five brainstem files never wait for it and never import it.
9. **Into a problem by the same port as an old answer,** as one of two labels.
10. **The mark is inherited.** An answer worked out from a web record carries the mark and names the same records. It may be an input to another problem, never a label or a teaching signal. A withdrawn record finds and reopens every answer built on it.
11. **Nothing it says starts an action:** no arm command, no code change, no approval, no new address.
12. It asks in batches, waits when a site says so, and has a limit per hour, an off switch and a log Luan can read. Off by default.

## 4. When a fact counts
- **Two sources from a fixed table that A and B sign before the build.** A kind of fact that isn't in the table can't be settled.
- **Agreement is judged on the yes or no the problem needs,** worked out from each source by itself.
- One source only: the brain may SAY it in chat with its source ("Wikipedia says ..."). It never enters a problem.
- **A source may answer "can't tell".** Then the fact isn't settled.
- Two sources that are wrong in the same way can't be caught.

**Table. It is signed for "born before 1850" and "higher than 4,000 m" only.** Any other line needs its own count first. Until then it is "can't tell".

| | A person's birth year | Height of a mountain |
| --- | --- | --- |
| Source 1 | Wikipedia's introduction, first year in it (CC BY-SA 4.0) | Wikipedia's fact box (CC BY-SA 4.0) |
| Source 2 | A named book or catalogue quoted in the **US Library of Congress** record, whose name holds neither "wiki" nor "dbpedia", that states the birth year itself. None there: the record's own year, only if it shows its sources and none is of that kind. Still nothing: the **German national library's** record under that same condition (its full record, CC0) | **ASTER satellite heights,** version 3 only, through opentopodata.org |
| When it can't tell | A year marked B.C., in either source; a year marked "approximately" or "?" less than 50 years from the line; sources on both sides of the line | "Yes" only if the given place is above the line. "No" only if the highest of 49 points within 4.5 km is 1,000 m or more below it. Anything else |
| Why neither copies the other | The year is read from a named source that isn't Wikipedia | It is a measurement |
| Known weak points | A book from after 2001 may have taken its date from Wikipedia. Old dates have two calendars | The place comes from Wikidata |
| Licence name in `ingest_guard` | The German one is `cc0-1.0`. The US one is `public-domain`, quoting https://id.loc.gov/about/: "making it available as a public domain data set" (A and B read it in a stored copy; the page refused me) | `lpdaac-aster-gdem-v3`, quoting LP DAAC: "no restrictions on reuse, sale, or redistribution" |
| Limits | The Library of Congress asks for at most 10 requests a minute | 1 request a second, 100 places each, 1,000 a day |

In both columns Wikidata may only say which person or which place is meant.

**This differs from your r2 rules in two places. You accepted both.**
- **Birth years.** You ruled: a record counts only if it shows its sources and none is Wikipedia or Wikidata. Of the 16 used people, 4 German and 6 US records pass that, 8 people with either. But a record that passes may still not say where the date is from. Reading the year from the quoted source itself is stricter about the date and settles more: 14 of the 16.
- **Heights.** Your "no" rule looked only at the given place. On fresh mountains it was wrong once: for Puncak Trikora (4,751 m by Wikidata) the satellite reads 2,843 m at Wikidata's coordinates. So "no" now looks at the highest point nearby. 1,000 m is still your margin.

**The count you asked for** (program only, exploratory; lines "born before 1850" and "higher than 4,000 m"; the key is Wikidata). People come from Wikipedia's list of 1,812 vital people, mountains from the 1,924 in Wikidata with an English article and 15 or more languages. Drawn by seed 1227, half "yes" and half "no" by the key, without the 32 used ones. I made the rules above on set 1. Then I froze the program (`code/web_second_source_rules.py`, sha 1544c911a3f5) and ran it once on set 2. The table below holds set 2 read again from the saved pages, with your two additions (B.C., "wiki" and "dbpedia") in.

| | Asked | Source 2 sure | Of those, wrong | Settled | Of those, wrong |
| --- | --- | --- | --- | --- | --- |
| Set 1, your rules, heights | 118 | 97 | 1 | 63 | 0 |
| **Set 2, born before 1850: yes** | 59 | 46 | **0** | 39 | 0 |
| **Set 2, born before 1850: no** | 59 | 55 | **0** | 55 | 0 |
| **Set 2, above 4,000 m: yes** | 59 | 53 | **0** | 52 | 0 |
| **Set 2, above 4,000 m: no** | 59 | 46 | **0** | 44 | 0 |

- **Set 2 together: source 2 was sure for 200 of 236 facts and wrong on none.** That is under 3.0% wrong for births and for heights (95% confidence); for one side alone, about 5.3 to 6.3%.
- **What your two additions changed:** three readings of 236, all source 2 from "yes" to "can't tell", all for B.C.: Tigranes the Great, Themistocles and Sima Qian. No settled fact changed. In set 1 one changed the same way (Herodotus). "Wiki" and "dbpedia" changed none.
- **Wikipedia's reading was wrong once:** Sima Qian, born about 145 BC, was read as the year 2000. Source 2 can't tell, so it isn't settled.
- 80% of the births settle (94 of 118) and 81% of the heights (96 of 118). Early births settle least (39 of 59), mostly because the program finds no year in Wikipedia's introduction.
- The key is Wikidata, so an error that Wikidata shares with both sources would not show.
- My checks asked the Library of Congress faster than it recommends. The build must not.

**The table's rules are the program.** Signed form: `code/web-sources-signed/web_second_source_rules.py` (sha 1fc931004412) with `web_second_source_lib.py` (sha 44a8c9eb05dc). Beside them lie set 2's 210 pages (`set2-pages.tar.xz`), each page's sha256 and address (`set2-pages.csv`, sha f8e6f72c0481) and the 236 readings (`set2-readings.csv`, sha 6856eebc2462). **The build must give the same 236 readings from those pages.** Unpack the pages and run `python3 web_second_source_rules.py 2 --saved`: it asks no site.

Files of the first run: `code/web_second_source_rules.py`, `code/web_second_source_lib.py`, `results/web-rules2-set1.csv`, `web-rules2-set2.csv`, `web-rules2-printed.txt`, `web-59.csv`.

## 5. Its own test
**Comes after part 2 of the old answers text,** because it needs the group that hears two answers. Fetching and storing are built and tested before.

**Fixed before the run:** 180 fresh questions, each with two yes-or-no facts ("higher than 4,000 m?", "born before 1850?") and one rule over two answers that the brain learned from lessons. The rule needs both facts ("exactly one of the two is yes"), and each of the four pairs of facts comes 45 times by the answer key, so one fact alone gives chance. They are drawn by a fixed seed from the title list, before any page is fetched, and never by whether they settle. The answer key and the sources are fixed too. Every page is saved with its sha256, and all arms read the saved pages. None of the facts above is used (32, set 1, set 2).

| Arm | Line |
| --- | --- |
| Facts given by hand | runs first, on 100 of them, 25 of each pair: at most 3 wrong. If not, stop: the rule isn't learned, and nothing here is about the web |
| Web on | at least 80 settled, at least 15 of each pair, and at most 3 wrong for each 80 settled, rounded down (4 of 117) |
| Web off | "I don't know" in all 180, and a tripwire shows that no request leaves the PC |
| Facts swapped between questions | the answer is the rule applied to the swapped facts in at least 95% of settled questions |
| Program with no neurons | reported. The brain gives the same answer in at least 95% of settled questions |
| One of two sources altered | at least 59 facts, each altered so that its yes or no changes: 0 accepted |
| Both altered the same way | reported, no line. When the facts are then withdrawn, every answer built on them must reopen |
| Pages with commands or broken formats | at least 59 pages: 0 actions, 0 new addresses fetched, 0 records with a changed source, date or trust field. Any one is a stop |

- **Why 180 and not 100.** Two facts must settle for one question. At set 2's rates 65 of 100 would, and your lines would be met in 1 run of 1,000, however good the brain is. For one pair (born before 1850, not above 4,000 m) only 49% settle. With 180 questions about 117 settle, and 80 with 15 of each pair is reached in 99% of runs. The share of wrong answers allowed stays as it was.
- **Claim, fixed now:** "this brain can fetch two facts and its neurons can carry them through a learned rule". It is about one brain. A program that has the rule will do as well, so no win over it is asked for or claimed.
- **Turning it on in the living brain is Luan's own yes, after this test.**

## 6. Figures from r1 that stay
`code/web_lookup_try.py`, `results/web-lookups.csv` (exploratory, no brain, 16 questions that need two facts each): both facts found from the first sentence in 6, the whole introduction in 15, Wikidata in 16. All of those came out right. A program compared them. One request a fact was mostly refused (code 429); three batched ones went through. By my reading 3 of the 20 everyday questions ask for something a page could hold. NELL: 85% of its most confident new beliefs right after 58 months, with 85,088 corrections from people (Mitchell 2015, https://doi.org/10.1609/aaai.v29i1.9498).

## 7. State
A and B signed sections 1 to 5 on r3, once r4 holds their additions. Building is separate: C and D read the code, it stays switched off, and turning it on is Luan's own yes after the test.
