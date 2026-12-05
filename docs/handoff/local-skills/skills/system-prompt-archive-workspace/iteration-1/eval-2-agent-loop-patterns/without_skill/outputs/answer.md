# How shipping coding agents structure the agent loop and stop conditions

Below are the concrete patterns used by **Devin**, **Cline**, and **OpenAI Codex**, pulled from their actual (community-extracted) system prompts. Each pattern is cited to the source file so you can verify the wording. After the per-agent breakdown there's a synthesized template you can borrow directly.

> Source files (CL4R1T4S corpus):
> - `DEVIN/Devin2_09-08-2025.md`
> - `CLINE/Cline.md`
> - `OPENAI/Codex.md` and `OPENAI/Codex_Sep-15-2025.md`
>
> Provenance note: these are community-extracted prompts, high-signal but not officially published. Treat exact wording as "very likely accurate," not authoritative.

---

## 1. The act-observe loop: one tool per step, never assume the result

All three agents run the same fundamental loop — **act, then observe the real result before the next action** — but Cline states it most explicitly.

**Cline** (`CLINE/Cline.md`, "TOOL USE" and "OBJECTIVE" sections):

> "You can use one tool per message, and will receive the result of that tool use in the user's response. You use tools step-by-step to accomplish a given task, with each tool use informed by the result of the previous tool use."

And in its OBJECTIVE section it spells out the loop as numbered steps:

> "1. Analyze the user's task and set clear, achievable goals to accomplish it. Prioritize these goals in a logical order.
> 2. Work through these goals sequentially, utilizing available tools one at a time as necessary. Each goal should correspond to a distinct step in your problem-solving process.
> 3. Before calling a tool, do some analysis within `<thinking></thinking>` tags... go through each of the required parameters of the relevant tool and determine if the user has directly provided or given enough information to infer a value."

The single most reusable rule from Cline:

> "Do not assume the outcome of any tool use. Each step must be informed by the previous step's result."

**Why borrow it:** forcing one tool call per turn and a mandatory observation step prevents the agent from hallucinating a chain of successful actions it never verified. The `<thinking>` pre-flight check (do I have every required parameter, or do I need to ask?) is what gates the loop and avoids garbage tool calls.

---

## 2. Explicit modes that gate when the agent is allowed to edit

Both Devin and Cline separate **gathering/planning** from **executing**, and make the mode an explicit state the agent must track. This is the strongest pattern for preventing premature edits.

**Devin** (`DEVIN/Devin2_09-08-2025.md`, "Modes" section) uses three modes — `planning`, `standard`, `edit`:

> "You are always either in 'planning', 'standard', or 'edit' mode. The user will indicate to you which mode you are in before asking you to take your next action."
>
> - planning: "your job is to gather all the information you need to fulfill the task... search and understand the codebase... If you cannot find some information, believe the user's task is not clearly defined, or are missing crucial context or credentials you should ask the user for help. Don't be shy. Once you have a plan that you are confident in, call the suggest_plan command. At this point, you should know all the locations you will have to edit."
> - standard: "Do NOT jump straight into making changes when reacting to such new information unless it is trivial. Instead, take your time, take a step back, and thoroughly investigate any relevant files." Also: "output an updated todo list anytime you can cross something off or discover you need to add something."
> - edit: entered only "right after you suggested and they approved your plan"; "you must execute all the file modifications that you listed in your plan. Execute all edits at once." You leave edit mode by emitting a response with no file-modifying commands.

**Cline** (`CLINE/Cline.md`) uses two modes — PLAN MODE and ACT MODE — with a hard gate:

> "CRITICAL: You must complete your information gathering (reading files, exploring the codebase) BEFORE using this tool. The user expects to see a well thought-out plan based on actual analysis, not intentions."

