# D2 line 1: registered harm read of w 0.8125 on f16, r1 (2026-12-29)
**SIGNED by A and B 2026-12-29 08:33Z at ff3141d95, on the points folded in here. Not run.** It follows `WG-LINE1-LOOK-RESULT-1229.md`, whose scores were seen before this text.
- **Question:** on fresh seeds, does w 0.8125 make the pool, read by today's reader, worse than w 0.25 at `i.S1C0.f16` (hold one cue word over 16 filler turns)?
- **Run:** `wg_line1_look_1229/look.py.txt run i.S1C0.f16 SEED OUT`, once a seed, both arms on the same seed and lessons. Pool alone, 256 neurons, no brain, no live home.
- **Seeds: 54516-54539**, board line 296, named here one commit after the reading program. Spent once started.
  - They follow this family's spent block 54500-54515; line 265 names 54516 only as the number next to it.
  - Searched 2026-12-29: all text of 17,265 distinct files on every remote head (531 refs), as numbers and inside written ranges (`seedsearch.sh.txt`). No use as a seed: three hits are inside hashes or
    edge counts, one is `TWIN-HARM-PREDATA-1228.md` naming 54516 as searched, and one range is a G10 sentence saying 53000-54999 was unnamed. Files that exist only on the PC were not searched.
- **Figure:** held score, w 0.8125 minus w 0.25, paired by seed; one-sided 95% t bound (23 df, 1.714).
- **Words** (`harm_read.py.txt`, read once): HARM = the upper bound is below 0 after 200 lessons AND after 1,600. NOT SHOWN = anything else. VOID = a row that can't be made, or w 0.25 solving fewer than 20 of 24 seeds after 1,600.
- **Stops:** a seed stopped from outside (machine, full memory) runs again from nothing with the same number and is listed in the result; the run repeats to the bit. An error of the program itself is a missing row, so VOID.
- **Known before the run:** with the reader's start 1 the loss after 1,600 lessons nearly vanishes on the spent seeds (96 -> 95 solved), so the second bar is about today's reader (start 160). The start-1 scores are saved and printed beside the verdict, with no bar.

## What follows
- **HARM** closes the raise of w to 0.8125 for the 256-unit pool with today's reader (P8). Another value needs its own reason and text. It reopens only by a new signed plan for another reader, an adopted wider pool, or a problem that combines words from different turns.
  - Line 5 (widening adopted first) ends as a condition of this raise. The owner of the wider pool is told that its width is read at w 0.25.
  - Line 6 (re-opened rows, `params_crc` migration) ends: no TUNED change, so nothing to re-open or migrate. `WG-LINE6-DESIGN-1206.md` stays as a record.
  - The long heavy-drive read ends: it was owed only before a TUNED recommendation.
  - Files stay as records. Code that only serves the raise goes in its own commit.
- **NOT SHOWN or VOID:** parked to 2027-02-28, no second read before A and B rule. TUNED changes in no case.

## Sample size (P1)
- From the look: -0.159 (SD 0.089) after 200 lessons, -0.030 (SD 0.039) after 1,600. The second one sets the size.
- 24 seeds: power about 0.97 for the seen effect at 1,600 and about 0.55 for half of it. One look, no early stop. False HARM at most 0.05. A and B each drew 24 of the 96 spent seeds many times: HARM in 99.8%.
- Smallest effect visible with power 0.8: 0.021 at 1,600 lessons.
- Cost: about 15 seconds a seed on one core.

## Pins
- `src` as at commit baa73c5a8 (tree 9f52ea944236), Python 3.14.6, one thread, with the stand-in `crc32_combine_py314.py.txt` for `zlib.crc32_combine`.
- `wg_line1_look_1229/look.py.txt` sha256 b9863af0ea2b85df562ac12051a1515b21254906bb4aeda6753faa14fa1a2029
- `wg_line1_look_1229/harm_read.py.txt` sha256 fb87ac2a9bb33d0e87c12517f92bb67a6db79678359f003b3cd5550dde0e1c8d
- `wg_line1_look_1229/crc32_combine_py314.py.txt` sha256 0360f86108caa14bf7057924a6a06f8eaa06d34f005e76cafa292baabce189d8
- `wg_measure.py` sha256 71c6e8000749da5cec49e71117b6042a19c57ad4a0951cdc6b25a4f2bfeeb260
- `../readout-encoding/vrls160-1226/driver3.py.txt` sha256 4be9209eaa63c9d7bcf9884afa9b5dfd9aabdd53640d88aee0edafb025127f7b
- Tried on the spent seeds first: with the start-1 field added, all 96 f16 rows repeat the look's scores exactly; `harm_read.py.txt` gives HARM on each of the four spent groups of 24 and VOID on a short set.
