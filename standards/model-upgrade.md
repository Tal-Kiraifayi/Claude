# Model upgrades: moving sessions to a newer model

How sessions move to a newer model when one becomes available, at the moment it costs the fewest tokens. Version 1.0, 2026-12-25 (ADR 0023). It applies to every Claude Code session run under this SOP: the orchestrator, long-lived role sessions and task sessions.

Disposition:
- **Adopt** ITIL change enablement. Moving to a newer model of the same family, through its alias, is a **standard change**: pre-approved, low risk, done the same way each time. Moving to another family (Opus to Sonnet, say) or pinning an old model is a normal change and needs the owner.
- **Adopt** ITIL release management for detection: a new model is a release from a supplier, checked at fixed points (section 2), not watched continuously.
- **Adapt** the restart SOP's clean handover (`session-restart-and-resume.md`, section 4) as the fallback way to move a session (section 4, way B).

## 1. How model changes work (facts, from the Claude Code documentation)

| Fact | Source |
|---|---|
| Aliases (`opus`, `sonnet`, `default`) move to newer models over time, but a session resolves its alias **once, at start**. A running session never moves by itself. | code.claude.com/docs/en/model-config (model aliases; when settings take effect) |
| A resumed session (`--resume`, `--continue`) keeps the model it was saved with. | model-config, "which model a resumed session uses" |
| Each model has its own prompt cache. After a switch, the next request reads the whole conversation with no cache hits. | code.claude.com/docs/en/prompt-caching, "switching models" |
| A session cannot change its own model with a tool. In a terminal session, someone types `/model <id>`. A session hosted on the Agent SDK can call `setModel`. | model-config; Agent SDK reference |
| `/compact` before `/model` is cheaper than the reverse: the summary request still reads the warm cache, and the new model then reads only the summary. | prompt-caching (cache mechanics); the order is an inference from them |
| The main conversation's cache lives about an hour on a subscription within plan limits, and five minutes on an API key or past usage credits. Past that, a switch costs no more than any other next turn. | prompt-caching, "cache lifetime" |
| No push notice for a new model is documented. A CLI update can move an alias, and the alias may require a minimum CLI version. | model-config, version history; the changelog |

## 2. When to check

At three fixed points, never on a timer:
1. **Each orchestrator start.** It compares its own model ID (shown in its system prompt and in `/status`) with the newest model of the same family in the documentation's version history and the changelog.
2. **Each checkpoint** the orchestrator writes. The same comparison, done in one line.
3. **When the owner mentions a new model.**

When a newer model is found, the orchestrator records it on the board and checks every long-lived session it runs (section 3). Task sessions need no check: they start on the alias, so the next one gets the newer model.

## 3. When to switch: the decision table

`scripts/model_switch_gauge.py` applies this table to a session's transcript. It reads the last model reply's model, its context size (all input tokens of that request) and its time. The first matching row wins.

| # | When | Then | Exit |
|---|---|---|---|
| 1 | The session already runs the newest model | No switch | 0 |
| 2 | It is a task session | No switch. It finishes; the next task session starts on the newest model | 0 |
| 3 | It is mid-task, or inside a maintenance window | Wait for the next task boundary | 4 |
| 4 | Its last reply is older than the cache life (default 60 minutes) | Switch now. The cache is already cold, so the switch adds nothing | 2 |
| 5 | Its context is at most 25% of the auto-compact window (for example, just after a compaction) | Switch now. The uncached re-read is small | 2 |
| 6 | Its context is at least 75% of the window | Wait. Let auto-compaction run, then switch (row 5 will match) | 4 |
| 7 | Anything else | At the next task boundary: compact first, then switch | 4 |
| — | The transcript is missing or holds no model reply | Not checked: report it, switch nothing | 3 |

The 25% and 75% bounds and the 60-minute cache life are settings of the table. Changing them is a standard change, made with their tests.

## 4. How to switch

- **Way A, the default: the owner types two commands.** When the table says "switch now", the orchestrator puts one line in its report to the owner: the session, the new model's full ID, and the two commands `/compact` and then `/model <full id>`. After a compaction that just happened, `/model` alone is enough. The owner does it when convenient; it is a standard change, so there is no card.
- **Way B, the fallback: a clean handover.** If a session cannot take the commands (no one at its terminal, or it is too near a limit to compact), the orchestrator starts a successor on the new model from the session's files and hands over by the restart SOP's section 4. The new session confirms before the old one stops.
- **Agent SDK sessions** switch with `setModel` at a task boundary, under the same table.

After any switch, the session states its new model ID in its next checkpoint.

## 5. Launch settings

- Launch long-lived and task sessions with the family alias (`--model opus`, `--model sonnet`, or `"model": "opus"` in settings), never a full ID. Then every new session starts on the newest model with no change to scripts.
- Pin a full ID only where a fixed model is the point, such as a scored evaluation run. Record the reason beside the pin.
- If a session started on the alias reports an older model than the documentation names, that is an incident: record the CLI version and the model, and check the documented conditions before pinning anything: fast mode (new sessions with fast mode on stay on a model that can run fast), organisation restrictions and defaults, `availableModels`, and the model environment variables such as `ANTHROPIC_DEFAULT_OPUS_MODEL`. `/status` shows the model and its source.

## 6. Measures

| Measure | Where the data comes from | Target |
|---|---|---|
| Hours from a new model's release to every long-lived session running it | Board entry (detection) and checkpoints (the switch) | Within one working day of detection |
| Switches made at row 4 or 5, out of all switches | Checkpoints | All of them |
| Sessions started on the alias that reported an older model | Section 5 incidents | 0 |
