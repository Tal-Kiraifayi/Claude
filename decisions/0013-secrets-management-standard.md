# 0013. Secrets management is its own standard

- Status: Accepted
- Date: 2026-12-06
- Decider: owner

## Context

A secrets review found problems of these kinds:
- Secret values in places outside their stores, such as shell history.
- Secrets with no inventory and no store of record.
- No tested emergency access path.
- A credentialed CI step that failed to authenticate while its job still showed success, because its gate was report-only and the step was allowed to fail.

The owner asked for a secrets policy and protocol SOP that every project aligns to and is onboarded with.

## Options considered

1. Each project writes its own secrets rules. Rejected: the rules drift apart, and lessons stay in one project.
2. Put the rules in the main SOP. Rejected: the main SOP loads into every session and must stay lean.
3. Hold the rules in their own on-demand standard. The main SOP keeps a register row and the one rule every session needs: agents never see secret values.

## Decision

Option 3: `standards/secrets-management-standards.md`.
- The base is an Adopt of the ITIL information security management practice and the OWASP Secrets Management Cheat Sheet.
- Rotation follows NIST SP 800-57 Part 1 Rev 5 for keys and NIST SP 800-63B-4 for passwords.
- Leaks follow ITIL incident management, with NIST SP 800-61 Rev 3.
- Agent-session rules are an Adapt of OWASP LLM01 and LLM02.

## Consequences

- Each project's onboarding checklist (section 11 of the standard) is recorded in its overlay or README.
- The default cryptoperiods are policy values that the owner may tune. They are not quoted from NIST.
- The standard holds no secret values and no inventory. Each owner's inventory is private.
- The reading index gains a "Security and secrets" area with the sources cited.
