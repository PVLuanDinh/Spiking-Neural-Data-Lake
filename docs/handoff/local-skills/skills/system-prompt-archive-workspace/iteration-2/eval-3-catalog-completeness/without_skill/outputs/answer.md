# Products that ship tool/function definitions in a SEPARATE file

Across the CL4R1T4S archive (`D:\AI project\CL4R1T4S`), **five products** split their tool, function, or command definitions into a dedicated file that is separate from the main system prompt. In every other product, the tool schemas (when present at all) are embedded inline in the single system-prompt file.

| Product | Separate tool/function definition file | Companion main system-prompt file |
|---|---|---|
| **Cursor** | `D:\AI project\CL4R1T4S\CURSOR\Cursor_Tools.md` | `Cursor_2.0_Sys_Prompt.txt` / `Cursor_Prompt.md` |
| **Devin** | `D:\AI project\CL4R1T4S\DEVIN\Devin_2.0_Commands.md` | `Devin_2.0.md` / `Devin2_09-08-2025.md` |
| **Manus** | `D:\AI project\CL4R1T4S\MANUS\Manus_Functions.txt` | `Manus_Prompt.txt` |
| **Replit** | `D:\AI project\CL4R1T4S\REPLIT\Replit_Functions.md` | `Replit_Agent.md` |
| **Windsurf** (Cascade) | `D:\AI project\CL4R1T4S\WINDSURF\Windsurf_Tools.md` | `Windsurf_Prompt.md` |

## Evidence

For each of the five, the dedicated file holds the actual tool/function/command definitions while the companion system-prompt file carries persona, behavioral rules, and tool-*usage* guidance but contains essentially no tool schemas:

- **Cursor** — `Cursor_Tools.md` is a numbered catalog of tools (`codebase_search`, `read_file`, ...). The main `Cursor_2.0_Sys_Prompt.txt` has zero inline tool schemas (only a `<tool_calling>`-style behavioral reference).
- **Devin** — `Devin_2.0_Commands.md` opens with "# Command Reference" and defines each command (`<think>`, reasoning/shell commands, etc.) with descriptions and parameters. `Devin_2.0.md` / `Devin2_09-08-2025.md` are the prose system prompts.
- **Manus** — `Manus_Functions.txt` is "## Function Calls and Tools / Functions Available in JSONSchema Format" containing JSON-schema function objects (`idle`, `message_*`, ...). `Manus_Prompt.txt` holds only identity and `<tool_use_rules>` behavioral text.
- **Replit** — `Replit_Functions.md` is "Available Functions" listing JSON-schema objects (`restart_workflow`, `search_filesystem`, ...). `Replit_Agent.md` is the role/system prompt.
- **Windsurf** — `Windsurf_Tools.md` is a `{functions}` block of JSON-schema tool objects (`browser_preview`, ...). `Windsurf_Prompt.md` is the Cascade persona prompt with only a `<tool_calling>` rules reference.

## Note on what does NOT qualify

Several products contain rich tool/function schemas, but **inline in their single system-prompt file**, so they are not "separate-file" cases — e.g. Anthropic's `Claude-Opus-4.7.txt`, Meta's `Muse_Spark_Apr-08-26.txt`, xAI's `GROK-4.20.mkd` (all embed `"parameters"`/`"name"`/`"description"` schema blocks inline), and Cline's `Cline.md` (defines tools inline under its "TOOL USE" section).

DIA also has two files (`Dia_CodingSkill.txt`, `Dia_DraftSkill.txt`), but these are two *skill* instruction documents, not a system-prompt-plus-separate-tools split, so DIA is not counted.

**Answer: Cursor, Devin, Manus, Replit, and Windsurf** ship their tool/function/command definitions in a separate file rather than inline in the main system prompt.
