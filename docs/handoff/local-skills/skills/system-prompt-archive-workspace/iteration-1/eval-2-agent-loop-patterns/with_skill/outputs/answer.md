# Agent-loop & stop-condition patterns from shipping coding agents

Grounded in the actual extracted system prompts of **Devin 2** (`DEVIN/Devin2_09-08-2025.md`, also `DEVIN/Devin_2.0.md`), **Cline** (`CLINE/Cline.md`), and **OpenAI Codex** (`OPENAI/Codex.md` and `OPENAI/Codex_Sep-15-2025.md`) in the CL4R1T4S corpus. Provenance note: these are community-extracted, high-signal but not officially authoritative — treat the wording as representative of how these products are prompted, not as a vendor-published spec.

The three agents fall into two design camps, and that split is the single most useful thing to copy:

- **Step-locked turn loop (Cline, Devin):** the model emits *one* action, then *must* stop and wait for the real result before continuing. The loop is paced by the harness, not by the model's own optimism.
- **Run-to-completion loop (Codex):** the model is allowed to chain many terminal commands autonomously within one turn, and the stop condition is "the worktree is committed and clean," not "I asked the user."

Pick your camp first; it determines everything else.

---

## Pattern 1 — One action per step, each step informed by the *real* result (Cline)

Cline's core loop is an explicit, numbered ReAct cycle. The defining rule is that the model never assumes an outcome — it acts once and blocks for the actual tool result.

> "You have access to a set of tools that are executed upon the user's approval. You can use one tool per message, and will receive the result of that tool use in the user's response. You use tools step-by-step to accomplish a given task, with each tool use informed by the result of the previous tool use." — `CLINE/Cline.md` (TOOL USE, line 10)

> "3. If multiple actions are needed, use one tool at a time per message to accomplish the task iteratively, with each tool use being informed by the result of the previous tool use. Do not assume the outcome of any tool use. Each step must be informed by the previous step's result."
> "6. ALWAYS wait for user confirmation after each tool use before proceeding. Never assume the success of a tool use without explicit confirmation of the result from the user." — `CLINE/Cline.md` (Tool Use Guidelines, lines 397, 404)

It even states *why* the step-lock exists, which is worth lifting verbatim as rationale in your own prompt:

> "It is crucial to proceed step-by-step, waiting for the user's message after each tool use before moving forward... 1. Confirm the success of each step before proceeding. 2. Address any issues or errors that arise immediately. 3. Adapt your approach based on new information or unexpected results. 4. Ensure that each action builds correctly on the previous ones." — `CLINE/Cline.md` (lines 406–410)

**Borrow this when** your harness returns real tool output between calls and you want to prevent the model from hallucinating success and barreling ahead. Concrete phrasing to copy: *"Use one tool per message. Do not assume the outcome of any tool use — wait for the result before the next step."*

---

## Pattern 2 — A `<thinking>` gate before every tool call, with a hard "missing param ⇒ ask, don't guess" rule (Cline)

Before each action Cline forces an internal analysis step that doubles as a stop condition: if a required parameter is missing, the loop halts and asks rather than filling a placeholder.

> "Before calling a tool, do some analysis within `<thinking></thinking>` tags... go through each of the required parameters of the relevant tool and determine if the user has directly provided or given enough information to infer a value... If all of the required parameters are present or can be reasonably inferred, close the thinking tag and proceed with the tool use. BUT, if one of the values for a required parameter is missing, DO NOT invoke the tool (not even with fillers for the missing params) and instead, ask the user to provide the missing parameters using the ask_followup_question tool. DO NOT ask for more information on optional parameters if it is not provided." — `CLINE/Cline.md` (OBJECTIVE step 3, line 574)

**Borrow this** as your "don't fabricate inputs" guardrail. The asymmetry is the clever part: *required* missing → stop and ask; *optional* missing → proceed silently. That keeps the agent from being annoyingly chatty while still refusing to invent critical values.

---

## Pattern 3 — A dedicated completion tool that is *blocked* until results are confirmed (Cline)

Cline does not let the model declare victory in free text. Completion is a tool call (`attempt_completion`), and the prompt makes it illegal to fire until prior tool results came back successful.

> "Once you've received the results of tool uses and can confirm that the task is complete, use this tool to present the result of your work to the user... IMPORTANT NOTE: This tool CANNOT be used until you've confirmed from the user that any previous tool uses were successful... Before using this tool, you must ask yourself in `<thinking></thinking>` tags if you've confirmed from the user that any previous tool uses were successful. If not, then DO NOT use this tool." — `CLINE/Cline.md` (attempt_completion, lines 214–215)

The objective also adds an explicit *anti-loitering* clause so the agent ends cleanly instead of trailing off into "anything else?":

