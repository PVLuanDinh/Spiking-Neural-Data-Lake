# Freshness sweep of the evidence pack (2026-12-10, run at 19:10 CST)

What it is: a read-only script that takes every excerpt source named in `pack/EXCERPTS-*.md` (a path and the commit
it was copied at) and every whole-file copy in `pack/`, and looks for a newer, different version of the same path on
the remote: on `origin/main`, on every pull request head and on every branch head. It is this thread's instrument,
not project code. It runs no test and builds no brain.

Why: twice on 2026-12-10 this thread quoted a copy that was older than its owner's record (plan row G3's "waits for
the owner" beside an answer of 10-29, and a snapshot of the join design from a third branch). A check that only asks
"does the quote match my copy" cannot see that.

How to read the output. `current`: no head holds a newer, different version of that path. `STALE`: at least one head
does; up to four are listed, newest first, with the size of the difference. A whole-file copy is compared with every
version of the file of the same name.

**What it cannot see.**

1. A new file. A result written to a new file name is not a newer version of any path excerpted here. The join
   thread's dose read was found by reading that pull request's commit list, not by this script.
2. A record outside git: the project library, the board, a chat message, a file on a machine.
3. Whether a newer version changes the meaning of the lines that were quoted. Each STALE row was read by hand; what
   was found is in `EXCERPTS-sweep-1210.md` and in `debate/d2-round2-fold.md`.
4. Seven whole-file copies were not found by name on `main` or on any pull request head (`no-source`), because the
   name search covered those heads only. They were checked by hand at 19:24 with `git log --all` on each file name.
   Five exist in git only as this folder's own copies: three reviewer sign-offs that came from the project library
   (A-sign-filtered-guard-counted-1210, A-sign-pool-births-counted-1209, REVIEWER-B-UNIT-SOURCE-COUNTED-1208), and two
   research notes that equal the local files under `research/` byte for byte. Two have a newer version on the branch
   `claude/land-g3-main-1210`: `g3-filtered-births-DESIGN-1208.md` (two added notes that its scripts were promoted to
   a module; nothing else) and `g3-learnability-look-1208.md` (eight added lines, a planted resume check, copied as
   block Z31 of `EXCERPTS-sweep-1210.md`). The project library itself was not re-read.
5. Anything after the minute it ran. The join branch had moved four times in the forty minutes before it, and pull
   request 66 moved twice in the twelve minutes after it (found by a fetch at 19:22).

Recurring use: run it before a draft is pushed, and again before a review round is briefed.

## A second check, 19:29 CST: the design's own "no record found" statements

The sweep cannot see a new file, so every sentence of draft d2.1 that says a record or a run does not exist was
tested another way: `git log --all -i -E --grep=<term> --since=2026-12-05` over the commit messages of every ref.
Terms: answers-reread, keep-state, reset-vs-carried, held-silence, label_margin, 50090, T129, second fixture, d0-6,
T142, supersede row, unnamed input, presized twin, T117a, first-live-use guard, breadth.

Two statements were wrong.

1. "This thread found no record that anyone has re-read them" (the recurrence labels, K3). The join branch holds the
   answers re-read, run 2026-12-05 to 12-07 and signed by reviewers C and D (block Z33).
2. "Not run, as far as this thread read" (keep-state against reset on the posed copy, K3). The steps 6 to 8 thread ran
   it on 2026-12-05 and decided RESET, and a second read on read length and reset was signed on 12-07 (blocks Z34 to
   Z37). The term "keep-state" matched nothing: those records say "carried" and "read length". The answers re-read
   result names them, and that is how they were found.


A second pass at 19:31 added: return port, ruling H, RETURN-EPISODE-BOUNDARY, connection 6, return path, deposit guard,
first live use, consolidate_posed, sleep caller, tuning port, connection 5, T4 re-cut, one-grower, G11, decision C,
layer-blind, sign forcing, JOIN_GROWTH_LIMIT. It found one more: row P11 called the return path "Unbuilt" without
mentioning that a class named `GrownReturnPort` is on `main`, or that a record on pull request 48 has reviewers A and B
deciding the episode-boundary rule of the posed path's return port on 2026-12-06 (blocks Z38 and Z39). Whether that
port is the plan's connection 6, and what the census of 12-06 means by the unbuilt "G5 Part D2 (return path)", are
questions for their owners. This thread does not answer them.

The other terms matched nothing that contradicts the draft. As searched at 19:31, no commit message on any ref names a
result for growth block 50090-50109, and the restricted read d0-6 has rows that its own commit calls "unread". A search
of commit messages is weaker than a read of the records: it misses any record whose commit does not use the term.

## A third check, 20:06 CST: is each copied excerpt still in its source, word for word?

The sweep compares file versions. This check compares the copied lines themselves, and it takes seconds, so it can
be rerun right before a draft is pushed. For every `Source:` line in the four excerpt files it takes the same path at
the newest commit of the source branch (fetched first) and looks for the copied lines there, verbatim and contiguous.
The five files outside git are compared by their sha256.

Result: 134 source lines. 128 are unchanged at the newest commit of their source, 2 have changed, and 4 cannot be
compared this way.

