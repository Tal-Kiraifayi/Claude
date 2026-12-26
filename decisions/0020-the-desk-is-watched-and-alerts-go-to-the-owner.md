# 0020. The orchestrator watches the decision desk and tells the owner directly when a card holds it up

- Status: Accepted; amended by [0022](0022-flat-session-model.md) (no scheduled check, no desk); see also [0024](0024-pull-work-enforced-by-hooks.md), which allows one timer that pulls work
- Date: 2026-12-10
- Decider: owner

## Context

An open question card holds the desk's turn open. While it is open the desk receives no messages and its timers don't fire. In one outage of about 12 hours, about 8 hours were an unanswered card, with three projects waiting behind it. The orchestrator's stall watch covered project sessions only, and it reported to the desk, which was the session that was stuck.

## Options considered

1. **The orchestrator watches the desk and alerts the owner directly.** Chosen.
2. **Every project's watch also checks the desk.** Not chosen: one stall would be reported once per project.
3. **No cards; plain text questions only.** Not chosen: button cards are an accessibility requirement (TPM SOP §12).

## Decision

Disposition: **Adapt** ITIL monitoring and event management. The exception to "the orchestrator sends owner items through the desk" (ADR 0018) is this one alert, because the normal route is what has failed.

- **Threshold:** a card open for more than 30 minutes with at least one message waiting. Both must be true, so a long card with nothing behind it makes no noise.
- **Who:** the orchestrator only, in one scheduled job (playbook 5.10d).
- **To whom:** the owner, directly, once per card. It resets when that card closes.
- **Prevention comes first:** the desk opens cards only while the owner is there (`standards/session-restart-and-resume.md`, section 3).

The owner, on the decision desk's card, 2026-12-10. Question: "Restart SOP (Claude #37): merge it once checks and Codex's review are clean? Your go also covers two small changes: EXE's 5-minute watch covers this desk session too, and your start-up reminder hook tells every resumed session to follow the restart steps." Answer: "Yes, merge + both changes (Recommended)". That card asked about the watch, not about who is told, so a second card asked.

The owner, second card, 2026-12-10. Question: "If one of my cards sits open over 30 minutes with work waiting behind it, may EXE tell you directly? I can't, because an open card stops me. It would be once per card, naming the card and what's waiting." Answer: "Yes (Recommended)". Card text: "Goes into the restart SOP as your decision".

## Consequences

- The owner can hear from the orchestrator directly, in this one case.
- Measure: cards open over 30 minutes with a message waiting; target 0. Revisit the threshold if the alert fires more than once a week.