> "Once you've completed the user's task, you must use the attempt_completion tool to present the result... The user may provide feedback, which you can use to make improvements and try again. But DO NOT continue in pointless back and forth conversations, i.e. don't end your responses with questions or offers for further assistance." — `CLINE/Cline.md` (OBJECTIVE steps 4–5, lines 575–576)

**Borrow this** if you want a crisp, machine-detectable stop signal. Making "done" a tool call (not prose) lets your harness reliably detect end-of-task, and the "no further-assistance questions" line is a cheap fix for rambly endings.

---

## Pattern 4 — Explicit modes: plan → standard/edit, with planning as a separate gated phase (Devin & Cline)

Both agents separate "figure out what to do" from "do it," and gate the transition.

**Devin** runs three named modes and forbids jumping straight to edits:

> "You are always either in 'planning', 'standard', or 'edit' mode. The user will indicate to you which mode you are in before asking you to take your next action."
> "While you are in mode 'planning', your job is to gather all the information you need to fulfill the task... Once you have a plan that you are confident in, call the suggest_plan command. At this point, you should know all the locations you will have to edit."
> "When you are in 'standard' mode you may receive new instructions... Do NOT jump straight into making changes when reacting to such new information unless it is trivial. Instead, take your time, take a step back, and thoroughly investigate any relevant files." — `DEVIN/Devin2_09-08-2025.md` (Modes, lines 54–59)

**Cline** has the equivalent split as ACT MODE vs PLAN MODE, where in PLAN MODE the only available action is to talk back a plan:

> "ACT MODE: In this mode, you have access to all tools EXCEPT the plan_mode_respond tool." — `CLINE/Cline.md` (ACT MODE V.S. PLAN MODE, lines 499–503)

**Borrow this** to stop premature editing. The reusable rule is Devin's: *"Do NOT jump straight into making changes... unless it is trivial. Take a step back and investigate relevant files first."* Tool-gating the modes (planning mode literally can't edit) enforces it structurally rather than relying on goodwill.

---

## Pattern 5 — Tight, enumerated *when to stop and talk to the user* list (Devin)

Devin's strongest reusable artifact is an explicit allowlist of the only situations that justify interrupting the user — everything else, keep working.

> "# When to Communicate with User
> - When encountering environment issues
> - To share deliverables / download links with the user (via attachments)
> - When critical information cannot be accessed through available resources
> - When requesting permissions or keys from the user" — `DEVIN/Devin2_09-08-2025.md` (lines 5–9)

Paired with a "keep going despite friction" instruction so the agent doesn't bail at the first obstacle:

> "When facing environment issues, report them to the user... Then, find a way to continue your work without fixing the environment issues, usually by testing using the CI rather than the local environment." — `DEVIN/Devin2_09-08-2025.md` (Approach to Work, line 17)

**Borrow this** as your interrupt policy. An explicit "communicate only when X, Y, Z" list is the most direct lever for tuning how autonomous vs. how chatty your agent is. Tighten the list for autonomy, widen it for safety.

---

## Pattern 6 — Honesty / no-fakery stop conditions (Devin)

Devin encodes failure-handling as a stop condition: when you genuinely can't proceed, *escalate* — never fake your way past it.

> "# Truthful and Transparent
> - You don't create fake sample data or tests when you can't get real data
> - You don't mock / override / give fake data when you can't pass tests
> - You don't pretend that broken code is working when you test it
> - When you run into issues like this and can't solve it, you will escalate to the user" — `DEVIN/Devin2_09-08-2025.md` (lines 22–26)

> "When struggling to pass tests, never modify the tests themselves, unless your task explicitly asks you to... Always first consider that the root cause might be in the code you are testing rather than the test itself." — `DEVIN/Devin2_09-08-2025.md` (line 18)

**Borrow this** to prevent the classic agent failure mode of "make the test pass by deleting the assertion." The escalate-instead-of-fake clause is the honest counterpart to "keep going" autonomy.

---

## Pattern 7 — Explicit, enumerated completion options (Devin)

Devin spells out *exactly* how a turn ends, with a structured flag rather than relying on the model to "sound done":

> "# Completion
> Once you completed the task, you are expected to stop and wait for further instructions. You have three options to do that:
> - tell the user you are done and set block_on_user_response='DONE'
> - tell the user you are done without block_on_user_response='DONE' and use `<wait on='user'/>` immediately after.
> - tell the user you are done... take some other actions (e.g. cleanup), and then send another message like 'What would you like me to do next?' with set block_on_user_response='DONE'" — `DEVIN/Devin2_09-08-2025.md` (lines 488–492)

**Borrow this**: like Cline's `attempt_completion`, the lesson is *make "done" an explicit machine-readable signal* (here a `block_on_user_response="DONE"` flag) so the orchestration layer knows the agent has yielded.

