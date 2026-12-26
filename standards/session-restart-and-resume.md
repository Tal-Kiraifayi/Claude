# Session restart and resume: SOP

How the orchestrator and its task sessions go down and come back when the computer, the app or the orchestrator's own session restarts, so work resumes from files instead of memory. Version 2.5, 2026-12-25 (2.5: after a restart the start hook restores the picker check and the orchestrator sets the timer again, or step 8 does both by hand. 2.4: the timed pull of work is the one timer, and it stops at a restart, section 3. 2.3: the report names a lost message's line and never prints it, section 5. 2.2: resend what is still open, and act on each message once, section 4. 2.1: machine restarts, section 4a: the kinds of restart and how to tell them apart afterwards, quieting writers, the owner's "back by" time, checks that the apps' agents are really back, and the compaction gap. 2.0, 2026-12-23: the flat session model of ADR 0022; the orchestrator and task sessions replace the desk and the per-project sessions; clean handover, dirty restart and compaction; no scheduled checks). Earlier: 1.0, 2026-12-10. It extends section 6 of `usage-limit-circuit-breaker.md` ("Session lost"), which covers a single session; this covers a restart of all of them at once.

Disposition:
- **Adopt** ITIL service continuity management (a continuity plan, recovery order, a drill) and incident management (log, restore, review).
- **Adopt** RTO and RPO (ISO 22301): how long until work moves again, and how much work may be lost.
- **Adapt** write-ahead logging to agent sessions: a session records what it owes before it can be interrupted, not after.

The roles (ADR 0022): the **orchestrator** plans, briefs, checks and keeps the records. A **task session** does one bounded task in its own worktree and ends. State lives in files, not in sessions, so the orchestrator's files must be current at all times.

## 1. The case this came from (one observed case, under the earlier model)

| Order | What happened | Effect |
|---|---|---|
| 1 | A session opened a button card while nobody was there to answer it | The card held that session's turn open. Its timers fire only between turns, so its scheduled jobs all stopped |
| 2 | Other sessions sent it four more messages | Never delivered. Three projects reached a point that needed it, and stopped |
| 3 | An operating system update restarted the computer twice | Every session, background command and test server ended |
| 4 | The app was opened again | Only the sessions that were opened or messaged came back |

About 12 hours passed. **The restart explains about 4 of them; the open card explains the rest.** No committed work was lost. The flat model removes the long-lived layers and the scheduled jobs that case depended on; what survives a restart (section 2) is still true.

## 2. What survives

Evidence labels: **Tested** means seen in the case above.

| Thing | After a restart | Label |
|---|---|---|
| Pushed commits, pull requests, issues, boards | Intact | Tested |
| Local commits and uncommitted files in a worktree | Intact on disk; nobody is told they are there | Tested |
| Session transcripts | Intact, including the text of messages that were never delivered | Tested |
| Messages sent to a session that was busy or blocked | **Not delivered** | Tested |
| A session nobody opens or messages | Not running | Tested |
| Background commands, listeners, stress runs, sub-agents | Gone | Tested |
| Local test servers and game clients | Gone | Tested |
| A session's grants to control the screen | Gone; the session asks again, and the owner answers in that session | Tested (one session) |
| Files in a temp or scratch folder | Survived this time. A cleanup can clear them | Tested (one case) |
| Files an app was writing when power was lost | Can be left at full size but filled with zero bytes; an app that reads one may refuse to start | Tested (one case) |
| An app that hosts an agent | Its window can open while its back end and agent do not; only a reply to a fresh message proves the agent is back | Tested (one case) |

## 3. Before a restart: files are current at all times

1. **Checkpoint at every handover point,** as the circuit-breaker SOP section 3 says: on push, on starting a task session, on a question to the owner, and at the end of a task.
2. **State lives somewhere durable.** Queues, snapshots and briefs go in a process repository or a synced notes folder, never only in a temp or scratch folder.
3. **The orchestrator keeps a queue file** with every open question, check and ruling it owes, written when the item arrives and ticked when it is answered. It writes a card's question and opening time there *before* it shows the card.
4. **The checkpoint says what should be running:** each task session, server, listener and long run, marked *needed* or *stopped on purpose*, and any usage breaker that is open. A stop or a cancelled run is written down **when it happens**, before it is stopped, not at the next handover point.
5. **Every task session has a written brief and ends with a commit and a result,** so its state is in files and an ended session loses nothing.
6. **Long runs write their output to a file as they go,** under their own name, and the checkpoint names the file.
7. **Don't let a planned restart surprise you.** Know the operating system's update window. Changing update settings is the owner's decision.

