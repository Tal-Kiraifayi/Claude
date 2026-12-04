# 0005. Tiered decision model adapts ITIL tiered support

- Status: Accepted
- Date: 2026-12-04
- Decider: owner (via the SOP)

## Context

The owner's direction: a smart model thinks and orchestrates, cheaper workers and plain code do the work, and the logic is curated rather than left in prompts. That needs a rule for which decision goes where.

## Options considered

1. A home-made tier scheme with its own names (the first draft).
2. ITIL tiered support with functional escalation, applied to decisions.
3. KCS Intelligent Swarming.

## Decision

Option 2, an Adapt. Tier 0 automation, tier 1 curated rules, tier 2 worker model, tier 3 planner model, then the change authority. Each tier handles what it can or escalates; every rule table ends in functional escalation. In GoF terms this is Chain of Responsibility. Swarming was not chosen because it routes work to people by expertise, while these tiers route decisions by cost, which is where the cost is controlled.

## Consequences

- Curation follows ITIL problem management and the KCS Evolve Loop: recurring escalations become problems, then known errors, then rules (shift-left).
- The shift-left rate is the measure that curation is working.