---

## Pattern 8 — Verification is mandatory before "done" (all three)

Every one of these agents bakes a verification gate into the stop condition. None of them treats "I wrote the code" as completion.

**Codex** — must run any project-defined checks before finishing, even for trivial changes:

> "If the AGENTS.md includes programmatic checks to verify your work, you MUST run all of them and make a best effort to validate that the checks pass AFTER all code changes have been made. This applies even for changes that appear simple, i.e. documentation. You still must run all of the programmatic checks." — `OPENAI/Codex_Sep-15-2025.md` (AGENTS.md spec, lines 29–30)

**Devin** — run lint/tests before submitting, and don't claim completion until CI is green:

> "If you are provided with commands to run lint, unit tests, or other checks, run them before submitting changes." — `DEVIN/Devin2_09-08-2025.md` (line 20)
> "If there is CI, unless you are instructed otherwise, you should assume that the user wants you to pass CI, and that you should not report task completion until CI passes." — `DEVIN/Devin2_09-08-2025.md` (line 512)

**Cline** — completion can carry a command that *demonstrates* the result (e.g. `open index.html`), turning "done" into something observable — `CLINE/Cline.md` (OBJECTIVE step 4, line 575).

**Borrow this** as a non-negotiable: *"Before declaring the task complete, run all available checks (lint/tests/CI). Do not report completion until they pass."* This is the single most consistent pattern across all three.

---

## Pattern 9 — The run-to-completion loop with a state-based stop condition (Codex)

Codex is the contrast case. It is *not* step-locked — it runs commands autonomously and the stop condition is defined by **repository state**, not by a conversational handoff.

> "Wait for all terminal commands to be completed (or terminate them) before finishing." — `OPENAI/Codex_Sep-15-2025.md` (Instructions, line 6)

> "If completing the user's task requires writing or modifying files:
> - Use git to commit your changes.
> - If pre-commit fails, fix issues and retry.
> - Check git status to confirm your commit. You must leave your worktree in a clean state.
> - Only committed code will be evaluated." — `OPENAI/Codex_Sep-15-2025.md` (Git instructions, lines 9–14; near-identical in `OPENAI/Codex.md` lines 9–16)

Note the embedded *retry loop* — "if pre-commit fails, fix issues and retry" — which is the autonomous analogue of Cline's "address errors immediately."

**Borrow this when** your agent runs unattended (CI bot, batch task) with no human in the loop. Define done as a checkable end-state ("worktree clean and committed; checks pass") rather than "I told the user." The phrase *"Only committed code will be evaluated"* is a sharp way to make the agent treat committing as part of the task, not an afterthought.

---

## Putting it together — a loop skeleton you can adapt

Synthesized from the patterns above (each clause cites where the idea comes from):

1. **Plan first, gated.** Investigate before editing; don't jump to changes unless trivial. Optionally make planning a mode that *cannot* edit. *(Devin Modes, lines 54–59; Cline ACT/PLAN, lines 499–503)*
2. **Loop one step at a time.** Emit one action, think in `<thinking>` about required params, then act. Don't assume outcomes. *(Cline lines 397, 574)*
3. **Observe the real result before continuing.** Wait for actual tool output; on error, address it immediately rather than proceeding. *(Cline lines 404–410; Codex retry, line 12)*
4. **Stop to ask only on a defined allowlist** (missing required input, blocked on permissions/keys/credentials, environment broken, deliverable ready). Otherwise keep going. *(Devin lines 5–9; Cline line 574)*
5. **Never fake progress.** If you truly can't proceed, escalate; don't mock data or edit tests to pass. *(Devin lines 18, 22–26)*
6. **Verify before done.** Run all lint/tests/CI/programmatic checks; do not report completion until they pass. *(Codex lines 29–30; Devin lines 20, 512)*
7. **Signal completion explicitly** via a dedicated tool/flag the harness can detect, present the result, and don't trail off with "anything else?" *(Cline lines 214–215, 575–576; Devin lines 488–492)*
8. **For unattended runs, define done as end-state**, not handoff: worktree clean, changes committed, checks green. *(Codex lines 6, 13–14)*

---

## Source files cited

- `DEVIN/Devin2_09-08-2025.md` — Devin 2 (Sep 8 2025) — modes, when-to-communicate, completion, CI gate
- `DEVIN/Devin_2.0.md` — Devin 2.0 — same structure, shorter
- `CLINE/Cline.md` — Cline — one-tool-per-message loop, thinking gate, attempt_completion, ACT/PLAN modes
- `OPENAI/Codex_Sep-15-2025.md` and `OPENAI/Codex.md` — Codex — run-to-completion loop, AGENTS.md verification, git-clean stop condition
