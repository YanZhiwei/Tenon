# Ralph Task Orchestrator

Use `speckit.ralph.run` as the standalone implementation owner for complex
work with an existing native Spec, Plan and Tasks. Ordinary work can use
`speckit.implement`; each task has a single implementation owner.

## Execution contract

Supply the actual `feature_dir` or use the current worktree's verified native
Spec Kit binding. Ralph reads the existing `spec.md`, `plan.md`, and `tasks.md`,
uses the current working branch under existing Git authorization, and keeps
`tasks.md` as the sole queue. It runs in dependency order and groups work by
Story when the native queue supports it.

For each selected unit, Ralph implements the work, runs the project's applicable
checks, marks the verified tasks, and creates an authorized local commit with
normal Git hooks. It can continue partial work from an interrupted iteration,
checking Git and the native queue to avoid duplicating a completed commit.
Tracked planning artifacts may be included when they belong to the authorized
change. Ignored native artifacts remain local.

The project owns final review, CI and PR/MR integration. Ralph reports checks,
commits and unresolved work. For the exact input, execution and handoff rules,
see the [installed command](commands/speckit.ralph.run.md).
