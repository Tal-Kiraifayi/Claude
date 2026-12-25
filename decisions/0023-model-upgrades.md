# 0023. Sessions move to a newer model at the cheapest moment, under a decision table

- Status: Accepted
- Date: 2026-12-25
- Decider: owner

## Context

A newer Opus model became available, and many long-lived sessions stayed on the older one. A Claude Code session resolves its model alias once, when it starts, so a running session never moves on its own. A resumed session keeps its saved model. Switching models drops the prompt cache, so the next request reads the whole conversation again with no cache hits. A badly timed switch wastes tokens; never switching wastes the newer model.

The owner, 2026-12-25: "I noticed that when models update, like when we got access to Opus 5.6, a lot of conversations were not being moved to it. So I'd like to also start looking into how to automatically upgrade to the most recent model when that becomes available, but to do it in a smart way, which means assessing how soon you can auto-compact and then going to the new model so that we're not wasting tokens. Also, that should probably go into SOP somewhere."

## Options considered

1. **A decision table, applied by a read-only gauge, with the switch made at the cheapest moment.** Chosen. The cheap moments are right after a compaction (a small context) or once the cache has expired (a long idle gap).
2. **Switch every session as soon as a new model is found.** Not chosen: a long session re-reads its whole context uncached on the new model.
3. **Never switch running sessions; only new sessions pick up the alias.** Not chosen: the orchestrator and long-lived role sessions run for days and would stay behind.
4. **Pin full model IDs everywhere and change them by hand.** Not chosen: every launcher and settings file would need a change for each release.

## Decision

Disposition: **Adopt** ITIL change enablement (moving to a newer model of the same family is a standard change) and release management (a new model is a supplier release, checked at fixed points). **Adapt** the restart SOP's clean handover as the default way to move a long-lived session.

- `standards/model-upgrade.md` holds the checks, the decision table, the two ways to switch and the launch rule (use the family alias).
- `scripts/model_switch_gauge.py` (tier 0) reads a session transcript and applies the table (tier 1). Its tests cover one row each, plus the no-input case.
- The owner's answers, 2026-12-25:
  - Long-lived sessions switch by clean handover. Typing `/model` was the recommended option and was not chosen.
  - New sessions: "We should probably just make it SOP that whenever a new session starts, that it always starts on the most recent mossel, but the effort always stays at the whatever the default designation is." ("mossel" is a typing slip for "model".) So a new model gets no copy of the old model's per-model settings.
  - Timing: after the session's next compaction. That is the normal point. A session whose cache has already gone cold can switch without waiting for one (row 4 of the table).
- Moving to another model family, or pinning an older model, stays a normal change for the owner.

## Consequences

- Long-lived sessions follow new models within a working day, at the lowest token cost the table can find.
- A handover needs the owner to start the successor, and loses any context that is not in the checkpoint. A session cannot change its own model from a tool. If Claude Code adds a supported way, revisit this.
- The 25% and 75% bounds and the 60-minute cache life are estimates. Review them after the first three switches, against the checkpoints' token counts.
- A session started on the alias can still land on an older model under documented conditions (for example fast mode on a model that cannot run fast). The SOP treats that as an incident to diagnose, not a reason to pin.
