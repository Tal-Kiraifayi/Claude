# 0023. Sessions move to a newer model at the cheapest moment, under a decision table

- Status: Proposed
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

Disposition: **Adopt** ITIL change enablement (moving to a newer model of the same family is a standard change) and release management (a new model is a supplier release, checked at fixed points). **Adapt** the restart SOP's clean handover as the fallback way to move a session.

- `standards/model-upgrade.md` holds the checks, the decision table, the two ways to switch and the launch rule (use the family alias).
- `scripts/model_switch_gauge.py` (tier 0) reads a session transcript and applies the table (tier 1). Its tests cover one row each, plus the no-input case.
- Moving to another model family, or pinning an older model, stays a normal change for the owner.

## Consequences

- Long-lived sessions follow new models within a working day, at the lowest token cost the table can find.
- The switch itself still needs `/model` typed in the session (way A) or a handover (way B). A session cannot change its own model from a tool. If Claude Code adds a supported way, revisit way A.
- The 25% and 75% bounds and the 60-minute cache life are estimates. Review them after the first three switches, against the checkpoints' token counts.
- A session started on the alias can still land on an older model under documented conditions (for example fast mode on a model that cannot run fast). The SOP treats that as an incident to diagnose, not a reason to pin.
