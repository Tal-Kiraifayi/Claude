# Model upgrades: moving sessions to a newer model

How sessions move to a newer model when one becomes available, at the moment it costs the fewest tokens. Version 1.0, 2026-12-25 (ADR 0023). It applies to every Claude Code session run under this SOP: the orchestrator, long-lived role sessions and task sessions.

Disposition:
- **Adopt** ITIL change enablement. Moving to a newer model of the same family, through its alias, is a **standard change**: pre-approved, low risk, done the same way each time. Moving to another family (Opus to Sonnet, say) or pinning an old model is a normal change and needs the owner.
- **Adopt** ITIL release management for detection: a new model is a release from a supplier, checked at fixed points (section 2), not watched continuously.
- **Adapt** the restart SOP's clean handover (`session-restart-and-resume.md`, section 4) as the default way to move a long-lived session (section 4; owner, 2026-12-25).

## 1. How model changes work

Status per row: **Verified** (the Claude Code documentation says so), **Observed** (seen in session transcripts, 2026-12-21 to 2026-12-25), **Inference** (follows from the rows above, not tested).

| Fact | Status and source |
|---|---|
| A session resolves its model alias (`opus`, `sonnet`, `default`) once, when it starts. Aliases move to newer models with CLI releases. A running session does not move by itself. | Verified for start-time resolution and for aliases moving (code.claude.com/docs/en/model-config). Observed for running sessions: two long-lived sessions started with `--model opus` stayed on the older model, while a new `--model opus` session on the current CLI the same day answered as the newer one. The owner then switched one of the two by hand, in the middle of a turn. Its transcript shows the new model on the next reply but no `/model` command, so read the model from the replies |
| A resumed session (`--resume`, `--continue`) keeps the model it was saved with. | Verified (model-config, "which model a resumed session uses") |
| Each model has its own prompt cache. After a switch, the next request writes almost the whole conversation to the cache again. | Verified (code.claude.com/docs/en/prompt-caching, "switching models"). Observed in two switches: of 138K and 161K context tokens, only 24K (the shared system prompt and tools) were still cached. The rest (113K and 137K) were written again. In a third switch, nothing was cached and all 135K were written |
| A session cannot change its own model with a tool. In a terminal session, someone types `/model <id>`. A session hosted on the Agent SDK can call `setModel`. | Verified (model-config; Agent SDK reference) |
| `/compact` before `/model` is cheaper than the reverse. The summary request still reads the warm cache, and the new model then reads only the summary. | Inference from the cache rows |
| The main conversation's cache lives about an hour on a subscription within plan limits, and five minutes on an API key or past usage credits. After that, a switch costs no more than any other next turn. | Verified (prompt-caching, "cache lifetime") |
| Per-model settings (effort, auto-compact window) are keyed by the full model ID. A newer model without its own entry runs on the defaults, which can be a larger auto-compact window. | Observed: a session on the newer model with no entry ran past the older model's 200K window, to 244K |
| No push notice for a new model is documented. A session started on the alias can still land on an older model under documented conditions (fast mode, organisation defaults, model environment variables). | Verified (model-config; changelog) |

## 2. When to check

At three fixed points, never on a timer:
1. **Each session start.** Every session, task sessions included, states the full model ID it runs on (its system prompt and `/status` show it). A launcher that captures a session's JSON output records the model that answered. The orchestrator compares it with the newest model of the same family in the documentation's version history and the changelog.
2. **Each checkpoint** the orchestrator writes. The same comparison, in one line, for every long-lived session it runs.
3. **When the owner mentions a new model.**

When a newer model is found, the orchestrator records it on the board and applies section 3 to each long-lived session. A task session that starts on the alias and reports the newer model needs nothing more. One that reports an older model is a section 5 incident.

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
| 7 | Anything else | Wait for the next compaction, then switch (row 5 will match) | 4 |
| — | The transcript is missing, holds no model reply, or has a damaged line after the last one; or its context is over the window given | Not checked: report it, switch nothing | 3 |

The gauge needs the session's real auto-compact window for its model (`--window`). If the context is larger than the window it was given, it reports "not checked" instead of guessing.

The 25% and 75% bounds and the 60-minute cache life are settings of the table. They are estimates: review them after the first three switches, against the token counts in the checkpoints. A change to them goes through `change-enablement.md` (same folder), with their tests.

## 4. How to switch

- **The default: a clean handover** (owner, 2026-12-25). When the table says "switch now", which is normally right after a compaction, the session writes its checkpoint and the orchestrator puts one line in its report to the owner: the session is ready to hand over, and which launch card starts its successor. The owner starts the successor, which gets the newest model from the alias. It confirms by the restart SOP's section 4 before the old session stops. Whatever is not in the checkpoint is lost, so the checkpoint comes first. It is a standard change, so there is no card.
- **The alternative: `/model <full id>`,** typed by the owner in the session. It keeps the working context and pays for it once, uncached. Use it when the owner prefers it for that session.
- **Agent SDK sessions** switch with `setModel` at a task boundary, under the same table.

**Effort stays at the new model's default** (owner, 2026-12-25). Do not copy the old model's effort to the new one. The default holds only where nothing else sets effort: the `CLAUDE_CODE_EFFORT_LEVEL` environment variable, and a top-level `effortLevel` in project, local or managed settings, apply to every model (code.claude.com/docs/en/model-config). Check both at a switch. **The auto-compact window is carried over** (owner, 2026-12-26, on a card: "Yes, 200k"): a newer model without its own entry runs on its default window, and every step re-reads the whole conversation. Observed on the first switch without it: conversations grew to 367K tokens where the older model stopped at 200K. The settings file is the owner's: when a session first runs on a newer model, by a switch or because it started there, look whether the entry is present, and if not, ask once for `modelSettings.<new model ID>.autoCompactWindow` with the old value. Until the entry is confirmed in the settings file, the session runs on the default window: give the gauge the window that really applies (`--window`), not the one asked for.

After any switch, the session states its new model ID in its next checkpoint.

## 5. Launch settings

- **Every new session starts on the most recent model, at its default effort** (owner, 2026-12-25). A brief that names another effort for one task still applies to that task.
- Launch long-lived and task sessions with the family alias (`--model opus`, `--model sonnet`, or `"model": "opus"` in settings), never a full ID. Then every new session starts on the newest model with no change to scripts.
- Pin a full ID only where a fixed model is the point, such as a scored evaluation run. Record the reason beside the pin.
- If a session started on the alias reports an older model than the documentation names, that is an incident: record the CLI version and the model, and check the documented conditions before pinning anything: fast mode (new sessions with fast mode on stay on a model that can run fast), organisation restrictions and defaults, `availableModels`, and the model environment variables such as `ANTHROPIC_DEFAULT_OPUS_MODEL`. `/status` shows the model and its source.

## 6. Measures

| Measure | Where the data comes from | Target |
|---|---|---|
| Hours from a new model's release to every long-lived session running it | Board entry (detection) and checkpoints (the switch) | Within one working day of detection |
| Switches made at row 4 or 5, out of all switches | Checkpoints | All of them |
| Sessions started on the alias that reported an older model | Section 5 incidents | 0 |
