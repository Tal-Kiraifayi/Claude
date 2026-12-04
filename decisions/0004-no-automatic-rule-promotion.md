# 0004. Rule promotion is never fully automatic

- Status: Accepted
- Date: 2026-12-04
- Decider: owner (via the SOP's maturity section)

## Context

Our maturity levels adopt the MLOps maturity model. At its level 4, model promotion can be policy-based and automatic. Our equivalent of a model is a curated decision rule.

## Options considered

1. Adopt MLOps level 4 as written: rules promote themselves when thresholds are met.
2. Deviate: automation may detect, analyze and draft, but a person approves.

## Decision

Option 2, a recorded Deviate. Rules are policy. Under ITIL change enablement a rule within pre-approved bounds is a standard change, and a rule that changes policy or an invariant is a normal change that needs a change authority.

## Consequences

- At maturity level 4, threshold breaches open problem records and the planner model drafts rule changes automatically; approval stays human.
- Revisit if the volume of standard changes makes human approval the constraint.
