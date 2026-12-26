# Prime orchestrator: a flat session model (proposed)

Status: **Proposed, on file.** Written 2026-12-16. Not adopted as a standard. ADR 0018 (the decision desk and the harness orchestrator) stays in force until an ADR supersedes it. Nothing here has been run for a full day yet; the figures are estimates unless marked measured. One protocol test was run (the measured section below). The research behind the cost rules is in `claude-session-economy.md`, beside this file.

The owner's words (2026-12-16): "Lets fix and adapt to a flattened hierarchy model. This is also to move forward with compaction at 200k and tasks should be sized and defined so that the sonnet low sessions can execute to economize token use. You are inhabiting the primary orchestration role that will now directly delegate project level orchestrated exe commands in ephemeral task level sessions now. For advanced reasoning you will use opus medium by default and if needed open a specialized research fork with fable as needs arise."

And: "Everything outside of your session should be ephemeral to the task. If there are complex tasks that you need to spawn a temporary orchestration node specific to the project, you can do that, and we should add that into the spec, as complex workflows may require that. But by default, for regular tasks and work, we want to be able to do this as economically as possible, as the extra communication costs."

## Why

The chain in ADR 0018 is owner, decision desk, harness orchestrator, a planner and a builder lead per project, then builders. Each layer is a long-lived session, and three costs came with that:

- **Standing watches.** Measured from one orchestrator session's own transcript, weighted by token price: a 5-minute stall watch took about 40% of that session's spend over ten days. Nearly every tick found nothing, and every tick re-read the whole conversation.
- **Relays.** A decision went owner, desk, orchestrator, planner, builder. Each hop is a full context read at the receiver.
- **Long contexts.** Every turn in a long-lived session re-reads its history.

## The model

```
Owner  --  Prime orchestrator  --  [parallel] task sessions that end with their task
```

| Layer | Who | Model, effort | Does |
|---|---|---|---|
| Change authority | The owner | n/a | Class O decisions, product choices, goes on irreversible or outward-facing steps |
| Tier 3, planner | The prime orchestrator | Most capable general model, medium effort; never switched mid-session | Plans, sizes and briefs tasks, classes readings, verifies, merges, keeps the records, cards the owner |
| Tier 2, workers | Task sessions, in parallel | Cheapest model that does the task, low effort | One bounded task each, in its own worktree, then end |
| Research, on need | A separate research session | The strongest model | One written question: novel design, hard diagnosis |

The duties of the desk, the harness orchestrator, the planner and the builder lead don't disappear. The prime orchestrator holds them.

## Session types

| | Prime orchestrator | Task session (default) | Project node (temporary) | Research session |
|---|---|---|---|---|
| Count | 1 | Many | 0 by default; 1 per complex workflow | As needed |
| Lives for | Until recycled | One task | One workflow, one day at most | One question |
| Folder | The main checkout, clean; writes no product files | Its own worktree | Its own worktree; its tasks get theirs | Read-only |
| Prompt cache | 1 hour | 5 minutes | 5 minutes, or 1 hour if it waits between steps | 5 minutes |
| Limits | Compaction window 200k; recycle at about 150k | Wall-clock timeout (start: 20 minutes); a budget cap; about 200 changed lines | A token and time budget set at start | Wall-clock timeout |
| In | The state files | One brief, one page | A work order: goal, steps, stops, milestones | The question, what's ruled out, what to read |
| Out | Cards and short notes to the owner | One report of 15 lines or fewer, and a result file | A milestone note of 15 lines or fewer, only at: change ready, blocked, done | Findings, each marked verified or not |
| Talks to | The owner; the sessions it started | Nobody. Blocked means stop and report. | The prime orchestrator; its own task sessions | Nobody |
| Decides | Classes, plans, verifies, merges | Nothing | The order of its own steps and retries, inside the work order | Nothing |

### Communication rules

Every message costs a full context read at the receiver.

- One brief in, one report out. No status pings and no acknowledgements.
- Never message an idle session to ask what a file or the repository host can answer.
- Results go to files. The orchestrator reads counts and exit codes, and opens a result file only when the count is wrong.
- A task session never messages another task session.

### When a project node is justified

The default is none. Start one only when at least one of these holds:

