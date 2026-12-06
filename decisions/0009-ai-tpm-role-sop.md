# 0009. One AI TPM role SOP, with project overlays

- Status: Accepted (owner, 2026-12-05: "accept PR 8")
- Date: 2026-12-05
- Decider: owner

## Context

Two projects each grew a session that plans, writes work orders, checks results and improves the process beside an orchestrator session:

- One project has a confirmed directives-and-audit SOP: directive files with IDs, an expected head, acceptance checks and stop conditions, a pre-send checklist, and conformance audits with root causes.
- The other has a playbook: routing of work shapes to role cards and models, a brief template, a lessons register, a dispatch log and dated retrospectives.

Each project has what the other lacks. The owner asked to import the best practices from both, standardize them, and define the role as one SOP named `ai_role_TPM.md`. The owner also wants the method reusable by anyone it is handed to.

## Options considered

1. Keep each project's practice separate. Rejected: two methods drift apart, and each lacks what the other learned.
2. Copy one project's practice into the other. Rejected: copies drift, and project values (repositories, ports, naming) get mixed into the method.
3. One SOP in this repository holds the method. Each project keeps an overlay holding only its values and its recorded deviations.

## Decision

Option 3. The SOP is `standards/ai_role_TPM.md`.

- The role is an Adapt of the Scrum Master accountability and an Adopt of maker-checker independence.
- A confirmed project standard outranks the SOP inside that project. The difference is recorded in the project's overlay and offered back here at a retrospective.

## Consequences

- The method changes here, and projects pick up the change through their pointer.
- Each project writes and keeps its overlay (section 16 of the SOP).
- The SOP cites the IHI SBAR tool, the ReAct paper and Saltzer and Schroeder (fail-safe defaults), which are added to the reading index.
- A second pass folded in 19 gaps reported from the first project's practice: stage gates, prototype runs, two-sided and fail-closed checks, a no-change window, pinned merges, reviewer prompts read from the base commit, injection-safe CI, leak handling, question IDs, and who drafts work orders as an overlay choice.
- Before publishing, an independent review checked the draft against both projects' sources and these standards: 39 findings, all acted on.
