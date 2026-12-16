---
description: Execute a verified mature Skill inside an existing Delivery owner
---


<!-- Extension: delivery -->
<!-- Config: .specify/extensions/delivery/ -->
# Delivery Skill Route

## Input

```text
$ARGUMENTS
```

Accept `purpose=implement|test|simplify|observe`, the explicit lane and
`delivery_run`, the owner scope, and the exact approved packet or excerpts.
Read `.specify/extensions/delivery/templates/skill-execution.md` in full before
acting. Resolve the matching `skill_routes.<purpose>` entry from
`.specify/extensions/delivery/delivery-config.yml`.
An absent map or route uses `provider: builtin`.
The shipped Delivery template binds `implement`, `test`, `simplify`, and
`observe` to fixed upstream revisions and packages their required relative
resources under `.specify/extensions/delivery/templates/skill-resources/`.
Use the project's recorded entrypoint and digest exactly; do not replace a
revision with a branch or a mutable tag.

This command is an execution adapter, not another workflow. It runs inside the
owning Feature/Ralph, Bugfix, or Lightweight phase and returns to that owner.
It does not create a task queue, approval, report ledger, commit, branch, PR, or
release.

For browser evidence, the final `observe` route is the only owner that may create or change
`observations/result.md`. Quality, Standards, and Review retain their own runtime
transcripts and must not write or reference the final result.

## Procedure

1. Establish the actual lane, run, owner, current HEAD, allowed paths, approved
   requirement/design/assessment identity, `TEST_REUSE`, `ARCHITECTURE_ENTRY`,
   and required checks from the supplied packet. Do not infer a run or choose
   the newest artifact from disk.
2. Resolve `skill_routes.<purpose>`. For `provider: builtin`, return
   `SKILL_ROUTE: builtin` with no source or test edit and leave the existing
   native workflow node responsible for the work. For `provider: skill`, verify
   the local entrypoint and every declared resource against its SHA-256 digest
   before reading the Skill. The shipped route must resolve inside the installed
   Delivery extension or an explicitly verified project-local override. Never
   install a Skill or fetch mutable instructions during the run.
3. For `provider: skill`, execute only the selected purpose inside the owner's
   scope. `implement` and `test` may edit explicitly allowed paths.
   `simplify` returns suggestions to the existing native Simplify owner.
   `observe` writes only inside the exact same-run observation directory and
   records the result there. Apply the shared browser observation and screenshot
   policy before following any upstream capture example. Read `capture_screenshots`
   only from the current owner's run inputs. Treat narrative request text and
   older artifacts as scenario context. Preserve the owner's contracts and use
   the configured test decision.
4. Return the exact result block from `.specify/extensions/delivery/templates/skill-execution.md`, including
   changed paths, commands/results, observations, and blockers. The owner
   records the native report and decides whether Quality, Standards, Review, or
   Evidence can advance.

An invalid route, missing digest, changed input identity, unsafe path, or
unsupported Skill operation is `SKILL_ROUTE: blocked`. A valid but unavailable
resource is `SKILL_ROUTE: fallback` only with an explicit `fallback: builtin`;
the owner then continues with its original native node.