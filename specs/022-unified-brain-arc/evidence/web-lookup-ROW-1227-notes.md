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

   So under 3% of the sure answers are wrong (95% confidence), under 6% for one side alone. The signed program is also
   never wrong on set 3 (sure on 100): the new rule closes gaps that made-up records show, at no cost in answers, and
   set 3 does not show that it is more often right. For births this reader's
   sha replaces the signed one. Set 3 is excluded from the test, like sets 1 and 2. Its 157 pages with their sha256,
   the readings and the script are in the project folder, architecture-1226/build-web-record/set3/.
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