- Changed: Y7, a code excerpt of `feed_readout.py` copied from the join branch at f55cbc925 (the file has been edited
  since), and E2, an excerpt of the filtered-births design copied from a third branch (its newest version is on
  `claude/land-g3-main-1210`; item 4 above says what was added to it).
- C7, the first draft of the join contrast, was copied from that same third branch. The join branch owns the file and
  holds a longer, newer text (blocks Y19 to Y21). The script still counts C7 as unchanged, because the branch of pull
  request 23 carries an old copy of the file. So for a block copied from a third branch, "unchanged" means only that
  some branch still holds those lines.
- Not comparable: a `git log` listing (Y10), a filtered scratch copy (the width lines of the G9 re-cut), and two lines
  inside copied text that begin with "Source:" (in Y23 and Z20).

What it cannot see: a new file, a record outside git, anything after the minute it ran, and whether lines added
around an unchanged excerpt change what the excerpt means.

The commits compared, by source label (a label with several commits was looked for at each in turn):

````text
pull/31=eeb06db64
pull request 31=eeb06db64
claude/project-thread-20muvq=eeb06db64|f9492207b|33ca19cd0|59fdf84de|5fa64d47e|83392dc3a|ae2306a69|4e11567cd|815445e0e|2d709726d|6380fd807
673d69ebd=f9492207b|2d709726d|6380fd807
pull/48=ae2306a69
pull/66=4e11567cd
pull/23=f9492207b
pull/46=33ca19cd0
pull/25=59fdf84de
pull/19=5fa64d47e
pull/55=815445e0e
pull/24=83392dc3a
origin/main=6380fd807
origin/claude/land-g3-main-1210=2d709726d
origin/claude/project-thread-o9kem7=580bcc4a4
origin/claude/grown-cascade-design-1205=05536455c
origin/claude/g9-recut-1205=20a6612ae
origin/claude/t131-machine-rows-1209=3fcbafc00
````

Output:

````text
Source lines: 134
  pull/31 at eeb06db64: 16 unchanged, 0 changed, 0 not there
  pull/23 at f9492207b: 9 unchanged, 0 changed, 0 not there
  pull/46 at 33ca19cd0: 4 unchanged, 0 changed, 0 not there
  pull/25 at 59fdf84de: 2 unchanged, 0 changed, 0 not there
  pull/19 at 5fa64d47e: 1 unchanged, 0 changed, 0 not there
  pull/66 at 4e11567cd: 2 unchanged, 0 changed, 0 not there
  origin/main at 6380fd807: 26 unchanged, 0 changed, 0 not there
  pull/55 at 815445e0e: 1 unchanged, 0 changed, 0 not there
  origin/claude/land-g3-main-1210 at 2d709726d: 1 unchanged, 0 changed, 0 not there
  pull/24 at 83392dc3a: 1 unchanged, 0 changed, 0 not there
  pull/48 at ae2306a69: 5 unchanged, 0 changed, 0 not there
  pull request 31 at eeb06db64: 27 unchanged, 1 changed, 0 not there
  local file: 5 unchanged, 0 changed, 0 not there
  origin/claude/project-thread-o9kem7 at 580bcc4a4: 2 unchanged, 0 changed, 0 not there
  claude/project-thread-20muvq at eeb06db64|f9492207b|33ca19cd0|59fdf84de|5fa64d47e|83392dc3a|ae2306a69|4e11567cd|815445e0e|2d709726d|6380fd807: 18 unchanged, 1 changed, 0 not there
  origin/claude/grown-cascade-design-1205 at 05536455c: 1 unchanged, 0 changed, 0 not there
  origin/claude/t131-machine-rows-1209 at 3fcbafc00: 2 unchanged, 0 changed, 0 not there
  673d69ebd at f9492207b|2d709726d|6380fd807: 2 unchanged, 0 changed, 0 not there
  origin/claude/g9-recut-1205 at 20a6612ae: 3 unchanged, 0 changed, 0 not there
  not compared (no commit given for the label): {}
  Source lines of another shape: Z20 Y10 Y23 4
  Y7 CHANGED since f55cbc925: src/snn_data_lake/growth/feed_readout.py lines 476,552 (compared at eeb06db64)
  C7 unchanged, found at f9492207b: docs/handoff/JOIN-CONTRAST-PREREG-DRAFT-1205.md
  D4 unchanged, found at f9492207b: specs/022-unified-brain-arc/evidence/g4-partb/RECORD-partb-closing-1205.md
  D5 unchanged, found at f9492207b: specs/022-unified-brain-arc/evidence/g4-part-d-amendment-DRAFT-1205.md
  D6 unchanged, found at f9492207b: specs/022-unified-brain-arc/evidence/g4-part-d-amendment-DRAFT-1205.md
  D7 unchanged, found at f9492207b: specs/022-unified-brain-arc/evidence/g4-part-d-amendment-DRAFT-1205.md
  E1 unchanged, found at 2d709726d: specs/022-unified-brain-arc/evidence/A-sign-pool-births-counted-1209.md
  E2 CHANGED since 59a8d09aa: specs/022-unified-brain-arc/evidence/g3-filtered-births-DESIGN-1208.md lines 81,119 (compared at 2d709726d)
  ? unchanged, found at f9492207b: specs/022-unified-brain-arc/evidence/g10-posed-reader-band-DESIGN-1207.md
  ? unchanged, found at f9492207b: specs/022-unified-brain-arc/evidence/g10-posed-reader-band-DESIGN-1207.md
  ? unchanged, found at f9492207b: specs/022-unified-brain-arc/evidence/g10-posed-reader-band-DESIGN-1207.md
