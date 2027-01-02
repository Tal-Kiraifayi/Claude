# Standards register and sources

Part of the agentic engineering standards (SOP), sections 3 and 12. Read it when a design, plan or proposal needs the established standard for a concern: search the table for the concern, do not read it through.

## 3. Standards register

Look here first. Use the current version of each.

| Concern | Standard |
|---|---|
| Service management | ITIL practices, named as in ITIL 4 (ITIL Version 5 has been current since February 2026; training providers report that it keeps all 34 practices, so check a name against Version 5 before relying on it): incident management, problem management, change enablement, release management, deployment management, service configuration management, knowledge management, monitoring and event management, service level management, information security management, service financial management, continual improvement. ISO/IEC 20000-1 where auditable requirements are needed. |
| Knowledge | KCS (Knowledge-Centered Service, Consortium for Service Innovation): Solve Loop and Evolve Loop |
| IT governance | COBIT; TOGAF architecture governance (compliance reviews, dispensations) |
| AI governance and risk | NIST AI Risk Management Framework (Govern, Map, Measure, Manage); ISO/IEC 42001 (AI management system); CAF AI agents (readiness, architecture and governance, operational standards) |
| AI security | OWASP Top 10 for LLM Applications (for example LLM01 prompt injection) |
| Limits on agents | `design-standard.md`, section 5, "Layered controls" (ADR 0034): defence in depth (NIST SP 800-53, PL-8(1)), design by contract (Meyer) and compensating controls (PCI DSS, Appendix B), all adapted. Deviation, with its reason in the ADR: separation of duties (AC-5) |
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
| Vocabulary and terminology | `glossary.md` (same folder; ADR 0030): one entry per meaning, each with its context cue. Concept-oriented terminology work (ISO 704, ISO 1087; not opened); SKOS labels (W3C); ubiquitous language and bounded context (Evans, domain-driven design); one sense per collocation (Yarowsky, 1993) |
| Decision heuristics | `decision-heuristics.md` (same folder): tier 1 rules for class H decisions (ADR 0018), applied by the orchestrator (ADR 0022) |
| Session model | Orchestrator-workers (Anthropic "Building effective agents"; Azure orchestration guide), with state in files: one orchestrator plans, briefs, checks, merges and keeps the records; bounded task sessions do one task and end; no scheduled check of other sessions, cards or tasks (ADR 0022, which supersedes ADR 0018 and amends ADR 0019 and ADR 0020); one timer pulls work while the session is up (ADR 0024) |
| Pull model | Kanban pull and WIP limits; Theory of Constraints Drum-Buffer-Rope; plan-approved merges (ADR 0019); limits by lane, 4 light and 1 server; the picker run by a hook and a timer, heuristic H4 (ADR 0024); documents-only and tests-only pull requests merge on the gates (ADR 0024), but one made while the owner is away stays a draft for the morning card until the owner has decided that point (ADR 0024, "Open"); Reading (ADR 0024, for the owner to confirm): a document that changes a standard, policy, heuristic or decision record still needs the owner's go. |
| Change types and approval | `change-enablement.md` (same folder; ADR 0031): one decision table from the owner's four factors and the way a change is applied to standard, normal or emergency change, its authority and its path. ITIL change enablement; DORA, streamlining change approval (review by peers, not by an outside board) |
| Usage limits | `usage-limit-circuit-breaker.md` (same folder); the Circuit Breaker pattern (Azure Architecture Center, cloud design patterns) |
| Automated review bot (CodeRabbit) | Ask it only for a pull request that changes code, scripts, pipelines or configuration. A pull request of documents only skips it; its independent review and Codex cover it. Owner, 2026-12-17: "if it is only documentation and it's not code or executing or configurations, we probably shouldn't be having CodeRabbit hit it." ADR 0021; builds on Hallonia's HAL-D-309 (2026-12-08). The free allowance is shared by every repository, so it is spent on code first |
| Model upgrades | `model-upgrade.md` (same folder): checks at orchestrator start and each checkpoint; a decision table for when a long-lived session switches (after compaction or once the cache is cold); launch on the family alias. ITIL change enablement (a standard change) and release management (ADR 0023) |
| Restarts and service continuity | `session-restart-and-resume.md` (same folder); ITIL service continuity management; RTO and RPO from ISO 22301 |
| User interface patterns and messages | Adopt the established pattern before any wording (ADR 0029): platform guidelines (Apple Human Interface Guidelines, alerts; GNOME HIG, notifications; Microsoft Windows UX guide, error messages), public design systems (GOV.UK notification banner and error message; Carbon notification pattern; Atlassian flag), Nielsen Norman Group on indicators, validations and notifications, WCAG 2.2 status messages (Understanding SC 4.1.3), WAI-ARIA 1.2. A message states what happened, what it means for the reader and what the reader can do; if the reader can only close it, the design changes instead |
| Data and messages across versions | Tolerant Reader (Fowler); must-ignore and must-understand (RFC 6709, section 4.7); unknown fields and enum values in Protocol Buffers (proto3 guide); schema resolution in Apache Avro (1.12 specification); PNG ancillary and critical chunks (W3C PNG 3) |
| Secrets and credentials | ITIL information security management; OWASP Secrets Management Cheat Sheet; NIST SP 800-57 Part 1 and SP 800-63B-4; NIST SP 800-61 for leaks. Read `secrets-management-standards.md` (same folder) before creating, handing over, rotating or revoking any secret, and when one may have leaked |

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

## Version history of the SOP

1.0 decision tiers and curated logic; 1.1 maturity model; 1.2 solution selection and the agent lifecycle standard; 2.0 comply-or-explain, the standards register, and established terms replacing the ones 1.x invented; 2.1 moved into the Claude repository, with decisions recorded as ADRs; 2.2 the reading index is public on GitHub Pages; 2.2.1 its ADR renumbered to 0011; 2.3 the secrets management standard (ADR 0013); 2.4 (2026-12-08) the Minecraft mod build and test row in the register (ADR 0017); the decision desk, the harness orchestrator and the decision heuristics register (ADR 0018); the pull model and plan-approved merges (ADR 0019); owner questions on button cards (TPM SOP 1.2); and the usage-limit circuit breaker (`usage-limit-circuit-breaker.md`). 2.5 (2026-12-10) the session restart and resume SOP and the desk stall watch (ADR 0020). 2.6 (2026-12-23) the flat session model, one orchestrator and task sessions that end (ADR 0022), which supersedes the decision desk and harness orchestrator of ADR 0018. 2.7 (2026-12-25) the model upgrade SOP: sessions move to a newer model at the cheapest moment (ADR 0023). 2.8 (2026-12-25) pulling work is enforced by a hook and a 30-minute timed pull, limits by lane, and documents-only and tests-only pull requests merge on the gates (ADR 0024, which amends ADR 0022 point 6 and ADR 0019). 2.9 (2026-12-26) the SOP split into a short core and two pages read on their trigger (ADR 0026). 2.10 (2027-01-01) one glossary for all standards, with a rule for words that have several meanings (ADR 0030). 2.11 (2027-01-01) change types: one page and one decision table (ADR 0031). 2.12 (2027-01-01) a new record names the closest existing one (ADR 0032); a rule is cited with its reason (ADR 0033). 2.13 (2027-01-01) every limit on agents has two independent layers, one of them a contract (ADR 0034). 2.14 (2027-01-01) where personal data may be kept (ADR 0035). 2.15 (2027-01-01) the orchestrator looks through the owner's other threads (ADR 0036).
