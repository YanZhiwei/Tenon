# Direct Skill execution contract

An existing implementation or verification owner may explicitly invoke an
external Skill within its authorized scope. An analysis-only method uses the
[method adapter](method-adapter.md).

## Skill routes

Projects can configure `skill_routes.implement`, `.test`, `.simplify` and
`.observe` in `.specify/extensions/delivery/delivery-config.yml`. An absent
entry is `{provider: builtin}`. An external binding has this shape:

```yaml
simplify:
  provider: skill
  entrypoint: .specify/extensions/delivery/templates/skill-resources/code-simplifier/SKILL.md
  origin: getsentry/skills@code-simplifier
  revision: <fixed Git SHA or released version>
  resources:
    - path: .specify/extensions/delivery/templates/skill-resources/code-simplifier/SKILL.md
      sha256: <64 lowercase hex characters for the exact bytes>
  fallback: block
```

The entry point must appear in `resources`. Resolve resources inside the project
unless the project explicitly accepted an absolute path. Verify readability and
exact file hashes before reading the Skill. An invalid configuration blocks. A
valid unavailable resource can use builtin execution only with an explicit
`fallback: builtin`. Preserve existing configuration. Use the packaged
[pinned examples](../skill-routes.opt-in.yml) as templates, and never fetch a
mutable `latest` or install an external Skill while executing the route.

## Owner and scope

The invoking owner supplies the native Spec/Plan/Task, Bug assessment, or bounded
request, exact allowed paths, current HEAD and relevant working-tree changes,
and required checks. Use `TEST_REUSE` and `ARCHITECTURE_ENTRY` when supplied.

- `implement` edits allowed source, test, and documentation paths.
- `test` runs a named regression or acceptance check and may edit authorized
  test paths. The official Bug extension owns its regression result.
- `simplify` returns read-only cleanup suggestions to the simplification owner.
- `observe` exercises the selected browser scenario and writes in the exact
  evidence location supplied by its owner.

The project owner retains Spec Kit artifacts, approvals, ADR status, Git
history, and the final checks. The Skill may only perform its delegated work.

## Browser observation and screenshots

When observation is requested, exercise the named scenario at its real entry
point. Save relevant assertions, actual commands, results, and text logs.
Capture screenshots only with an explicit `capture_screenshots=true` from the
current invocation, using only the agreed screen and state. Keep automatic
video, filmstrips and screenshots off. Compare before and after only when
requested and reachable under comparable conditions. Record the actual revision
of any capture. Uploads require separate authorization.

Use the exact project-local evidence location supplied by the caller. When a
safe `delivery_run` is supplied without a different location, the observation
result lives at `.specify/delivery/<delivery_run>/observations/result.md`. Only
`observe` writes that final result. Other checks use their own transcripts.
Include current HEAD and the relevant input identity, scenario, commands, and
artifact paths with SHA-256 digests. Report `observed`, `not-run`, or
`unavailable` and the actual `screenshot_status` (`not-requested`, `captured`, or
`unavailable`). Missing optional captures do not change an observed result.

## Result

```text
SKILL_ROUTE: builtin | skill | fallback | blocked
SKILL_PURPOSE: implement | test | simplify | observe
SKILL_ENTRYPOINT: <verified local path or builtin>
SKILL_INPUT_IDENTITY: <approved source, HEAD, and scope, with supplied run ID if any>
SKILL_CHANGED_PATHS:
- <path or none>
SKILL_TESTS:
- <command and result, or none>
SKILL_OBSERVATION: <observation status and result, simplification suggestions, or none>
SKILL_BLOCKERS: <none or exact recovery>
```

The owner verifies actual changed paths, behavior and scope, then records the
result through the project's existing checks. A Skill result conveys only the
selected operation's outcome.
