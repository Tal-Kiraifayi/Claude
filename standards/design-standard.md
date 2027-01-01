# Design standard: solution type, decision tiers, maturity and done

Part of the agentic engineering standards (SOP), sections 4 to 6 and 8 to 11. Read it before designing or reviewing a solution, an agent, a decision table or a process.

## 4. Solution type

From the CAF AI agent decision tree and the Azure orchestration guide's complexity ladder. Stop at the first answer that works.

1. Fixed, predictable steps? **Code or workflow automation.** No model.
2. Answers from known content, or one-pass generation (classify, summarize, translate)? **Direct model call or retrieval (RAG).** No agent.
3. A prebuilt agent or existing skill or plugin does it? **Use it.**
4. Needs reasoning over variable input and choosing actions? **Single agent with tools.** The default for building.
5. Only if it crosses a security or compliance boundary, has several owning teams, has known growth, or a single-agent test failed: **multi-agent orchestration**, with the pattern named per stage.

For step 4 or 5, read `agent-lifecycle-standards.md` (same folder) before designing.

## 5. Tiered decision model

Disposition: **Adapt** of ITIL tiered support with functional escalation. Support tiers grade who resolves a ticket by cost and skill; here they grade who makes a decision. Intelligent Swarming (KCS) was considered and not used: it routes work to people by expertise, while these tiers route by cost, and the tiers are where the cost is controlled.

| Tier | Decides | Form | Proof |
|---|---|---|---|
| 0 Automation | Anything fixed or time-critical | Code, state machines | Unit tests |
| 1 Policy | Known judgement calls with known inputs | DMN-style decision tables and settings, held as configuration items | One test per row, plus the no-match case |
| 2 Worker model | Bounded tasks: extract, classify, format, fill a known template | Narrow skill or sub-agent on a cheaper model, fixed output schema | Scored evaluation set (rubric or model judge, not exact match) |
| 3 Planner model | Novel cases, plans, trade-offs, review of tier 2 output | Capable model, orchestrating | Logged decisions reviewed by a person |
| Change authority | Irreversible, costly, outward-facing or policy-changing | ITIL change enablement | Recorded authorization |

Rules:
- Every tier 1 table ends in **functional escalation** for cases it does not cover. No silent failure.
- Invariants (limits, security, money, ownership) are enforced at tier 0 or 1 on the server side, never only in instructions to a model.
- If a model is unavailable: graceful degradation to the last safe state, reported once. How: `usage-limit-circuit-breaker.md` (same folder) covers usage limits, owner resets and lost sessions.

### Layered controls: limits on agents

Disposition: **Adapt** defence in depth (NIST SP 800-53, PL-8(1)) and design by contract (Meyer); reasons in [ADR 0034](../decisions/0034-layered-controls.md).

**The rule** (owner, 2027-01-01): every limit on agents has two layers that can't fail together; one is a contract with a closed list; where consequences are high, another tells the owner or lies outside the agents' reach.

**Our reading,** everything below; the owner's button didn't show it:

- **Independent:** no single failure takes out both. The same agent, login or file behind both makes them one.
- **High consequences** are those of [change-enablement.md](change-enablement.md), section 2. "Another" may be the second layer.
- **A check that fails or can't run means no.**
- **An existing limit with one layer** is not a failed check. It stays in use while its scope, the owner's approval (the rollout or an exception) and a review date are recorded.
- **Prevented:** mistakes, misreadings and drift, by the contract and its check. **Reported to the owner,** independently of the agent: a change to either, and an action that went past them. An agent that can edit them isn't prevented, unless the other layer lies outside its reach. So a conduct contract alone is no compensating control.

**The conduct contract** is one page or record; an existing decision table or approval record will do. Its eight parts:

| Part | What it holds |
|---|---|
| Terms | Links to the [glossary](glossary.md), no own definitions |
| Allowed | The closed list of actions. No match means no |
| Before | What must be true first, the recorded approval included |
| After | What must be true then, and the trace it leaves |
| Always | What no action on the list may break |
| Who may change it | And who is told |
| Test | One case per row of the list, and one refusal |
| Its other layer | What the two share; a test that it works while the contract fails; who sees its result |

## 6. Shift-left: how the logic is curated

Disposition: **Adopt** ITIL problem management and the KCS Evolve Loop; the goal is **shift-left**, moving resolution to cheaper tiers.

| Step | Established term | What happens |
|---|---|---|
| Record | Incident and event records | Each tier 2 and 3 decision is logged: input reference, choice, outcome, model, cost |
| Analyze | Problem management (trend analysis) | On a fixed cadence (per release or sprint), recurring escalations with the same answer become problems |
| Document | Known error and workaround (KCS article) | The answer is written as a candidate tier 1 rule |
| Change | Change enablement | `change-enablement.md` gives the change type; a rule that changes policy or an invariant always needs the change authority. Every rule ships with its test in the same change. |
| Retire | Problem management | A rule that causes incidents or is overridden is withdrawn back to escalation, with the reason |
| Improve | Continual improvement register | The trend is reviewed (section 9); if the shift-left rate is flat, curation is not happening |

