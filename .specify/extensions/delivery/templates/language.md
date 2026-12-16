# Delivery artifact language

This is the single owner of the language used for reader-facing prose in a
Delivery run. It covers the Spec/Plan/Tasks and other Core planning artifacts,
Delivery-owned records such as the exploration packet and `slices.md`, gate
presentations, user-facing replies, and the rendered PR body. Evidence's own
command owns the editability of its durable record; it uses the same selection
rule for new prose.

## Resolve one language

Use the first available source:

1. An explicit project output-language convention in project governance
   (`AGENTS.md`, `CONTRIBUTING.md`, `.specify/memory/constitution.md`) or an
   explicit language choice for this request.
2. The language of the current user request.
3. The conversation's dominant language when the request itself is
   language-neutral.

The language of this prompt, an installed template, the extension source, or a
model default is not a source. A Chinese request with no project override gets
Chinese reader-facing prose even when the installed commands and templates are
written in English.

Record the resolved language in the exploration packet as `Artifact language`
before Feature specification. Carry that value through every phase handoff so a
separate host process does not re-resolve it from its own prompt.

## Scope and literal content

Write new reader-facing prose in the selected language: scope and findings,
requirements and acceptance criteria, design rationale, task descriptions,
review/gate summaries, explanations of results and failures, limitations, and
follow-up actions.

Keep literal: code and symbols, file paths, commands and flags, API, protocol
and product names, schema/machine field names, status and enum values, block
markers, hashes, raw logs, quoted source, and historical records. Explain raw
output in the selected language rather than translating or rewriting the source.

Use one selected language consistently within an artifact. Do not mix languages
for style, and do not translate an artifact that already belongs to a fixed
project convention. The selected PR template controls structure and its fixed
headings; body prose still follows this contract unless the project explicitly
fixes a different PR language.

## Gates and changes

Every presentation gate verifies the artifact's prose language before asking for
approval. A mismatch is a defect, not a cosmetic issue: return the artifact to
its owner, correct the prose, and present it again. Do not approve it with a
promise to translate later.

A language change changes the presented bytes. Re-present the exact changed
artifact and renew its owning approval; never reuse an earlier choice for
translated or rewritten content. Do not translate historical snapshots,
original reports, machine receipts, or another owner's accepted record.