### Cards must not hold the line

An open card stops the session that shows it: no other work, no messages. So the orchestrator:
1. **Clears first.** It answers every check and ruling it can decide itself before it opens a card.
2. **Shows cards only while the owner is there.** "There" means the owner wrote or answered within the last 60 minutes and has not said they are leaving. Otherwise the question goes in the queue file and in one plain message, and the card is shown when the owner next writes (ADR 0022, which carries this rule over from ADR 0020).

There is no scheduled check on a card or on any session (ADR 0022: "No scheduled check"). A card the owner has not seen is noticed when the orchestrator next runs. The one timer is the 30-minute pull of work while the session is up (ADR 0024); it starts work and does not look at cards. It stops when the computer or the app restarts. After a restart, the start hook restores the picker check where the hook is installed, and the orchestrator sets the timer again; where no hook is installed, step 8 of the restart checklist (section 4) does both by hand: run the picker, then set the timer.

## 4. Three ways the orchestrator changes or stops

### Clean handover

The old orchestrator is still working and a new one takes over (for example, to start fresh before its context is full).
1. The old orchestrator brings its files up to date: checkpoint, queue file, board, and a line for each task session in flight (its brief, branch, and head).
2. It says what authority it holds, as recorded in the files: the owner's words and the plan versions and heads they are bound to.
3. The new orchestrator starts from the files, not from the old session's memory. It inherits the authority recorded there and no other: a go that is not in the files, or is bound to a head that has since moved, is not inherited (ADR 0019).
4. It reads the board and checks branch heads and pull requests against the checkpoint before it acts. The old one stops once the new one has confirmed what it read.

### Dirty restart

The computer, the app or the orchestrator's session went down without a handover, and the owner starts a new orchestrator session. The owner does one thing: start it. Targets: **RTO 15 minutes** from the start; **RPO zero** for committed work.

