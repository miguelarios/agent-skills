# Shipping gates

Go through every line and report each as pass, fail or not applicable. Don't call the skill done while one fails, unless the user accepts that gap.

**Every skill**

- [ ] The description says what it does and when to use it, and the name matches the directory.
- [ ] `quick_validate.py` passes, and every warning is fixed or explained.
- [ ] References are linked with when-to-read guidance.
- [ ] Scripts were actually run.
- [ ] The evals pass, or the user accepted the gaps.

**If it's a workflow**

- [ ] A numbered outline of every step sits near the top, and each step has a section with the same number and name.

**If it runs in more than one app**

- [ ] Every built-in tool it relies on is named for each app, side by side, and fallbacks are only for a missing or failing tool.
- [ ] It checks for abilities (subagents, nesting, a browser), not for an app's name.

**If it needs any tool, MCP, CLI, key or other skill**

- [ ] `compatibility` lists them in one plain line.
- [ ] You confirmed each one exists and works: the exact tool name is in a live tool list, the CLI runs, the key is present. Try the tools that only read. For ones that send, change or delete something, check that they're available without running them. Say which ones you couldn't check here.
- [ ] Prerequisites, above the first step, has the run-time check from "Creator's job or skill's job?" and says what to do when each one is missing.
- [ ] A skill that runs in Hermes and needs an API key declares it in `required_environment_variables`.

**If it names an MCP tool**

- [ ] Every name is `ServerName:tool_name`, and the skill says once to match on the tool name.

**If it was designed to use subagents** (the user asked for them, or the workflow has a coordinator or workers)

- [ ] Prerequisites contains this sentence: "This skill requires subagents. Invoking it means the user has explicitly asked for them." A variant of an engine skill inherits it from the engine.
