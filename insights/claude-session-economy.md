# Claude session economy: end a session or compact it (research, informational)

Status: **informational, on file.** Researched 2026-12-16. Not a standard.

The question: for a long-lived orchestrator session, should it be ended and restarted from a state file instead of compacted, and where is the line between reasonable and excessive? This file holds what Anthropic's own sources say, what others have published, and what that changes in the proposed flat session model (`prime-orchestrator-flat-model.md`, beside this file).

**How this was gathered.** Two read-only research passes by Sonnet subagents on 2026-12-16: one limited to Anthropic's own sources, one on everyone else. The orchestrating session compared the two reports with each other and with the model's own estimates. It did not re-open the pages itself. Marks: **V** = the researcher read the page; **NV** = search snippet only, or the page wasn't opened; **ND** = not documented in the pages read. Re-read a page before quoting it anywhere that matters.

Short page names used below: `C/` = `code.claude.com/docs/en/`; `P/` = `platform.claude.com/docs/en/`; `A/` = `anthropic.com/engineering/`.

## 1. Bottom line

| Position | Verdict | Why |
|---|---|---|
| If the cache has gone cold, restart instead of resuming or compacting | **Holds** | The docs say a compaction on a cold cache reprocesses the whole history uncached, and the first message after a break longer than the cache lifetime reprocesses the full context. A fresh, smaller context writes less. |
| Compaction only as a safety net | **Soften** | Anthropic's own guidance treats a warm `/compact` with a focus hint, at a natural break, as normal practice. For an orchestrator whose state is on the board, restart is still the better default, but a warm, focused compact mid-day is reasonable, not excessive. |
| Never poll in the model | **Holds in direction; our own evidence** | The docs say a scheduled task sends the full context on every fire, even when idle, and call the Monitor tool often more token-efficient than polling. No outside measurement was found. Our own figure (a 5-minute watch took about 40% of one orchestrator session's spend) is the only measurement we have. |
| Restart costs about 100k full-price tokens | **Probably high** | A new session in the same directory can reuse the cached system prefix when the start-up git status snapshot matches. Start restarts from a clean checkout to get that. |
| The orchestrator on one model, research on a stronger one | **Holds, with a rule** | Each model has its own cache, so switching model inside the orchestrator throws its cache away. Research goes to a separate session; the orchestrator never changes model mid-session. Effort changes keep the cache on Opus 5.5 and Sonnet 5.5. |
| Plan limits weigh cached tokens like the price list | **Still open** | Not documented. Measure with `/usage`. |
| The patterns (Scheduler-Agent-Supervisor, pool recycling, supervisor trees) | **Our own mapping** | The search found nobody applying those names to LLM agents. The only named pattern others use is durable execution (checkpoint and resume). Record the mapping as ours in the ADR. |

## 2. Anthropic's own sources

### 2.1 Prompt cache (V; `C/prompt-caching`, `P/build-with-claude/prompt-caching`)

| Fact | Value |
|---|---|
| Main conversation, including `claude -p` and SDK turns, on a subscription inside included usage | 1 hour |
| Main conversation on an API key, a cloud provider, or usage past the plan's limit | 5 minutes |
| Subagents, workflows, teammates, forks, compaction requests, titles | 5 minutes everywhere (a few server-controlled helpers get 1 hour) |
| Controls | `CLAUDE_CODE_PROMPT_CACHE_TTL` / `promptCacheTtl` (main); `CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL` / `subagentPromptCacheTtl` (others); `FORCE_PROMPT_CACHING_5M`; `ENABLE_PROMPT_CACHING_1H` |
| Price against base input | 5-minute write 1.25x; 1-hour write 2x; read 0.1x, except 0.05x on Opus 5.5 and Sonnet 5.5 and 0.025x on Fable and Mythos 5.1/5.2 |
| Smallest cacheable prompt | 512 tokens on the 5.5 models and Fable 5.x |
| **Throws the cache away** | A model switch; an effort change on most models (kept on Opus 5.5, Sonnet 5.5, Haiku 5.5, Fable 5.1+); fast mode; a change to the tool set (adding or removing an MCP server, denying a whole tool) unless tool search defers them; compaction; image trimming; a Claude Code upgrade |
| **Keeps the cache** | Editing CLAUDE.md (it's read at start only), permission mode, output style, skills, `/recap`, `/rewind` |
| `/clear` | Starts a new prefix (project context is re-read) |
| Resume | Sends the whole history again; reads from cache only inside the lifetime |

### 2.2 Cache across sessions (V; `C/prompt-caching`, cache scope)

- The cache is in effect scoped to one machine and one directory, because memory paths and the working directory are part of the prefix.
- Parallel sessions in the same directory can share it.
- Sequential sessions share the prefix only when the start-up git status snapshot matches.
- A fork reads its parent's cache on its first request. A subagent does not.

### 2.3 Compaction (V; `C/prompt-caching`, `C/context-window`, `C/how-claude-code-works`, `C/model-config`, `C/costs`, `C/best-practices`)

- The summary is a separate request that carries the system prompt, the tools and the full history. Warm, it reads the prefix at the cached rate. Cold, it's a full uncached pass, so it costs most when resuming an old session.
- Afterwards the cache is rebuilt for the shorter history.
- **Survives:** CLAUDE.md, auto memory, the system prompt, skill descriptions, up to 5 recent files, invoked skills (capped), the plan file, background tasks.
- **Summarised away:** path-scoped rules, nested CLAUDE.md files, context added by hooks, and detailed instructions from early in the conversation.
- **Threshold:** on the 1M-window models the default is a 400k window, compacting at about 367k. Set it with `/autocompact 200`, `--autocompact`, the `autoCompactWindow` setting, or `CLAUDE_CODE_AUTO_COMPACT_WINDOW` (the environment variable wins). Minimum 100k.
- **Idle compaction:** a conversation left idle on the 1-hour lifetime can be compacted by the client. `idleCompaction: false` turns it off (v2.1.290+).
- Auto-compaction stops with an error after a few tries if one output keeps refilling the context.
- Guidance: `/clear` between unrelated tasks; `/compact` at natural breaks, with a focus.
- **Conflicting:** one pass reported `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` as documented in `C/env-vars`; the other didn't find it in the pages it read. Use `CLAUDE_CODE_AUTO_COMPACT_WINDOW=200000` and don't rely on the percentage variable until it's re-read.

### 2.4 Guidance on long-running agents (V unless marked)

| Source | Date | What it says |
|---|---|---|
| Effective context engineering for AI agents (`A/effective-context-engineering-for-ai-agents`) | 2025-09-29 | Recall drops as the window fills ("context rot"). Use compaction, notes kept outside the window, and subagents that return a summary of about 1,000 to 2,000 tokens. |
| Effective harnesses for long-running agents (`A/effective-harnesses-for-long-running-agents`) | 2025-11-26 | Compaction alone isn't enough. A progress file, git history and a feature list carry state into fresh sessions. |
| How we built our multi-agent research system (`A/multi-agent-research-system`) | 2025-06-13 | The lead saves its plan to external memory and spawns fresh subagents with handoff summaries. An Opus lead with Sonnet subagents beat single-agent Opus by 90.2% on their evaluation. Agents use about 4x the tokens of chat; multi-agent about 15x. |
| Using Claude Code: session management and 1M context (`claude.com/blog/using-claude-code-session-management-and-1m-context`) | n/a | Start a new session per new task. `/compact` is lossy; compact early, with a hint about the next step. Subagents return only a final report. |
| Claude Code best practices (`C/best-practices`) | current | A focused context gives better and cheaper answers, even on 1M-window models. |
| Building effective agents | n/a | NV: not opened in this pass. |

### 2.5 Plan limits, idle cost and scheduled tasks (`C/costs`, `C/scheduled-tasks`, support articles)

- **ND:** whether cache reads and writes count toward the 5-hour and weekly limits, and at what weight.
- V: a long session draws more, because every turn re-reads the history at the cached rate, even for a one-line question.
- V: a session-scoped scheduled task fires while the session is idle and sends the full context each time. Background check-ins, cross-session messages, session recap and idle compaction also spend while idle.
- V: limits are shared across models; switching model doesn't restore access.
- V: `/loop 5m` fires at 4 minutes 45 seconds to stay inside a 5-minute cache. Other recurring tasks can run late. Recurring tasks expire after 30 days. They fire only while the session is open and idle.
- V: the Monitor tool is described as often more token-efficient than polling.
- V: `/usage` shows a cache-hit line and a row for loops (v2.1.242+).
- ND: a token figure per loop tick.

### 2.6 Subagents and cost guidance (V; `C/sub-agents`, `C/costs`)

- A subagent has its own window and starts fresh. Only its summary returns. Its requests count toward the same limits.
- Model: the `model` field or `CLAUDE_CODE_SUBAGENT_MODEL`. The docs recommend cheaper models for scoped work.
- Agent teams use about 7x the tokens in plan mode, roughly in proportion to team size.
- Published averages: about $13 per developer per active day; under $30 for 90% of users.
- Recommendations: `/clear` between tasks; focused `/compact`; Opus for complex work and Sonnet for scoped work; subagents for verbose output; hooks to trim output; CLAUDE.md under 200 lines; lower effort.

## 3. What others have published

Evidence here is thin. No GitHub issue, Hacker News thread or measured Claude Code study was opened. Rows marked NV are leads, not findings.

| Topic | Finding | Source | Mark |
|---|---|---|---|
| Cost model | From list prices: reading a 50k prefix warm costs about 1/12 of rewriting it after expiry. Argues one long warm session often beats several short ones. Computed, not measured. | recca0120.github.io, 2026-04-13 | V |
| Cold resume | One user's 586k-token resume: about $7 to $12 cold against $0.15 warm. | DEV Community; an "Idle Tax" page that returned 404 | NV |
| Fresh context per task | The "Ralph loop" (Geoffrey Huntley, 2025): a fixed prompt in a loop, each pass with a fresh context. Thoughtworks Radar (Assess, April 2026): avoids the degradation of an accumulating context, at significant token cost. | thoughtworks.com/radar/techniques/ralph-loop | V |
| Compaction loss | Practitioners report compaction losing file paths, errors and corrections; they keep a session file or a hook that saves state first. | dev.to posts, 2026 | NV |
| Quality at large context | Chroma's "Context Rot" (July 2025): 18 models get less reliable as input grows; on LongMemEval the gap between a full prompt (about 113k tokens) and a focused one was largest for Claude models. Vendor research on synthetic tasks, not agentic coding. | trychroma.com/research/context-rot | V |
| Against splitting work | Cognition, "Don't Build Multi-Agents" (June 2025): parallel subagents make conflicting implicit decisions; share full traces or compress carefully. | cognition.com/blog/dont-build-multi-agents | V |
| Failure modes | MAST (UC Berkeley, arXiv 2503.13657): 14 multi-agent failure modes in three groups: specification, misalignment between agents, task verification. | arxiv.org/abs/2503.13657 | NV |
| Stall detection in harnesses | Liveness judged by session-log growth; a 10-minute staleness default in a kanban heartbeat skill; CCManager infers idle, busy or waiting from terminal output. | docs.bernstein.run; skillsmp.com; CCManager README | NV |
| Other frameworks | LangGraph checkpointers save at each step and resume skips finished nodes. Temporal argues a run dies with its process, and moves durability outside it. | docs.langchain.com; temporal.io | NV |
| Polling | Third-party guides note each loop tick is a full call. Nobody found recommending scripts over in-model polling, and nobody measuring it. | betterstack.com, shipyard.build | NV |

**Not covered:** Microsoft Agent Framework, OpenAI Agents SDK, Google ADK; claude-squad, claude-flow, vibe-kanban and conductor on session lifetime; "lost in the middle" and other long-context benchmarks.

## 4. What disagrees with the position

1. **A warm, long session is cheap.** Caching makes re-reads a small fraction of the price, so restarting often can cost more than staying. This is why the rule is "restart when cold or at a boundary", not "restart often".
2. **Anthropic recommends `/compact` at natural breaks.** "Safety net only" was too strong.
3. **Splitting work loses implicit decisions** (Cognition, MAST). A Sonnet low task that needed a decision the brief didn't carry will guess. This supports the "no open decisions in a brief" rule, and it's the main risk of the flat model.
4. **Fresh context per task costs tokens** (Thoughtworks on the Ralph loop). Ephemeral sessions aren't free: each one writes its own prefix, and multi-agent work runs at several times the tokens of a single session.
5. **Restart has a human cost** when state isn't written down. One practitioner reports 15 to 30 minutes of re-explaining (NV). The task board and the decision log exist to make that zero.

No measured case was found of a restart losing to compaction, or the reverse.

## 5. What it changed in the flat model

| # | Change | Rests on |
|---|---|---|
| 1 | Recycle rule: add "a warm `/compact` with a focus hint at a batch boundary is fine; restart when cold, at day start, or past 150k". Drop "safety net only". | 2.3, 2.4, 4.2 |
| 2 | Restart from a clean checkout in the same directory, so the new session can reuse the cached system prefix. Measure the first restart's cache-hit line in `/usage`. | 2.2 |
| 3 | The orchestrator never switches model mid-session. Research runs in a separate session. | 2.1 |
| 4 | Set the window with `CLAUDE_CODE_AUTO_COMPACT_WINDOW=200000` or `/autocompact 200`. Don't rely on the percentage variable. | 2.3 |
| 5 | Decide on `idleCompaction: false` for the orchestrator: if it restarts when cold anyway, an idle compaction is wasted spend. Test before setting. | 2.3 |
| 6 | Standing rules go in CLAUDE.md or the state file, never only in chat: early chat instructions are what compaction loses. | 2.3 |
| 7 | Prefer the Monitor tool and background commands over any timed tick. The stopgap heartbeat stays at 30 minutes while inside included usage (1-hour cache), and stops in overage. | 2.1, 2.5 |
| 8 | Task sessions: 5-minute cache, small prompts, no idle gap over 5 minutes inside a task. | 2.1, 2.6 |
| 9 | Add a measure: tokens per finished task against the same work done in one session, so the multi-agent multiple is seen, not assumed. | 2.4, 2.6, 4.4 |
| 10 | Mark the pattern table as our own mapping, and add durable execution (checkpoint and resume) as the term others use. | 3 |

## 6. Still open

- How plan limits weigh cached reads and writes. Measure: run a day, compare `/usage` against the transcript's token counts.
- Whether a restart in the same directory really hits the cached prefix here (git status must match).
- The actual cost of one warm compaction at 200k on Opus, from `/usage`.
- First-pass rate of low-effort task sessions.
- The NV rows in section 3, if any of them is going to be cited.

## 7. Worth reading first

1. `code.claude.com/docs/en/prompt-caching`: lifetimes, what breaks the cache, cold compaction.
2. `claude.com/blog/using-claude-code-session-management-and-1m-context`: Anthropic's own "new session or compact" guidance.
3. `anthropic.com/engineering/effective-harnesses-for-long-running-agents`: state in files and git across fresh sessions.
4. `cognition.com/blog/dont-build-multi-agents`: the best argument against the flat model's main risk.
5. `trychroma.com/research/context-rot`: the evidence for recycling before the window fills.
