# 0001. Standards first: comply or explain

- Status: Accepted
- Date: 2026-12-04
- Decider: owner

## Context

Agent work was drifting into home-made patterns and terms ("reinventing customized wheels", owner commentary entry 2), including in our own first drafts, which invented 18 pattern names and several process terms that ITIL, KCS and DORA already name.

## Options considered

1. Write our own pattern language for agent work.
2. Adopt established standards only, with no tailoring.
3. Comply or explain: adopt established standards by default, tailor with a recorded reason, replace only with a recorded fit failure.

## Decision

Option 3. Every element of a solution is marked Adopt, Adapt or Deviate. A Deviate is written as an ADR. Local terms survive only as glossary aliases. "Comply or explain" is itself borrowed from the UK Corporate Governance Code; TOGAF calls a recorded exception a dispensation.

## Consequences

- Every design opens with a standards alignment table.
- Reviews can reject bespoke work that lacks one.
- Microsoft's agent guidance takes the same position (extend existing frameworks rather than build separate systems), so Microsoft-hosted work aligns without translation.
- Cost: a search for the standard before building anything. Accepted as cheaper than rework.
