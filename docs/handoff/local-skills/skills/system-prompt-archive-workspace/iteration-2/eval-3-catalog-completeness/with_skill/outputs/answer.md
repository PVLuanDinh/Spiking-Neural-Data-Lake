# Products that ship tool/function definitions in a SEPARATE file

Across the entire CL4R1T4S archive (`D:\AI project\CL4R1T4S`, 68 files), **five products** keep their tool / function / command definitions in a dedicated file rather than embedding the schemas inline in the main system prompt. In every case the main prompt file contains no tool schemas — they live only in the companion file.

| Product | Separate tool/function file | Companion main prompt (no inline tools) |
|---|---|---|
| **Cursor** | `CURSOR/Cursor_Tools.md` | `CURSOR/Cursor_2.0_Sys_Prompt.txt`, `CURSOR/Cursor_Prompt.md` |
| **Windsurf (Cascade)** | `WINDSURF/Windsurf_Tools.md` | `WINDSURF/Windsurf_Prompt.md` |
| **Manus** | `MANUS/Manus_Functions.txt` | `MANUS/Manus_Prompt.txt` |
| **Replit (Agent)** | `REPLIT/Replit_Functions.md` | `REPLIT/Replit_Agent.md`, `REPLIT/Replit_Initial_Code_Generation_Prompt.md` |
| **Devin** | `DEVIN/Devin_2.0_Commands.md` | `DEVIN/Devin_2.0.md`, `DEVIN/Devin2_09-08-2025.md` |

All paths are relative to the corpus root `D:\AI project\CL4R1T4S`.

## Per-product detail

- **Cursor** — `CURSOR/Cursor_Tools.md` lists 10 tools in a prose/markdown "Available Tools" format: `codebase_search`, `read_file`, `run_terminal_cmd`, `list_dir`, `grep_search`, `edit_file`, `file_search`, `delete_file`, `reapply`, `web_search`. Neither main prompt file embeds these definitions.

- **Windsurf** — `WINDSURF/Windsurf_Tools.md` (~25 KB) is a JSONSchema `{functions}` block defining 19 tools (e.g. `browser_preview`, `codebase_search`, `grep_search`, `replace_file_content`, `run_command`, `write_to_file`, `view_file`). The main `Windsurf_Prompt.md` has zero inline schemas.

- **Manus** — `MANUS/Manus_Functions.txt` (~26 KB) is an explicit "Function Calls and Tools / Functions Available in JSONSchema Format" file defining 27 functions (e.g. `idle`, `message_ask_user`, `shell_exec`, `file_read`, `info_search_web`, the `browser_*` family, `deploy_apply_deployment`). The main `Manus_Prompt.txt` carries none of these schemas.

- **Replit** — `REPLIT/Replit_Functions.md` (~21 KB) is an "Available Functions" file with 18 JSONSchema function definitions (e.g. `restart_workflow`, `search_filesystem`, `packager_tool`, `execute_sql_tool`, `str_replace_editor`, `bash`, `ask_secrets`). The `Replit_Agent.md` prompt does not embed them.

- **Devin** — `DEVIN/Devin_2.0_Commands.md` (~30 KB) is a "Command Reference" file grouping the agent's commands by category (Reasoning, Shell, Editor, Search, LSP, Browser, Deployment, User-interaction, Plan, Misc). The `Devin_2.0.md` main prompt references the commands but does not define them inline.

## Contrast: products that keep tools INLINE (not part of the answer, for grounding)

The opposite pattern — tool/function schemas embedded directly in the main system prompt — appears in, for example, `ANTHROPIC/Claude-Design-Sys-Prompt.txt`, `ANTHROPIC/Claude_Opus_4.6.txt`, `ANTHROPIC/Claude-Opus-4.7.txt`, `META/Muse_Spark_Apr-08-26.txt`, and `XAI/GROK-4.20.mkd`. These vendors do **not** ship a separate tool file, so they are excluded from the list above.

## Method / caveats

Determined by walking the full corpus tree and, for each candidate, (1) confirming the companion file actually contains tool/function/command definitions and (2) confirming the corresponding main prompt has no inline tool schemas. Only files that genuinely exist in the archive are listed. Provenance of the archive is community-extracted and unverified, but the split-file structure is directly observable in the file layout.