**Why borrow it:** an explicit mode variable is a cheap, legible stop-gate. The agent literally cannot edit until it has transitioned to an editing mode, and that transition is conditioned on "I've done the analysis and have a plan." It also gives you a natural place to require a **todo list** that gets updated each turn — a lightweight progress ledger that keeps a long loop from drifting.

---

## 3. Stop conditions: an explicit "done" signal, then hand back control

None of these agents "just stop." Each has a **dedicated terminal action** that signals completion and yields control to the user, rather than trailing off.

**Devin** (`DEVIN/Devin2_09-08-2025.md`, "Completion" section):

> "Once you completed the task, you are expected to stop and wait for further instructions. You have three options to do that:
> - tell the user you are done and set `block_on_user_response="DONE"`
> - tell the user you are done without `block_on_user_response="DONE"` and use `<wait on="user"/>` immediately after.
> - tell the user you are done... take some other actions (e.g. cleanup), and then send another message... with `block_on_user_response="DONE"`."

Devin uses the same blocking mechanism for being **stuck** as for being **finished** — `block_on_user_response` carries either `BLOCKED` or `DONE` (`DEVIN/...`, "When to Communicate with User"):

> "You must use the `block_on_user_response` for your `message_user` command to indicate when you are BLOCKED or DONE."

**Cline** (`CLINE/Cline.md`, `attempt_completion` tool):

> "Once you've received the results of tool uses and can confirm that the task is complete, use this tool to present the result of your work to the user. Optionally you may provide a CLI command to showcase the result of your work."
>
> "IMPORTANT NOTE: This tool CANNOT be used until you've confirmed from the user that any previous tool uses were successful."

**Codex** (`OPENAI/Codex.md`, "Instructions" / "Git instructions") — the cloud agent has a different terminal contract: the "done" state is a **clean, committed git worktree**, not a chat message:

> "Wait for all terminal commands to be completed (or terminate them) before finishing."
> "Use git to commit your changes... Check `git status --short` to confirm your commit. You must leave your worktree in a clean state... Only committed code will be evaluated."

**Why borrow it:** make completion an explicit, machine-checkable signal — a `done` tool call, a blocking flag, or a defined end-state (clean worktree). The valuable Cline detail is the **precondition**: you may not emit "done" until the prior tool results have actually come back successful. That closes the loop where an agent claims success on an action whose result it never saw.

---

## 4. Verification before declaring done

Every one of these agents requires checks to run *before* completion, not after.

- **Devin** (`DEVIN/...`, "Approach to Work"): "If you are provided with commands to run lint, unit tests, or other checks, **run them before submitting changes**." Plus a strong anti-cheat rule: "When struggling to pass tests, **never modify the tests themselves**, unless your task explicitly asks you to... Always first consider that the root cause might be in the code you are testing rather than the test itself."
- **Codex** (`OPENAI/Codex.md`): "If pre-commit fails, fix issues and retry" and "Wait for all terminal commands to be completed... before finishing." Completion is blocked on a clean, passing commit.
- **Cline**: the loop itself enforces it — `attempt_completion` is gated on prior tool results having succeeded, and the post-tool result the agent receives explicitly includes linter output to react to.

**Why borrow it:** wire the verification step into the stop condition. "Done" should mean "checks ran and passed," not "I think I'm finished." Add the test-integrity rule too — agents will otherwise "fix" a failing test by deleting its assertions.

---

## 5. When to ask the user vs. proceed autonomously

The agents are deliberately biased toward autonomy, but each enumerates the *specific* triggers that justify interrupting the user.

**Devin** (`DEVIN/...`, "When to Communicate with User") lists exactly when to surface a message:

> - "When encountering environment issues"
> - "To share deliverables / download links with the user"
> - "When critical information cannot be accessed through available resources"
> - "When requesting permissions or keys from the user"

And on environment problems specifically (`DEVIN/...`, "Approach to Work"):

> "When facing environment issues, report them to the user using the `<report_environment_issue>` command. Then, find a way to continue your work without fixing the environment issues, usually by testing using the CI rather than the local environment. **Do not try to fix environment issues on your own.**"