1. The workflow is a chain of five or more dependent steps whose intermediate results the orchestrator doesn't need.
2. The work is serialised on a shared resource with fix rounds, so it's a long back-and-forth.
3. The back-and-forth would add more than about 30k tokens to the orchestrator's own context (estimate).

A node costs its own start-up and context, so it pays only when it keeps more than that out of the orchestrator's. It keeps a state file, takes no scheduled ticks, never asks the owner directly, and never merges: the orchestrator verifies and merges, so the maker isn't the checker.

## Sizing a task for a low-effort worker

| Rule | Starting value |
|---|---|
| Purpose | One, in one sentence |
| Scope | One file set that no other running task touches |
| Decisions | None left open. Every choice is in the brief, or the task stops and reports. |
| Done | Checkable by a command or a named test, written in the brief |
| Size | About 200 changed lines or fewer; a brief of one page or less |
| Stops | Named: "stop and report if X" |
| Output | Fixed shape: what changed, the commands run and their results, what wasn't done |

Escalation, with a cap at each step: the cheap worker; one retry with a corrected brief; a stronger worker or the orchestrator itself; a research session with a written question; the owner, for a product choice or anything irreversible.

## What a task session costs before it does anything (measured 2026-12-16)

A headless session on the cheap model at low effort, asked for a one-word reply, on one workstation with a typical set of plugins and connectors installed:

| Profile | Tokens written to cache | Tokens read from cache |
|---|---|---|
| Default profile, cold | about 76,000, at the 1-hour rate | 0 |
| Default profile, repeated in the same folder | about 30,000 | about 45,000 |
| Slim (no MCP servers, no skills, six tools, 5-minute cache), cold | about 18,000 | about 4,000 |
| Slim, repeated within 5 minutes | about 1,000 | about 20,000 |

- The fixed cost of a short-lived session is its prompt prefix. With the default profile, that fixed cost is larger than most small tasks; by API price the slim cold start cost about a seventh of the default one, and a warm slim repeat about a sixtieth.
- Keep one fixed slim profile for every task session, and start them in batches, so they share the cached prefix. A different cache lifetime, tool list or MCP set makes a different prefix.
- Project hooks still ran in the slim profile: a command naming a secret file was refused.
- Launch environment matters. Started from one shell, the project's hooks couldn't find their interpreter and refused every command; started from another, the same session worked. Test the launcher from the shell it will really use.
- The client had no turn-cap flag, so a hung task is bounded by a wall-clock timeout and a budget cap.

## Waking and polling

**Wake on events, bound every wait with a timeout, and poll in the model only as a stopgap.** The orchestrator starts every task, so it knows what's running and when each must end.

| What can stall | How it's caught | Tokens while waiting |
|---|---|---|
| A task finishes | It runs as a background subagent or a headless process; its exit wakes the orchestrator | 0 |
| A task hangs | A wall-clock timeout and a budget cap end it; the board row goes to "stopped", then the escalation ladder | 0 |
| CI or a review bot | A background command that blocks until the checks finish, with its own timeout | 0 |
| A planned item becomes unblocked | Unblocking only happens when the orchestrator merges or closes something, so it checks the board in that same turn | 0 extra |
| A dated event | A one-shot scheduled job | One tick |
| The owner hasn't answered | Not polled; listed in the next roll-up | 0 |
| The orchestrator itself is stuck | A scheduled script outside the model reads its transcript and the board, and notifies the owner | 0 |

A stopgap heartbeat inside the orchestrator, until the outside script exists: every 30 minutes, one tool call per tick, created when the first task starts and deleted when nothing is running. It's only reasonable while the 1-hour prompt cache applies; with a 5-minute cache every such tick re-writes the whole context.

## Recycling the orchestrator

Recycle on a threshold, before a stall.

**Restart, at the next point where nothing is in flight, if any of these is true:**

| Signal | Why |
|---|---|
| Context at or past about 150k | Ahead of the 200k compaction backstop |
| Idle for more than the cache lifetime | The cache is cold; resuming re-writes everything, and a fresh start writes less |
| A compaction happened | The owner's exact words may now be a paraphrase |
| It re-asks something decided, misquotes a ruling, or repeats finished work | The context has degraded |
| Two corrections on the same point didn't stick | The vendor's own guidance is to clear and start again with a better prompt |
| The client was upgraded, or the tool set changed | The cache is gone anyway |

