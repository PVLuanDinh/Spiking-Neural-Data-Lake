# G5 D2 PD-P2 (planted, chat-channel neuter red): RESULT, 2026-12-15

**PD-P2 = MET (8 of 8 seeds).** Seeds 11464-11471 are now SPENT; they are never re-run or reused.

## Run identity

- Rules: amendment D2-PD-P2 in `g5-readout-variants.md`.
- Code: `g5_part_d2.py` at 6b722b36 (`code_sha256` 3187814c...3814, which equals the pin). The tree was clean.
- Where it ran: Luan's PC, win32, Python 3.15.3 free-threaded.
- When: 2026-12-15 00:27:33-00:27:51Z, about 18 s for 8 seeds.
- Go: the coordinator's relay of Luan's 2026-12-14 20:26Z fast-track, under the Dec 11 09:31Z rule. Board: SEEDS.md line 156.
- Live lake: untouched. The before and after snapshot digests are equal (405e80e1...).
- Files in this folder are byte-exact copies of the PC output. Git line-ending conversion is turned off here.
  - `g5-pd-p2.json` is the raw CRLF file, sha256 6c8dfa1b...07e2. With CR removed it hashes to a867c63b...5dc8, which equals the printed sha.
  - `g5-pd-p2.json.seeds.jsonl` is the per-seed log.
  - `g5-pd-p2.log` is the console output, UTF-16.

## Per seed (`met_rule`, P2.3)

Every seed was MET:
- before teaching, the answer was the baseline;
- INTACT gave the planted target, GREET;
- NEUTER, ZERO and LATE each gave that seed's baseline.

| seed | baseline | episodes taught | posed re-attempt INTACT / NEUTER (reported) |
|---|---|---|---|
| 11464 | MEMORY | 1 | 0.50 / 0.50 |
| 11465 | SAFETY | 3 | 0.50 / 0.50 |
| 11466 | EXPLORE | 1 | 0.00 / 0.00 |
| 11467 | ARM | 2 | 0.25 / 0.25 |
| 11468 | CONSCIOUS | 1 | 0.00 / 0.00 |
| 11469 | SAFETY | 1 | 0.00 / 0.00 |
| 11470 | CONSCIOUS | 1 | 0.50 / 0.50 |
| 11471 | GOAL | 1 | 0.50 / 0.50 |

## What this shows, and what it does not (P2.4)

**What it shows:** on a CONSTRUCTED population, this instrument's chat channel sees a learned return. The return flips
the next chat answer to its planted target, and the answer goes back to the baseline under each neuter.

**What it does not show:**
- It credits nothing to connection 6 or to PD-R4.
- The posed re-attempt was equal under INTACT and NEUTER on every seed. That is expected, because the posed channel
  has no positive control yet (design section 5 item 2). It is reported, not read.
- The time-shuffle red and the posed-channel control are separate blocks, 11488-11495 and 11526-11533.
- The run is win32-only. The cloud fixture seeds are not compared with it.
- AMD-5's instrument limit applies: the posed reader is the incumbent R.
