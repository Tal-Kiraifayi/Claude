# 0014. Projects onboard to the secrets standard in two tiers

- Status: Accepted
- Date: 2026-12-06
- Decider: owner

## Context

The secrets management standard (ADR 0013) scales each item by the risk of each secret, and section 11 gives one onboarding checklist for every project. The projects differ in how they are governed: one follows a written specification with decision records and conformance audits, another runs on a README, its requirements and a security file. On 2026-12-06 the owner said the more regulated project should carry specification callouts in its repository and sessions, and that the other is less regulated.

## Options considered

1. **Two project tiers, same controls.** Baseline and Regulated. Every project meets all nine items; the tier sets the evidence, the traceability and the runbook depth.
2. **No project tiers.** Risk per secret only, as written in 1.0. Rejected: it gives no rule for how a regulated project traces the items, so each project would invent one.
3. **Baseline projects skip items.** Like a security control baseline that selects fewer controls at a lower impact level (for example NIST SP 800-53B). Rejected: the nine items are cheap for any project, and skipping one leaves a gap that a later change in the project's risk would expose.

## Decision

Option 1, chosen by the owner on 2026-12-06. Section 11 of the standard gains a project tier table. Disposition: Adapt, under ITIL 4's tailoring of practices.

## Consequences

- Each project records its tier, set by the owner, in its overlay or README.
- A Regulated project maps each item to an identifier in its own specification or decision records and cites it in commits, tests and pull requests.
- A Baseline project records one line per item in its security file or overlay.
- The standard moves to version 1.1.
