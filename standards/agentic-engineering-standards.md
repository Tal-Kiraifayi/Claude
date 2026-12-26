# Agentic engineering standards (SOP)

Applies to every code session, in every repository, for any agent (Claude, Codex, Copilot). Covers application code, IaC, scripts, pipelines, skills, prompts, agent designs and the processes around them. Version 2.8, 2026-12-25. Owner: the repository owner. Source of truth: this repository (project "Agentic Best Practice and Standards", repository "Claude"). Change it here, with an ADR in `decisions/` for any decision; copies elsewhere are pointers to this file.

Version history: 1.0 decision tiers and curated logic; 1.1 maturity model; 1.2 solution selection and the agent lifecycle standard; 2.0 comply-or-explain, the standards register, and established terms replacing the ones 1.x invented; 2.1 moved into the Claude repository, with decisions recorded as ADRs; 2.2 the reading index is public on GitHub Pages; 2.2.1 its ADR renumbered to 0011; 2.3 the secrets management standard (ADR 0013); 2.4 (2026-12-08) the Minecraft mod build and test row in the register (ADR 0017); the decision desk, the harness orchestrator and the decision heuristics register (ADR 0018); the pull model and plan-approved merges (ADR 0019); owner questions on button cards (TPM SOP 1.2); and the usage-limit circuit breaker (`usage-limit-circuit-breaker.md`). 2.5 (2026-12-10) the session restart and resume SOP and the desk stall watch (ADR 0020). 2.6 (2026-12-23) the flat session model, one orchestrator and task sessions that end (ADR 0022), which supersedes the decision desk and harness orchestrator of ADR 0018. 2.7 (2026-12-25) the model upgrade SOP: sessions move to a newer model at the cheapest moment (ADR 0023). 2.8 (2026-12-25) pulling work is enforced by a hook and a 30-minute timed pull, limits by lane, and documents-only and tests-only pull requests merge on the gates (ADR 0024, which amends ADR 0022 point 6 and ADR 0019).

## 1. Principles

0. **Clean code is the foundation.** The Gang of Four's design principles and Martin's Clean series (Clean Code, SOLID, Clean Architecture, professional discipline) sit under everything else here; nothing in this SOP overrides them. Before designing, writing or reviewing any code, script, IaC, pipeline, skill, prompt, decision table or agent, read `clean-code-foundation.md` (same folder) and cite its principles by ID (G1, C3, S5, A4…) in reviews.
1. **Standards first: comply or explain.** If an established standard, term or pattern covers it, use it. Adapt it only with a recorded reason. Replace it only when it is unacceptable as it currently exists, and say why (section 2). This is the ITIL 4 guiding principle *start where you are*: reuse what exists before building anything new.
2. **Curated logic, not organic prompts.** Decision logic is a configuration item: written down, versioned, reviewed, tested and changed through change enablement. A prompt that holds business rules is a defect.
3. **The model is a cost layer, and usually the constraint** (Theory of Constraints). Spend it only where judgement is needed.
4. **Orchestrator and workers.** A capable model plans, decides and verifies; cheaper models and deterministic code do bounded work. Each agent gets the model that matches its task's complexity (Azure orchestration guide; Anthropic orchestrator-workers).
5. **Keep it simple and practical** (ITIL 4). The lowest level of complexity that reliably works.
6. **Proof is part of done** (Scrum definition of done). Deterministic tests for deterministic logic; scored evaluations for model output.

## 2. Comply or explain

The mechanic for every solution. "Comply or explain" is the governance principle from the UK Corporate Governance Code; TOGAF calls a recorded exception a *dispensation*.

For each element of a solution (a process, term, pattern, metric, artifact or role):

1. **Find the standard.** Name the established standard, its term and its version. If a search finds none, record the search.
2. **Choose a disposition:**

| Disposition | When | What to record |
|---|---|---|
| **Adopt** | The standard fits as it is | Its name and source. Use its terms. |
| **Adapt** | It fits with tailoring (ITIL 4 expects tailoring) | What was tailored and why |
| **Deviate** | It is unacceptable here as it currently exists | The concrete fit failure (which requirement or constraint it breaks), what replaces it, the risk, and when to revisit. Written as an architecture decision record (ADR). |

3. **Use the standard's terms.** A local term is allowed only as an alias in a glossary that maps it to the standard term.
4. **Review deviations** when the standard is revised and at each major release's post-mortem. A deviation that no longer has a reason goes back to Adopt.

Every design, proposal or plan includes a **standards alignment table**: element, standard and term, disposition, reason. Present it before any bespoke work. "We built our own" without that table is the defect this SOP exists to prevent.

## 3. Standards register

Look here first. Use the current version of each.

