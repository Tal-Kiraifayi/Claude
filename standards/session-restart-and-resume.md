# Session restart and resume: SOP

How a set of AI sessions goes down and comes back when the computer or the app restarts, so work resumes from records instead of memory. Version 1.0, 2026-12-10. It extends section 6 of `usage-limit-circuit-breaker.md` ("Session lost"), which covers a single session; this covers all of them at once.

Disposition:
- **Adopt** ITIL service continuity management (a continuity plan, recovery order, a drill) and incident management (log, restore, review).
- **Adopt** RTO and RPO (ISO 22301): how long until work moves again, and how much work may be lost.
- **Adapt** write-ahead logging to agent sessions: a session records what it owes before it can be interrupted, not after.

## 1. The case this came from (one observed case)

| Order | What happened | Effect |
|---|---|---|
| 1 | The decision desk opened a button card while nobody was there to answer it | The card held the desk's turn open. Its timers fire only between turns, so the watch, nudge and roll-up jobs all stopped |
| 2 | The orchestrator sent the desk four more messages | Never delivered. Three projects reached a point that needed the desk, and stopped |
| 3 | An operating system update restarted the computer twice | Every session, background command and test server ended |
| 4 | The app was opened again | Only the sessions that were opened or messaged came back |

About 12 hours passed. **The restart explains about 4 of them; the open card explains the rest.** No committed work was lost.

## 2. What survives

Evidence labels: **Tested** means seen in the case above.

| Thing | After a restart | Label |
|---|---|---|
| Pushed commits, pull requests, issues, boards | Intact | Tested |
| Local commits and uncommitted files in a worktree | Intact on disk; nobody is told they are there | Tested |
| Session transcripts | Intact, including the text of messages that were never delivered | Tested |
| Messages sent to a session that was busy or blocked | **Not delivered** | Tested |
| A session's scheduled jobs | Came back, with the same ids, in the one session checked. Never assume it: run the job list | Tested (one session) |
| A session nobody opens or messages | Not running. Its jobs don't run either | Tested |
| Background commands, listeners, stress runs, sub-agents | Gone | Tested |
| Local test servers and game clients | Gone | Tested |
| Files in a temp or scratch folder | Survived this time. A cleanup can clear them | Tested (one case) |

## 3. Before a restart: be ready to lose the session at any moment

1. **Checkpoint at every handover point,** as the circuit-breaker SOP section 3 says: on push, dispatch, a question to the owner, and the end of an item.
2. **State lives somewhere durable.** Queues, snapshots and job prompts go in a process repository or a synced notes folder, never only in a temp or scratch folder.
3. **The desk keeps a queue file** with every open question, check and ruling it owes, written when the item arrives and ticked when it is answered.
4. **Long runs write their output to a file as they go,** under their own name, and the checkpoint names the file.
5. **Don't let a planned restart surprise you.** Know the operating system's update window. Changing update settings is the owner's decision.

### Cards must not hold the line

An open card stops the session that shows it: no timers, no messages, no other work. So the desk:
1. **Clears first.** It answers every check and ruling it can decide itself before it opens a card.
2. **Shows cards only while the owner is there.** "There" means the owner wrote or answered within the last 60 minutes and has not said they are leaving. Otherwise the question goes in the queue file and in one plain message, and the card is shown when the owner next writes.
3. **Is watched too.** The orchestrator's stall watch includes the desk. A desk turn open for more than 30 minutes with messages waiting is a stall.

## 4. After a restart: the recovery order

Targets: **RTO 15 minutes** from the first session opening; **RPO zero** for committed work and for messages between sessions.

The owner does one thing: open the app and write anything in the decision desk. The sessions do the rest.

| Step | Who | Does |
|---|---|---|
| 1. Detect | The first session to resume | Compares the computer's boot time with its own last activity. If the boot is later, this SOP applies |
| 2. Assess | Decision desk | Runs the read-only report (section 5) and reads the queue file. Tells the owner the cause and the gap in one line |
| 3. Recover messages | Decision desk | Reads the undelivered messages from the report and answers what it can decide |
| 4. Wake | Orchestrator | Messages every project session that isn't live. A message starts it; a session that doesn't answer is opened by the owner, named in one line |
| 5. Re-read | Every session | Reads its checkpoint, checks branch heads and pull requests against it, runs its job list and recreates what is missing. Nothing is assumed: a go is bound to a head |
| 6. Restart services | The session that owns each one | Test servers come back through the project's normal deploy gate, never by hand from memory |
| 7. Resume work | Every session | In the circuit-breaker SOP's order: items blocking the owner, in-flight pull requests, Ready items, reviews, research |
| 8. Redo dead runs | The session that started them | A listener, stress run or sub-agent that died is started again, or recorded as not finished. A half-finished run is never counted as a pass |
| 9. Close | Orchestrator | One line per session (alive, next step), the outage length in the digest, and an issue for anything that didn't come back |

Rules while recovering:
- Read before writing. No merge, push or deploy until step 5 is done in that session.
- Uncommitted work found in a worktree is reported to its owner session. No other session commits, stashes or deletes it.
- Missed scheduled jobs (a daily check) run once, late, and say so.

## 5. The report

`scripts/restart_report.py` is read-only. It lists:
- messages between sessions that never reached anyone (from the transcripts);
- worktrees touched in that window that hold uncommitted or unpushed work, and how many older ones there are;
- which local service ports are down.

```
python scripts/restart_report.py --hours 24 --repo <path> --repo <path> --port <n>
```

The boot time and the restart's cause come from the operating system: on Windows, the last boot time and System log events 1074 (who asked for the restart) and 6008 (an unexpected shutdown).

## 6. Measures

| Measure | Source | Target |
|---|---|---|
| Recovery time: app open to every session working | The orchestrator's closing line | 15 minutes |
| Undelivered messages found later than step 3 | The report | 0 |
| Desk turns blocked over 30 minutes by a card | The orchestrator's stall watch | 0 |
| Committed work lost | Step 5 | 0 |

## 7. Drill

Once after adopting this, and after any change to it: close the app while one session has a message waiting and one has a background command running, reopen it, and follow section 4. Pass: the waiting message is found by the report, the dead command is noticed and restarted, and every session reports within 15 minutes. Mark the result as a drill in the digest.
