# AGENTS.md - Living Documentation

This file is the entry point for Codex and agent-style tools.

Before making changes:

1. Read `livingdoc/AI/PROJECT-INSTRUCTIONS.md`.
2. Read `livingdoc/AI/PROJECT-STACK.md` to understand the stack, useful source areas, core concepts, and structural conventions.
3. Read `livingdoc/AI/PROJECT-USEFUL-COMMANDS.md` to know the development, build, test, lint, and setup commands.
4. Read `memory/MEMORY.md` and load only useful memory files.
5. Read rules in `livingdoc/AI/rules/*.md`.
6. Read `livingdoc/WORKLOG/current-task.md` if present to resume the state of the current task, and `livingdoc/WORKLOG/ROADMAP.md` if present to know which ticket to pick up next.
7. Inspect ADRs in `livingdoc/ADRS/` by reading `description` and `tags` first, then open the full ADR only when relevant.

## Living Documents

`PROJECT-STACK.md` and `PROJECT-USEFUL-COMMANDS.md` are living documents. If the agent discovers that they are wrong, incomplete, or obsolete, it should propose or perform their update in the same task unless the user says otherwise.

If a rule or project instruction conflicts with the user request, state the conflict explicitly before proceeding.
