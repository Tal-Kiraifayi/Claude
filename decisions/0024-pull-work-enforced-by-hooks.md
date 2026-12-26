# 0024. Pulling work is enforced by a hook and a timed pull, with limits by lane and merges of documents and tests on the gates

- Status: Accepted (owner, 2026-12-25). It amends [0022](0022-flat-session-model.md) (point 6 and option 4) and [0019](0019-pull-model-and-plan-approved-merges.md) (the work limit and the merge rule).
- Date: 2026-12-25
- Decider: owner

How to read this record: text marked **Owner** is the owner's own words, quoted, picked on a button card on 2026-12-25. Text marked **Reading** is the drafter's interpretation, to be confirmed when the owner accepts this record. Unmarked text describes the situation or carries out a marked decision.

## Context

The rule to start free work in parallel (playbook 3c) failed twice on 2026-12-25. A post-mortem in the owner's private process repository found the root cause: the rule was a document and a script that nothing ran, so it depended on a session's memory. That is heuristic H4 (a rule is claimed in a document but not enforced by code).

Measured there (the figures come from that post-mortem, not from this repository): on each of six days, no worker was running for 62% to 100% of the time sessions were active; a work-picker ran once in 7 hours while 52 rows were free.

More parallel work also means more pull requests waiting for the owner's yes. Every one first passes CI, a fresh reviewer, Codex and the merge-gate script.

## Options considered

1. **Hooks run the work-picker, a timed pull while the session is up, limits by lane, and documents-and-tests merges on the gates.** Chosen in four answers on one card (below).
2. **A checklist only.** Not chosen: that is the rule that failed. A checklist is again a document that depends on memory.
3. **No timed wake.** Not chosen: the orchestrator would pull work only when something already woke it, and nothing wakes it while the owner is away.
4. **Cloud runs while the PC is off.** Left for later: not decided here.
5. **Keep the limit at 3 rows in total.** Not chosen: rows that wait for a server run or for the owner held slots, so free capacity sat unused.
6. **8 light sessions now.** Not chosen: the owner chose 4 and a daily raise by one, gated on first-pass results.
7. **One batch card a day for merges.** Not chosen: every pull request still waits for the owner.
8. **A card per pull request.** Not chosen: this is the per-item go that ADR 0019 removed for plan items, and it is the queue that grows with more parallel work.

## Decision

### Standards alignment

| Element | Standard and term | Disposition | Reason |
|---|---|---|---|
| Enforcing the rule | Heuristic H4 (`standards/decision-heuristics.md`) | Adopt | A rule claimed in a document is enforced by code with a test, or marked as not enforced |
| Work limit | Kanban WIP limits | Adapt | One limit per lane (light, server) instead of one for all rows; rows that wait hold no slot |
| Ready rows ahead of the sessions | Theory of Constraints Drum-Buffer-Rope (the ready buffer) | Adopt | The picker keeps the ready buffer pulled into free slots; the owner's decisions stay the drum |
| Merge of documents and tests | ITIL change enablement, standard change | Adopt | A pre-authorized, low-risk, repeatable change that passes every gate |
| Timed pull of work | Kanban pull; ADR 0022 point 6 (no scheduled check), itself a Deviate from ADR 0018's scheduled watch | Adapt | One timer is allowed, for pulling work only; the watch on cards, hung tasks and other sessions stays off |

### The owner's answers (2026-12-25)

**1. Enforcement.** Question: "The pull-work rule failed twice on 12-25 because nothing runs it: it depends on my memory. How should it be enforced?"
**Owner:** "Hooks run it (Recommended)". The option read: "A hook runs the work-picker at start, on resume, after each compaction and when a turn ends. I can't end a turn with free slots and free rows unless I state why. It changes the Claude Code settings on this PC, acts only in a PO session, and has tests."

**2. Timed pull.** Question: "When you're away or asleep, should I wake myself to pull work? On 12-17 you chose "No scheduled check", so a yes amends that decision (ADR 0022)."
**Owner:** "Yes, while session is up (Recommended)". The option read: "I wake every 30 minutes and the picker decides. Overnight I only start work that needs no decision, and it ends as draft pull requests for one morning card. It stops if the PC or app restarts."

**3. Limit.** Question: "How many task sessions may run at once? The limit today is 3 rows in total, and rows that wait for a server run hold a slot."
**Owner:** "4 light + 1 server (Recommended)". The option read: "Up to 4 on documents, tests, Python and refactors, and 1 on Minecraft server runs. Rows waiting for a server run or for you no longer hold a slot. I raise the 4 by one per day only while most tasks pass their check the first time."

**4. Merges.** Question: "More parallel work means more pull requests waiting for your yes. How should merges reach you? Every one first passes CI, a fresh reviewer, Codex and the merge-gate script."
**Owner:** "Auto-merge docs and tests". The option read: "A standing rule: pull requests that change only documents or tests merge without a card once every gate passes, and I list them in my report so you can veto. Changes to what a mod does still come on a card."

### What this record decides

1. **A hook runs the picker** at start, on resume, after each compaction and when a turn ends, in the orchestrator's session only. The orchestrator cannot end a turn with a free slot and a free row unless it states why. The hook and the picker have tests (tier 0). (Owner, answer 1.)
   - **Reading:** the owner's card says "a PO session"; PO is the owner's local name for the orchestrator's session, and this repository uses the standard term.