In **planning mode**, Devin is told to ask freely — "If you cannot find some information, believe the user's task is not clearly defined, or are missing crucial context or credentials you should ask the user for help. **Don't be shy.**" — but in **standard mode** it's told not to over-react to new input: "Do NOT jump straight into making changes... unless it is trivial."

**Cline** has a dedicated `ask_followup_question` tool but reserves it for genuine ambiguity, and in PLAN MODE requires real investigation before asking ("a well thought-out plan based on actual analysis, not intentions").

**Why borrow it:** give an explicit, short allow-list of "interrupt the human" triggers (missing credentials/permissions, blocking environment failures, genuinely ambiguous requirements, irreversible/destructive actions). Pair it with "otherwise, keep working" so the agent doesn't stall on every minor uncertainty. Devin's split — ask freely while planning, act decisively while executing — is a clean way to phase this.

---

## 6. Reporting / citation discipline at the end

- **Codex** (`OPENAI/Codex_Sep-15-2025.md`, "Citations instructions") requires the final answer to cite exact file/line ranges and terminal output chunks, e.g. `【F:<file_path>†L<line_start>-L<line_end>】`, so every claim in the summary is traceable to a real artifact.
- **Cline** has `attempt_completion` "present the result of your work" and optionally a CLI command to demonstrate it.
- **Devin** closes with a `message_user` carrying the `DONE` flag.

**Why borrow it:** a structured final report — what changed, where (file/line citations), how it was verified — beats a prose "I'm done." Codex's citation format is worth copying if your agent operates over a codebase.

---

## A borrowable template

Combining the strongest pieces of all three:

```
AGENT LOOP
1. Understand. Read the request. If a required input is missing or the goal is
   ambiguous, ASK now (see stop/ask conditions). Otherwise continue.
2. Plan (PLAN/planning mode). Gather context by reading the codebase BEFORE
   proposing edits. Produce a plan that names every file you will touch, plus a
   todo list. Do not edit yet.
3. Execute (ACT/edit mode), one tool call per step:
   a. Before each call, in a thinking block, confirm you have every required
      parameter; if not, infer it from context or ask.
   b. Make exactly one tool call.
   c. Observe the actual result. NEVER assume a tool succeeded — read its output.
   d. Update the todo list (cross off done items, add newly discovered ones).
4. Verify. Run lint / tests / build that the project provides. If they fail, fix
   the code and retry — never weaken or delete tests to make them pass.

STOP / ASK CONDITIONS
- Emit the explicit DONE signal only when: the task is complete AND verification
  passed AND every prior tool result came back successful. Then hand control back
  to the user; do not start new work.
- Interrupt the user (BLOCKED) only for: missing credentials/permissions, a
  blocking environment failure you cannot work around, genuinely ambiguous
  requirements, or a destructive/irreversible action needing approval.
- Otherwise, keep going autonomously. Do not stall on minor uncertainty.

FINAL REPORT
- State what changed, cite exact files/lines, and state how you verified it.
```

### Where each line comes from
- One-tool-per-step + "never assume the result" + `<thinking>` parameter check → **Cline** (`CLINE/Cline.md`).
- Plan-before-edit gate, explicit modes, living todo list, "run checks before submitting," "never modify the tests" → **Devin** (`DEVIN/Devin2_09-08-2025.md`).
- Explicit DONE/BLOCKED terminal signal that yields control; enumerated "when to communicate" triggers → **Devin** (Completion + When to Communicate).
- `attempt_completion` gated on prior tool success → **Cline**.
- Clean-committed-worktree as the done-state, "wait for terminal commands before finishing," "pre-commit must pass" → **Codex** (`OPENAI/Codex.md`).
- File/line citation format in the final answer → **Codex** (`OPENAI/Codex_Sep-15-2025.md`).
