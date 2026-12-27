# Dated notes to the web lookup row (web-lookup-ROW-1227.md, r4, sha256 17f22d03a741...)

The signed text beside this file is never edited. What A and B decided after signing it stands here.

**2026-12-27, the readers (`sensorimotor/web_lookup.py`) and the record (`sensorimotor/web_records.py`)**

1. **How the US record gives a birth year (A and B, joint).** The signed program (1fc931004412) took any year
   from a quoted source, so also reigns, jobs, marriages, pages and Islamic years: "(Senator, 1881-1885)" alone
   was a sure "no" for someone born in 1835, and "(b. 1310 H.)", which is 1892, a sure "yes" (B's list). Now:
   - A quoted year counts only if it equals the birth year in the record's own heading (100 $d).
   - With no birth year in the heading, only "b." or "born" counts, never a bare span.
   - A year followed by H., A.H. or Q. never counts.
   - A "b." or "born" year on the other side of 1850 than the heading gives "can't tell". A bare span doesn't.
   - A doubt mark in the heading or at the quoted year makes it doubtful.
   - The B.C. rule, the wiki rule, the record's own year and the German record stay as signed.

   The builder read four things into it, each only towards "can't tell": a year after "d.", "active", "jin shi" or
   the like at the start of a heading is no birth year; "1849 or 1850" and "1849/1850" are doubtful; a span after
   "born in Paris, studied there" is still a span; if no quoted year counts, the heading alone counts under the
   signed condition (sources shown, none a wiki). A found one more: "186-?-1930" in an older heading is a
   decade, the 1860s, and no birth year; the signed program read it as the year 186. A and B: yes.

   On the 236 facts: source 2 sure for 100 of 118 births, 0 wrong. Three readings differ from the signed program:
   Queen Victoria is now "yes"; Constantine and Kumarajiva are now "can't tell", also after their German records.
   The rule was made after looking at these facts, so they can't confirm it.

   **Its own count, set 3: PASSED (2026-12-27, 10:09 UTC).** 118 new births from the same list and draw (draw(3) of
   the signed program, none used before), read once with the frozen reader, sha256 b0ba4d547484... B's bar, fixed
   before the reading: source 2 wrong on none of the births where it is sure.

   | | births | source 2 sure | wrong | settled | wrong |
   |---|---|---|---|---|---|
   | before 1850 | 59 | 50 | 0 | 48 | 0 |
   | 1850 or later | 59 | 51 | 0 | 51 | 0 |

   So under 3% of the sure answers are wrong (95% confidence), under 6% for one side alone. The signed program is
   also never wrong on set 3 (sure on 100): the new rule closes gaps that made-up records show, at no cost in
   answers, and set 3 does not show that it is more often right. Its "other side" rule stopped three records there:
   Jacques-Louis David (1748), where the US record also quotes a namesake "born August 30, 1978", and Khomeini
   ("b. 1279") and Mosaddegh ("b. 1261"), Iranian solar years with no H. beside them. A and B each ran the reading
   again from the saved pages with no network: the same file, byte for byte. Set 3 is excluded from the test, like
   sets 1 and 2. Its 157 pages with their sha256, the readings and the scripts are in the project folder,
   architecture-1226/build-web-record/set3/.

   **Narrowed after set 3 (found by A, C and D, words by A and B, same day).** Only where the heading has no birth year:
   - Between "b." or "born" and the year stand only names, a month, a day and small words (in, on, at, of, near, the,
     about, around, approximately, ca.). So "b. not known, d. 972", "born in Agra A.H. 1135" and "moved to London in
     1881" no longer count. Set 3 had the first two as a sure "yes", right only by luck.
   - A year followed by "Hijri", "Shamsi", "S.H.", "Sh.", "(H)" or another year in brackets, "1310 [1931 or 1932]", does
     not count.
   - The wider reading still stops an answer: any year after "b." or "born" on the other side of 1850 gives "can't
     tell". So the US reading can only lose sure answers against the frozen reader. On 220,500 made-up records it
     gave none that the frozen reader does not give, and lost 41,265.
   - With a birth year in the heading nothing changes. The narrow words would drop the doubtful year in heading
     "1849-1903" with "b. in York, moved ca. 1849", and the heading alone would then decide.

   The reader is now sha256 14bdc3f68cdb... Set 3's own count was made with b0ba4d547484; the new reader was then
   read on the same pages, which is a repeat and not a fresh count. Because it can only lose US answers, A and B
   asked for no new set. Sets 2 and 3 again from the saved pages, all
   236 births: 0 wrong; set 2 sure on 100 and settled on 95 as before, set 3 sure on 100 (was 101) and settled on 99
   as before. Changed: Sviatoslav I, "yes" to "can't tell". Mir Taqi Mir, the US "yes" to "can't tell", then "yes"
   from the German record (1722), which is now asked: a fact as a whole can still become settled that way. For Prince
   and Mulla Sadra one quoted note no longer counts, and the reading stays.

   Known weak points: "b. 1279", "b. York, Senator 1881" and "b. Boston, Harvard, 1881" read as that birth year
   where the heading has none; they can't be told from "b. Boston, Massachusetts, 1881" by their form. So do
   "b. 1310, H.", "b. H. 1310", "b. 1780 Saka", "b. 1849, or 1851" and "his wife was born 1861" (C's list).
   Wikipedia's reader takes the introduction's first year, so "(died 3 May 1903)" reads as 1903. A wrong fact
   settles only when both sources land on the same wrong side.

   A and B: yes to 14bdc3f68cdb as the birth reader in place of the signed program. C and D: confirmed.
2. Source 2's doubtful years. "b. 1839?", "b. 1839 (?)", and "ca." or "?" in the German record count only 50
   years or more from the line, as the signed text says; the signed program missed these forms. A doubtful year
   near the line is left out, so it does not block a sure year from another source. Beside Wikipedia's year a
   "c." or "?" is not read. A and B: yes.
3. If the US record gives no sure answer, also when its sources stand on both sides of the line, the German
   record is asked. Only a B.C. year stops it. A and B: yes.
4. A record keeps every second source that was asked, in the signed order, each with its own words. The last one
   decides. A German source with no US one before it means that Wikidata holds no US library number for this
   person. A and B: yes.
5. A number of more than 12 characters in a fact box is no height. A and B: no objection.

**2026-12-27, the fetching process and its inbox (`sensorimotor/web_fetch.py`, `sensorimotor/web_inbox.py`)**

Built from section 3 of the signed text. Off, and nothing calls either side.

- The brain's side (`web_inbox`) writes its own answer into the lake (schema `web-guess.v1`, the web tag),
  then puts name and line into `<home>/web/outbox`. The fetching process answers into `<home>/web/inbox`
  and never opens the lake. The brain makes each record again from what its sources say, under the name and
  the line it asked for, and is the only writer.
- Off switch: the file `<home>/web/ON`. It isn't there unless somebody makes it, so a scratch home is off.
- Name list: every article title of the English Wikipedia, from Wikipedia's own file (19,399,828 titles on
  2026-12-27, 427 MB on disk). Checked by the brain's side and again where the name would leave the PC.
- Limits: 120 pages an hour, counted from the log; 8 MB a page; ten names a request; ten pages a minute to
  the Library of Congress, and ten a minute to Wikipedia and Wikidata together. The last is Wikimedia's own
  limit for a client that gives no contact data (mediawiki.org, Wikimedia APIs/Rate limits, read
  2026-12-27). The signed text wants a plain name that isn't the project's, so this limit is ours.
- "No answer" and "couldn't ask" are kept apart. A busy or refusing site, an offline PC, a login page, a page
  that was cut short or an error that came as "200 OK" ends the round: the questions wait, and the next
  round comes after 10 minutes, then 20, up to 2 hours, one name at a time and in random order. Only a page
  over the size limit, a request the site calls wrong, a whole page the readers can't read, or a day of
  waiting closes a question without an answer. The first live try had closed two questions because Wikidata
  was busy, and C and D found the other ways.
- A page cut short is never read (C and D): cutting the 231 saved US records at 39 places each had turned
  "can't tell" into a sure answer in 26 cases (C). `web_ingest.fetch_bytes` now refuses a body shorter than it was announced,
  for all its callers, and a library page must end in `</record>`.
- While the lake takes no writes, no question goes out and no answer is taken in.
- Known: a redirect to another listed site is a page that isn't counted or logged. The two libraries
  redirected in no try; the other three were not looked at for it.
- `web_ingest.fetch_bytes` got a `user_agent`, and its size limit raises `TooLong`, still a ValueError.

**Fourth slice, 2026-12-27: into a problem (`web_think.py`, composite form `pairs.v1`).** Its text is
`two-answers-group-DESIGN-1227.md` beside this file. A and B agreed to r1 with ten terms, and they are in it.
D's read of the code added two rules after r3: a brain that closed its learning latch (`_r2_fault`) gives no answer,
keeps none and asks nothing; and every unit of the form is switched on (an 18th way to break it).
C's read added three. A question whose only record was withdrawn is one that was looked up (section 2b), so it isn't
asked again by itself; before, the same page could bring the same wrong answer back. A correction whose name no record
and no listed article has, letter for letter, is refused; before, it closed nothing and said nothing. The threshold is
a written number, because another math library may round `exp` differently and refuse a saved group.
For growth (C): the admission door marks new units as allowed to vote, and this form refuses that. It must be handled
before units of this form are born through the door.
