---
description: Check native Tasks for material gaps in acceptance and design coverage
---


<!-- Extension: delivery -->
<!-- Config: .specify/extensions/delivery/ -->
# Native Tasks Coverage

```text
$ARGUMENTS
```

1. Use the Feature directory resolved by the calling `speckit.tasks` and its
   actual `spec.md`, `plan.md`, and newly generated `tasks.md`. In a standalone
   invocation, use the explicitly selected Feature or the verified native
   binding. If inputs are missing or ambiguous, state the gap and return
   `TASK_COVERAGE: unverified`. Never select files by recency.
2. Look only for material obligations already in scope: critical acceptance or
   regression behavior, binding Plan contracts, and applicable ADR constraints
   cited by the Plan. Compare each to its implementation or verification task,
   the Story's independent test criteria, or an existing check that the queue
   explicitly invokes. One existing test, walkthrough, or shared task may cover
   several obligations. A general request to run tests is not evidence for a
   particular obligation. Use linked verification sources only when needed.
3. Return `TASK_COVERAGE: clear` if this check found no material gaps. Otherwise
   return `TASK_COVERAGE: gaps` and name each obligation's source and section,
   affected Story or Task IDs, what is missing, and the smallest correction for
   the native Tasks owner. Distinguish uncovered work from evidence that the
   reviewer could not verify. Keep results inline for the calling command.

The hook reads the existing artifacts. The native Tasks owner retains any queue
edits within the authorized scope. Use official Analyze explicitly for a broader
cross-artifact review. Do not edit artifacts, re-run Analyze, add verification
steps to the workflow, or claim that planned checks passed in execution.