## 8. Maturity

Disposition: **Adopt** the MLOps maturity model; **Adapt** it for generative AI as Microsoft's GenAIOps guidance directs (workload-specific levels, assessed per area, with measurable entry and exit criteria). The MLOps "model" maps to tier 1 rules and tier 2 skills; "training" to shift-left curation; "drift triggers retraining" to escalation and override rates triggering problem analysis.

| Level | Name | What is true | Exit criteria |
|---|---|---|---|
| 0 | No MLOps (logic in prompts) | Testing manual; nothing logged | Every decision point inventoried and tiered; prompts and skills under version control |
| 1 | DevOps but no MLOps | Code, prompts and skills versioned; builds and tier 0 tests automated; decisions not logged | Tier 1 rules with tests and escalation; tier 2 and 3 decisions logged |
| 2 | Curated (MLOps: automated training) | Problem analysis runs by hand each release; tier 2 skills have tracked evaluation sets; cost per decision measured | Rule tests and skill evaluations run in CI; each decision traces to the rule or skill version |
| 3 | Automated deployment | Rules and skills ship through CI/CD; new rules run in shadow before going live; full traceability | Thresholds for escalation rate, override rate, evaluation score and token cost defined and monitored |
| 4 | Automated operations | Threshold breaches open problem records automatically; the planner model drafts rule changes | Hold; review thresholds each release |

Rules:
- Climb one level at a time. Set a target level per workload.
- **Deviation from MLOps level 4:** a rule is never promoted fully automatically. Reason: rules are policy, and policy changes are normal changes under ITIL change enablement.
- Report maturity per area as a table, not a single number.
- Microsoft's GenAIOps maturity assessment is reference only: its guidance is built on Prompt flow, which retires on 2027-04-20.

## 9. Measures

| Measure | Established name | Tells you |
|---|---|---|
| Share of decisions per tier | Shift-left rate | Whether logic is moving to cheaper tiers |
| Tier 3 escalations per release | Escalation rate | Whether curation works |
| Cost per successful task | Cost per successful task (CAF) | Where the constraint is |
| Rule override rate | Change failure rate (DORA), applied to rules | Rules to withdraw |
| Evaluation score per worker skill | Acceptance threshold (CAF) | Whether a cheaper model still does the job |
| Delivery health | DORA metrics | Whether the pipeline supports the target maturity |

## 10. Definition of done for any design

- [ ] Clean code foundation applied: the G4 causes-of-redesign walk done, Beck's four rules (C12) met, the chapter 17 smells (C15) checked, dependency arrows point inward (A1).
- [ ] Standards alignment table present; every Deviate has an ADR.
- [ ] Solution type chosen with section 4, reason recorded.
- [ ] Every decision point has a tier; every tier 1 table ends in functional escalation.
- [ ] For an agent: owner and risk classification recorded; `agent-lifecycle-standards.md` applied.
- [ ] Invariants enforced in code or policy, not in prompts.
- [ ] Each new limit on agents has two independent layers, one a conduct contract; an existing one-layer limit is recorded (section 5, ADR 0034).
- [ ] Graceful degradation defined and tested.
- [ ] Tests: unit tests for tiers 0 and 1; scored evaluation sets for tiers 2 and 3.
- [ ] Measures named, with where the data comes from.
- [ ] Change authority placed only on irreversible, outward-facing or policy-changing steps.
- [ ] Total cost of ownership and technical debt check: what will need rework next cycle, and why that is acceptable.
- [ ] Pattern before wording: no text goes to the owner until the situation, its cause, the industry pattern with its source and what the reader can do are named; if the reader can only close the message, the design changes instead (ADR 0029).
- [ ] Reuse before a new record (C12, rule 2, no duplication): every new stored record, level set or identifier list names the closest existing one and says why it can't be read from there; the answer is written in the design's standards alignment table, or on the record's own page (ADR 0032).
- [ ] Each new rule names its reason and when to look at it again, for example "kept the scope small until X" (ADR 0033).
- [ ] Maturity: current level, target level, next exit criteria.

## 11. Anti-patterns

| Anti-pattern | Instead |
|---|---|
| A new name for something a standard already names | The standard's term; a glossary alias at most |
| Bespoke process where an ITIL practice exists | Adopt or adapt the practice; Deviate only with an ADR |
| Business rules only in a prompt | Tier 1 rule, enforced server-side |
| One large prompt or skill that does everything | Small single-purpose skills, composed with a named orchestration pattern |
| Agent per step when the path is fixed | Sequential workflow or plain code |
| Multi-agent when one agent with tools would do | Section 4, step 4 |
| Loops without caps (tool calls, maker-checker, handoffs) | Iteration limit and a defined fallback |
| Exact-match tests on model output | Rubric or model-judge scoring |
| Silent failure when no rule matches | Functional escalation |
| A message whose only action is to close it, or wording sent to the owner before its pattern is named | Prevent it, handle it, or report the cause where the cause lives; name the pattern first (ADR 0029) |
| Pilot with no baseline or stop criteria | Measure first; expand, improve or retire from results |
