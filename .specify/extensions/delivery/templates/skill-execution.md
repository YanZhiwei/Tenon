# Direct skill execution contract

This contract governs a mature external Skill that performs implementation,
test, simplification, or product-observation work inside an existing Spec Kit
and Delivery phase. It complements the analysis-only method adapter. It does
not create another workflow, queue, approval, or ledger.

## Skill routes

Project configuration may define these routes in
`.specify/extensions/delivery/delivery-config.yml`:

```yaml
skill_routes:
  implement:
    provider: builtin
  test:
    provider: builtin
  simplify:
    provider: builtin
  observe:
    provider: builtin
```

An absent `skill_routes` map or absent route uses `provider: builtin`.

`provider: builtin` keeps the native owner. `provider: skill` selects one
reviewed local Skill resource:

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

The `entrypoint` must appear in `resources`. Every resource must be a
project-relative or explicitly accepted absolute file with a current SHA-256
digest. The shipped routes use the installed Delivery extension's
`.specify/extensions/delivery/templates/skill-resources/` directory, so a clean
Bundle installation supplies the exact local bytes before a workflow starts.
Do not resolve a mutable `latest` resource, install a Skill during a workflow,
or treat an origin label as proof that local bytes were checked.
Invalid configuration blocks. An unavailable valid resource may use
`fallback: builtin` only when the project explicitly selects that fallback.
The shipped Delivery configuration uses `fallback: block` for its four fixed
routes. Existing project configurations preserve their current provider until
the project explicitly adopts the pinned route map.

## Owner and scope

The invoking owner supplies the lane, delivery run, approved Spec/Plan/Task or
Bug assessment, exact allowed paths, current HEAD, `TEST_REUSE` decision,
`ARCHITECTURE_ENTRY`, and the required checks. The Skill reads the same packet
and acts only inside that scope.

- `implement` is used by Ralph or an approved Lightweight/Bugfix implementation
  owner. The Skill may edit allowed source, test, and documentation paths.
- `test` is used for a named regression or acceptance check. The Skill may edit
  the allowed test paths and run the declared checks.
- `simplify` evaluates behavior-preserving cleanup inside the supplied scope.
  Before native Simplify approval it works read-only and returns suggestions
  to the native scan. The existing lane owner applies approved candidates.
- `observe` exercises the selected browser scenario within the owner-provided
  evidence location. Follow the browser observation policy below.

The Skill must not edit `spec.md`, `plan.md`, `tasks.md`, Bug assessments,
Delivery runtime state, approvals, ADR status, or Git history. It must not
create a second queue, commit, branch, PR, or release. Ralph, Bugfix, or
Lightweight remains responsible for those operations and for the final checks.

## Browser observation and screenshots

During the existing request, Spec Clarify, or Bug scope discussion, the router
checks whether a named user scenario needs browser verification and whether
seeing a specific screen or visual difference would help acceptance. For
backend, CLI, or documentation work with no browser acceptance scenario,
continue with the native checks. For a browser flow where the choice is open,
recommend a mode and ask once in the existing discussion, naming the scenario
and, when useful, the proposed screen and comparison. Reuse a clear choice
already in the user's request. The three choices are:

| User choice | Workflow inputs |
| --- | --- |
| Skip browser observation | `with_observe=false` |
| Verify the browser flow and keep text results | `with_observe=true`, `capture_screenshots=false` |
| Verify the browser flow and capture the agreed screen | `with_observe=true`, `capture_screenshots=true` |

Both inputs default to `false`. For a direct workflow, the operator supplies
the chosen inputs and names the scenario in the lane request. For a shared
session, the router passes the actual choice to the observe owner and Evidence
for this run. An unanswered optional question leaves capture off and never
blocks delivery. When browser observation has been requested separately,
continue with text results. The presence of UI changes, a failed assertion,
an upstream Skill example, or a prior run's selection grants no capture.

The final `observe` route is the only owner that may create or change
`.specify/delivery/<delivery_run>/observations/result.md`. Quality, Standards,
and Review may run their configured browser checks and save owner-specific
transcripts under `runtime/`, but they must not write, replace, or reference
the final observation result. Review uses its own stable probe transcript or
the Quality check receipt at that point. Evidence consumes `result.md` only
after the final observe companion has completed.

When asked to observe, use the named scenario, reachable entry point, and the
reviewed version. Save the assertion and outcome, and only relevant text
snapshots or logs. Only the current owner's explicit `capture_screenshots=true`
(case-insensitive boolean) permits a screenshot. Missing, false, or ambiguous
capture inputs leave it off. Keep video, trace filmstrips, screenshot-on-failure,
and other automatic image capture off. With screenshots selected, capture only
the agreed screen and state. Make a before/after comparison only when requested
and both revisions can be exercised under comparable conditions. Record the
actual revision for every image and state why a comparison was unavailable
when applicable. Capturing evidence gives no authority to upload it.

Write the result block to the same run's
`.specify/delivery/<delivery_run>/observations/result.md`. Include the final
Review's `reviewed_head` and content fingerprint in `SKILL_INPUT_IDENTITY`.
Record the scenario, actual commands, and artifact paths with SHA-256 digests.
Use `observed` for an exercised flow, `not-run` when it did not apply, and
`unavailable` when a necessary entry point or tool was missing. In
`SKILL_OBSERVATION`, also record `screenshot_status` as `not-requested`,
`captured`, or `unavailable`, with a reason when requested images are missing.
Include only the captures produced for the current selection. Missing optional
images leave the browser outcome and native delivery verdicts intact.

## Result

Return this block to the invoking owner:

```text
SKILL_ROUTE: builtin | skill | fallback | blocked
SKILL_PURPOSE: implement | test | simplify | observe
SKILL_ENTRYPOINT: <verified local path or builtin>
SKILL_INPUT_IDENTITY: <lane, delivery run, approved source, HEAD, and scope>
SKILL_CHANGED_PATHS:
- <path or none>
SKILL_TESTS:
- <command and result, or none>
SKILL_OBSERVATION: <observation status and result, simplification suggestions, or none>
SKILL_BLOCKERS: <none or exact recovery>
```

The owner verifies changed paths, test results, architecture boundaries,
acceptance traceability, and the current snapshot before recording its native
receipt. A successful Skill process is not a Quality, Standards, Review, task,
or delivery verdict.
