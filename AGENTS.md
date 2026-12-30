# CSPE repository instructions

## Purpose and language

This repository develops Controlled Software Primitive English (CSPE), an independent proposed language standard for humans and software agents. Write repository documentation in English. Preserve precise technical meaning; prefer the simplest sufficient solution.

## Authority

- `README.md` states purpose, scope and current public status.
- `ROADMAP.md` states development direction. GitHub issues and milestones track execution.
- `design/` contains proposed designs and recorded decisions. A proposal is not normative; record its status.
- `research/` contains sources, experiments, corpus data and evidence, including limitations and negative results.
- `spec/`, once established, is the canonical language specification. Do not treat design or research as a released specification.
- `examples/` illustrates the standard; `conformance/` verifies defined language behavior. Neither silently changes the specification.
- `tools/`, `skills/` and `integrations/` implement or distribute the standard and must not create alternate language authority.

Add directories only when a deliverable needs them. Keep one authoritative source per material rule. Derived artifacts must identify the source version and be reproducible where practical.

## Development

Start from current repository state, existing decisions and relevant evidence. Do not invent unresolved language semantics or lock untested grammar, vocabulary or tooling prematurely. Separate hypotheses, proposals, approved decisions, normative requirements and observations.

For substantive changes, use a focused issue and PR, verify the original requirements and affected sources, and leave the merge decision to the maintainer. Do not expand scope or weaken tests to pass them. Record material blockers and evidence limitations. Avoid duplicate instructions or unnecessary automation.

For research, prefer primary references and original or appropriately licensed examples. Never publish confidential project content or redistribute third-party material without permission. Do not claim token savings, semantic equivalence, machine parseability, compatibility or conformance without supporting evidence.

For authoring or converting specifications, preserve exact payload, scope, conditions, quantifiers, modality, negative requirements, identity and temporal relationships. Ask the responsible authority if semantics conflict or remain unresolved.
