# The web lookup's own test, 2026-12-28

The test that `../web-lookup-ROW-1227.md` asks for in its section 5. It ran once, and it passed. The lookup is off, and turning it on is the owner's own yes.

**Result:** [counted/RESULT.md](counted/RESULT.md). The brain answered 106 of 180 questions, all right, and stayed silent on 74 because a source was missing or unclear.

**What it shows, and no more:** this brain can fetch two facts and its neurons can carry them through a learned rule. One brain, one rule, one sentence form, on pages saved before, and it was told which two facts to look up. A program with the rule did as well. It isn't shown that units hearing both facts were needed.

**Spent:** seed 9680 and the 180 questions. The run is never repeated; another one needs a new text and new questions.

## Files
| File | What it is |
| --- | --- |
| `TEXT.md` | the test's text, as it stood when the run began. A and B signed r4 (68caf68dc526); its section 7 lists what was added since. The two boxes still open there were met before the start: see "The go, on record" in the result |
| `questions.csv`, `lessons.csv` | the 180 questions with their key, the 24 lessons and 96 exam sentences |
| `web_test.py.txt`, `pages.py.txt` | the program, and what makes the altered and the hostile pages |
| `test_web_test.py.txt` | the program's own 58 checks |
| `draw.py.txt`, `lessons.py.txt`, `save_pages.py.txt`, `practice_set.py.txt` | how the questions, the lessons, the saved pages and the practice set were made |
| `pages.csv`, `key-pages.csv` | each saved page's name, sha256, time and address |
| `counted/` | what the counted run wrote |
| `practice/` | the practice results, exploratory |

The scripts end in `.txt` because they are a record, not code of the engine. The reader of the sources is `src/snn_data_lake/sensorimotor/web_lookup.py` (sha256 14bdc3f68cdb).

## Not in this repository
The 520 saved pages are other people's texts, so they stay in the project folder, under `architecture-1226/web-test/`:

| File | sha256 |
| --- | --- |
| `saved-pages.tar` | 30721f1eab9981c92691230daa9c9b5bef3177c65ce79aa95287142c4c1943b7 |
| `counted/records.json` (the looked-up records, with the lines they quote) | fd2cf8000524b60496cce9f6ad9c11acf4e3bd96fcebaf88363d934629673e3b |
| `counted/homes.tar.gz` (the run's brains) | 9d478f732d2586e894a6da8f7d32044d558eb4c75e07e83d43951d3604eabf8e |

## The engine's commit
The counted run used 4e71eabe32f59b61de2cb47bb9ac40a8da64e3f9. Keep that commit in the history: merge, don't squash or rebase. Later code refuses to open the run's saved brains (`G9_CODE_CHANGED`), so read those on that commit.

On 3492d6c97, the commit this folder was added to, the 58 checks pass. One practice brain (seed 9900, spent) gives the same lines there as before. Its line "80 settled" fails, as in every practice, because the practice set has only 116 questions.

## Running the checks
Copy this folder somewhere outside the repository and take `.txt` off the scripts' names. Then, in the copy, on Linux, with the engine's `src` and `tests` on `PYTHONPATH`, a scratch `NORD_HOME` and `SNDL_LIVE_HOME_GUARD=1`:

    python -B -m pytest -c /dev/null test_web_test.py

The checkout must have no uncommitted changes, or four of the checks refuse. They open no connection. `draw.py`, `save_pages.py` and `practice_set.py` do go to the web or to files of the project folder; nothing needs them again. The program hasn't been tried on Windows (it uses `fcntl`).
