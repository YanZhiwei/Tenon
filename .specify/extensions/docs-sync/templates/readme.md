# <project-or-package-name>

<One sentence: what it provides and who it is for.>

<Reciprocal language links using the actual README filenames, when a pair is adopted.>

<!-- Unified English template. Adapt using readme-contract.md and the project
or package profile. Replace every placeholder from verified facts, remove
authoring comments, preserve equivalent existing headings and link real docs. -->

## Contents

- [Introduction](#introduction)
- [Background and problem](#background-and-problem)
- [Quick start](#quick-start)
- [Usage](#usage)
- [Compatibility and limits](#compatibility-and-limits)
- [Development](#development)
- [Contributing](#contributing)
- [Documentation map](#documentation-map)
- [Release and versioning](#release-and-versioning)
- [License](#license)

## Introduction

<What the project/package is, its intended readers and the core approach. Keep
two or three useful sentences here rather than only linking to another page.>

### Optional: overall architecture

Template skeleton only, not the project's implementation. Replace every
placeholder with verified nodes/edges, add a source-backed caption, or omit.

```mermaid
flowchart LR
    consumer["CONSUMER_PLACEHOLDER"] -->|PUBLIC_ENTRY_PLACEHOLDER| owner["OWNER_PLACEHOLDER"]
    owner -->|VERIFIED_DEPENDENCY_PLACEHOLDER| boundary["BOUNDARY_PLACEHOLDER"]
```

## Background and problem

<Describe the current usage context and concrete problem. Explain why this
approach fits, without inventing history, metrics or superiority claims.>

| User problem | What this provides | Boundary or non-goal |
| --- | --- | --- |
| <verified problem> | <implemented capability and approach> | <explicit limit or responsibility owned elsewhere> |

## Quick start

Prerequisites: <actual runtime/platform/service requirements; link detailed setup>.

### Install or set up

```text
<verified-install-or-setup-command>
```

### Smallest working example

```text
<verified-minimal-usage>
```

Expected result: <observable behavior, not an invented execution transcript>.

### Optional: shortest use flow

Template skeleton only. Show the verified input, entry and observable result;
keep the working example above and omit this view when it adds no information.

```mermaid
flowchart LR
    input["INPUT_PLACEHOLDER"] --> entry["ENTRY_PLACEHOLDER"]
    entry --> result["OBSERVABLE_RESULT_PLACEHOLDER"]
```

## Usage

### Common scenarios

| Scenario | Entry or example | More detail |
| --- | --- | --- |
| <actual primary user/integration task> | <real API/CLI/UI entry> | <existing guide or sample> |

### Optional: real interface screenshot

<Insert only an actual, redacted run capture with descriptive alt text, a caption
and a verified relative asset path. No interface or capture means omit, not a
generated mockup or an invented image link.>

### Public interface and configuration

| API, command or key | Purpose | Default or prerequisite |
| --- | --- | --- |
| <literal public identifier> | <verified behavior> | <actual default or not-applicable> |

<One concise additional example when it helps; link the complete reference.
Application integration belongs here, not under contributor setup.>

## Compatibility and limits

| Item | Current contract |
| --- | --- |
| Stability/version source | <stable/preview/skeleton and actual version source> |
| Supported runtimes/platforms | <verified supported scope> |
| Dependencies or services | <actual required and optional prerequisites> |

<Important errors, constraints, unsupported behavior and migration links.
Do not treat planned capabilities or unexecuted checks as supported.>

## Development

### Layout and boundaries

| Path or module | Owns | Does not own |
| --- | --- | --- |
| <actual source/test/package path> | <verified responsibility> | <dependency or contract boundary> |

### Optional: developer interaction

Template skeleton only. Replace participants/messages from real call evidence,
add the question and source caption, or omit; do not invent adapters or ordering.

```mermaid
sequenceDiagram
    participant caller as CALLER_PLACEHOLDER
    participant owner as OWNER_PLACEHOLDER
    participant adapter as ADAPTER_PLACEHOLDER
    caller->>owner: REQUEST_PLACEHOLDER
    owner->>adapter: VERIFIED_CALL_PLACEHOLDER
    adapter-->>owner: RESULT_PLACEHOLDER
    owner-->>caller: RESPONSE_PLACEHOLDER
```

### Local development and verification

Working directory: <actual repository/workspace/package directory>.

```text
<verified-developer-setup-command>
<verified-build-command-if-applicable>
<verified-test-command-if-applicable>
<verified-non-fixing-quality-command-if-applicable>
```

<Required developer tools, meaningful verification scope and known environment
limits. Link the owning architecture/testing/quality docs; do not copy rules.
Remove inapplicable commands rather than inventing a package-specific workflow.>

## Contributing

<Actual ownership, issue/change/review route and links to existing contribution
and security policies. Do not assume a team, CLA, PR process or reporting address.>

## Documentation map

| Document | Reader question it answers |
| --- | --- |
| <existing user guide> | <how to use a supported capability> |
| <existing architecture or package map> | <where responsibilities and dependencies live> |
| <existing quality/testing/Harness guide> | <how to develop and verify safely> |

<!-- Use real links; preserve each document's ownership and register new pages.
Do not leave rows for absent docs or depend on ignored feature/run files. -->

## Release and versioning

<Current versioning/release contract and links to changelog, compatibility or
migration docs. Link detailed publication steps; keep release history out of here.>

## License

<Actual license name and link to the applicable license source.>