| Step | Does |
|---|---|
| 1. Detect | This SOP applies when the computer started after the last checkpoint, or the app was closed and reopened, or background work the checkpoint lists is gone. Compare with the last checkpoint, never with the message that woke the session. If the computer restarted without a plan, first run the boot classification and the file and agent checks in section 4a, "After", before services or work resume |
| 2. Read first | The newest checkpoint, the queue file and the board, then the read-only report (section 5) from the checkpoint's time. Tell the owner the cause and the gap in one line |
| 3. Take in messages | Read any message the report shows was never delivered and write it in the queue file. **Intake only:** nothing is ruled on or acted on yet |
| 4. Sort the work in flight | **Sort only:** nothing is started yet. For each task session the checkpoint lists, first check whether it is still running: a missing result alone does not mean it stopped. **Still running** (only the orchestrator's session was lost): leave it alone and wait for its result. **Ended:** it left a commit and a result; read the result and check it as for any finished task. **Cut off:** confirmed to have stopped, with no result; mark it to start again in step 8. If you can't tell, it counts as running, and no second session starts in its worktree. A half-finished run is never counted as a pass |
| 5. Re-read | Check branch heads and pull requests against the checkpoint. Anything that moved is re-verified, never assumed |
| 6. Rule | Take each queued message: check who sent it, find the owner's own recorded words for any go it claims (ADR 0018, as ADR 0022 keeps it), look for a later decision by the owner on the same thing, and read the current head (ADR 0019). Then rule it, act on it or card it. A go for another head is not a go, except under ADR 0019's update-only rule |
| 7. Restart services | Only what the checkpoint marks *needed*, after checking it isn't already running, and through the project's normal deploy gate. Stopped on purpose, or not recorded: it stays stopped and the orchestrator decides |
| 8. Resume work | First set the 30-minute pull timer again, and where no start hook is installed run the work-picker by hand (ADR 0024). Then, in the circuit-breaker SOP's order: items blocking the owner, in-flight pull requests, Ready items, reviews, research. A usage breaker that was open is still open until that SOP's probe passes. Only now start the cut-off task sessions again from their briefs, each after its model's breaker is known to be closed |
| 9. Close | In its report at the start: one line per task session (still running, ended, started again, or waiting), the outage length, and an issue for anything that didn't come back |

Rules while recovering:
- Read before writing. No merge, push or deploy until step 5 is done.
- **Resend what is still open.** Where sessions talk over a message bus with a stored queue, the queue keeps a message until its receiver has taken it in. Taken in is not done: after a restart each sender lists the messages it has no result for and sends those again with their first ID. It first checks that the message still stands. A go or a hold is resent only if the owner's latest recorded words still say it. A decision can also be recorded and never sent. So a message that is owed goes in the queue file, with its ID and receiver, before it is sent, and after a restart the orchestrator compares the owner's recorded words since the last checkpoint with that list. Any go or hold with no message gets one now, holds first.
- **Act on each message once.** One message asks for one action and carries an ID, and the result names that ID. Before acting on a message that may be a repeat, the receiver looks for the result, or for the action's effect (the merge, the commit, the comment). If the result is there, the receiver answers with it and does nothing else. If only the effect is there, it doesn't act again: it answers with what it can check now (the commit, the checks that ran at that head) and names what it can't know. A check with no record counts as not run. If it can't tell, it asks the sender. (Established patterns: at-least-once delivery with an idempotent receiver.)
- After a restart, the orchestrator does not act on a go the owner gave before the restart until it has checked it against the owner's recorded words and the current head. Merges under ADR 0019's plan rule keep their usual gates.
- Uncommitted work found in a worktree of a cut-off task session is not committed, stashed or deleted by anyone else; the orchestrator looks at it when it starts that task again and tells the owner what it found.

### Compaction

Compaction is a lossy hand-over. In an interactive Claude Code session **the owner triggers it** (`/compact`); otherwise it runs automatically near the context limit, and the documentation names no tool call that starts it (checked 2026-12-25). An Agent SDK session can compact by sending `/compact` as a prompt. Before a planned restart (section 4a), compact each session that can be compacted on request, even below its usual threshold, and confirm that it finished; where a client can't, write the checkpoint, record the gap in the restart's report, and don't claim a clean pass for that client. Compaction reduces what a session carries; it doesn't protect files. Because the orchestrator's files are current at all times (section 3), a compaction at any moment loses nothing: afterwards the orchestrator re-reads its checkpoint, queue file and board, and checks branch heads before it acts, as after a dirty restart from step 5 on.

## 4a. Machine restarts

A restart of the whole computer ends every session at once, and a computer that doesn't come back can't tell anyone. So the plan for one is written before it starts.

### The kinds, and how to tell them apart afterwards

| Kind | Comes back by itself | Windows evidence |
|---|---|---|
| Programmatic restart (`shutdown /r`, an update, Start > Restart) | Yes | 1074 type restart; Kernel-Power 109 action 5; the next boot's Kernel-Boot 20 says the last shutdown was good |
| Clean power-off (`shutdown /s`, Start > Shut down) | No: the owner presses power, as expected | 1074 type power off; 109 action 6 (not yet seen on a real log; with Fast Startup on, confirm it at the next planned power-off) |
| Power lost or reset | Not shown by the log | Kernel-Power 41 with bugcheck 0 and no power-button timestamp. Microsoft's Event 41 guide (Scenario 3) says an automatic reset can look the same, so 41 does not show who powered the machine on |
| Hang, forced off | Not shown by the log | 41 with a power-button timestamp or a long press |
| Crash | Not shown by the log | 41 with a bugcheck code |

`scripts/boot_classify.py --since <UTC>` gives one verdict for **every** boot since that time, oldest first; its decision table ends in UNKNOWN, which a person reads. Read every boot, not only the last: in the case behind this section, the first boot alone said "clean restart", the second alone said "unclean", and only both together showed a clean restart followed by a power loss a minute later. Exit 0: nothing unexpected (every boot came back by itself or followed a requested power-off). Exit 2: power lost, forced off or a crash. Exit 3: a person has to look.

### Before

1. **Say whether it is attended** (the owner is at the computer) **or unattended**, and plan for the computer not coming back: an unattended restart is run only where the owner has accepted that it may wait, powered off, until they return.
2. **Tell the owner the kind and a time:** "a restart; back by HH:MM; if the screen is still dark at HH:MM plus 5 minutes, press the power button". A dead computer can't send that message afterwards. The time covers one restart. After a firmware update, or when memory is being retrained, a long dark screen is expected: say so, and say that power must not be pressed during it. If the owner wants to be told when a computer doesn't come back, the alert must come from something not on that computer; that is the owner's decision.
3. **Checkpoint every session** (section 3) and compact where possible (section 4, Compaction).
4. **Quiet the writers.** Close apps that write state (agent apps, editors, sync clients) the normal way, and copy their small configuration files to a dated folder. Operating-system snapshots are a backstop, not the plan. This makes a repair one step; it does not stop apps that start again at sign-in from writing while the new boot is still settling.
5. **Use the operating system's restart with a grace timer** the owner can cancel, and log what was running first.

### After

`<T>` is the start of the window to check. For a planned restart, use the time the restart was requested (recorded in the checkpoint). For an unplanned outage, use the last checkpoint time; if there is none, use the last clean boot in the classifier's output. The classifier reads earlier boots for context, so a later `<T>` does not change a verdict.

1. Run `boot_classify.py --since <T>` and record the verdict in the report. A power-lost, forced-off or crash verdict is an incident; two in 30 days open a problem record, whatever the cause seems to be.
2. Run `scripts/nul_scan.py --since <T> --root <user profile> --root <shared app-data folder>`: it lists files written since then that are entirely zero bytes. `--root` replaces the default, so give every folder you want scanned. Exit 3 means some folders or files could not be read, files locked by a running app included: the scan is not clean. Close the app that holds a listed file, or fix access, and run it again. Record any path that stays locked as not checked.
   An all-NUL file is a candidate, not proof. Check each one: does the app that owns it treat it as valid, or as empty by design? If it is damaged, keep a copy of the current file first. Only then restore from the dated copy, else from a snapshot. Move caches aside rather than delete them.
3. **Check each agent app from outside it.** Its back-end process is running, its log is moving, its message queue is draining, and its agent answers a fresh message by echoing a new id. A check that runs inside the app can't report that the app is down. An agent the owner had to open by hand counts as an assisted recovery.
4. Then the dirty restart (section 4) from step 1.

## 5. The report

`scripts/restart_report.py` is a helper for finding lost messages quickly. **It is not proof that none were lost.** That is why the orchestrator also reads each task session's result and brief. It lists:
- messages between the named sessions (the orchestrator and any task session it started) that the recipient did not receive: time, sender, recipient, and the transcript line that holds the message. It never prints the text or the summary (secrets standard, section 6): the orchestrator opens that one line when it needs the message. UNCLEAR marks a message when one that arrived could have been it, for example the same text sent twice. Deliveries are read from the app's own record of each one, not from what a turn's text says;
- worktrees that hold uncommitted or unpushed work, and how many of them were last touched before the checkpoint;
- local ports that nothing is listening on. A port that answers is not proof that the right service is healthy.

```
python scripts/restart_report.py --since <last checkpoint, UTC> --session <id>=<transcript> --repo <path> --port <n>
```

`--session`, `--repo` and `--port` repeat. `<transcript>` is the first 8 characters of the session's transcript file name. Messages to or from a session that isn't named are not checked. Keep the full command, with the sessions, repositories and ports of the setup, in the project's private overlay. Exit status 3 with NOT CHECKED means a source could not be read: that part is unknown, not empty. With UNCLEAR it means a person has to look. A message that was refused when it was sent is listed too, because nobody received it.

What it can't know: a message that was never written to a transcript, one sent before the time you give it, which of two identical messages arrived when the receipt could be for either, and whether a delivered message was acted on. Two sessions that share copied history can also hide a loss.

The boot time and the restart's cause come from the operating system: `scripts/boot_classify.py` (section 4a) reads the Windows System log for every boot since a time. Event 6008 (an unexpected shutdown) gives the last moment the system was known to be well, not the time it went down, so don't use it to time the loss.

## 6. Measures

| Measure | Source | Target |
|---|---|---|
| Recovery time: the owner starts the orchestrator to the work moving again | The orchestrator's closing line | 15 minutes |
| Undelivered messages found later than step 3 | The report | 0 |
| Committed work lost | Step 5 | 0 |
| Boots that ended unexpectedly (power lost, forced off, crash), counted as a manual power-on only where there is separate evidence of one | `boot_classify.py` over 30 days | 0 |
| Agent apps back without the owner opening them | Section 4a, After, step 3 | All |

## 7. Drill

Once after adopting this, and after any change to it: close the app while the orchestrator has a message waiting, one task session is running and has not ended, and one background command is running. Reopen it, start the orchestrator, and follow the dirty restart in section 4. Pass: the waiting message is found by the report, the task session is confirmed to have stopped before it is started again from its brief, the dead command is noticed and, if it is marked needed, restarted, and the orchestrator reports within 15 minutes. Mark the result as a drill in its report.

For a machine restart (section 4a), run it only inside a window the owner has approved, with the owner's go for that one restart. Pass: the owner was told the kind and the time first; `boot_classify.py` says RESTART_CLEAN for every boot since the request; no zero-filled files; each agent app came back from its sign-in start and answered a fresh message; and the dirty restart's own pass above.
