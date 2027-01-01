# 0034. Every limit on agents has two independent layers, one of them a contract

- Status: Accepted (owner, 2027-01-01, on a button, rule `layered-controls@2027-01-01`: "Yes, worst limits first (Recommended)"); amends [0015](0015-agent-and-automation-identity.md) (interactive agent sessions keep the owner's one GitHub login; "interactive only" is our reading)
- Date: 2027-01-01
- Decider: owner

## Context

Agents work with the owner's own GitHub login. Asked that day whether they should get another, the owner answered on a button: "No, keep one login". The option's text accepts that going around a limit stays possible, but visible. The owner then typed:

"The corresponding compensating control for this kind of an issue would be that our ontology contracts are tight enough that they wouldn't be able to do it from there. And we need to think of that as a standard way of operating when it comes to the conduct of our AIs. That way, we're not in a spot of one localized control fails and now we have non-compliant behavior. This allows us to have layers."

How many layers each of our limits has was measured on 2027-01-01; the list is kept privately.

## Options considered

1. **Two independent layers for every limit, added to the worst limits first.** Chosen.
2. **The same, for all limits at once.** Not chosen: many changes to what agents may do in one step.
3. **A tight contract alone.** Not chosen: it stops mistakes and drift, but not an agent that can edit it.
4. **A login of their own for agents.** Not chosen by the owner.

## Decision

The rule, as the button showed it: "Every limit on agents has two layers that can't fail together; one is a contract with a closed list; where consequences are high, another tells you or lies outside agents' reach."

- The full text is in `design-standard.md`, section 5, "Layered controls", with one line in its definition of done.
- **Our reading,** marked so there, because the button didn't show it: what makes layers independent, that "another" may be the second layer, that a check that fails or can't run means no, how existing one-layer limits are treated, what is prevented and what is reported, and the eight parts of a contract. The always-loaded SOP page gets one sentence in section 7. It needs no new trigger: its row for designs, tier 1 tables and invariants already opens that page.
- **Worst limits first,** by risk and consequences. The option names the first ones; they are left out here, with the private list.
- **One button per step** (the option: "Each step gets its own button."). This record authorizes no change to a hook, a setting or a script.

## Alignment

| Element | Standard and term | Disposition | Reason |
|---|---|---|---|
| Several layers for one limit | Defence in depth, NIST SP 800-53 PL-8(1): controls allocated to locations and architectural layers, so that they reinforce each other | Adapt | It doesn't ask for independent layers; the owner's rule does ("can't fail together") |
| The contract | Design by contract (Meyer, 1992): precondition, postcondition, invariant | Adapt | Applied to what agents may do, not to routines. Meyer advises against checking a condition twice; we do it on purpose, where the second check lies in another reach. The closed list is default deny, as in ADR 0028 |
| The contract as compensating control | PCI DSS 4.0.1, Appendix B: similar level of defence, and "above and beyond" what is required anyway | Adapt | We take its test, not its worksheet or assessor. By that test a contract compensates only together with its other layer |
| One login for the owner and the agents | Separation of duties, NIST SP 800-53 AC-5; dual authorization, CM-5(4) | Deviate | See below |

**The deviation.**
- **Fit failure:** both controls need two people or roles that the system can tell apart. With one owner and one login, it can't.
- **Instead:** layers that share no agent, login or file where possible, and the owner told where consequences are high.
- **Risk:** the forge can't prove that a yes is the owner's (ADR 0015 says the same), and what the login can change can be gone around.
- **What is prevented:** mistakes, misreadings and drift, by the contract and its check.
- **What is only reported:** a change to a contract or its check, and an action that went past them. Another layer reports it to the owner, independently of the agent. It is prevented only where that layer lies outside the agents' reach.
- **Revisit:** when a limit is gone around on purpose, when agents run unattended with more rights than today, or when the forge offers a separate identity that the owner wants; at the latest at the next major release's post-mortem.

## Consequences

- A new limit costs a second layer, and a contract's page names it.
- A limit that has one layer today stays in use while its scope, the owner's approval (the rollout or an exception) and a review date are recorded. That is a known gap, not a failed check: a check that fails or can't run still means no.
- ADR 0015's identity for interactive agent sessions waits; the secrets standard, section 6, says so. Our reading, for the owner to confirm: the answer covers interactive sessions only, so ADR 0015 stands for CI jobs and for every unattended session, one on the owner's PC too.
- Risk: two layers that look independent share something nobody noticed. Naming what they share proves nothing, so the other layer is tested while the contract fails, and the contract says who sees the result.

**Why the rule exists, and when to look at it again** (ADR 0033): one failed control must not be enough. What remains prevents the breach or reports it, as listed above. Look again when agents get their own login, or when second layers catch nothing over two releases.

## Measure

| Measure | Source | Baseline | Target |
|---|---|---|---|
| Limits with two independent layers | The private list, counted again at each release review | Measured on 2027-01-01, kept privately | Every limit, except those with a recorded exception of the owner |

## Sources

Opened on 2027-01-01: NIST SP 800-53 release 5.2.0 (the OSCAL catalog); PCI DSS 4.0.1, Appendix B (a university's copy); Meyer, "Applying 'Design by Contract'", *Computer*, October 1992.

**Undo:** revert the merge. It also takes out the commit "Change enablement 1.1: the list wins", which is not part of this decision: pick that one again.
