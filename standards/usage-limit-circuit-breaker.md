# Usage limits and session loss: circuit-breaker SOP

What every session does when a model's usage limit is hit, when the owner resets usage, and when a session is lost or restarted, so work stops cleanly and resumes without guesswork. Version 1.3, 2026-12-25 (1.3: the one timer, the pull of work in ADR 0024, is not a limit watch; no number or threshold changes). Earlier: 1.2, 2026-12-23 (1.2: the flat session model of ADR 0022; the report path is task session to orchestrator to owner, and only the orchestrator pushes; no number or threshold changes). Earlier: 1.1, 2026-12-10 (points to the restart SOP). It extends SOP §5 ("If a model is unavailable: graceful degradation to the last safe state, reported once") and ADR 0022 (roles: the orchestrator and task sessions).

Disposition:
- **Adopt** the Circuit Breaker pattern (Azure Architecture Center, cloud design patterns): closed, open, half-open.
- **Adopt** ITIL incident management for the report, and ITIL service continuity for checkpoints.
- **Adapt** both to agent sessions: the "service" is a model's usage allowance.

## 1. Breakers and their triggers

| Breaker | Trips when (from the tool's error) | Scope |
|---|---|---|
| **Model limit** | An API error of type `rate_limit` / HTTP 429 that names a usage limit ("You've hit your weekly limit · resets <time>") | That model only. Limits are per model: a Sonnet limit doesn't stop Opus, and the reverse |
| **Session limit** | The session's own model hits its limit | Everything that session does |
| **Session lost** | A session is closed, crashes, is compacted beyond use, or the app restarts | That session's in-flight work |
| **Short throttle** | A rate-limit error with no "limit" wording, or a retry-after of minutes | Retry with back-off (3 tries, doubling from 30 s); if it persists, treat as a model limit |

Status of two claims above: "limits are per model" and the error wording used as triggers are a **Hypothesis (from one observed case; confirm on the next trip)**. Until confirmed, a session that sees a limit error on one model checks the others with the section 2 probe before relying on them.

## 2. States

```
 CLOSED ──limit hit──► OPEN ──reset time passed or owner reset──► HALF-OPEN ──probe OK──► CLOSED
                         ▲                                            │
                         └──────────────probe fails───────────────────┘
```

| State | Rule |
|---|---|
| **Closed** | Normal work |
| **Open** | No new calls to the tripped model: no dispatch, no retries in a loop. Finish only what needs no call to it. Checkpoint (section 3). Report once (section 4) |
| **Half-open** | One probe: the smallest possible call to that model (a sub-agent asked to reply "OK", no tools). Pass: close and resume (section 5). Fail: back to open, with the new reset time |

## 3. Checkpoints: written ahead, and when a breaker opens

**Proactively.** A session may lose its own model without warning, and then it can't write anything. So every session writes a checkpoint at every handover point, not only when a breaker opens: when it commits or pushes, when it starts or receives a sub-agent or task session, when it sends a question to the owner, and at the end of each item. The newest checkpoint is always the resume point.

**When a breaker opens** (each affected session, before it stops, if its own model still answers): write a short checkpoint. The orchestrator writes it to the project's process repo (`handover/` or the overlay's handover location); a task session writes it to the result file its brief names:

```markdown
## Checkpoint <date time zone>: <breaker> open (<model>, resets <time per the error>)
- Work in flight: <item ID> at <branch>@<head>, pushed: yes/no
- Sub-agents interrupted: <role, task, agent handle if resumable>
- Next step on resume: <one line>
- Blocked on the owner: <decision ID or none>
```

Then commit what is finished, so no work lives only in the session. A task session commits locally and does not push (ADR 0022): it records its head as "pushed: no", and the orchestrator pushes what should be kept elsewhere, after its usual checks. The orchestrator pushes its own files before it stops. One writer per worktree. Never start a destructive or irreversible step while a breaker is open.

## 4. Report once

| Who | Tells | How |
|---|---|---|
| The task session that tripped it | The orchestrator | One message: breaker, model, reset time, the checkpoint's path |
| The orchestrator | The owner | One line per breaker, not per session, plus a button card only if there's a choice. A **usage reset or extra usage is the owner's spend decision** (class O); the orchestrator offers it as an option, never as a default, and no agent buys or triggers it |

There is no scheduled check of limits (ADR 0022). The one timer, the 30-minute pull of work (ADR 0024), does not watch limits. A limit is reported once, when the orchestrator learns of it, and not again until the breaker's state changes.

