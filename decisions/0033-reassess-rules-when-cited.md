# 0033. Reassess a rule when it is cited

- Status: Accepted (owner, 2027-01-01, typed on a button, plan reassess-rules@2027-01-01)
- Date: 2027-01-01
- Decider: owner

## Context

Some rules are made early in a project so that a feature is not overscoped or overbuilt against the rest. As the project grows, the reason can lapse while the rule stays. Example: a list of faults that block a release, written before the four-factor rating existed, was replaced by that rating when it was met again. The owner: "Start reassessing the utility of your rules as you're coming across them, because some rules are made in early development because we don't want to overscope or overbuild a feature out of proportion with the rest of the project as it naturally moves forward. Make that a consideration in your SOP when evaluating statements like my rule, my contract."

## Decision

Disposition: **Adopt** Chesterton's fence and ADR supersession; **Adapt** them to a session's habit.

- SOP section 2, item 5 (two sentences): a rule, contract or earlier decision cited as a reason is cited with why it was made. If that reason no longer holds, the session says so and proposes the change to the owner. It never drops or bends the rule itself. Safety rules and the owner's hard stops are not weakened this way.
- `design-standard.md`, section 10: each new rule names its reason and when to look at it again.

## Alternatives

1. A periodic audit of all rules: not chosen; the owner asked for it as rules are met.
2. Sessions relax a rule whose reason lapsed: not chosen; only the owner changes a rule.

## Standard

- Chesterton's fence (G. K. Chesterton, *The Thing*, 1929, as quoted on Wikipedia): understand why a thing was put up before clearing it; when its use is seen, it may go.
- MADR status "superseded by ADR-NNNN" (adr.github.io template): a changed decision gets a new record.
- ITIL continual improvement is the wider frame; not opened for this record.

## Consequences

- A session that cites a rule states its reason; a lapsed reason becomes a proposal, not a silent change.
- Two more sentences in the always-loaded SOP page.
- Risk: a session calls a live reason lapsed. The owner decides, so the cost is a question.

## Remediation plan

One revert: remove the SOP item 5, the checklist line and the index row; mark this record Superseded.

## Measure

Proposals to retire a rule that the owner accepts, per release (source: the decision log; baseline 1). Review at the next release review.
