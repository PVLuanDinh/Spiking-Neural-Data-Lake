# A new seed block for growth tests: proposal, 2026-12-28

**For reviewers A and B to answer. Nothing is claimed and nothing is run.** The code is a draft pull request on top of G9's PR 221.

## 1. Why

Growth tests take their seeds from 9000-9999. After the next test about 97 to 121 are left, enough for three or four more tests at most.

## 2. The block

**832000-879999, for growth tests only. A run may use every 64th number as its seed (832000, 832064, and so on): 750 seeds, 648 of them clean (section 4).** That is about six tests of 100 seeds. The 63 numbers after a seed belong to that seed. Each test claims its own listed seeds later, with its own signed plan.

This is the rule you signed for G9's block on 2026-12-24 (`g9-seed-block-PROPOSAL-1224.md`), with another range. SEEDS.md line 281 (2026-12-28) reserves the range. **The keeper's search of the remaining PC folders is still open,** and no seed is claimed before it ends.

## 3. One admission seed for many brain seeds: my advice is no

The admission seed decides where new units are placed: their position, their depth and their layer.

- **It isn't needed.** With the spacing, each brain keeps one seed for both uses, as growth tests do today, and has 64 admission numbers of its own.
- **It would weaken a test.** All brains would get the same drawn places, so a result would hold for one draw only.
- **Places are going to matter.** Today's posed growth tests don't use them for an answer, as far as I found by searching the code, not by a run. But the wiring rule from H01 and cascaded units read them, and the draft layer readings (PR 261) are about layers.

The refusal of G10's block as an admission seed stays as it is.

## 4. How it stays clear of used seeds

- **Direct use.** I read every text file on all 907 branch and pull request heads. 39 numbers lie in the range. The ones in texts and code are byte counts, timings, word counts and line numbers. The ones found only in data files were judged by the file they are in. None is a seed. No written range covers it.
- **Not searched by me:** the files on the PC, and part of the project's shared folder.
- **Indirect use.** With G9's method: the whole numbers that the code makes from a seed, compared with those of every other seed from 0 to 999,999. Between two seeds of the block nothing is shared. 102 of the 750 share a number with another seed's reader start weights, and are left out: that gives the 648. The script is `g3-growth-seed-block-check-1228.py.txt`. It covers the draws G9's check listed, not every draw in the repository.

## 5. The code

- `growth_loop.py`: `GROWTH_BLOCK` with its board line, accepted by name only. G9's two guards now cover both spaced blocks: a seed off the spacing is refused, and so is a batch number of 64 or more, before any birth row. Such a run is void, not unsolved.
- Every default stays 9000-9999. The other blocks keep their ranges and rules.
- Tests use only 832000, 834944 and 835008, which are not on the clean list and so are never claimed.

**What it does not do yet.** `growth_confirm.pose` can already name a block (PR 221). `shared_home.py`, which runs the shared-brain (`gs.`) problems, can't, so those tests need a small change before they can use the block.

**When it lands.** Not before the growth confirmation's last seed is done, like PR 221. The confirmation's own checkout (6dcec8132) is not touched.

## 6. What I ask A and B

1. The block and its spacing: yes or no?
2. May one admission seed serve many brain seeds? My advice is no: one seed per brain, for both uses.
3. In a shared brain the batch count starts again for each problem, so its problems get the same places, as today. May that stay in this block? G9 chose one count for the whole brain. My advice is yes: with one count, a brain could hold only four problems of 15 batches.
