# Troubleshooting

Common issues and solutions, organized by symptom.

## Contents

- [Skill Never Loads Automatically](#skill-never-loads-automatically)
- [Skill Loads for Unrelated Queries](#skill-loads-for-unrelated-queries)
- [Skill Loads but MCP Calls Fail](#skill-loads-but-mcp-calls-fail)
- [Skill Executes but Results Are Inconsistent](#skill-executes-but-results-are-inconsistent)
- [Skill Performance is Slow or Degraded](#skill-performance-is-slow-or-degraded)
- [Skill Won't Upload](#skill-wont-upload)
- [Instructions Not Followed](#instructions-not-followed)
- [claude.ai upload says "Unexpected key(s) in SKILL.md frontmatter"](#claudeai-upload-says-unexpected-keys-in-skillmd-frontmatter)
- [Trigger optimization scores look wrong](#trigger-optimization-scores-look-wrong)

## Skill Never Loads Automatically

**Likely cause:** Description too generic or missing trigger phrases.

**Solutions:**
- Revise description to include specific trigger phrases users would say
- Add file types, tool names, and action verbs
- See `references/description-optimization.md` for good/bad examples
- Make description slightly "pushier" to combat undertriggering
- Include edge cases: "even if they don't explicitly mention X"

**Debug approach:** Ask the AI assistant: "When would you use the [skill name] skill?" It will quote the description back. Adjust based on what's missing.

**Important nuance:** AI assistants typically only consult skills for tasks requiring knowledge beyond what they can handle alone. A simple "read this PDF" may not trigger a PDF skill because the agent can handle it with basic tools. Skills trigger most reliably for specialized knowledge, unfamiliar APIs, domain-specific workflows, or uncommon formats.

## Skill Loads for Unrelated Queries

**Likely cause:** Description too broad, lacking scope boundaries.

**Solutions:**
- Add negative triggers:
  ```yaml
  description: Advanced data analysis for CSV files. Use for statistical
  modeling, regression, clustering. Do NOT use for simple data exploration
  (use data-viz skill instead).
  ```
- Narrow scope:
  ```yaml
  # Too broad
  description: Processes documents
  # Specific
  description: Processes PDF legal documents for contract review
  ```
- Clarify boundaries with other skills

## Skill Loads but MCP Calls Fail

**Likely cause:** Connection, authentication, or tool naming issues.

**Checklist:**
1. Verify MCP server is connected (check settings/extensions)
2. Confirm authentication (API keys valid, permissions correct, tokens refreshed)
3. Test MCP independently (without skill): "Use [Service] MCP to fetch my projects"
   - If this fails, the issue is MCP, not the skill
4. Verify tool names match MCP server documentation (case-sensitive)
5. Use fully qualified tool names: `ServerName:tool_name`. If the skill has an `mcp__...` name copied from another app, replace it: prefixes and server names differ between apps

## Skill Executes but Results Are Inconsistent

**Likely causes:** Vague instructions, contradictions between files, or missing error handling.

**Solutions:**
1. **Add validation gates** with specific checks before critical operations
2. **Bundle scripts for critical validations** — code is deterministic; language isn't
3. **Use verifiable intermediate outputs** — have the AI create a plan file and validate before executing
4. **Read execution transcripts**, not just final outputs — if the agent wastes time on unproductive steps, instructions may be too vague, inapplicable, or offer too many options without a clear default
5. **Look for contradictions** between SKILL.md, its references and sibling skills. Two rules that disagree make results vary by which file was read.
6. **If the reasoning looks shallow, raise the effort level** rather than adding lines like "be thorough".

## Skill Performance is Slow or Degraded

**Likely cause:** Too much content loaded, or too many skills active.

**Solutions:**
1. Move detailed docs to `references/`, keep SKILL.md under 500 lines / 5,000 words
2. Reduce active skills — evaluate if >20-50 are enabled simultaneously
3. Check for content that loads unnecessarily — could large references use grep patterns?

## Skill Won't Upload

| Error | Fix |
|-------|-----|
| "Could not find SKILL.md" | Rename to exactly `SKILL.md` (case-sensitive) |
| "Invalid frontmatter" | Check `---` delimiters, close quotes, valid YAML |
| "Description contains an unquoted ': ' sequence" | Quote the entire description, use a block scalar, or rewrite without `: ` |
| "Invalid skill name" | Use kebab-case: `my-cool-skill` not `My Cool Skill` |
| "Description contains angle brackets" | Remove all `<>` from description |
| "Name too long" | Max 64 characters |
| "Consecutive hyphens" | `my-skill` not `my--skill` |

## Instructions Not Followed

- **Instructions too verbose** — Keep concise, use numbered steps
- **Critical info buried** — Put important instructions early and give the reason. Current models follow plain wording; capitals and `CRITICAL:` make them over-apply a rule
- **Ambiguous language** — Replace "validate things properly" with specific checks
- **Too many options** — Provide one default approach, not five alternatives
- **Missing "why"** — Explain reasoning; agents follow instructions better when they understand the purpose

## claude.ai upload says "Unexpected key(s) in SKILL.md frontmatter"

The upload path rejects every top-level key outside `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`. Run `scripts/quick_validate.py <skill> --target claude-ai` to list them, then either move them under `metadata.<platform>` or build with `scripts/package_skill.py <skill> --target claude-ai`, which strips them from the packaged copy. A dotted key like `metadata.openclaw:` is a common cause; indent it under `metadata:`.

## Trigger optimization scores look wrong

- `--dry-run` scores are meaningless by design.
- `--runner hermes` simulates skill selection; compare descriptions with it, do not read the rate as ground truth. Add `--distractor-dir` so the skill has competition.
- `--runner claude` must run from the project root so `.claude/commands/` is found, and cannot run on claude.ai.
