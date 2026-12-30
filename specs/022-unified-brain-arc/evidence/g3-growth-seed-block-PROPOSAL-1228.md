# A new seed block for growth tests: proposal, 2026-12-28

**Reviewers A and B said yes at 10:16Z, once the keeper's search of the PC finds no seed. It found none (section 4, 16:30Z). Nothing is claimed and nothing is run.** The code is a draft pull request on top of G9's PR 221.

## 1. Why

Growth tests take their seeds from 9000-9999. After the next test about 97 to 121 are left, enough for three or four more tests at most.

## 2. The block

**832000-879999, for growth tests only. A run may use every 64th number as its seed (832000, 832064, and so on): 750 seeds, 648 of them clean (section 4).** That is about six tests of 100 seeds. The 63 numbers after a seed belong to that seed. Each test claims its own listed seeds later, with its own signed plan.

Growth tests are test brains only, **never a living brain**: the stop at batch 64 would stop a living brain from growing. **G10's exam is a user of this block too** (`g10-exam-seeds-DRAFT-1228.md` r2, PR 92). Its share is the last 101 of the 648 clean seeds, 872640 to 879936 as the check script lists them. G3's tests take from the front: 547 seeds, 832064 to 872576. Neither takes from the other's share without a dated line here. G10's exam opens its seeds in order and gives unopened ones back.

**Each plan lists its seeds from the clean list. Before its claim it shows, from the budget the ledger really opens and by the count it uses, that no brain can need 64 batches.** Today it is 15 per problem. It also says how a void problem is counted (it is neither solved nor unsolved), whether later problems of that brain still count, and it lists each void one by name (reviewers E and F).

This is the rule you signed for G9's block on 2026-12-24 (`g9-seed-block-PROPOSAL-1224.md`), with another range. SEEDS.md line 281 (2026-12-28) reserves the range. The keeper's search of the PC found no seed in it (section 4). No seed is claimed yet.

## 3. One admission seed for many brain seeds: no

The admission seed decides where new units are placed: their position, their depth and their layer.

- **It isn't needed.** With the spacing, each brain keeps one seed for both uses, as growth tests do today, and has 64 admission numbers of its own.
- **It would weaken a test.** All brains would get the same drawn places, so a result would hold for one draw only.
- **Places are going to matter.** Today's posed growth tests don't use them for an answer, as far as I found by searching the code, not by a run. But the wiring rule from H01 and cascaded units read them, and the draft layer readings (PR 261) are about layers.

The refusal of G10's block as an admission seed stays as it is.

## 4. How it stays clear of used seeds

- **Direct use.** I read every text file on all 907 branch and pull request heads. 39 numbers lie in the range. The ones in texts and code are byte counts, timings, word counts and line numbers. The ones found only in data files were judged by the file they are in. None is a seed. No written range covers it.
- **The PC.** The keeper searched the text, data and code files of `lanes`, `sndl-d14` and `sndl-gitattr` for every 64th number of the range: 1,439 lines. I judged each by what stands around the number: H01 cell coordinates, memory sizes, token counts and parts of hashes or ids. None is a seed. The list is `g3-mult64-round2-1228.txt` (795de2ca0b40) in the shared folder.
- **Not searched:** on the PC, 167 paths that gave an error (the 12 looked at are locked temporary folders in `lanes\sndl-r1build-1015`), files over 20 MB, `.git` and `graphify-out` folders, and other file types, such as `.npz`. Also part of the project's shared folder. The second search also covers only the 64 step; a first one read all numbers in the range but missed some written without a space between them.
- **Indirect use.** With G9's method: the whole numbers that the code makes from a seed, compared with those of every other seed from 0 to 999,999. Between two seeds of the block nothing is shared. 102 of the 750 share a number with another seed's reader start weights, and are left out: that gives the 648. The script is `g3-growth-seed-block-check-1228.py.txt`. It covers the draws G9's check listed, not every draw in the repository.

## 5. The code

- `growth_loop.py`: `GROWTH_BLOCK` with its board line, accepted by name only. G9's two guards now cover both spaced blocks: a seed off the spacing is refused, and so is a batch number of 64 or more, before any birth row. Such a run is void, not unsolved.
- Every default stays 9000-9999. The other blocks keep their ranges and rules.
- Tests use only 832000, 834944 and 835008, which are not on the clean list and so are never claimed.

**The shared brain.** `shared_home.py`, which runs the shared-brain (`gs.`) problems, learns to name the block in its own pull request on top of this one. There a run past batch 64 ends as void, not as a crash (reviewers E and F).

**When it lands.** Not before the growth confirmation's last seed is done, like PR 221. The confirmation's own checkout (6dcec8132) is not touched.

## 6. What A and B answered (2026-12-28, 10:16Z)

1. **The block and its spacing: yes,** once the keeper's search of the remaining PC folders finds no seed in the range. If it finds one, this text comes back to them.
2. **One admission seed for many brains: no.** One seed per brain, for both uses. Otherwise a result about places would rest on a single draw.
3. **The count starts again for each problem in a shared brain: yes, with a limit.** With one count, a brain could hold only four problems of 15 batches. The price is that batch k of every problem in one brain lies on exactly the same places. G9 chose one count for the whole brain for that reason. So:

**A test in which any answer, wiring or choice reads a unit's place, depth or layer may not use this count.** That holds for wiring by H01's distances, for cascaded units and for the layer readings. Such a test uses one count for the whole brain (at most four problems of 15 batches), or it waits for places drawn from a text that holds the seed, the problem and the batch, as the start weights are now. That text key would also end the need for the spacing. It is not built now, because it changes every placed unit. Owner: thread "Build the G3 growth runners", with the first test that reads places, or by 2027-02-28.
