# Load-Time Commands

A `SKILL.md` can run a shell command as it loads. The output replaces the command before the agent reads the skill, so the agent starts with a fact instead of having to remember to check it.

```markdown
Today: !`date +%F`
```

The agent reads `Today: 2026-03-14`.

## When to use it

Use it for a small fact that is **needed every time, cheap to get, and changes what the agent does**.

| Use case | Line in SKILL.md | Runs in |
|---|---|---|
| Date math, "this week", file names | ``Today: !`date +%F` `` | Claude Code, Hermes |
| Different steps per machine | ``This machine: !`hostname -s 2>/dev/null \|\| echo unknown` `` | Claude Code, Hermes |
| Is a needed tool installed? | ``ffmpeg: !`command -v ffmpeg >/dev/null 2>&1 && echo installed \|\| echo missing` `` | Both; Claude Code needs `allowed-tools: Bash(command -v *)` |
| Is a local service up? | ``API: !`curl -fsS -m 3 -o /dev/null http://127.0.0.1:8080/ && echo up \|\| echo down` `` | Both; Claude Code needs `allowed-tools: Bash(curl *)` |
| State of the user's project | ``Changes: !`git status --short 2>/dev/null \| head -20 \|\| true` `` | Claude Code only (see "Working folder") |

Don't use it for:

- anything that writes, sends, deletes or costs money: it runs on every load, even when the user only asked a question
- secrets: the output goes into the conversation
- slow or large output: tell the agent to run the command when it needs it
- facts only some runs need
- hiding a skill or protecting private content: the agent still sees the whole skill

## Always handle "it didn't run"

Some runtimes don't run the command, so every use needs a line that covers it.

| Runtime | What the agent sees |
|---|---|
| Claude Code | The output |
| Claude Code, skill synced from a claude.ai account (terminal, VS Code) | Usually the output; can also be the command as plain text (per the docs). Ran in `claude -p` on 2.1.358 |
| Claude Code with `disableSkillShellExecution`, Cowork | A "disabled by policy" message (per the docs) |
| Hermes with `skills.inline_shell: true` | The output |
| Hermes by default, and community-hub skills | The command as plain text |
| Claude chat (web, phone) | The command as plain text (per the docs) |

Example with every case covered:

```markdown
## Host check

This machine: !`hostname -s 2>/dev/null || echo unknown`

- **build-server:** follow the server steps.
- **A command or an error instead of a name:** run `hostname -s` yourself, then use the matching line.
- **Any other name, or you can't run commands:** say this skill only works on build-server, and stop.
```

## Differences that break skills

- **Working folder.** Claude Code runs the command in the session's current directory, normally the user's project; it moves with `cd`. Hermes runs it in the skill's own folder, so `git status`, `ls` and relative paths describe the skill, not the project. If the skill is linked from a git checkout, `git status` reports on that checkout and looks believable. For project state in a skill both runtimes use, tell the agent to run the command.
- **Failures.** In Claude Code a non-zero exit stops the whole skill from loading, except exit 1 from search and comparison commands. End with a fallback such as `|| true` or `|| echo unknown`. Hermes inserts the error text instead.
- **Permissions.** Claude Code checks each part of the command. If one part needs approval, the skill doesn't load and a fallback doesn't help. Simple read-only commands (`date`, `hostname`, `git status`) passed under default permissions; `curl`, `python3` and `command -v` didn't. Pre-approve only what the line needs with `allowed-tools`. In auto mode the skill still loads, with an instruction to run the command first (per the docs).
- **Bundled scripts.** Claude Code uses `${CLAUDE_SKILL_DIR}` and Hermes uses `${HERMES_SKILL_DIR}`, and neither knows the other's. In a skill both use, have the agent run the script as a normal step.

## Syntax rules

- Put it in the **body of `SKILL.md`**. Files in `references/` are not processed. In frontmatter, Claude Code leaves it as text in `description` and never shows the agent `compatibility`.
- Put a space or a line start before the exclamation mark. Claude Code requires it; Hermes doesn't.
- Keep it on one line, with no backticks inside. Claude Code also has a fenced multi-line form (a code block opened with three backticks and an exclamation mark), which Hermes ignores.
- **Avoid accidents.** In Hermes, an exclamation mark directly before a backtick starts a command anywhere in `SKILL.md`, up to the next backtick on that line, including in tables and code samples. Write such text without the backticks, or move the sample to `references/`.

## Test it

1. Load the skill in each runtime it targets and read what replaced the command.
2. In Claude Code, test with default permissions. Your own settings may already allow the command:
   `claude -p "/<skill>" --setting-sources project --permission-mode default`
3. Test the case where it didn't run: turn the feature off, or read the raw file as Claude chat would.

Docs: <https://code.claude.com/docs/en/skills>
