# Local Claude skills for SNDL threads (draft, uncertified, never to main)

Read this first. Uploaded 2026-12-05 at the owner's request (project chat 17:52Z-17:54Z:
"I approve for all claude skills import from local machine", "All of the skills, every skill",
"All threads both cloud or local must run SNDL Protocol skills"). These are copies of the skills
on the owner's machine (`~/.claude/skills/` and plugin caches) so cloud threads can read and follow
them. They are text only. `docs/POLICIES.md` outranks every skill here.

## SNDL Protocol: what a thread runs at start, restart and every compaction

1. Declare the route in one line: `route: sndl-reload -> memory + j-space (context: SNDL)`.
2. Read every SNDL Protocol skill below, in this order, and follow it for the session:
   j-space, karpathy-guidelines, thinking-pre-mortem, thinking-red-team, thinking-steel-manning,
   thinking-map-territory, hub, raising-ambition (self-apply mode), task-observer, agent-fleet,
   ponytail (level ultra), i-have-adhd (always on; it shapes every user-facing message).
3. Read `docs/POLICIES.md` from the file: P2, P3, P8 with its amendment, the cross-cutting
   invariants. Then PLAN-FINAL Part I (`specs/022-unified-brain-arc/PLAN-FINAL-2026-09-02.md`).
4. Ground truth: origin heads of the branches you work on.
5. Say in one line to the person that the protocol ran, then resume.

Cloud gaps, said plainly: the local protocol also reads memory files (START-HERE, handoff, the
seed board) and claude-mem. Those are NOT uploaded (owner data, board and memory content stay off
GitHub). A cloud thread asks the coordinator for anything it needs from them. Local hooks
(routing gate, task-observer storage, the policy manifest) do not run in the cloud either: follow
the skill text by hand. Paths in the skills that start with `~` mean the owner's home folder.

## Skills in `skills/`

| Skill | Path | Role |
|---|---|---|
| j-space | skills/j-space/ | multi-step reasoning and planning |
| karpathy-guidelines | skills/karpathy-guidelines/ | coding discipline (from the andrej-karpathy-skills plugin 1.0.0) |
| thinking-pre-mortem | skills/thinking-pre-mortem/ | failure analysis before acting |
| thinking-red-team | skills/thinking-red-team/ | adversarial check |
| thinking-steel-manning | skills/thinking-steel-manning/ | strongest form of the other view |
| thinking-map-territory | skills/thinking-map-territory/ | model vs reality check |
| hub | skills/hub/ | skill router (CATALOG.md is generated locally) |
| raising-ambition | skills/raising-ambition/ | self-apply mode before each prereg |
| task-observer | skills/task-observer/ | logs where skills went wrong (log dir is local only) |
| agent-fleet | skills/agent-fleet/ | message board + lane fleet (binary needs WSL/tmux, not uploaded) |
| ponytail | skills/ponytail/ | minimum-code discipline, level ultra |
| i-have-adhd | skills/i-have-adhd/ | output shape for the owner (from the i-have-adhd plugin 0.3.0) |
| webgrab | skills/webgrab/ | web fetching when WebFetch is blocked (scripts need the local venv) |

## Left out on purpose

- Binaries: `agent-fleet/scripts/bin/fleetcore` and `fleetcore.exe`, `webgrab/bin/obscura/*.exe` (about 160 MB).
- Generated or backup files: `webgrab/graphify-out/` (a local graph full of machine paths),
  `hub/*.bak-*` backups.
- `.git` folders, caches, logs.
- Edited: the owner's Windows home path is replaced by `~` in 6 files. The scan found no API keys,
  tokens, passwords or private keys (the only password-shaped text is a `user@example.com` sample
  in a webgrab reference).

## Everything else

The rest of the local skills sit beside the SNDL ones: all other user skills in `skills/` (claude.ai-synced ones in `skills/synced/`), plugin skills in `plugin-skills/<plugin>/<skill>/` (newest cached version), and slash commands in `commands/`. `INVENTORY.md` lists every one with file count and size, and every file left out with its reason. The second scan found no real secrets: only placeholders (`your_api_key_here`, `your-bearer-token`, `mysecretpassword` in a "never do this" example), one fake test key in a claude-mem test, and public author emails in font licences and one third-party README.
