# Testing the Tools a Skill Relies On

Do this before drafting. A skill drafted from tool schemas alone sends every run into the same dead end.

- **Call each tool once with a realistic query** and note what it actually returns: empty results, blocked routes, truncation. Write the procedure around the routes that worked.
- **Run the whole chain on real data, down to the last call** (list, then comments, then open the attachment). A tool can require an argument its schema doesn't list, and only the live error shows it.
- **Check size limits.** An MCP that passes file contents through the conversation can't replace a local copy for large binaries.
- **Test a filter or restriction on several targets, not one,** and check that the results really come from the target. A filter can work for one site and silently return nothing, or a similarly named neighbor, for the next.
- **Treat an empty result as unproven** until an easy query the target must answer also comes back empty, because services drop sites without an error.
- **Retest every listed source when rewriting the skill,** since access changes in both directions.
- **Say when the skill's preferred tool overrides a general environment default.** Otherwise runs silently fall back to the default built-in tools.
- **Put the same tool instructions inside any brief the skill hands to subagents,** since children do not read the parent skill.
