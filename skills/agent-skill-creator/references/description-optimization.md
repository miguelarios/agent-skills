# Description Optimization

The `description` field is the single most important factor in whether your skill gets used. The AI assistant reads it to decide which skill to load from potentially hundreds available.

## Contents

- [Say what it does and when to use it, not how it works](#say-what-it-does-and-when-to-use-it-not-how-it-works)
- [Writing Effective Descriptions](#writing-effective-descriptions)
- [Keyword Coverage](#keyword-coverage)
- [Naming Conventions](#naming-conventions)
- [Systematic Description Optimization](#systematic-description-optimization)
- [Debugging Triggering Issues](#debugging-triggering-issues)
- [Anti-Pattern: "When to Use" in the Body](#anti-pattern-when-to-use-in-the-body)

## Say what it does and when to use it, not how it works

The spec asks for both what the skill does and when to use it. Leave out the steps: when a description summarizes the process, the agent may follow that summary instead of reading the full SKILL.md.

```yaml
# BAD: Summarizes workflow — AI assistant may follow this instead of reading skill
description: Use when executing plans - dispatches subagent per task with code review between tasks

# BAD: Too much process detail
description: Use for TDD - write test first, watch it fail, write minimal code, refactor

# GOOD: What it does and when, no steps
description: Carries out a written implementation plan task by task. Use when executing plans with independent tasks in the current session.

# GOOD: What it does and when, no steps
description: Test-driven development for features and fixes. Use when implementing any feature or bugfix, before writing implementation code.
```

## Writing Effective Descriptions

### Structure

`[What it does] + [When to use it] + [Key trigger phrases]`

### Format Rules

- Use imperative phrasing: "Use this skill when..." not "This skill does..."
- Focus on user intent, not implementation details
- Write in third person (injected into system prompt)
- Under 1024 characters (aim for under 500 when possible). The spec's 1024 is the limit. Some runtimes clip descriptions in their skill listing or have their tools enforce a shorter cap; that is a display or tool setting, not a reason to rewrite a description shorter. Check the runtime's notes in SKILL.md, and never shorten a user's existing description to fit without asking.
- No XML angle brackets (`<>`)
- Quote the entire value or use a block scalar when the description contains `: ` (colon followed by a space); an unquoted `: ` breaks YAML frontmatter
- Include specific tasks users might say
- Mention file types if relevant
- Err on the side of being "pushy" — explicitly list contexts where the skill applies
- Include synonyms and variations of key terms

### Good Examples

```yaml
# Specific, actionable, includes trigger phrases
description: Analyzes Figma design files and generates developer handoff documentation. Use when user uploads .fig files, asks for "design specs", "component documentation", or "design-to-code handoff".

# Clear value prop with trigger phrases
description: End-to-end customer onboarding workflow for PayFlow. Handles account creation, payment setup, and subscription management. Use when user says "onboard new customer", "set up subscription", or "create PayFlow account".

# Includes negative triggers to prevent over-triggering
description: Advanced data analysis for CSV files. Use for statistical modeling, regression, clustering. Do NOT use for simple data exploration (use data-viz skill instead).

# Broad applicability with explicit edge cases
description: >
  Analyze CSV and tabular data files — compute summary statistics,
  add derived columns, generate charts, and clean messy data. Use when
  the user has a CSV, TSV, or Excel file and wants to explore, transform,
  or visualize the data, even if they don't explicitly mention "CSV" or "analysis."
```

### Bad Examples

```yaml
# Too vague — won't trigger for anything useful
description: Helps with projects.

# Missing triggers — AI assistant won't know when to load it
description: Creates sophisticated multi-page documentation systems.

# Too technical, no user-facing triggers
description: Implements a Project entity model with hierarchical relationships.

# First person — wrong voice for system prompt injection
description: I can help you with async tests when they're flaky.
```

## Keyword Coverage

Use words the AI assistant would search for when matching a query to a skill:

- **Error messages**: "Hook timed out", "ENOTEMPTY", "race condition"
- **Symptoms**: "flaky", "hanging", "zombie", "pollution"
- **Synonyms**: "timeout/hang/freeze", "cleanup/teardown/afterEach"
- **Tools**: Actual commands, library names, file types
- **Natural phrases**: What a user would literally type

## Naming Conventions

Prefer active voice, verb-first names:
- `creating-skills` not `skill-creation`
- `condition-based-waiting` not `async-test-helpers`

Gerunds (-ing) work well for processes: `creating-skills`, `testing-skills`, `debugging-with-logs`.

Avoid vague names: "Helper", "Utils", "Tools", "Documents", "Data".

## Systematic Description Optimization

For skills where triggering accuracy matters, use this structured eval loop rather than ad-hoc testing.

### Step 1: Design Trigger Eval Queries

Create ~20 realistic user prompts labeled with whether they should trigger:

```json
[
  {"query": "I've got a spreadsheet in ~/data/q4_results.xlsx with revenue in col C — can you add a profit margin column?", "should_trigger": true},
  {"query": "whats the quickest way to convert this json file to yaml", "should_trigger": false}
]
```

**Should-trigger queries (8-10):** Vary phrasing (formal/casual), explicitness (names the domain vs. describes the need), detail level (terse vs. context-heavy), and complexity (single-step vs. multi-step). The most useful are cases where the skill would help but the connection isn't obvious.

**Should-not-trigger queries (8-10):** Focus on **near-misses** — queries sharing keywords but needing something different. "Write a fibonacci function" is too easy; "write a python script that reads a CSV and uploads rows to postgres" (shares CSV keyword but is actually ETL, not analysis) is a real test.

**Make them realistic:** Include file paths, column names, personal context, casual language, abbreviations, typos.

**Review with user:** Use `assets/eval_review.html` to present the query set for review. Replace the placeholder data and skill name, save to a temp file, and open in a browser. The user can edit queries, toggle should-trigger, add/remove entries, and export the final set as JSON.

### Step 2: Split Train/Validation

Split your queries 60/40 to avoid overfitting:

- **Train set (~60%)**: Used to identify failures and guide improvements
- **Validation set (~40%)**: Held out — only used to check whether improvements generalize

Ensure both sets have proportional mixes of should-trigger and should-not-trigger. Keep the split fixed across iterations.

### Step 3: Test and Iterate

1. **Evaluate** current description on both sets. Use train results to guide changes; validation results to check generalization.
2. **Identify failures** in the train set only.
3. **Revise the description:**
   - Failing should-trigger → description too narrow, broaden scope
   - Failing should-not-trigger → description too broad, add specificity
   - Avoid adding specific keywords from failed queries (that's overfitting) — address the general category instead
   - If stuck after several iterations, try a structurally different framing
4. **Repeat** until train set passes or improvement plateaus.
5. **Select best iteration** by validation pass rate (not train rate).

Five iterations is usually enough. Run each query 3x to account for nondeterminism and compute trigger rates. `scripts/generate_report.py` renders an HTML report (per-query pass/fail across iterations, train/test coloring); `run_loop.py` writes it for you.

### Running it: the scripts and runners

```bash
python -m scripts.run_loop --eval-set evals.json --skill-path <skill> --runner claude|hermes \
  [--model ID] [--max-iterations 5] [--runs-per-query 3] [--holdout 0.4] \
  [--results-dir DIR] [--report none|auto|PATH] [--no-open] [--verbose]
python -m scripts.run_eval --eval-set evals.json --skill-path <skill> --runner ...   # one pass, JSON out
python -m scripts.improve_description --eval-results r.json --skill-path <skill> --runner ...
```

`--dry-run` (alias for `--runner dry`) uses a keyword-overlap stub: no LLM, no network. It exists to check plumbing and file formats; its scores mean nothing.

| Runner | How "triggered" is decided | Fidelity | Cost |
|---|---|---|---|
| `claude` | Writes a temporary command file under `.claude/commands/` so the description appears in the skill list, runs `claude -p` with the raw query, and watches the stream for a `Skill` or `Read` tool call naming it. | High: observes the real decision. Run from the project root. | One agent run per query per repeat. |
| `hermes` | Runs `hermes chat -Q --oneshot` once per query with a prompt that lists the candidate skill (plus optional siblings via `--distractor-dir`) and asks which single skill it would load first, answering as JSON. Triggered when the answer names the candidate. | Medium: a simulated decision, not an observed `skill_view` call. The model knows it is being asked and does no task work, so it tends to over-trigger on borderline queries. | One short completion per query per repeat. |

Honest limits of the `hermes` runner: good for ranking descriptions against each other and spotting dead phrasing; poor as an absolute trigger rate. Without `--distractor-dir` the candidate has no competition, so should-not-trigger queries are easier than in real use; point it at your skills directory for a realistic listing. Real Hermes behavior also depends on the toolsets and skill-visibility rules (`requires_tools`, `fallback_for_tools`) in effect, which the simulation ignores. Before trusting a final description, spot-check 3-5 queries in a real session.

If neither CLI is available (claude.ai), write the queries anyway, reason through each against the description, and have the user try a few in the real runtime.

### Step 4: Verify with Fresh Queries

After selecting the best description, test with 5-10 entirely new queries as a final sanity check.

## Debugging Triggering Issues

**Undertriggering** (skill doesn't load when it should):
- Add more trigger phrases and synonyms
- Include file types and tool names explicitly
- Make description slightly "pushier"
- Include edge cases: "even if they don't explicitly mention X"

**Overtriggering** (skill loads for unrelated queries):
- Add negative triggers: "Do NOT use for..."
- Be more specific about scope
- Clarify boundaries with other skills

**Debug approach:** Ask the AI assistant: "When would you use the [skill name] skill?" It will quote the description back. Adjust based on what's missing or too broad.

## Anti-Pattern: "When to Use" in the Body

All "when to use" information belongs in the description, not in the SKILL.md body. The body is only loaded *after* the skill triggers, so a "When to Use This Skill" section in the body is never seen during the triggering decision.
