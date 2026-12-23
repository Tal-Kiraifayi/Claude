# 0018. A decision desk for the owner, a harness orchestrator for the sessions, and a heuristics register

- Status: Accepted; superseded by [0022](0022-flat-session-model.md) once 0022 is accepted
- Date: 2026-12-08
- Decider: owner

## Context

On 2026-12-08 the owner walked through three projects' reviews in a session forked from Executive Coordination (EXE). It recorded about 30 decisions in one sitting while EXE kept running the build and review sessions. Two things showed up:

- **The constraint is the owner's decisions, not build capacity** (Theory of Constraints). Every orchestrator and build session queues on them.
- **Sessions filled the gap by deciding themselves.** EXE granted fix-round cap exceptions, set a mergeq rule, and interpreted an owner answer, none of which the owner had ratified.

The owner, 2026-12-08: "Actually, I'm thinking we may have stumbled onto a more efficient pattern where the exe session becomes the holistic harness orchestrator for the other TPM orchestrator and build sessions, while you are the human accelerator that actually works with me to work through all the decisions, since you guys are actually bottlenecked by my decisions. And we'll figure out a way so that way we can get heuristics made so that more decisions can be made from standards, so that way I have less decision fatigue."

The owner chose option A ("A"): adopt it, write it up, start the heuristics register with six heuristics at adoption, drawn from that day's decisions, and measure it. H7 was added 2026-12-08 (register 1.1).

## Options considered

1. **Two roles, three decision classes and a heuristics register,** with relay authority for the decision desk. Chosen.
2. **The role split now; each heuristic approved by the owner one by one before any default decision.** Not chosen: slower to relieve the constraint. The veto in the daily digest gives the same control.
3. **Try it informally first.** Rejected. Unrecorded authority is what let sessions make rules the owner never ratified.

## Decision

Disposition:
- **Adopt** the Theory of Constraints five focusing steps:
  - identify: the owner's decisions;
  - exploit: the decision desk;
  - subordinate: sessions queue to the desk instead of interrupting the owner;
  - elevate: the heuristics register;
  - repeat: the measures below.
- **Adopt** SOP §5 (tiers) and §6 (shift-left).
- **Adapt** ITIL change enablement: the owner stays the change authority, and a heuristic is a pre-approved model for standard changes.

### Glossary
- **Harness orchestrator** = Executive Coordination (EXE): the session that runs the other sessions.
- **Decision desk** = the owner-facing desk session that works decisions through with the owner.

### Roles
| Role | Is | Does | Doesn't |
|---|---|---|---|
| **Harness orchestrator** (the Executive Coordination session) | One named session per owner | Runs session lifecycle, relays, labels, merges on the owner's go, scheduled tasks (for example the daily Minecraft lab check, ADR 0017), the tooling track and the stall watch. Sends every owner decision to the decision desk's queue. | Bring decisions to the owner directly, except for an incident (a leak, data loss in progress) or a hard stop. Decide what the owner hasn't decided. |
| **Decision desk** (the Human Comprehension Accelerator session) | One named session per owner, owner-facing | Keeps the decision queue; digests each item with options and a recommendation, one at a time; records the owner's words with the date; applies the heuristics register; publishes a daily digest; hands decisions to the harness orchestrator to relay. | Change state (repositories, settings, sessions, memory), unless the owner says so in that session for a named action. Send to project sessions directly. |

Each session's id is recorded in each project's private overlay, not here.

### Relay authority
Decisions recorded by the decision desk count as the owner's words when the harness orchestrator relays them. They must be:
- verbatim and dated;
- in a decisions file or message that names the desk session.

This extends each project's own relay rule for the harness orchestrator. A session other than these two, a fork included, never counts.

### Decision classes
| Class | When | Who decides | Owner sees it |
|---|---|---|---|
| **S: standard** | A standard, an ADR or a project rule already answers it | The session doing the work; it logs the decision with the citation | In the daily digest, as a count plus anything unusual |
| **H: heuristic** | A row in the heuristics register matches, and the decision is reversible | The decision desk, by default, logged "default under Hn" | In the daily digest, with a veto. A veto undoes the default and is recorded against the heuristic |
| **O: owner** | Novel; irreversible; outward-facing (publishing, sending, money); weakens a security control; changes a standard, policy or heuristic; touches a hard stop; or no rule matches | The owner, through the decision desk | One at a time, digested, with a recommendation |

The decision table ends in functional escalation (SOP §5): anything not clearly S or H is O.

The heuristics are in `standards/decision-heuristics.md`.

### Measures (SOP §9)
| Measure | Source | Target direction |
|---|---|---|
| Owner decisions per day | The desk's decisions files | Down |
| Default decisions (class H) per day | Same | Up, while the veto rate stays low |
| Veto rate per heuristic | Vetoes against defaults | Low. A heuristic vetoed twice is withdrawn for review (SOP §6, retire) |
| Recommendation acceptance | The owner's answers vs the desk's recommendation | Tracked; a falling rate means the recommendations need work |

## Consequences
- **Actions the app's permission check gates (as first found; superseded in part by the 2026-12-09 update below).** On 2026-12-08 the app refused a merge made on a go the owner gave at the desk and the harness orchestrator relayed. The desk relay counts under this ADR, but not to the app. So for a gated action (merges, hooks, settings), the desk works the decision through with the owner and then hands over one ready-to-paste line for the acting session. Verified 2026-12-08: first the owner typed a standing rule in the harness orchestrator: "merge goes I give at the decision desk, relayed by it with my words, count as typed by me here, for PRs that pass every gate". After that, a desk-card go relayed with the owner's words and the expected heads merged 5 PRs, with no refusal. So merge goes now reach the owner as desk button cards. A paste line is the fallback only if the app refuses.
  - **Update 2026-12-09 (owner, at the desk):** "You need to stop asking me to stop manually pasting between sessions. Execution if I say here should be sufficient", then "If I unblock actually failing I can, but it should be try yourself first". The paste-line fallback is withdrawn. The relayed go is the instruction; the acting session tries every reasonable route first and, only after a real refusal, reports once, and the desk asks the owner once to unblock that one action. Verified the same day: a standing rule relayed from the desk (no typing in the acting session) went through with no refusal.
- The owner gets one place for decisions, and one digest a day, instead of pings from several sessions.
- Sessions stop deciding in the gaps: anything not S or H waits in the desk's queue, and build work continues around it.
- Two sessions are now single points of coordination. If the desk is down, decisions queue at the harness orchestrator and reach the owner directly only for incidents.
- Recorded under this ADR: the session-harness playbook (`playbooks/session-harness-playbook.md`), the owner-questions (button-card) rule in the TPM SOP §12, and the usage-limit circuit-breaker SOP (`standards/usage-limit-circuit-breaker.md`). These landed in the same release as this record (pull requests #24, #25 and #26, merged in order) and are in force.
- Revisit when the agent identities of ADR 0015 exist (relay authority becomes provable), or when the veto rate shows the heuristics drifting.