**When the session's own model is the one that's out,** it can't send its report. Then:
- the orchestrator writes the report for it, from that session's last checkpoint (section 3) and its visible state (the error, branch heads, PR state);
- if the orchestrator's own model is out, it writes its checkpoint and stops. It reports to no one: the owner's start of a new session resumes from the files, and the newest checkpoints are the resume point (`session-restart-and-resume.md`, dirty restart).

## 5. Resume (half-open, then closed)

Triggers: the reset time in the error has passed; or the owner says they reset usage (a "full refresh"); or, when the error gave **no reset time** (for example a throttle promoted to a model limit after its retries), a cooldown has passed: 30 minutes, then doubling after each failed probe (1 h, 2 h), capped at 4 hours between probes. Each failed probe is logged; the report to the owner is not repeated.

1. **Probe:** the orchestrator (or the session itself) runs the one-call probe for each tripped model. Report the result in one line.
2. **Order:** resume sessions in this order:
   - items blocking the owner (merge questions, owner decisions);
   - in-flight PRs;
   - Ready items;
   - reviews;
   - research.
3. **Interrupted sub-agents:** resume each from its transcript, by sending it a message where the tool allows. Start it fresh only if it can't be resumed, and say so in its brief.
4. **Re-read before acting:** each session reads its checkpoint, checks branch heads against the checkpoint, and re-fetches PR state. Anything that moved is re-verified, never assumed (stale-authorization rule: a go is bound to a head; a moved head needs a fresh go, except an update-only carry-over with the same patch-id, no conflict and green checks).
5. **Close:** the checkpoint gets a "resumed <time>" line, and the orchestrator's next report notes the outage and its length.

## 6. Session lost (no limit involved)

This section is for one lost session. When the computer or the app restarted and every session went down, follow `session-restart-and-resume.md` (same folder).

1. The orchestrator notices the missing task session when it reads the board, or when the session's result does not arrive. It confirms that the session has stopped before it starts another in the same worktree. If the orchestrator itself is lost, the owner starts a new one.
2. A new session starts from its brief (for the orchestrator, the role prompt for its role in the session-harness playbook) plus the newest checkpoint or handover note.
3. It confirms its role, reads the overlay, and re-fetches state as in section 5, step 4.
4. Memory and process repos carry continuity. A session never relies on another session's memory of what it was doing.

## 7. Degrade, don't stall, while a breaker is open

- **A worker model is limited:**
  - send bounded work to another available model only if the [routing table](ai_role_TPM.md#72-the-routing-table) (TPM SOP §7.2) allows it (the cheapest model that does the job well, SOP §7). A more capable model costs more, so note it in the orchestrator's report;
  - otherwise queue the work.
- **The orchestrator's model is limited:** the orchestrator checkpoints and stops. Nothing is handed to a less capable model for decisions, verification or design (SOP §7: the orchestrator doesn't hand design decisions to workers).
- **Never:**
  - loop retries against an open breaker;
  - create new accounts or keys to get around a limit;
  - trigger a paid reset.

## 8. Measures

| Measure | Source |
|---|---|
| Breaker trips per week, per model | The orchestrator's report lines |
| Time open (trip to close) | Checkpoints |
| Work lost to a trip (commits that can no longer be found) | The heads in the checkpoints, compared with the branches; target 0 |

## 9. Drill: testing the breaker without a real limit

Run once when this SOP is adopted in a project, and after any change to it. No real limit is needed, and nothing is retried against a model.

1. **Simulated trip:** give a session a test note in place of an error, for example "DRILL: simulated 429 for <model>, resets <time>". It must treat the note as a model limit for that model only.
2. **Checkpoint write:** the task session writes a checkpoint marked DRILL (section 3) and commits its work locally. Check: the checkpoint names the work in flight, the head, "pushed: no", and the next step, and the orchestrator finds that head.
3. **Report path:** the task session reports once to the orchestrator, which sends one line to the owner. Check: one line each, no repeats.
4. **Own-model-out path:** stop a test session without letting it report. Check that the orchestrator writes the report from that session's last checkpoint.
5. **Resume:** the drill note is withdrawn; the session runs the one-call probe, reads its checkpoint, re-fetches PR state and adds "resumed <time>".

Pass: every check above holds. Record the result as a drill line in the orchestrator's report, apart from real trips, so the section 8 measures aren't skewed.
