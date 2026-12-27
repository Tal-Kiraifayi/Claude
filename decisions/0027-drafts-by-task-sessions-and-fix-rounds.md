# 0027. Task sessions open drafts, a yes "once cleared" covers fixes, and the owner decides after three fix rounds

- Status: Accepted (owner, 2026-12-27, on button cards). Amends [0019](0019-pull-model-and-plan-approved-merges.md) ("one head") and the owner's cap of 2026-12-06 on fix rounds (TPM SOP, sections 5 and 8).
- Date: 2026-12-27
- Decider: owner

## Context

A static check of the orchestrator's rule pages found three rules that practice had left. Task sessions pushed drafts although the TPM SOP said the orchestrator pushes. A merge go covered one head, but heads moved after a "Yes, once cleared". The cap of two fix rounds was counted nowhere and passed several times.

## Decision

The words of the options the owner picked:

| Question | Owner's answer |
|---|---|
| May helper sessions push their own work and open a draft? | "Yes, drafts only (Recommended)": "Helpers may push their own branch and open a draft. Never merge, never mark it ready, never start a server run." |
| Does "Yes, once cleared" cover later versions that only fix what the reviews found? | "Yes, for fixes only (Recommended)": "Your yes holds while the changes only mend review findings. Anything a player would newly notice comes back to you." |
| How many rounds of fixes before the owner is asked? | "Ask after the third (Recommended)": "Counted on the board. After three rounds you decide: go on, cut it smaller, or drop it." |

Not chosen: drafts only in private repositories, or only the orchestrator pushes; a new yes for each version; no limit for bug fixes, or two rounds enforced.

**Reading:** "player" is any user of the product. What such a user would newly notice goes back to the owner also when it answers a review finding, and also when every gate is green. "May" is a permission: the brief says whether a session pushes. A forced push is not covered; it stays with the orchestrator.

Disposition: **Adopt** draft pull requests as the forge has them; the round limit is the "iteration limit and a defined fallback" of the design standard (section 11), with the owner's number.

## Consequences

- The secret scan and the privacy check come before every push of a task session, follow-up fixes too, and cover the pull request's text: a public draft is public at once.
- The maker is still not the checker: the orchestrator reviews, marks ready and merges. Every new head is reviewed again, at exactly that head.
- A permission rule that denied task sessions every push now denies merge, mark-ready and forced pushes.

## Open

Whether "server run" leaves room for a server on a task session's own port. Until the owner rules otherwise it does not: a task session starts no server, also not on a port of its own and not through a script that starts one. The orchestrator runs those checks and hands over the evidence. A port of one's own avoids collisions; it gives no permission.

## Revisit

When a task session's push publishes something it should not, or when most changes reach a fourth round.