| Concern | Standard |
|---|---|
| Service management | ITIL practices, named as in ITIL 4 (ITIL Version 5 has been current since February 2026; training providers report that it keeps all 34 practices, so check a name against Version 5 before relying on it): incident management, problem management, change enablement, release management, deployment management, service configuration management, knowledge management, monitoring and event management, service level management, information security management, service financial management, continual improvement. ISO/IEC 20000-1 where auditable requirements are needed. |
| Knowledge | KCS (Knowledge-Centered Service, Consortium for Service Innovation): Solve Loop and Evolve Loop |
| IT governance | COBIT; TOGAF architecture governance (compliance reviews, dispensations) |
| AI governance and risk | NIST AI Risk Management Framework (Govern, Map, Measure, Manage); ISO/IEC 42001 (AI management system); CAF AI agents (readiness, architecture and governance, operational standards) |
| AI security | OWASP Top 10 for LLM Applications (for example LLM01 prompt injection) |
| Architecture decisions | Architecture decision records (Nygard; the MADR template) |
| Cloud architecture | Azure Well-Architected Framework; CAF landing zones; Azure Architecture Center cloud design patterns |
| Agent solution type and orchestration | CAF AI agent decision tree; Azure AI agent orchestration patterns (Sequential, Concurrent, Group chat with maker-checker, Handoff, Magentic); Anthropic "Building effective agents" (prompt chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer) |
| Operations maturity | MLOps maturity model; GenAIOps guidance; ITIL Maturity Model for practice capability |
| Delivery | Scrum Guide; Kanban; DORA metrics (deployment frequency, lead time for changes, change failure rate, time to restore) |
| Decision logic | DMN decision tables; BPMN for process flow; state machines; behaviour trees and utility AI for game or embodied agents |
| Code | Gang of Four *Design Patterns*; Clean Code; Clean Architecture; Ports and Adapters |
| Tools and instructions | MCP for tools; Agent Skills (SKILL.md) for instructions |
| Testing | xUnit test patterns (stub, fake, mock); ISTQB terms |
| Minecraft mod build and test | ADR 0017 (an Adapt of blue-green deployment): every Minecraft mod targets the lab world's current instance (Lab N), with Lab N−1 kept beside it; each lab server is started on demand (amended 2026-12-23). A version roll is a normal change: a version check at each orchestrator start and a report, then the owner's OK (the check: amended 2026-12-23, owner 2026-12-17 "None; check at each start") |
| Decision heuristics | `decision-heuristics.md` (same folder): tier 1 rules for class H decisions (ADR 0018), applied by the orchestrator (ADR 0022) |
| Session model | Orchestrator-workers (Anthropic "Building effective agents"; Azure orchestration guide), with state in files: one orchestrator plans, briefs, checks, merges and keeps the records; bounded task sessions do one task and end; no scheduled check of other sessions, cards or tasks (ADR 0022, which supersedes ADR 0018 and amends ADR 0019 and ADR 0020); one timer pulls work while the session is up (ADR 0024) |
| Pull model | Kanban pull and WIP limits; Theory of Constraints Drum-Buffer-Rope; plan-approved merges as standard changes (ADR 0019); limits by lane, 4 light and 1 server; the picker run by a hook and a timer, heuristic H4 (ADR 0024); documents-only and tests-only pull requests merge on the gates as a standard change (ADR 0024); Reading (ADR 0024, for the owner to confirm): a document that changes a standard, policy, heuristic or decision record still needs the owner's go. |
| Usage limits | `usage-limit-circuit-breaker.md` (same folder); the Circuit Breaker pattern (Azure Architecture Center, cloud design patterns) |
| Automated review bot (CodeRabbit) | Ask it only for a pull request that changes code, scripts, pipelines or configuration. A pull request of documents only skips it; its independent review and Codex cover it. Owner, 2026-12-17: "if it is only documentation and it's not code or executing or configurations, we probably shouldn't be having CodeRabbit hit it." ADR 0021; builds on Hallonia's HAL-D-309 (2026-12-08). The free allowance is shared by every repository, so it is spent on code first |
| Model upgrades | `model-upgrade.md` (same folder): checks at orchestrator start and each checkpoint; a decision table for when a long-lived session switches (after compaction or once the cache is cold); launch on the family alias. ITIL change enablement (a standard change) and release management (ADR 0023) |
| Restarts and service continuity | `session-restart-and-resume.md` (same folder); ITIL service continuity management; RTO and RPO from ISO 22301 |
| Secrets and credentials | ITIL information security management; OWASP Secrets Management Cheat Sheet; NIST SP 800-57 Part 1 and SP 800-63B-4; NIST SP 800-61 for leaks. Read `secrets-management-standards.md` (same folder) before creating, handing over, rotating or revoking any secret, and when one may have leaked |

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

## 6. Shift-left: how the logic is curated

Disposition: **Adopt** ITIL problem management and the KCS Evolve Loop; the goal is **shift-left**, moving resolution to cheaper tiers.

