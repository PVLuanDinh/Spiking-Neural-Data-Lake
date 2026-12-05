# REPO-BRANCHES ARCHIVE-PLAN (DRAFT v3): archive tags, then delete, for the 23 stale remote branches (GITHUB-AUDIT-1107.md s3, audit v3)

v3 2026-11-08 00:17 CST by the system clock (builder-1; v2 1ca3f3cc3a61 kept as ARCHIVE-PLAN.v2.1ca3f3cc3a61.md): s6 adds reviewer-4's per-branch table, the PER-BRANCH delete gate (read logged), engine-cycle-integration = KEEP, deletes owner-only. v2 (v1 = 5d2652ee0588 kept as ARCHIVE-PLAN.v1.5d2652ee0588.md) applies the orchestrator's resolution of my count finding: `git ls-remote --heads origin` = 26 heads; the 10 `rows/*` of the earlier audit were STALE LOCAL remote-tracking refs (refs/remotes/rows/*), not GitHub branches, so the rows family is DROPPED. Stale set = 23 (7 early + 14 cloud/* + d1 + claude/int3); keepers = main, engine-cycle-integration, research/representational-drift-map. Section 1 below is rewritten; the sections that follow still carry v1's wording where v2 does not change them, and v2's rule wins.

Drafted by builder-2, 2026-11-07 23:39:17 -06:00 (system clock), on the orchestrator's D-426 audit item 3. TEXT ONLY: nothing below was executed. No tag was created, nothing was pushed, no branch was deleted, no network call was made (I read the audit file and the LOCAL remote-tracking refs with `git.exe for-each-ref`, which is offline). Deleting remote branches is OWNER-ONLY (COMMON): the integrator runs section 3 only after the owner's explicit yes, in that session, and the owner reads section 1's discrepancy first.
Excluded (never touched by this plan): `main` (847706a7), `engine-cycle-integration` (08c2fd18; the owner must say what it is), `research/representational-drift-map` (81c1c331, HW4 drift map, keep). Also untouched: the local `int3`, `claude/arc7-unit1-1107` and every local branch.

## 1 v2. THE SET: 23 branches, and the STOP RULE (this replaces s1 below)
The stale set is EXACTLY these 23 names (tips in s3's table, LOCAL at last fetch, re-read in s2): 004-mujoco-so101-arm, 014-live-sensor-transduction, 015-resolve-weight-transport, 016-tier-consistency-check, 017-tier0-invariant-and-p0, p4c-audit-refactor-20260805, claude/stoic-mestorf-856a5c; cloud/append-budget-seed-1029, cloud/docs-ci-claims-1029, cloud/docs-sweep-1028, cloud/docs-sweep-1028-r1, cloud/docs-sweep-1028-r2, cloud/drift-d0-instrument-1102, cloud/g9-critical-path-1029, cloud/persist-learners-prereg-1028, cloud/plan-amend-sleep-1028, cloud/qaii-stack-repair-prereg-1029, cloud/restart-probe-1028, cloud/session-record-1028, cloud/winpaths-1028, cloud/winpaths-1028-r1; d1/readout-staleness-prereg; claude/int3. Keepers (never touched): main, engine-cycle-integration, research/representational-drift-map. FRESH-LS-REMOTE STOP RULE: before any tag, `git.exe ls-remote --heads origin` must list exactly 26 heads = these 23 + the 3 keepers, each stale tip equal to the sha in the table. Any other head, any missing head, or any tip that differs STOPS the run; report to the owner, make no tag. The section-3 loop takes its branch list from the fresh `ls-remote` filtered to these 23 names, never from a table.

## 1. (v1, SUPERSEDED) COUNT DISCREPANCY the owner must read (my local refs may be STALE)
The audit says 37 remote branches and proposes deleting 30 (7 numbered + 10 rows/* + 12 cloud/* + d1 + claude/int3 = 31 by its own line 16, not 30). My offline read of the local remote-tracking refs (last `git fetch`: origin/main commit date 2026-11-04) lists 26 branches, which is NOT the 37: it has NO `rows/*` refs at all, and it has 14 `cloud/*` branches, not 12. So the local refs predate part of the remote. Consequently:
- Family counts here are LOCAL and UNVERIFIED: numbered 7, cloud 14, d1 1, claude/int3 1 = 23 branches with a local tip; rows/* = 0 locally (the audit says 10; their tips are UNKNOWN to me).
- The integrator MUST first run section 2 (a `git.exe fetch --prune origin` plus a fresh `ls-remote`) and re-derive the list; section 3 reads its branch list from that fresh output, never from the tables below. Any branch the fresh list shows that is not in a family below STOPS the run (ask the owner), and any family count that differs from the audit's is reported before any tag is made.

## 2. Pre-flight (read-only except the one fetch; integrator, after the owner's yes to proceed)
All commands are `git.exe` in `D:\AI-project\spiking-neural-data-lake`, PowerShell. Nothing here creates a tag or touches a branch.
```
git.exe fetch --prune origin
git.exe ls-remote --heads origin | Sort-Object > $env:TEMP\heads-before.txt
git.exe ls-remote --tags origin "refs/tags/archive/*" > $env:TEMP\tags-before.txt
(Get-Content $env:TEMP\tags-before.txt).Count          # expect 0: any archive/* tag already there STOPS the run (no overwrite)
(Get-Content $env:TEMP\heads-before.txt).Count         # expect 26 (v2 STOP RULE, s1 v2)
```
Check the keep set is present and unchanged: main = 847706a7f9b3d3d50cef0c5807b6be408914d3ab (or newer; if moved, report it), engine-cycle-integration = 08c2fd183da1e0a4a7e900c343bb81c5290412f2, research/representational-drift-map = 81c1c3318b9cd097ae0a4e0d0b6bec04099f272f.

## 3. The families, their tags, and the commands
TAG SCHEME (a deviation from "one tag per family", stated plainly): a git tag points at ONE object, so a single `archive/<family>-<date>` cannot sit on every branch tip. Each branch gets its OWN lightweight tag under the family prefix: `archive/<family>-<date>/<branch-name>` (the family is the prefix; one tag per tip; `git tag --list "archive/<family>-<date>/*"` returns the family). Lightweight tags only (they preserve the exact tip; no message needed). A tag name collides only if two branches share a name, which cannot happen.
| Family | Prefix | Branches (LOCAL tips at last fetch; [V] = re-read in section 2) |
|---|---|---|
| numbered feature branches 2026-07/08 | `archive/numbered-0807` | 004-mujoco-so101-arm 878238ad848119428b5f02db76bf0240ca86467a (08-02); 014-live-sensor-transduction 1caa27651c6a29ad324a4b820c631777439144f3 (08-13); 015-resolve-weight-transport f8e29e4bb76dc4f4e461f36536a48943a790d1f7 (08-14); 016-tier-consistency-check 097bab0cf625938a0123e2a74cdca7d0895869af (08-13); 017-tier0-invariant-and-p0 93e14fab13effc761f25ce5eadc1b2dddb655574 (08-14); p4c-audit-refactor-20260805 bcad89eaf126f6e6490a6257ac35429e86cd2635 (08-05); claude/stoic-mestorf-856a5c 07ce495fe0f760500e50b45ec92b41679bef5fab (07-29) |
| rows/* (v2: DROPPED, not GitHub branches: stale local refs only) | none | no tag, no delete, nothing to run |
| cloud/* docs, preregs, probes 2026-10-28..11-03 | `archive/cloud-1028` | append-budget-seed-1029 c79dbf325114804945b0ca6372344fa654ca6095; docs-ci-claims-1029 c333346832e5e0dd5f132e0c5e7d23f578ca789b; docs-sweep-1028 2d6fad5064de74f7e7b68f8840c8193a36f43556; docs-sweep-1028-r1 1d5815c61f72e86cdf1cae92e2c1d5eb4849a77f; docs-sweep-1028-r2 d982f6194eef20d1d0bb348023d008af4fffd1cc; drift-d0-instrument-1102 53ebbc33ec9891ecfdc49706a750d6772728f39a (11-03); g9-critical-path-1029 44be6f5023af534d9e48da416010729fafc4029d; persist-learners-prereg-1028 3ced10dfea4510de9fb5df986ed7186b09e42263; plan-amend-sleep-1028 a85e05664b6afcfe9ca62e83cb61279321251f86; qaii-stack-repair-prereg-1029 e59679175d1ad58848f11faee1eabacdca89bd71; restart-probe-1028 a88938118cea6a911f960a1b95c2f5b0b33b33ff; session-record-1028 f6244ff69a866e0d210331a4e5f3eaca9b35e309 (11-02); winpaths-1028 c2e22fd86415e32cdae29aeb4d5cd41e1941a777; winpaths-1028-r1 73aaeb568fd5c49a361a357c207963b72305ddd0 (14 branches, confirmed by the orchestrator's v3 audit) |
| d1 | `archive/d1-1028` | d1/readout-staleness-prereg 2875259c9d6e2749b61005246b76ff544ee44622 |
| stale copy of int3 | `archive/int3-stale-1011` | claude/int3 58311d39716d63310d9856c3e34cd1ebf09b7126 (10-11; the LOCAL int3 is 53895374, a different, newer line: this remote copy is the one deleted) |
OWNER CAUTION before any `cloud/*` delete: the audit says their content was "folded or superseded per the 10-28/29 ledgers", which this plan did NOT re-verify; `cloud/session-record-1028` (11-02) and `cloud/drift-d0-instrument-1102` (11-03) are the newest and most likely to hold unfolded records. The archive tag keeps them reachable, so deleting the BRANCH loses nothing; but the owner may prefer to keep those two.

The run (one family at a time, abort on any non-zero exit). PowerShell, the branch list for a family taken from section 2's fresh output into `$fam` as objects with `.Name` and `.Sha` (the table above is only the expectation to compare against):
```
# A. refuse if a tag already exists locally or remotely, then tag each tip (lightweight)
foreach ($b in $fam) {
  $tag = "archive/$prefix/$($b.Name)"                         # e.g. archive/cloud-1028/cloud/docs-sweep-1028
  if (git.exe tag --list $tag) { throw "tag exists: $tag" }
  git.exe tag $tag $b.Sha; if ($LASTEXITCODE) { throw "tag failed: $tag" }
}
# B. push the family's tags (no force), then PROVE each landed at the same sha on the remote
git.exe push origin "refs/tags/archive/$prefix/*:refs/tags/archive/$prefix/*"; if ($LASTEXITCODE) { throw "push tags failed" }
$rtags = (git.exe ls-remote --tags origin "refs/tags/archive/$prefix/*") -join "`n"   # ONE string: -notmatch on an array filters it instead of returning a boolean
foreach ($b in $fam) { if ($rtags -notmatch ("(?m)^" + $b.Sha + "\s+refs/tags/archive/$prefix/" + [regex]::Escape($b.Name) + "$")) { throw "remote tag mismatch: $($b.Name)" } }
# C. only now delete the remote branches of the family, one push per branch
foreach ($b in $fam) { git.exe push origin --delete $b.Name; if ($LASTEXITCODE) { throw "delete failed: $($b.Name)" } }
```
Replace `$prefix` with the prefix column's text after `archive/` (for example `cloud-1028`). Step C runs ONLY if step B's remote check passed for EVERY branch of the family.

## 4. Verification (after each family, and once at the end)
Every deleted tip is reachable from a tag, and no keep-set branch changed:
```
foreach ($b in $fam) {
  $tagSha = git.exe rev-parse "refs/tags/archive/$prefix/$($b.Name)^{commit}"
  if ($tagSha -ne $b.Sha) { throw "tag does not point at the deleted tip: $($b.Name)" }
  if (-not (git.exe ls-remote --tags origin "refs/tags/archive/$prefix/$($b.Name)")) { throw "tag not on remote: $($b.Name)" }
  if (git.exe ls-remote --heads origin $b.Name) { throw "branch still on remote: $($b.Name)" }
}
git.exe ls-remote --heads origin | Sort-Object > $env:TEMP\heads-after.txt
# the diff of heads-before vs heads-after must be EXACTLY the deleted branches; main, engine-cycle-integration and research/representational-drift-map unchanged
Compare-Object (Get-Content $env:TEMP\heads-before.txt) (Get-Content $env:TEMP\heads-after.txt)
```
A tag count line at the end: `(git.exe ls-remote --tags origin "refs/tags/archive/*").Count` must equal the number of branches deleted. To undo a deletion (owner's choice): `git.exe push origin refs/tags/archive/<prefix>/<name>:refs/heads/<name>` recreates the branch at its old tip.

## 5. What this plan does not decide
Whether to delete at all (owner); what `engine-cycle-integration` is (owner); the real branch count and the rows/* names and tips (section 2's fresh output); whether the two newest cloud branches stay; whether to keep the audit's 30 or the 31/33 this plan's counts suggest. Nothing here was run.

## 6. v3 ADDITIONS (builder-1, on the orchestrator's D-458 ruling; v2 1ca3f3cc3a61 kept as ARCHIVE-PLAN.v2.1ca3f3cc3a61.md). Where s6-s9 differ from s1-s5, THESE govern. TEXT ONLY; nothing was executed; deletes remain OWNER-ONLY.
### 6.1 The per-branch table (reviewer-4's read-only verification #10275 against the LIVE remote: `git ls-remote --heads/--tags origin`, reachability by `merge-base --is-ancestor <tip> 847706a7`; 26 of 26 heads present with matching tips; 555 remote tags, 0 under refs/tags/archive/)
REACHABLE from origin/main 847706a7 (8 of the 23 stale tips; deleting them loses nothing even without a tag): the 7 early branches (004-mujoco-so101-arm 878238ad, 014-live-sensor-transduction 1caa2765, 015-resolve-weight-transport f8e29e4b, 016-tier-consistency-check 097bab0c, 017-tier0-invariant-and-p0 93e14fab, p4c-audit-refactor-20260805 bcad89ea, claude/stoic-mestorf-856a5c 07ce495f) and claude/int3 58311d39.
NOT REACHABLE (15 tips, 14 cloud/* + d1): the archive tag is the ONLY thing keeping them reachable, so a delete without a verified tag LOSES commits. Commits not in main per branch (counts may overlap between branches):
| branch | tip (8) | commits not in main |
|---|---|---|
| cloud/append-budget-seed-1029 | c79dbf32 | 7 |
| cloud/docs-ci-claims-1029 | c3333468 | 1 |
| cloud/docs-sweep-1028 | 2d6fad50 | 6 |
| cloud/docs-sweep-1028-r1 | 1d5815c6 | 11 |
| cloud/docs-sweep-1028-r2 | d982f619 | 12 |
| cloud/drift-d0-instrument-1102 | 53ebbc33 | 9 |
| cloud/g9-critical-path-1029 | 44be6f50 | 1 |
| cloud/persist-learners-prereg-1028 | 3ced10df | 2 |
| cloud/plan-amend-sleep-1028 | a85e0566 | 2 |
| cloud/qaii-stack-repair-prereg-1029 | e5967917 | 2 |
| cloud/restart-probe-1028 | a8893811 | 1 |
| cloud/session-record-1028 | f6244ff6 | 9 |
| cloud/winpaths-1028 | c2e22fd8 | 3 |
| cloud/winpaths-1028-r1 | 73aaeb56 | 4 |
| d1/readout-staleness-prereg | 2875259c | 5 |
The v2 text relied on "the archive tag keeps them reachable" (s1, s3); that is true ONLY if the tag is pushed AND verified on origin BEFORE the branch delete, which is what s6.2 makes the gate PER BRANCH. TAG COLLISIONS: none (0 tags under refs/tags/archive/); the v2 step A also refuses an existing tag.
### 6.2 The delete gate is PER BRANCH (replaces step C of s3; step B's family-level check stays as a first pass)
Before EACH `git push origin --delete <branch>`, the integrator READS `git.exe ls-remote --tags origin refs/tags/archive/<prefix>/<branch>` and the branch's own head, and the run proceeds ONLY if the tag line shows the SAME sha as the tip it is about to delete; the read is LOGGED (a timestamped line per branch in a log file). One branch, one gate; a failure stops that branch and the run (no further deletes in the family):
```
$log = "$env:TEMP\archive-delete-log.txt"
foreach ($b in $fam) {
  $tagRef = "refs/tags/archive/$prefix/$($b.Name)"
  $tagRead  = (git.exe ls-remote --tags  origin $tagRef) -join "`n"
  $headRead = (git.exe ls-remote --heads origin $b.Name) -join "`n"
  Add-Content $log ("{0} READ tag [{1}] head [{2}] want {3}" -f (Get-Date -Format o), $tagRead, $headRead, $b.Sha)
  if ($tagRead  -notmatch ("(?m)^" + $b.Sha + "\s+" + [regex]::Escape($tagRef) + "$")) { throw "gate: remote tag != tip, NOT deleting $($b.Name)" }
  if ($headRead -notmatch ("(?m)^" + $b.Sha + "\s+")) { throw "gate: head moved since tagging, NOT deleting $($b.Name)" }
  git.exe push origin --delete $b.Name; if ($LASTEXITCODE) { throw "delete failed: $($b.Name)" }
  Add-Content $log ("{0} DELETED {1}" -f (Get-Date -Format o), $b.Name)
}
```
The reads are `ls-remote` against the LIVE origin, never the local tag. The log is the evidence that each delete was preceded by its own read. Undo for any one branch: `git.exe push origin refs/tags/archive/<prefix>/<name>:refs/heads/<name>`.
### 6.3 engine-cycle-integration 08c2fd18 is KEEP, not stale (reviewer-4 #10275 (d))
It is a line of SIX commits on top of main that are NOT in main: 11-04 d31e68c3 "register canonical engine cycle integration", dee3a474, 1b1aaa4c, 72dd1f14 (docs: integration controls / stack blockers), 26501ed3 "fix: support bounded Engine grow retain and restore cycle"; 11-05 08c2fd18 "research: archive showcase protocols and evidence". All six are marked "NOT VERIFIED BY A BATTERY" and were authored by an identity different from the lane sessions (read `git log`). It carries ONE src fix (26501ed3) plus docs, so it is NOT stale and NOT in the delete set. OWNER QUESTION (three options): INTEGRATE it (through the local gate, which has not verified it), ARCHIVE it (tag it like the others, leave the branch or delete it later), or LEAVE it as it is. This plan does not touch it.
### 6.4 Deletes remain OWNER-ONLY
The plan, the tag pushes and every `push --delete` need the owner's explicit go for the named family or branch. The integrator runs s2 (pre-flight) and the tag steps only after that go; a tag push is outward-facing and is not authorised by the plan being agreed.
