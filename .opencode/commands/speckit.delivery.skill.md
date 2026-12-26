---
description: Execute a verified external Skill inside a named implementation or verification scope
---


<!-- Extension: delivery -->
<!-- Config: .specify/extensions/delivery/ -->
# Delivery Skill Route

```text
$ARGUMENTS
```

Accept `purpose=implement|test|simplify|observe`, the owning work and exact
native inputs or excerpts. An explicit `delivery_run` is an optional scratch
namespace. Observation needs an exact evidence location.

1. Read `.specify/extensions/delivery/templates/skill-execution.md`. Identify the
   supplied owner, relevant native artifacts, current HEAD and working changes,
   allowed paths, and required checks. Use the supplied `TEST_REUSE` and
   `ARCHITECTURE_ENTRY` decisions when applicable.
2. Resolve `skill_routes.<purpose>` from the project Delivery configuration.
   An absent entry uses `provider: builtin`; return `SKILL_ROUTE: builtin` and
   leave the existing owner responsible for the work. For `provider: skill`,
   verify the recorded resource digests and revision before reading the Skill.
   `skill-routes.opt-in.yml` provides examples and is never active configuration.
3. Execute only the delegated purpose within the allowed paths. `implement`
   and `test` may edit owner-authorized paths. `simplify` returns suggestions.
   `observe` is the only owner that may create or change its final observation
   result. Use `capture_screenshots` only from the current invocation and follow
   the shared observation policy before using any upstream capture example.
4. Return the `SKILL_*` result from the shared contract, including changed
   paths, actual commands and results, observations, and blockers. The owner
   decides which existing project checks or reviews are applicable.

A malformed route, an unsafe path, or a mismatch in inputs or digests returns
`SKILL_ROUTE: blocked`. A valid but unavailable optional resource returns
`SKILL_ROUTE: fallback` only when the project explicitly configured builtin
fallback. Keep Spec/Plan/Tasks, ADR status, Git actions, and publication with
their owners.