````

## A fourth check, 20:26 CST: the same comparison after two new commits on the join branch

Every head was fetched again first. Only the join branch had moved (to bea314b3a). Five blocks had been added to
`EXCERPTS-sweep-1210.md` from that head (Z46 to Z50), so there are 139 source lines now.

Result: 130 are unchanged, 5 have changed, and the same 4 cannot be compared this way.

- Changed since the third check: Y6 (the owed log), Y9 (the pool's join) and Z8 (the live caller's comment). All
  three hold lines that the join thread reworded at 20:11 CST, after this thread asked whether "NO incoming recurrent
  entries" read backwards. Blocks Z46, Z47 and Z49 are the reworded lines.
- Still changed: Y7 and E2, as in the third check. Y7's file changed once more (the live join gained a refusal, block
  Z48).
- Of the 49 blocks copied from pull request 31, 45 are unchanged at bea314b3a.

The commits compared:

````text
pull/31=bea314b3a
pull request 31=bea314b3a
claude/project-thread-20muvq=bea314b3a|f9492207b|33ca19cd0|59fdf84de|5fa64d47e|83392dc3a|ae2306a69|4e11567cd|815445e0e|2d709726d|6380fd807
673d69ebd=f9492207b|2d709726d|6380fd807
pull/48=ae2306a69
pull/66=4e11567cd
pull/23=f9492207b
pull/46=33ca19cd0
pull/25=59fdf84de
pull/19=5fa64d47e
pull/55=815445e0e
pull/24=83392dc3a
origin/main=6380fd807
origin/claude/land-g3-main-1210=2d709726d
origin/claude/project-thread-o9kem7=580bcc4a4
origin/claude/grown-cascade-design-1205=05536455c
origin/claude/g9-recut-1205=20a6612ae
origin/claude/t131-machine-rows-1209=3fcbafc00
````

Output:

````text
Source lines: 139
  local file: 5 unchanged, 0 changed, 0 not there
  origin/main at 6380fd807: 26 unchanged, 0 changed, 0 not there
  origin/claude/project-thread-o9kem7 at 580bcc4a4: 2 unchanged, 0 changed, 0 not there
  claude/project-thread-20muvq at bea314b3a|f9492207b|33ca19cd0|59fdf84de|5fa64d47e|83392dc3a|ae2306a69|4e11567cd|815445e0e|2d709726d|6380fd807: 18 unchanged, 1 changed, 0 not there
  origin/claude/grown-cascade-design-1205 at 05536455c: 1 unchanged, 0 changed, 0 not there
  origin/claude/t131-machine-rows-1209 at 3fcbafc00: 2 unchanged, 0 changed, 0 not there
  673d69ebd at f9492207b|2d709726d|6380fd807: 2 unchanged, 0 changed, 0 not there
  origin/claude/g9-recut-1205 at 20a6612ae: 3 unchanged, 0 changed, 0 not there
  pull request 31 at bea314b3a: 25 unchanged, 3 changed, 0 not there
  pull/31 at bea314b3a: 20 unchanged, 1 changed, 0 not there
  pull/23 at f9492207b: 9 unchanged, 0 changed, 0 not there
  pull/46 at 33ca19cd0: 4 unchanged, 0 changed, 0 not there
  pull/25 at 59fdf84de: 2 unchanged, 0 changed, 0 not there
  pull/19 at 5fa64d47e: 1 unchanged, 0 changed, 0 not there
  pull/66 at 4e11567cd: 2 unchanged, 0 changed, 0 not there
  pull/55 at 815445e0e: 1 unchanged, 0 changed, 0 not there
  origin/claude/land-g3-main-1210 at 2d709726d: 1 unchanged, 0 changed, 0 not there
  pull/24 at 83392dc3a: 1 unchanged, 0 changed, 0 not there
  pull/48 at ae2306a69: 5 unchanged, 0 changed, 0 not there
  not compared (no commit given for the label): {}
  Source lines of another shape: 4 Y10 Y23 Z20
  C7 unchanged, found at f9492207b: docs/handoff/JOIN-CONTRAST-PREREG-DRAFT-1205.md
  D4 unchanged, found at f9492207b: specs/022-unified-brain-arc/evidence/g4-partb/RECORD-partb-closing-1205.md
  D5 unchanged, found at f9492207b: specs/022-unified-brain-arc/evidence/g4-part-d-amendment-DRAFT-1205.md
  D6 unchanged, found at f9492207b: specs/022-unified-brain-arc/evidence/g4-part-d-amendment-DRAFT-1205.md
  D7 unchanged, found at f9492207b: specs/022-unified-brain-arc/evidence/g4-part-d-amendment-DRAFT-1205.md
  E1 unchanged, found at 2d709726d: specs/022-unified-brain-arc/evidence/A-sign-pool-births-counted-1209.md
  E2 CHANGED since 59a8d09aa: specs/022-unified-brain-arc/evidence/g3-filtered-births-DESIGN-1208.md lines 81,119 (compared at 2d709726d)
  ? unchanged, found at f9492207b: specs/022-unified-brain-arc/evidence/g10-posed-reader-band-DESIGN-1207.md
  ? unchanged, found at f9492207b: specs/022-unified-brain-arc/evidence/g10-posed-reader-band-DESIGN-1207.md
  ? unchanged, found at f9492207b: specs/022-unified-brain-arc/evidence/g10-posed-reader-band-DESIGN-1207.md
  Y6 CHANGED since f55cbc925: docs/handoff/JOIN-CALLER-BATTERY-OWED.md lines 112,134 (compared at bea314b3a)
  Y7 CHANGED since f55cbc925: src/snn_data_lake/growth/feed_readout.py lines 476,552 (compared at bea314b3a)
  Y9 CHANGED since f55cbc925: src/snn_data_lake/reservoir/recurrent_pool.py lines 1248,1316 (compared at bea314b3a)
  Z8 CHANGED since e8739c2e5: src/snn_data_lake/growth/feed_readout.py lines 474,485 (compared at bea314b3a)