**Don't restart** while tasks or a node are running, while a question to the owner is open, or when the session is warm, small and behaving. A warm, focused compaction at a batch boundary is a reasonable alternative to a restart.

**Expected cadence:** once at the start of each day, and at most once or twice more. More than three a day means task reports are too large.

**Procedure:** the orchestrator checkpoints (board and decision log current, nothing running or each running task's timeout written down, checkout clean); it's closed; a new one starts in the same folder, reads the model, the board and the tail of the decision log, and reports the board's counts; the counts are compared.

**State lives in files:** a task board (one row per task: state, session, timeout, brief, result), a decision log of the owner's words, one brief and one result file per task, and one state file per project node. A standing rule goes into the instruction files the moment the owner gives it, never only into the conversation, because early conversation is what compaction loses.

## Standards alignment

| Element | Standard and term | Disposition | Reason |
|---|---|---|---|
| One planner, bounded workers | Orchestrator-workers (Anthropic, "Building effective agents"); section 7 of the SOP | Adopt | n/a |
| Who decides, by cost | Tiered decision model, section 5 of the SOP | Adopt | The tiers stay; the number of sessions between them drops |
| Board, task sessions, outside watchdog | Scheduler-Agent-Supervisor (Azure Architecture Center, cloud design patterns) | Adapt | The scheduler is a model session, not a service. **This mapping is ours:** a search on 2026-12-16 found nobody applying the name to LLM agents. |
| Checkpoint, then a fresh session | Durable execution: checkpoint and resume. Anthropic's "Effective harnesses for long-running agents" describes the same for agents: a progress file, version history and a feature list carry state into fresh sessions. | Adopt | The term others use |
| Restart on a threshold with overlap | Application pool recycling (IIS) | Adapt | The threshold is context size and cache age, not requests or memory |
| A supervisor that does no work | Supervision trees (Erlang/OTP); Health Endpoint Monitoring (Azure Architecture Center) | Adapt | The supervisor is a scheduled script |
| State outside the process | The Twelve-Factor App, factors VI (processes) and IX (disposability) | Adopt | n/a |
| Planned items start when unblocked | Kanban pull; ADR 0019 | Adopt | n/a |
| The owner's decisions | ADR 0018's classes S, H and O; change enablement | Adopt | Only the path to the owner is shorter |
| Decision desk and harness orchestrator as separate sessions | ADR 0018 | **Deviate (proposed)** | Fit failure: the standing cost above. Replaced by one orchestrator. Risk: the maker and the checker are one session. Needs an ADR before it's adopted. |

## Risks and open questions

| # | Concern | Handling proposed |
|---|---|---|
| 1 | Maker and checker are one session: the desk classed a merge and the orchestrator performed it | Keep an independent check on every merge: CI, the review bot for code, and a second reviewer that didn't write the brief |
| 2 | A low-effort worker on work that has judgement in it will guess | No open decisions in a brief; a stronger worker where the task has design in it; measure the first-pass rate before fixing the split |
| 3 | Splitting work loses implicit decisions (see the research file) | The same rule as 2, and the orchestrator verifies every result before reporting it |
| 4 | Ephemeral sessions forget | State in issues and files, never in a session |
| 5 | Fresh sessions aren't free: each writes its own prompt prefix | Small briefs, only the tools needed, the 5-minute cache; measure tokens per finished task against the same work in one session |
| 6 | Hooks and deny rules must apply in every task session | Test it once per session type and record the result |
| 7 | How a subscription's usage limit weighs cached tokens isn't documented | Measure a day against the client's usage report |
| 8 | Work in flight under the old model | Drain it; new items start under the new one |

## Measures

| Measure | Where the data comes from |
|---|---|
| First-pass rate of low-effort tasks | The task board |
| Retries and escalations per task | The task board |
| Tokens per finished task, and against the same work in one session | Session transcripts |
| Tokens spent on quiet ticks per day (target 0) | Session transcripts |
| Longest time a hung task sat unnoticed | The board's timestamps |
| Owner interruptions per day | The decision log |

## What would make this a standard

An ADR that supersedes ADR 0018; a week of the measures above; the role cards and the session-harness playbook brought in line; and the outside watchdog script with its tests.
