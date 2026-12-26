# 0022. A flat session model: one orchestrator, bounded task sessions that end

- Status: Accepted (owner, 2026-12-23). It supersedes [0018](0018-decision-desk-and-harness-orchestrator.md) and amends [0019](0019-pull-model-and-plan-approved-merges.md) and [0020](0020-the-desk-is-watched-and-alerts-go-to-the-owner.md). Point 6 and option 4 are amended by [0024](0024-pull-work-enforced-by-hooks.md) (2026-12-25): one 30-minute timer that pulls work while the session is up.
- Date: 2026-12-23 (the owner's answers are dated 2026-12-16 and 2026-12-17)
- Decider: owner

How to read this record: text marked **Owner** is the owner's own words, quoted, with the date. Text marked **Reading** is the drafter's interpretation of those words; the owner confirmed the readings by accepting this record on 2026-12-23. Unmarked text describes the situation or carries out a marked decision.

## Context

ADR 0018 set up a chain of long-lived sessions: the owner, a decision desk, a harness orchestrator, and a planning and a build-lead session for each project, then builders. ADRs 0019 and 0020 hang on that chain: the desk runs the decision sweep, builders pull their own items, and the orchestrator watches the desk on a schedule.

On 2026-12-16 and 2026-12-17 the owner reviewed the chain and chose a flatter one. The proposal is described publicly in open pull request #44 (an insight note, "a flat session model with one prime orchestrator (proposed)", and its research note). That note is a proposal; this record is the decision that adopts its session model.

**Owner**, 2026-12-17, on the question of the operating model: "Flat model (Recommended)".

**Owner**, 2026-12-16: "Everything outside of your session should be ephemeral to the task. If there are complex tasks that you need to spawn a temporary orchestration node specific to the project, you can do that, and we should add that into the spec, as complex workflows may require that. But by default, for regular tasks and work, we want to be able to do this as economically as possible, as the extra communication costs."

## Options considered

1. **The flat model.** One orchestrator plans, briefs, checks and keeps the records. Bounded task sessions do the work and end. Chosen by the owner.
2. **Keep the 0018 chain and trim its watches.** Not chosen. The cost the owner named is the communication between long-lived layers, and trimming a watch leaves the layers.
3. **A flat model with no exception for complex work.** Not chosen: the owner allowed a temporary orchestration node for a complex piece of work.
4. **A scheduled heartbeat that wakes the orchestrator** (the proposal in pull request #44 offered one as a stopgap). Not chosen: see "No scheduled check" below. *Amended 2026-12-25 by [0024](0024-pull-work-enforced-by-hooks.md): the owner has since chosen a timed wake that pulls work, not one that watches other sessions.*

## Decision

Disposition: **Adopt** orchestrator-workers (a planner and bounded workers) and the proposal's rule that state lives in files, not in sessions. **Adopt** ITIL change enablement and the tiered decision model (SOP §5) as they stand. **Deviate** from ADR 0018's separate desk and harness orchestrator; the reason is the cost of the layers, which is the fit failure recorded in the proposal.

### The owner's answers (2026-12-17)

| Question | Owner's answer |
|---|---|
| Operating model | "Flat model (Recommended)" |
| Model for task sessions | "Sonnet low for everything" (one corrected retry, then Opus at medium effort) |
| Independent check before a merge that needs no owner go | "Fresh reviewer + Codex (Recommended)" |
| Scheduled heartbeat | "No scheduled check" |

The owner's rule of 2026-12-16 is quoted in the Context above.

### What this record decides

1. **One orchestrator, bounded task sessions.** The orchestrator plans, briefs, checks and keeps the records. A task session does one bounded task in its own worktree and ends. Nothing outside the orchestrator's own session outlives its task. (Owner: the flat model and the 2026-12-16 rule.)
2. **The desk, executive, planning and per-project orchestrator layers of ADR 0018 go away.** Their duties fold into the orchestrator. (Owner: "Flat model".)
   - **Reading:** the three decision classes of ADR 0018 (S, H, O), the heuristics register and relay of the owner's recorded words stay as rules, and the orchestrator applies them. Only the sessions that carried them are removed. Class O decisions go to the owner from the orchestrator, one at a time, as button cards.
3. **A temporary orchestration node is allowed** for one complex piece of work, and is the exception, not the default. (Owner: 2026-12-16 rule.)
   - **Reading:** the node's conditions come from the proposal (a chain of five or more dependent steps, a shared resource with fix rounds, or a back-and-forth that would add more than about 30k tokens to the orchestrator's own context; the figure is the proposal's estimate). A node never merges, so the maker is not the checker; the orchestrator verifies and merges. It ends with the piece of work.
4. **Models.** Task sessions run Sonnet at low effort. If the check fails, one retry with a corrected brief. Then Opus at medium effort. (Owner: "Sonnet low for everything", with that ladder.)
   - **Reading:** a task is sized so that a low-effort session can finish it without a design decision, and "everything" means every task session, not the orchestrator. The orchestrator's own model is not decided here.
5. **Independent check.** Before a merge that needs no owner go, a fresh reviewer session (one that did not write the brief or the change) and Codex both review. (Owner: "Fresh reviewer + Codex (Recommended)".)
6. **No scheduled check.** The orchestrator is not woken by a timer to look at the state of the work. (Owner: "No scheduled check".) This amends ADR 0020; see below.
   - **Amended 2026-12-25 by [ADR 0024](0024-pull-work-enforced-by-hooks.md).** The owner's words above stay as given on 2026-12-17. On 2026-12-25 the owner answered "Yes, while session is up (Recommended)" to a timed wake every 30 minutes that pulls work. The timed wake pulls work; it is not a watch on a card, a hung task or another session, so the rest of this point stands.
   - **Reading:** a task session that finishes, times out or fails reports to the orchestrator as part of its own run, and the orchestrator reads the board when it starts and after each task. The owner's answers give no rule for a task that hangs; the proposal bounds one with a wall-clock timeout and a budget cap, and this record leaves the values to the playbook.
7. **Open: more than one orchestrator.** The owner has since allowed more than one orchestrator at a time, as peers with a shared board. That arrangement is still a proposal in its own repository and is not decided here.

### What it supersedes

ADR 0018 is superseded in full: the decision desk, the harness orchestrator as a separate role, relay authority through the desk, and the daily digest by the desk. Its glossary and role table no longer apply. The Theory of Constraints reasoning (the owner's decisions are the constraint) is not withdrawn; it is why the orchestrator still sends class O decisions to the owner one at a time.

### What it amends

**ADR 0019: the sentences amended.** The pull model, the definition of ready, plan-approved merges as standard changes and the list of exceptions that need the owner's go all stand. These sentences change. Each change is a **Reading** of the flat model: 0019 does not say who releases or who merges except by naming the desk, builders and the harness orchestrator, so the amendment replaces those roles.

| Where in 0019 | Sentence as written | Amended to read |
|---|---|---|
| Table, "Decision sweep" | "the decision desk (ADR 0018) walks every class O decision it implies with the owner, in one batch, before items become Ready" | "the orchestrator" walks the decisions. The batch and its timing do not change. |
| Table, "Pull loop" | "Each builder (an orchestrator session, Codex, or another agent) takes the top Ready item, works it to done, then takes the next." | The orchestrator releases the top Ready item to a new task session; the session works it to done and ends. The orchestrator releases the next. Codex is still reached only through pull requests and comments. |
| Table, "Pull loop" | "WIP limit: one item per builder." | One item per task session. The parallel rule stays: only items with no dependency and no shared files. |
| Table, "Merge as a standard change" | "once every gate passes: CI, the review bot, Codex, and the project's merge gate" | Every gate passes: CI, the project's merge gate, a fresh reviewer and Codex, and, for code, scripts, pipelines and configuration, the review bot as ADR 0021 sets. The orchestrator performs the merge; no task session or node merges. |
| Table, "Freeze once asked" | "(or the PR is on a desk card)" | "(or the PR is on an owner card)". |
| Table, "Exceptions don't stop the line" | "goes to the decision desk, and the builder takes the next Ready item" | The orchestrator puts the item on hold and cards the owner, and releases the next Ready item. |
| Consequences, Standing rule 2 | The owner's typed words are not edited. "once the decision desk confirms the quotes are verbatim" and "List every such merge in the daily digest" | Read with the orchestrator in the desk's place. With no scheduled digest, the list goes in the orchestrator's report at each start. This is a **Reading** of a rule the owner typed, named to the owner and confirmed on acceptance. |
| Consequences, amendment of 2026-12-09 | "Each use is listed in the daily digest." | Same change: listed in the orchestrator's report at each start. |

The measures table, the exceptions list and the revisit line of 0019 are unchanged.

**ADR 0020: the sentences amended.** 0020 exists because the orchestrator watched a desk session that could be stuck on an open card. With no desk, and with no scheduled check, most of its mechanism has no subject.
- "**Who:** the orchestrator only, in one scheduled job (playbook 5.10d)." Amended by the owner's answer "No scheduled check": no scheduled job exists, so this line is withdrawn.
- "Disposition: **Adapt** ITIL monitoring and event management. The exception to 'the orchestrator sends owner items through the desk' (ADR 0018) is this one alert" falls with 0018: there is no desk to go through, so there is no exception to make.
- "**Threshold**" and "**To whom**" and the consequence "The owner can hear from the orchestrator directly, in this one case" no longer describe a special case, because the orchestrator now speaks to the owner directly in every case. The measure (cards open over 30 minutes with a message waiting) goes with them.
- **Kept, as a Reading:** "the desk opens cards only while the owner is there" is carried over to the orchestrator: it opens a card only while the owner is there. An open card still holds the session's turn.
- The owner's two quoted answers of 2026-12-10 stay as the history that explains 0020.

### Follow-up, out of scope here (one line each)

- `standards/ai_role_TPM.md`: rewrite for one orchestrator and task sessions (the owner-questions rule, §8 and the tiers stay). Done, 2026-12-23.
- `playbooks/session-harness-playbook.md`: replace the desk, harness and per-project roles with the session types and the board; remove job 5.10d. Done, 2026-12-23.
- `standards/session-restart-and-resume.md`: clean handover, dirty restart, compaction, and when to restart the orchestrator. Done, 2026-12-23.
- The `team-method` plugin's skill file that names the desk: reword, then sync and bump the plugin version. Done, 2026-12-23.
- `standards/decision-heuristics.md`: name the orchestrator where it names the desk. Done, 2026-12-23.
- The merge gate script: its record of the plan version is a separate tooling question, not decided here.

## Consequences

Good:
- Fewer long-lived sessions, so fewer full-context reads at the receiving end of each hand-off. (A reason given by the owner and the proposal; not measured here.)
- A task's state lives in its brief and result, so an ended session loses nothing.
- The maker and the checker stay separate for merges: a task session or a node never merges, and a fresh reviewer and Codex check.
- No timer-driven waking, so no tokens spent on ticks that find nothing. *(Amended 2026-12-25 by [0024](0024-pull-work-enforced-by-hooks.md): one timer, the 30-minute pull of work, is allowed; its cost is measured there.)*

Bad or risky:
- One orchestrator is a single point of failure for the records, the decision queue and the merges. Its files must be current at all times, so a restart or compaction at any moment loses nothing.
- The orchestrator now holds the desk's duties and so its context grows faster. It can carry owner decisions only as accurately as it keeps them in files.
- With no scheduled check, a hung task or a card the owner has not seen is noticed only when the orchestrator next runs. The cost of a missed check is not measured. *(2026-12-25, [0024](0024-pull-work-enforced-by-hooks.md): still true; the one timer allowed there pulls work and does not look at tasks or cards.)*
- A low-effort task session on work that has judgement in it will guess. The mitigation is the sizing rule and the retry ladder; the first-pass rate decides whether it works.
- The orchestrator is both the planner of the work and the one who merges it. The fresh reviewer and Codex are the independent part.
- ADR 0019's wording changes under a plan the owner already approved. The amendments are readings of the flat model.

## Not yet measured

- Savings: none are claimed. The proposal in pull request #44 reports that a 5-minute stall watch took about 40% of one orchestrator session's spend over ten days, weighted by token price, from that session's own transcript. That is the cost of one watch under the old model, from one session; it is not a saving of the flat model, and it has not been re-run for this record.
- The proposal also reports the start-up cost of a short session on one workstation (measured 2026-12-16): about 76,000 tokens written to the cache cold with the default profile, against about 18,000 for a slim profile. That is one machine and one set of plugins, and it supports keeping task sessions small; it does not give a flat-model total.
- Not measured yet: tokens per finished task against the same work in one session, the first-pass rate of Sonnet at low effort, retries and escalations per task, owner interruptions per day, how long a hung task sits unnoticed with no scheduled check, and whether the change failure rate of ADR 0019 holds with the new gates. *(2026-12-25, [0024](0024-pull-work-enforced-by-hooks.md): the cost of the one timer, picker runs per active hour, is now measured there.)*
- How a subscription's usage limit weighs cached tokens is not documented, per the proposal.
- Revisit after a week of these measures.
