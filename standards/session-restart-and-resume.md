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
| A session's scheduled jobs | Came back, with the same ids, in the two sessions checked. Never assume it: run the job list | Tested (two sessions) |
| A session nobody opens or messages | Not running. Its jobs don't run either | Tested |
| Background commands, listeners, stress runs, sub-agents | Gone | Tested |
| Local test servers and game clients | Gone | Tested |
| A session's grants to control the screen | Gone; the session asks again, and the owner answers in that session | Tested (one session) |
| Files in a temp or scratch folder | Survived this time. A cleanup can clear them | Tested (one case) |

## 3. Before a restart: be ready to lose the session at any moment

1. **Checkpoint at every handover point,** as the circuit-breaker SOP section 3 says: on push, dispatch, a question to the owner, and the end of an item.
2. **State lives somewhere durable.** Queues, snapshots and job prompts go in a process repository or a synced notes folder, never only in a temp or scratch folder.
3. **Every session keeps a list of the messages that must not get lost** in its checkpoint, one-way notices included: to whom, when, the summary, and where the full text is. It writes the line before it sends, and ticks it when the receiver has acknowledged the message.
4. **The desk keeps a queue file** with every open question, check and ruling it owes, written when the item arrives and ticked when it is answered. It writes a card's question and opening time there *before* it shows the card.
5. **The checkpoint says what should be running:** each server, listener and long run, marked *needed* or *stopped on purpose*, and any usage breaker that is open. A stop or a cancelled run is written down **when it happens**, before it is stopped, not at the next handover point.
6. **Long runs write their output to a file as they go,** under their own name, and the checkpoint names the file.
7. **Don't let a planned restart surprise you.** Know the operating system's update window. Changing update settings is the owner's decision.

### Cards must not hold the line

An open card stops the session that shows it: no timers, no messages, no other work. So the desk:
1. **Clears first.** It answers every check and ruling it can decide itself before it opens a card.
2. **Shows cards only while the owner is there.** "There" means the owner wrote or answered within the last 60 minutes and has not said they are leaving. Otherwise the question goes in the queue file and in one plain message, and the card is shown when the owner next writes.
3. **Is watched too.** The orchestrator alone runs the desk watch (playbook 5.10d). A card open for more than 30 minutes with at least one message waiting is a stall. Measure it by the age of the unanswered card: a session's "last activity" time also moves when a message is queued for it. The orchestrator tells the owner directly, once per card, because a message to a blocked desk goes nowhere (ADR 0020).

## 4. After a restart: the recovery order

Targets: **RTO 15 minutes** from the first session opening; **RPO zero** for committed work and for messages between sessions.

The owner does one thing: open the app and write anything in the decision desk. The sessions do the rest.