| Step | Established term | What happens |
|---|---|---|
| Record | Incident and event records | Each tier 2 and 3 decision is logged: input reference, choice, outcome, model, cost |
| Analyze | Problem management (trend analysis) | On a fixed cadence (per release or sprint), recurring escalations with the same answer become problems |
| Document | Known error and workaround (KCS article) | The answer is written as a candidate tier 1 rule |
| Change | Change enablement | A new row inside pre-approved bounds is a **standard change**. A rule that changes policy or an invariant is a **normal change** and needs the change authority. Every rule ships with its test in the same change. |
| Retire | Problem management | A rule that causes incidents or is overridden is withdrawn back to escalation, with the reason |
| Improve | Continual improvement register | The trend is reviewed (section 9); if the shift-left rate is flat, curation is not happening |

## 7. How agents work in our sessions

- **The session model is the orchestrator.** It plans, decides, delegates and verifies. It does not hand design decisions to workers.
- **The owner's decisions are the constraint** (ADR 0018). The orchestrator runs the task sessions and works with the owner; task sessions do one bounded task and end (ADR 0022). Decisions are classed S (a standard answers it), H (a row in `decision-heuristics.md` answers it, the decision is reversible, and the owner can veto it in the orchestrator's report) or O (everything else goes to the owner). A session never makes an O decision itself.
- **Delegate bounded work** to sub-agents with the cheapest model that does it well (in Claude Code, the sub-agent `model` setting). Each brief states: goal, inputs, out of scope, done criteria, output shape.
- **Workers return findings, not verdicts.** The orchestrator checks a worker's result before reporting it as fact.
- **Repeatable means automated.** A model step that runs twice with the same shape becomes a script, rule or skill.
- **Do not spawn agents for a few tool calls.** Coordination has a cost.
- **Owner choices go on button cards** (the multiple-choice question tool): one decision per card, or up to four related ones, with the recommendation first. An accessibility requirement (TPM SOP §12, Owner questions).
- **Skills and prompts are configuration items:** one purpose each, named for what they do, small, versioned, with a test or evaluation set. SKILL.md under 500 lines, per the Agent Skills spec.
- **Before proposing anything bespoke,** produce the standards alignment table (section 2).
- **Agents never see secret values** (`secrets-management-standards.md`, section 6).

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
- [ ] Graceful degradation defined and tested.
- [ ] Tests: unit tests for tiers 0 and 1; scored evaluation sets for tiers 2 and 3.
- [ ] Measures named, with where the data comes from.
- [ ] Change authority placed only on irreversible, outward-facing or policy-changing steps.
- [ ] Total cost of ownership and technical debt check: what will need rework next cycle, and why that is acceptable.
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
| Pilot with no baseline or stop criteria | Measure first; expand, improve or retire from results |

## 12. Sources

**Education index (every source below and in the register, with publisher links, access and version):** source file `education/reading-index.html` in this repository, published publicly at https://tal-kiraifayi.github.io/Claude/education/reading-index.html (GitHub Pages, ADR 0011). Links were checked on 2026-12-04; when a source is revised, update the index and this file together.

Standards bodies and frameworks: ITIL 4 (PeopleCert / AXELOS); ISO/IEC 20000-1; ISO/IEC 42001; KCS v6 (Consortium for Service Innovation); COBIT (ISACA); TOGAF (The Open Group); NIST AI RMF 1.0; OWASP Top 10 for LLM Applications; Scrum Guide; DORA; OMG DMN and BPMN.

- CAF, AI agent adoption strategy and decision tree: https://learn.microsoft.com/azure/cloud-adoption-framework/ai-agents/executive-strategy
- Session harness (roles, rules and prompts for running AI sessions with an orchestrator and task sessions): `playbooks/session-harness-playbook.md` in this repository
- Azure Architecture Center, AI agent orchestration patterns: https://learn.microsoft.com/azure/architecture/ai-ml/guide/ai-agent-design-patterns
- Azure Architecture Center, cloud design patterns: https://learn.microsoft.com/azure/architecture/patterns/
- Azure Architecture Center, MLOps maturity model: https://learn.microsoft.com/azure/architecture/ai-ml/guide/mlops-maturity-model
- Azure Architecture Center, GenAIOps for organizations with MLOps investments: https://learn.microsoft.com/azure/architecture/ai-ml/guide/genaiops-for-mlops
- Azure Machine Learning, GenAIOps maturity levels: https://learn.microsoft.com/azure/machine-learning/prompt-flow/concept-llmops-maturity
- Anthropic, Building effective agents: https://www.anthropic.com/engineering/building-effective-agents
- Agent Skills specification: https://agentskills.io/specification
- Claude Code sub-agents: https://code.claude.com/docs/en/sub-agents.md
- OMG DMN: https://www.omg.org/dmn/
- ADR templates (MADR): https://adr.github.io/
- More CAF sources: `agent-lifecycle-standards.md`
