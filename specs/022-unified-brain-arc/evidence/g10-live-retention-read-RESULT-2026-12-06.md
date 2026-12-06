# G10 live-lake retention read (read-only, on a copy): RESULT step 1 (2026-12-06; author's reading, AWAITING A+B)

Pre-data r3 (this folder, g10-live-retention-read-PREDATA-2026-12-06.md) with its run sheet step 1 (PR 28 2e20088c).
Luan's go: 2026-12-06 16:46Z ("Yes"). Measures only; decides nothing, changes nothing, fills no rung. UNCERTIFIED.

## Run (once, on Luan's machine)

- Run by the steps 6-8 owner, 16:57:14-16:59:13Z, landing branch claude/project-thread-1sesx2 at 223940e7d (clean
  worktree). The daemon was not running. The script was copied byte for byte from PR 28 2e20088c.
- Copy: D:\AI-project\lanes\lake-copy-1206\g10-copy (stays until Luan deletes it). The owner reports that the
  backup sha matches the live sha.

## Output (verbatim JSON, as relayed)

```json
{"changed_files": [], "episode_kinds": {"None": 661530, "sleep": 119917, "turn": 3421}, "episodes": 784868,
 "lake_sha256": "695d01cfd0f3ae2c8cfe98ce44be4e78ec0da09e827c23f9e8d643350b84af8c", "live_files": 30,
 "live_unchanged": true, "posed_ops": {}, "posed_problem_events": 0, "posed_problem_ids": [],
 "precondition": "NOT MEASURABLE ON THIS LAKE", "segments_dir_present": false, "solved_events": 0}
```

## Reading (by the pre-data's own rules)

- Live home unchanged: 30 files, the same SHA-256 before the copy and after the read.
- 0 posed_problem events, so 0 solved events and 0 posed actors.
- **Drift row: "NOT MEASURABLE ON THIS LAKE"** (never "no drift"). Description section: no posed actor exists, so
  there is nothing to describe. Wording fixed in the pre-data: "no solved posed problem on the live lake; nothing
  to read." The read is finished; there is no step 2.
- This matches the expectation written before the run (2026-12-05 byte scan; the landing branch has no "solved"
  op).

## Side observation (reported, not read)

- 661,530 of 784,868 episodes carry no `kind` field (counted as "None"); the rest are 119,917 `sleep` and 3,421
  `turn`. What those records are is not read here (a guess, unchecked: older episode schemas). It does not touch this read: a posed_problem
  event always carries kind "posed_problem". Not investigated here.
- `segments/` is absent, so the BinLog count covers the whole lake.

## May not say

"The brain retains" or "the brain does not forget": nothing was read. The hazard named in the pre-data (chat syncs
can move a published solved actor) stays open as a code finding with no known damage on this lake.