````

The script, `pack-vs-head.js`:

````js
// pack-vs-head.js: is each copied excerpt still in its source, word for word?
// For every "Source:" line in the given pack files: a git source is compared with the same path at the commit given
// for its label (the copied lines must appear verbatim and contiguous); a local file outside git is compared by its
// sha256 prefix. Every Source line is counted, so a label with no commit given shows up as "not compared".
// usage (repo root): node pack-vs-head.js "<label>=<commit>,<label>=<commit>..." <pack.md>...
const { execFileSync } = require('child_process');
const crypto = require('crypto');
const fs = require('fs');
const path = require('path');
const [map, ...packs] = process.argv.slice(2);
// A label may name several commits, "a|b|c": the block counts as unchanged if its lines are at any of them.
const at = Object.fromEntries(map.split(',').map(s => { const [k, v] = s.split('='); return [k, v.split('|')]; }));
const cache = {};
const show = (c, p) => {
  const k = c + ':' + p;
  if (!(k in cache)) {
    try { cache[k] = execFileSync('git', ['show', k], { encoding: 'utf8', maxBuffer: 1 << 28, stdio: ['ignore', 'pipe', 'ignore'] }).replace(/\r/g, ''); }
    catch (e) { cache[k] = null; }
  }
  return cache[k];
};
let sources = 0;
const per = {}, notCompared = {}, odd = [], diff = [];
const tally = (label, key) => { per[label] = per[label] || { same: 0, changed: 0, missing: 0 }; per[label][key]++; };
for (const f of packs) {
  const L = fs.readFileSync(f, 'utf8').replace(/\r/g, '').split('\n');
  let id = '?';
  for (let i = 0; i < L.length; i++) {
    const h = L[i].match(/^#{2,4} ([A-Za-z0-9]+)\. /);
    if (h) { id = h[1]; continue; }
    if (!/^Source: /.test(L[i])) continue;
    sources++;
    const loc = L[i].match(/^Source: `([^`]+)` \(a local file outside git; sha256 ([0-9a-f]+)\)/);
    if (loc) {
      const p = path.resolve('..', loc[1]);
      if (!fs.existsSync(p)) { tally('local file', 'missing'); diff.push(`${id} LOCAL FILE MISSING: ${loc[1]}`); continue; }
      const sha = crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
      if (sha.startsWith(loc[2])) tally('local file', 'same');
      else { tally('local file', 'changed'); diff.push(`${id} LOCAL FILE CHANGED: ${loc[1]}`); }
      continue;
    }
    const s = L[i].match(/^Source: `([^:`]+):([^`]+)`, lines (\d+),(\d+) \(commit ([0-9a-f]+)\)/);
    if (!s) { odd.push(id); continue; }
    if (!(s[1] in at)) { notCompared[s[1]] = (notCompared[s[1]] || 0) + 1; continue; }
    let k = i + 1;
    while (k < L.length && !/^````/.test(L[k])) k++;
    let e = k + 1;
    while (e < L.length && !/^````\s*$/.test(L[e])) e++;
    const body = L.slice(k + 1, e).join('\n');
    let state = 'missing', where = '';
    for (const c of at[s[1]]) {
      const cur = show(c, s[2]);
      if (cur === null) continue;
      if (cur.includes(body)) { state = 'same'; where = c; break; }
      state = 'changed'; where = where || c;
    }
    tally(s[1], state);
    if (state === 'missing') diff.push(`${id} FILE AT NONE OF THE COMMITS GIVEN: ${s[2]} (copied from ${s[5]})`);
    else if (state === 'changed') diff.push(`${id} CHANGED since ${s[5]}: ${s[2]} lines ${s[3]},${s[4]} (compared at ${where})`);
    else if (where !== at[s[1]][0]) diff.push(`${id} unchanged, found at ${where}: ${s[2]}`);
  }
}
console.log(`Source lines: ${sources}`);
for (const [label, t] of Object.entries(per)) console.log(`  ${label}${at[label] ? ' at ' + at[label].join('|') : ''}: ${t.same} unchanged, ${t.changed} changed, ${t.missing} not there`);
console.log('  not compared (no commit given for the label): ' + JSON.stringify(notCompared));
console.log('  Source lines of another shape: ' + (odd.length ? odd.join(' ') : 'none'));
for (const d of diff) console.log('  ' + d);
````

## Output of the run at 19:10 CST

````text
remote heads: 364 (66 pull requests, 298 branches); not yet local: 0

== Excerpt sources (40 paths)
current  f55cbc925 docs/handoff/FREEZE-JOIN-CONTRAST-1205.md
current  580bcc4a4 docs/handoff/G3-FEED-DESIGN-OPTIONS-1204.md
current  f55cbc925 docs/handoff/JOIN-CALLER-BATTERY-OWED.md
current  f55cbc925 docs/handoff/JOIN-CALLER-DESIGN-1205.md
STALE    59a8d09aa docs/handoff/JOIN-CALLER-DESIGN-1205.md  (cited version last changed 2026-12-05T09:12:08Z; 1 newer version(s))
    2026-12-05T09:26:35Z  claude/project-thread-a4e6s9 = pull/31/head e8739c2e5 (+1 more heads): 30 insertions(+)
current  f55cbc925 docs/handoff/JOIN-COIN-RESCALE-AMENDMENT-1211.md
current  f55cbc925 docs/handoff/JOIN-CONTRAST-PREREG-DRAFT-1205.md
STALE    59a8d09aa docs/handoff/JOIN-CONTRAST-PREREG-DRAFT-1205.md  (cited version last changed 2026-12-05T09:06:17Z; 2 newer version(s))
    2026-12-06T01:50:31Z  claude/project-thread-a4e6s9 = pull/31/head e8739c2e5: 420 insertions(+), 2 deletions(-)
    2026-12-05T11:36:54Z  claude/reservoir-v4-followups-1205 = pull/47/head 3db7535f2: 412 insertions(+), 2 deletions(-)
current  f55cbc925 docs/handoff/JOIN-POOL-CONTRAST-PLAN-DRAFT-1205.md
current  f55cbc925 docs/handoff/JOIN-SCALE-NOTE-1205.md
current  580bcc4a4 docs/handoff/RULING-THE-RESERVOIR-1205.md
current  f55cbc925 docs/handoff/join-contrast-pilot/README.md
current  f55cbc925 docs/handoff/join-dose/DOSE-READ-PREDATA-DRAFT-1211.md
current  f55cbc925 docs/handoff/join-dose/NOCOIN-ARM-PREDATA-DRAFT-1211.md
current  f55cbc925 docs/handoff/join-pool-confirm/README.md
current  f55cbc925 docs/handoff/join-pool-m320/README.md
current  f55cbc925 docs/handoff/join-pool-pilot/README.md
current  c919c1839 docs/handoff/join-scale/CONNECTION-PICKING-CHECKS-1211.md
current  f55cbc925 docs/handoff/phase-b/DEBATE-ITEMS-2-1205.md
current  3fcbafc00 docs/handoff/readout-encoding/CONTEST-TEXT-DRAFT-1205.md
current  3fcbafc00 docs/handoff/readout-encoding/READOUT-ENCODING-DESIGN-DRAFT-1205.md
current  f55cbc925 docs/handoff/recurrence-reach/ANSWERS-REREAD-PREDATA-DRAFT-1205.md
current  f55cbc925 docs/handoff/recurrence-reach/RESULT-1205.md
current  59a8d09aa specs/022-unified-brain-arc/evidence/A-sign-pool-births-counted-1209.md
current  05536455c specs/022-unified-brain-arc/evidence/GROWN-CASCADE-DESIGN-1205.md
current  59a8d09aa specs/022-unified-brain-arc/evidence/g10-posed-reader-band-DESIGN-1207.md
STALE    6380fd807 specs/022-unified-brain-arc/evidence/g2-taught-problems.md  (cited version last changed 2026-11-01T15:58:08-06:00; 1 newer version(s))
    2026-12-05T19:55:51-06:00  claude/g2-aii-fold5-1204 = pull/19/head 5fa64d47e: 154 insertions(+)
STALE    59a8d09aa specs/022-unified-brain-arc/evidence/g2-taught-problems.md  (cited version last changed 2026-11-01T15:58:08-06:00; 1 newer version(s))
    2026-12-05T19:55:51-06:00  claude/g2-aii-fold5-1204 = pull/19/head 5fa64d47e: 154 insertions(+)
STALE    59a8d09aa specs/022-unified-brain-arc/evidence/g3-filtered-births-DESIGN-1208.md  (cited version last changed 2026-12-08T22:40:10-06:00; 1 newer version(s))
    2026-12-10T15:34:52-06:00  claude/land-g3-main-1210 2d709726d: 4 insertions(+), 4 deletions(-)
STALE    6380fd807 specs/022-unified-brain-arc/evidence/g3-growth-loop.md  (cited version last changed 2026-11-01T13:39:02-06:00; 4 newer version(s))
    2026-12-06T04:49:57Z  claude/g10-engine-binder-1205 = pull/44/head 46094d503 (+8 more heads): 450 insertions(+)
    2026-12-06T02:43:47Z  claude/posed-trial-door-1206 = pull/50/head 3deb0fad0 (+1 more heads): 433 insertions(+)
    2026-12-05T19:17:37Z  claude/g10-engine-generation-1205 = pull/40/head 2c80dc3db (+2 more heads): 430 insertions(+)
    2026-12-05T10:10:40Z  claude/g3-separability-reader-1205 = pull/43/head 6c4df7b0b: 272 insertions(+)
current  59a8d09aa specs/022-unified-brain-arc/evidence/g4-part-d-amendment-DRAFT-1205.md
current  59a8d09aa specs/022-unified-brain-arc/evidence/g4-partb/RECORD-partb-closing-1205.md
current  6380fd807 specs/022-unified-brain-arc/evidence/g4-wiring-prior.md
STALE    6380fd807 specs/022-unified-brain-arc/evidence/g5-readout-variants.md  (cited version last changed 2026-11-01T15:58:06-06:00; 2 newer version(s))
    2026-12-05T17:45:54Z  claude/project-thread-2qdymg = pull/25/head 59fdf84de: 248 insertions(+)
    2026-12-05T08:34:23Z  claude/g5-d2c-1205 = pull/37/head 34ef8aa7a: 199 insertions(+)
STALE    6380fd807 specs/022-unified-brain-arc/evidence/g6-sleep-durable-memory.md  (cited version last changed 2026-10-15T15:43:44-05:00; 1 newer version(s))
    2026-12-06T04:18:25Z  claude/project-thread-b9wpb4 = pull/24/head 83392dc3a: 35 insertions(+)
current  6380fd807 specs/022-unified-brain-arc/evidence/g7-organizing-unit.md
STALE    6380fd807 specs/022-unified-brain-arc/evidence/g9-campaign-prereg-DRAFT.md  (cited version last changed 2026-11-01T16:23:13-06:00; 2 newer version(s))
    2026-12-11T01:03:27Z  claude/project-thread-a4e6s9 = pull/31/head e8739c2e5: 2 insertions(+)
    2026-12-05T13:37:22-06:00  claude/g9-recut-1205 = pull/29/head 20a6612ae: 368 insertions(+), 1 deletion(-)
STALE    20a6612ae specs/022-unified-brain-arc/evidence/g9-campaign-prereg-DRAFT.md  (cited version last changed 2026-12-05T13:37:22-06:00; 1 newer version(s))
    2026-12-11T01:03:27Z  claude/project-thread-a4e6s9 = pull/31/head e8739c2e5: 3 insertions(+), 368 deletions(-)
STALE    673d69ebd specs/022-unified-brain-arc/evidence/posed-sleep-install-DESIGN-1207.md  (cited version last changed 2026-12-07T21:05:19Z; 2 newer version(s))
    2026-12-08T00:36:52Z  claude/land-g3-main-1210 2d709726d (+1 more heads): 150 insertions(+)
    2026-12-07T22:33:15Z  claude/project-thread-gtfq8l = pull/59/head bee886f31: 92 insertions(+)
STALE    6380fd807 specs/022-unified-brain-arc/tasks.md  (cited version last changed 2026-12-03T14:08:29-06:00; 4 newer version(s))
    2026-12-10T13:11:17-06:00  claude/project-thread-6w8qr7 = pull/65/head b6137fa12: 3 insertions(+), 1 deletion(-)
    2026-12-08T04:09:51Z  claude/checkpoint-boot-1205 = pull/42/head 11a61a03d: 1 insertion(+)
    2026-12-07T23:19:43Z  claude/project-thread-rxmtbu = pull/55/head 815445e0e: 1 insertion(+), 4 deletions(-)
    2026-12-05T18:37:16Z  claude/project-thread-6ycc2d = pull/46/head 33ca19cd0 (+1 more heads): 1 insertion(+), 3 deletions(-)
STALE    f55cbc925 src/snn_data_lake/growth/feed_readout.py  (cited version last changed 2026-12-11T00:36:23Z; 1 newer version(s))
    2026-12-11T01:06:31Z  claude/project-thread-a4e6s9 = pull/31/head e8739c2e5: 400 insertions(+), 2 deletions(-)
current  6380fd807 src/snn_data_lake/growth/wiring_prior.py
current  f55cbc925 src/snn_data_lake/reservoir/recurrent_pool.py
STALE    6380fd807 src/snn_data_lake/reservoir/recurrent_pool.py  (cited version last changed 2026-12-05T03:44:00-06:00; 9 newer version(s))
    2026-12-11T00:36:23Z  claude/project-thread-a4e6s9 = pull/31/head e8739c2e5: 1086 insertions(+), 188 deletions(-)
    2026-12-10T13:30:35-06:00  claude/land-g3-main-1210 2d709726d: 548 insertions(+), 20 deletions(-)
    2026-12-07T23:16:13-06:00  claude/final-compose-1208-pr18 6982957be (+1 more heads): 66 insertions(+)
    2026-12-05T23:22:57Z  claude/wg-wide-1205 = pull/49/head 98a22e900: 90 insertions(+), 162 deletions(-)
STALE    6380fd807 tests/test_recurrent_pool.py  (cited version last changed 2026-11-03T23:56:09-06:00; 2 newer version(s))
    2026-12-11T00:36:23Z  claude/project-thread-a4e6s9 = pull/31/head e8739c2e5: 138 insertions(+), 8 deletions(-)
    2026-11-07T16:17:30-06:00  claude/arc7-d10rev-1107 271db979c (+2 more heads): 4 insertions(+), 4 deletions(-)

== Whole-file copies (15 files)
no-source A-sign-filtered-guard-counted-1210.md  (not found by name on main or any pull request head)
no-source A-sign-pool-births-counted-1209.md  (not found by name on main or any pull request head)
no-source REVIEWER-B-UNIT-SOURCE-COUNTED-1208.md  (not found by name on main or any pull request head)
current  T131-GROWTH-ROW-PREDATA-DRAFT-1206.md  = newest docs/handoff/readout-encoding/T131-GROWTH-ROW-PREDATA-DRAFT-1206.md (2026-12-06T20:10:38Z, claude/project-thread-6ycc2d = pull/46/head)
differs  T131-TAIL-FIX-BLOCK50070-RESULT-1210.md  from every version of docs/handoff/readout-encoding/T131-TAIL-FIX-BLOCK50070-RESULT-1210.md (1 versions); newest 2026-12-11T00:07:13Z claude/project-thread-6ycc2d = pull/46/head 33ca19cd0: 6 insertions(+)
STALE    T131-TAIL-FIX-DESIGN-DRAFT-1206.md  matches an older version of docs/handoff/readout-encoding/T131-TAIL-FIX-DESIGN-DRAFT-1206.md; newest 2026-12-11T00:10:12Z claude/project-thread-6ycc2d = pull/46/head 33ca19cd0: 72 insertions(+)
current  engine-structure-2026-09-25.md  = newest specs/022-unified-brain-arc/evidence/engine-structure-2026-09-25.md (2026-09-25T12:44:05-05:00, arc7-close-pre-rebase-1130)
current  g10-alpha-learnability-RESULT-1206.md  = newest specs/022-unified-brain-arc/evidence/g10-alpha-learnability-RESULT-1206.md (2026-12-06T22:09:23Z, claude/grown-cascade-design-1205 = pull/45/head)
current  g10-composition-alpha-route-DESIGN-1206.md  = newest specs/022-unified-brain-arc/evidence/g10-composition-alpha-route-DESIGN-1206.md (2026-12-06T22:53:31Z, claude/grown-cascade-design-1205 = pull/45/head)
current  g10-generator-contract-DRAFT-2026-12-05.md  = newest specs/022-unified-brain-arc/evidence/g10-generator-contract-DRAFT-2026-12-05.md (2026-12-05T16:47:18Z, claude/g10-engine-binder-1205 = pull/44/head)
current  g10-selection-s1-RESULT-2026-12-07.md  = newest specs/022-unified-brain-arc/evidence/g10-selection-s1-RESULT-2026-12-07.md (2026-12-07T00:19:26Z, claude/project-thread-zyf1rq = pull/28/head)
no-source g3-filtered-births-DESIGN-1208.md  (not found by name on main or any pull request head)
no-source g3-learnability-look-1208.md  (not found by name on main or any pull request head)
no-source reservoir-ruling-research-2026-12-05.md  (not found by name on main or any pull request head)
no-source selection-learning-research-2026-12-06.md  (not found by name on main or any pull request head)
````

## The script

````js
// fresh-sweep2.js: is any excerpt or whole-file copy in the evidence pack older than the newest record anywhere on the remote?
// Run from the repo root: node fresh-sweep2.js
// Scans origin's branch heads AND pull request heads. Reads only; fetches missing heads by name (FETCH_HEAD).
const { execFileSync } = require('child_process');
const fs = require('fs');
const git = (...a) => { try { return execFileSync('git', a, { encoding: 'utf8', maxBuffer: 1 << 28, stdio: ['ignore', 'pipe', 'ignore'] }); } catch (e) { return ''; } };
const R = 'specs/022-unified-brain-arc/evidence/engine-design-review-1210';
const BR = 'refs/heads/claude/project-thread-6w8qr7';
const short = s => s.slice(0, 9);

const ls = git('ls-remote', 'origin', 'refs/pull/*/head', 'refs/heads/*').trim().split('\n').filter(Boolean).map(l => l.split('\t'));
const missing = ls.filter(([sha]) => git('cat-file', '-t', sha).trim() !== 'commit');
console.log(`remote heads: ${ls.length} (${ls.filter(x => x[1].startsWith('refs/pull/')).length} pull requests, ${ls.filter(x => x[1].startsWith('refs/heads/')).length} branches); not yet local: ${missing.length}`);
for (let i = 0; i < missing.length; i += 40) git('fetch', '-q', 'origin', ...missing.slice(i, i + 40).map(x => x[1]));
const still = ls.filter(([sha]) => git('cat-file', '-t', sha).trim() !== 'commit');
if (still.length) console.log(`WARN: ${still.length} heads could not be fetched: ${still.slice(0, 5).map(x => x[1]).join(', ')}`);
// one entry per distinct head commit, keeping every ref name that points at it
const heads = new Map();
for (const [sha, ref] of ls) { if (!heads.has(sha)) heads.set(sha, []); heads.get(sha).push(ref.replace(/^refs\/(heads\/)?/, '')); }

// 1. excerpt sources
const cited = new Map(); // path -> Set(commit)
for (const f of fs.readdirSync(`${R}/pack`).filter(f => f.startsWith('EXCERPTS-'))) {
  const t = fs.readFileSync(`${R}/pack/${f}`, 'utf8');
  for (const m of t.matchAll(/Source: `[^:`]+:([^`]+)`, lines \d+,\d+ \(commit ([0-9a-f]+)\)/g)) {
    if (!cited.has(m[1])) cited.set(m[1], new Set()); cited.get(m[1]).add(m[2]);
  }
}
// 2. whole-file copies: resolve by basename on pull request heads and main
const copies = fs.readdirSync(`${R}/pack`).filter(f => !f.startsWith('EXCERPTS-') && f !== 'join-law-replica-1210.md');
const copyPaths = new Map(); // basename -> Set(path)
const prHeads = ls.filter(x => x[1].startsWith('refs/pull/') || x[1] === 'refs/heads/main').map(x => x[0]);
for (const sha of new Set(prHeads)) {
  for (const p of git('ls-tree', '-r', '--name-only', sha).split('\n')) {
    const b = p.split('/').pop();
    if (copies.includes(b) && !p.startsWith(R)) { if (!copyPaths.has(b)) copyPaths.set(b, new Set()); copyPaths.get(b).add(p); }
  }
}
const allPaths = new Set([...cited.keys()]);
for (const s of copyPaths.values()) for (const p of s) allPaths.add(p);

// 3. every head's blob for every path
const versions = new Map(); // path -> Map(blob -> [sha...])
const plist = [...allPaths];
for (const sha of heads.keys()) {
  for (const line of git('ls-tree', sha, '--', ...plist).split('\n')) {
    const m = line.match(/^\d+ blob ([0-9a-f]+)\t(.+)$/); if (!m) continue;
    if (!versions.has(m[2])) versions.set(m[2], new Map());
    const v = versions.get(m[2]); if (!v.has(m[1])) v.set(m[1], []); v.get(m[1]).push(sha);
  }
}
const lastTouch = (sha, p) => { const o = git('log', '-1', '--format=%ct %cI', sha, '--', p).trim().split(' '); return { t: +o[0] || 0, iso: o[1] || '?' }; };
const stat = (a, b) => git('diff', '--shortstat', a, b).trim().replace(/^1 file changed, /, '') || 'identical';
const names = sha => heads.get(sha).slice(0, 2).join(' = ');

console.log(`\n== Excerpt sources (${cited.size} paths)`);
for (const [p, commits] of [...cited].sort()) {
  const v = versions.get(p) || new Map();
  const dated = [...v].map(([blob, shas]) => ({ blob, shas, ...lastTouch(shas[0], p) })).sort((a, b) => b.t - a.t);
  for (const c of commits) {
    const cb = git('rev-parse', '-q', '--verify', `${c}:${p}`).trim();
    const ct = lastTouch(c, p);
    const newer = dated.filter(d => d.blob !== cb && d.t > ct.t);
    if (!newer.length) { console.log(`current  ${short(c)} ${p}`); continue; }
    console.log(`STALE    ${short(c)} ${p}  (cited version last changed ${ct.iso}; ${newer.length} newer version(s))`);
    for (const d of newer.slice(0, 4)) console.log(`    ${d.iso}  ${names(d.shas[0])} ${short(d.shas[0])}${d.shas.length > 1 ? ` (+${d.shas.length - 1} more heads)` : ''}: ${stat(cb, d.blob)}`);
  }
}
console.log(`\n== Whole-file copies (${copies.length} files)`);
for (const b of copies.sort()) {
  const mine = git('rev-parse', '-q', '--verify', `${BR}:${R}/pack/${b}`).trim();
  const ps = [...(copyPaths.get(b) || [])];
  if (!ps.length) { console.log(`no-source ${b}  (not found by name on main or any pull request head)`); continue; }
  for (const p of ps) {
    const v = versions.get(p) || new Map();
    const dated = [...v].map(([blob, shas]) => ({ blob, shas, ...lastTouch(shas[0], p) })).sort((a, b2) => b2.t - a.t);
    const top = dated[0];
    if (v.has(mine) && top.blob === mine) console.log(`current  ${b}  = newest ${p} (${top.iso}, ${names(top.shas[0])})`);
    else if (v.has(mine)) console.log(`STALE    ${b}  matches an older version of ${p}; newest ${top.iso} ${names(top.shas[0])} ${short(top.shas[0])}: ${stat(mine, top.blob)}`);
    else console.log(`differs  ${b}  from every version of ${p} (${dated.length} versions); newest ${top.iso} ${names(top.shas[0])} ${short(top.shas[0])}: ${stat(mine, top.blob)}`);
  }
}
````