2. **A timed pull.** While the session is up, the orchestrator wakes every 30 minutes and the picker decides what to start. While the owner is away, only work that needs no decision is started, and it ends as draft pull requests for one morning card. The timer stops if the PC or the app restarts. (Owner, answer 2.)
   - **Reading:** the timed wake is a pull of work, not a watch on other sessions. It does not check on a card, a hung task or another session, so the "no scheduled check" of ADR 0022 stays true for those. It ends the owner's 2026-12-17 answer only for pulling work.
   - **Reading:** "away" is when the owner is not "there" in the sense of ADR 0020 and ADR 0022 (wrote or answered in the last 60 minutes and has not said they are leaving). The owner's word is "Overnight"; this record reads it as any time the owner is away, because the reason (no decision can be asked) is the same.
3. **Limits by lane.** Up to 4 task sessions in the light lane (documents, tests, Python, refactors) and 1 in the server lane (Minecraft server runs). A row that waits for a server run or for the owner holds no slot. The 4 rises by one per day only while most tasks pass their check the first time. (Owner, answer 3.)
   - **Reading:** "most" means more than half of the tasks finished that day, by the first-pass rate in the report (playbook 5.6). The owner gave no number.
   - **Reading:** a row's lane is set when the orchestrator writes the brief; a row with no lane is light.
4. **A standing rule for merges.** A pull request that changes only documents or tests merges without a card once every gate passes (CI, the merge-gate script, a fresh reviewer and Codex). Each such merge is listed in the orchestrator's report with a line for the owner's veto. Changes to what a mod does still come on a card. (Owner, answer 4.)
   - **Reading:** "only documents or tests" is checked from the pull request's changed files: every file is a document (Markdown or plain text) or a test. A change to a script, pipeline, configuration or code that is not a test is not covered. The review bot stays as ADR 0021 sets it.
   - **Reading:** this is a standing rule of the same kind as Standing rule 2 in ADR 0019, and it is typed in the orchestrator the same way (playbook section 4).

### What it amends

- **ADR 0022, point 6 ("No scheduled check") and option 4.** "No scheduled check" now excludes one timer: the 30-minute pull of work while the session is up. The owner's words of 2026-12-17 stay as written and are the history. Everything else in point 6 stands: no timer looks at a card, a hung task or another session.
- **ADR 0019, "Pull loop" ("WIP limit: one item per builder", amended by 0022 to one item per task session).** The limit on sessions running at once is by lane (point 3). One item per task session still holds.
- **ADR 0019, "Merge as a standard change" and "Exceptions that still need the owner's go".** Plan-approved items still merge on the gates. A pull request of documents only or tests only now merges on the gates whether or not it belongs to an approved plan item: for such a pull request this replaces the exception "anything outside the approved plan". The other exceptions stand.
  - **Reading** (ADR 0024, for the owner to confirm): a document that changes a standard, policy, heuristic or decision record still needs the owner's go. It is a Reading of the existing exceptions list: a pull request in this repository that edits a standard, a heuristic or an ADR changes a standard or policy, so it keeps an owner go even though its files are documents. The owner's words say "documents or tests" without this carve-out; the carve-out is the existing exception in 0019.

## Consequences

Good:
- The rule runs without anyone remembering it (H4). The hook's tests are the proof.
- Free slots and free rows are pulled into work while the owner is away.
- Rows that wait on a server or the owner no longer block unrelated work.
- Fewer cards: documents and tests no longer wait for a yes.

Bad or risky:
- The hook changes the Claude Code settings on the owner's PC. A broken hook can block turns from ending; the orchestrator states why and ends the turn when it cannot start work.
- The timed pull spends tokens on ticks that find nothing. The picker is a script (tier 0), so an empty tick costs a wake and a short read, not a decision. The cost is measured (below).
- The timer dies with the PC or the app. After a restart nothing pulls work until the orchestrator starts again (restart SOP, section 4a).
- More parallel work raises merge volume and review load. Documents and tests merge on the gates; the change failure rate (ADR 0019) is the safeguard, and the veto line in the report is the owner's check.
- Overnight work is limited to work with no decision in it, so it can be small.
- The two rules about overnight pull requests are not fully settled (see "Open").

## Measures (SOP §9)

Reported in the orchestrator's report at each start (playbook 5.6).

| Measure | Target or use | Data from |
|---|---|---|
| Share of active time with a worker running | Above the 0% to 38% measured on the post-mortem's six days | Session and task logs |
| Free rows while sessions are active | Down | The board |
| Picker runs per active hour | At least 2 (a wake every 30 minutes) | The picker's log |
| First-pass rate of task sessions | Decides the daily raise of the light limit | Task results |
| Age of pull requests waiting for the owner | Down | The forge |
| Merges under the documents-and-tests rule, and vetoes | Vetoes near 0; change failure rate does not rise | The report |

## Open

- Overnight work "ends as draft pull requests for one morning card" (answer 2), and documents-and-tests pull requests "merge without a card once every gate passes" (answer 4). These do not say whether an overnight documents-only draft waits for the card or merges once ready and green. Until the owner says, the drafts wait for the morning card.
- Cloud runs while the PC is off: left for later.

## Revisit

After one week of the measures above, and when the light limit has been raised three times or the first-pass rate falls below half for two days. Revisit the documents-and-tests rule at the first veto or the first change failure it lets through.
