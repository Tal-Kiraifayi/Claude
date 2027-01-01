# 0034. Every limit on agents has two independent layers, one of them a contract

- Status: Accepted (owner, 2027-01-01, on a button, rule `layered-controls@2027-01-01`: "Yes, worst limits first (Recommended)"); amends [0015](0015-agent-and-automation-identity.md) (agent sessions keep the owner's one GitHub login)
- Date: 2027-01-01
- Decider: owner

## Context

Agents work with the owner's own GitHub login. Asked that day whether they should get another, the owner answered on a button: "No, keep one login". The option's text accepts that going around a limit stays possible, as long as it is visible. The owner then typed:

"The corresponding compensating control for this kind of an issue would be that our ontology contracts are tight enough that they wouldn't be able to do it from there. And we need to think of that as a standard way of operating when it comes to the conduct of our AIs. That way, we're not in a spot of one localized control fails and now we have non-compliant behavior. This allows us to have layers."

How many layers each of our limits has was measured on 2027-01-01; the list is kept privately.

## Options considered

1. **Two independent layers for every limit, added to the worst limits first.** Chosen.
2. **The same, for all limits at once.** Not chosen: many changes to what agents may do in one step.
3. **A tight contract alone.** Not chosen: it stops mistakes and drift, but not an agent that can edit it.
4. **A login of their own for agents.** Not chosen by the owner.

## Decision

The rule, as the button showed it: "Every limit on agents has two layers that can't fail together; one is a contract with a closed list; where consequences are high, another tells you or lies outside agents' reach."

- The full text is in `design-standard.md`, section 5, "Layered controls", with one line in its definition of done. The always-loaded SOP page gets one sentence in section 7. It needs no new trigger: its row for designs, tier 1 tables and invariants already opens that page.
- **Worst limits first,** by risk and consequences. The option names the first ones; they are left out here, with the private list.
- **One button per step** (the option: "Each step gets its own button."). This record authorizes no change to a hook, a setting or a script.

## Alignment

| Element | Standard and term | Disposition | Reason |
|---|---|---|---|
| Several layers for one limit | Defence in depth, NIST SP 800-53 PL-8(1): controls in layers that reinforce each other | Adopt | Names what the owner asked for |
| The contract | Design by contract (Meyer, 1992): precondition, postcondition, invariant | Adapt | Applied to what agents may do, not to routines. Meyer advises against checking a condition twice; we do it on purpose, where the second check lies in another reach. The closed list is default deny, as in ADR 0028 |
| The contract as compensating control | PCI DSS 4.0.1, Appendix B: similar level of defence, and "above and beyond" what is required anyway | Adapt | We take its test, not its worksheet or assessor. By that test a contract compensates only together with its other layer |
| One login for the owner and the agents | Separation of duties, NIST SP 800-53 AC-5; dual authorization, CM-5(4) | Deviate | See below |

**The deviation.**
- **Fit failure:** both controls need two people or roles that the system can tell apart. With one owner and one login, it can't.
- **Instead:** layers that share no agent, login or file where possible, and the owner told where consequences are high.
- **Risk:** the forge can't prove that a yes is the owner's (ADR 0015 says the same), and a limit that the login can change is detected when broken, not prevented.
- **Revisit:** when a limit is gone around on purpose, when agents run unattended with more rights than today, or when the forge offers a separate identity that the owner wants; at the latest at the next major release's post-mortem.

## Consequences

- A new limit costs a second layer, and a contract's page names it.
- Limits that have one layer today stay in force as they are; each gap is an open action until its button.
- ADR 0015 stands for CI jobs and unattended automation. Its identity for interactive agent sessions waits.
- Risk: two layers that look independent share something nobody noticed. So a contract names what its layers share.

**Why the rule exists, and when to look at it again** (ADR 0033): one failed control must not be enough for non-compliant behaviour. Look again when agents get their own login, or when second layers catch nothing over two releases.

## Measure

| Measure | Source | Baseline | Target |
|---|---|---|---|
| Limits with two independent layers | The private list, counted again at each release review | Measured on 2027-01-01, kept privately | Every limit, except where the owner accepts one layer |

## Sources

Opened on 2027-01-01: NIST SP 800-53 release 5.2.0 (the OSCAL catalog); PCI DSS 4.0.1, Appendix B (a university's copy); Meyer, "Applying 'Design by Contract'", *Computer*, October 1992. ISO/IEC 27001, which the glossary names for "control", was not.

**Undo:** revert the commit. No other record depends on it.