| Step | Who | Does |
|---|---|---|
| 1. Detect | The first session to resume | This SOP applies when the computer started after the session's last checkpoint, or the app was closed and reopened (the resume reminder or the owner says so), or background work the checkpoint lists is gone. Compare with the last checkpoint, never with the message that woke the session |
| 2. Wake the orchestrator | Decision desk | Messages the orchestrator and waits for its answer **before opening any card**. No answer in 5 minutes: names that one session for the owner to open |
| 3. Assess | Decision desk | Runs the read-only report (section 5) from the last checkpoint and reads the queue file. Tells the owner the cause and the gap in one line |
| 4. Take in messages | Decision desk | Reads the undelivered messages and writes each one in the queue file. **Intake only:** nothing is ruled on or relayed yet |
| 5. Wake the rest | Orchestrator | Messages every project session that isn't live. A message starts it; a session that doesn't answer is opened by the owner, named in one line |
| 6. Re-read | Every session | Reads its checkpoint, checks branch heads and pull requests against it, runs its job list and recreates what is missing. Then sends again every open message on its list, marked RESENT with the first time it was sent, **except the owner's decisions**: a go, a merge, a hold or any other is sent again only by the desk, in step 7. A receiver first checks whether the work was already done, in its own checkpoint and where the result would be (the pull request, issue or file). If it was, it answers with the result. If it can't tell, it asks and does not act |
| 7. Answer | Decision desk | Takes each queued message: checks who sent it, finds the owner's own recorded words for any go it claims (ADR 0018), looks for a later decision by the owner on the same thing, and reads the current head (ADR 0019). Then rules, relays or cards it. The desk's own open messages that carry an owner's decision get the same checks before they are sent again. A go for another head is not a go, except under ADR 0019's update-only rule |
| 8. Restart services | The session that owns each one | Only what the checkpoint marks *needed*, after checking it isn't already running, and through the project's normal deploy gate. Stopped on purpose, or not recorded: it stays stopped and the owning session decides |
| 9. Resume work | Every session | In the circuit-breaker SOP's order: items blocking the owner, in-flight pull requests, Ready items, reviews, research. A usage breaker that was open is still open until that SOP's probe passes |
| 10. Redo dead runs | The session that started them | A needed listener, stress run or sub-agent is started again; anything else is recorded as not finished. A half-finished run is never counted as a pass |
| 11. Close | Orchestrator | One line per session (alive, next step), the outage length in the digest, and an issue for anything that didn't come back |

Rules while recovering:
- Read before writing. No merge, push or deploy until step 6 is done in that session.
- Uncommitted work found in a worktree is reported to its owner session. No other session commits, stashes or deletes it.
- A missed scheduled job (a daily check) runs once, late, and says so. Look first for that day's output (the report or message it makes) and then for its recorded run: the job may have fired by itself, or posted and stopped before it recorded that.

## 5. The report

`scripts/restart_report.py` is a helper for finding lost messages quickly. **It is not proof that none were lost;** the resend in step 6 is the safeguard. It lists:
- messages between the named sessions that the recipient did not receive: time, sender, recipient and summary. The text is printed only with `--full`. UNCLEAR marks a message when one that arrived could have been it, for example the same text sent twice. Deliveries are read from the app's own record of each one, not from what a turn's text says;
- worktrees that hold uncommitted or unpushed work, and how many of them were last touched before the checkpoint;
- local ports that nothing is listening on. A port that answers is not proof that the right service is healthy.

```
python scripts/restart_report.py --since <last checkpoint, UTC> --session <id>=<transcript> --repo <path> --port <n>
```

`--session`, `--repo` and `--port` repeat. `<transcript>` is the first 8 characters of the session's transcript file name. Messages to or from a session that isn't named are not checked. Keep the full command, with the harness's own sessions, repositories and ports, in the project's private overlay. Exit status 3 with NOT CHECKED means a source could not be read: that part is unknown, not empty. With UNCLEAR it means a person has to look. A message that was refused when it was sent is listed too, because nobody received it.

What it can't know: a message that was never written to a transcript, one sent before the time you give it, which of two identical messages arrived when the receipt could be for either, and whether a delivered message was acted on. Two sessions that share copied history can also hide a loss.

The boot time and the restart's cause come from the operating system: on Windows, the last boot time and System log events 1074 (who asked for the restart) and 6008 (an unexpected shutdown).

## 6. Measures

| Measure | Source | Target |
|---|---|---|
| Recovery time: app open to every session working | The orchestrator's closing line | 15 minutes |
| Undelivered messages found later than step 4 | The report | 0 |
| Cards open over 30 minutes with a message waiting | The orchestrator's desk watch | 0 |
| Committed work lost | Step 6 | 0 |

## 7. Drill

Once after adopting this, and after any change to it: close the app while one session has a message waiting and one has a background command running, reopen it, and follow section 4. Pass: the waiting message is found by the report, the dead command is noticed and, if it is marked needed, restarted, and every session reports within 15 minutes. Mark the result as a drill in the digest.
