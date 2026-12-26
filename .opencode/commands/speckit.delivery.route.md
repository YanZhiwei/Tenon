---
description: Use the applicable native Spec Kit commands and the project's existing delivery process
---


<!-- Extension: delivery -->
<!-- Config: .specify/extensions/delivery/ -->
# Spec Kit Delivery Route

## Input

```text
$ARGUMENTS
```

## Delivery

A leading `action=...` is a retired SD Workflow handoff. Report that it is
unsupported and stop without changing project files.

1. Read the request, applicable project instructions, Constitution, Harness
   documentation, and the relevant code or current diff. Follow explicit ADR
   references that already govern the request. Determine which outcome the
   user authorized. Keep analysis read-only
   and stop planning-only work at the requested planning artifact. Continue
   from the actual artifacts or project context. If the active Feature or Bug
   is ambiguous, resolve its identity before opening or editing it. Never choose
   a record by recency.
2. Use the applicable native commands in the active host. Discover their
   rendered prompts or skills and follow their instructions with the relevant
   request and artifact paths. Use the same conversation for an interactive
   handoff when supported. Do not launch a Workflow or create a parallel run,
   copied context, or approval record. An explicitly requested Workflow is
   handled through Spec Kit's native Workflow interface.
   - For new behavior or a change that needs a design, use `speckit.specify`,
     `speckit.plan`, and `speckit.tasks` as needed, reusing current native
     artifacts. Use `speckit.clarify` when a material ambiguity changes the
     acceptance criteria or design. Let native Plan run any enabled Decision
     `before_plan` hook in the active host. Reuse the resulting ADR references
     and constraints in Tasks and implementation. Do not dispatch a separate
     ADR search around Plan. Let the native `after_plan` and `after_tasks` hooks
     return their advice to the calling commands. Apply applicable feedback in
     the affected native document and reconcile dependent work only. Resolve
     material design and applicable ADR decisions with their owner before implementation.
   - For a reported defect, use `speckit.bug.assess`, `speckit.bug.fix`, and
     `speckit.bug.test` as needed. Reuse current assessment and reproduction
     evidence. Native Bug Fix runs any enabled Decision `before_bug_fix` hook
     within that assessment's scope. Preserve official repair and regression
     results. Resolve material design decisions before expanding the fix.
   - For a bounded documentation, mechanical, or behavior-preserving change,
     make the scoped edit directly and run the applicable project checks.
3. Use `speckit.implement` for ordinary execution of native Tasks. For complex
   work that benefits from Story checkpoints, dependency-ordered verification,
   and authorized local commits, use `speckit.ralph.run` with the real Feature
   directory and its existing `tasks.md` as the implementation owner for that
   work. Pick one implementation owner for each task. Keep user work and
   completed tasks intact when resuming. Stop at the planned output when the
   user requested planning only.
4. Follow the project's ADR policy and decision authority for durable changes.
   Reconcile affected ADRs and other durable owners under the project's document
   handoff rules before concluding work. Use the Decision commands on demand for
   ADR writes. Keep ignored Spec and Bug reports available for ongoing work;
   summarize verification in the project change record. Report actual changes,
   checks and gaps. Use the project's tests, Git hooks,
   CI, and PR/MR review. Commit, publish, or merge only under existing
   authorization. SD adds no review, quality receipt, or readiness gate. Honor
   any required checks and reviews already adopted by the project.

If a needed command is unavailable, name the missing native command and its
host entry. Continue independent work within the authorized scope. Do not
substitute an invented Spec Kit artifact or report a check that did not run.

## Explicit operations

- `/sd` or `/sd help` shows the installed native entry points and the current
  project context without starting work.
- `/sd init` delegates to `speckit.delivery.init` for first-time Harness setup.
  `/sd sync` delegates to `speckit.delivery.sync` for existing governance.
- `/sd sync adr [mode=apply]` runs
  `<python> .specify/extensions/delivery/scripts/delivery_check.py sync-adr --json`.
  Report counts and each issue with its path and reason. Apply only confirmed
  corrections through the Decision owner and recheck before reporting them fixed.
- `/sd audit <request>` delegates to the read-only `speckit.delivery.audit`.
- `/sd status [run]` uses `specify workflow status <run>` or, without a run ID,
  `specify workflow list`. For `/sd resume <run>`, inspect the named run first.
  The retired `feature-delivery`, `bugfix-delivery`, and `lightweight-delivery`
  workflows can still be inspected. Continue their work through the applicable
  native commands using the retained artifacts. For a supported run,
  use `specify workflow resume <run>` and preserve its ID. Honor actual gate
  choices and resolve a failed step's cause before resuming. Never answer a gate
  on the user's behalf.
- `/sd pr <number|GitHub URL>` delegates to the read-only `speckit.delivery.pr-status`
  with the explicit PR. Report observed remote facts only.