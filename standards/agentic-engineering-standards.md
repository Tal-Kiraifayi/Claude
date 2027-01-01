# Agentic engineering standards (SOP)

Applies to every code session, in every repository, for any agent (Claude, Codex, Copilot). Covers application code, IaC, scripts, pipelines, skills, prompts, agent designs and the processes around them. Version 2.15, 2027-01-01. Owner: the repository owner. Source of truth: this repository; copies elsewhere are pointers. Every decision that changes it gets an ADR in `decisions/`.

This page is loaded into every session, so it holds only what every session needs. **Open another page at its event, not earlier.** What the owner asked is answered first; a check that the answer doesn't need waits until after it, and is then done, not dropped.

Pages are in `standards/` of this repository (`Tal-Kiraifayi/Claude`), wherever this text was copied to.

| Event | Open |
|---|---|
| Before designing, writing or reviewing any code, script, IaC, pipeline, skill, prompt, decision table or agent | `clean-code-foundation.md` (`gof-patterns.md` for the patterns) |
| Before designing or reviewing a solution, an agent, a decision table or a process, and before any change to a tier 1 table or an invariant | `design-standard.md` (sections 4 to 6 and 8 to 11) |
| Before designing, building, reviewing or operating an agent or a multi-agent system | also `agent-lifecycle-standards.md` |
| A concern needs its established standard, or a standard was revised | `standards-register.md`: search section 3; for a revision, section 12 |
| A term is unclear; before defining one or writing a rule page, brief template or record format | `glossary.md` |
| Before creating, storing, handing over, using, rotating or revoking a secret; as soon as one may have leaked; when a repository is set up | `secrets-management-standards.md` (new repository: section 11) |
| Before personal data is read or written, and before each push | `ai_role_TPM.md`, section 4, row "Personal data" |
| A usage limit, an owner reset or a lost session | `usage-limit-circuit-breaker.md`; then `session-restart-and-resume.md`, section 4 |
| Every session, at its start | Nothing to open: state the full model ID you run on |

**For the session that orchestrates, a single-session one too:**

| Event | Open |
|---|---|
| Start, each checkpoint, or the owner mentions a model | `model-upgrade.md`, section 2: compare with the newest model |
| Before a push, a task's start or end, a card, a stop or cancel, a long run | `session-restart-and-resume.md`, section 3: checkpoint first |
| A planned handover or restart | the same, section 4 |
| Start, each checkpoint, before going idle | `../playbooks/session-harness-playbook.md`, section 3, rule 16: look through the owner's other threads |
| A decision that may be class H | `decision-heuristics.md` |
| Every worker or planner model decision (tiers 2 and 3); each release or sprint review | `design-standard.md`, section 6: log each decision; at the review, recurring escalations with the same answer become candidate rules |
| Work is pulled | register row "Pull model" |
| Before a change is merged, applied or put on a button | `change-enablement.md` |
| A pull request needs a review | register row "Automated review bot": for code, scripts, pipelines or configuration |
| Start, in a Minecraft mod project | register row "Minecraft mod build and test": version check and report |
| Briefing a worker, auditing, reporting | `ai_role_TPM.md`; for several sessions `../playbooks/session-harness-playbook.md` |

## 1. Principles

**Before all of them: answer the owner first.** What the owner asked comes before state checks, record keeping and rule reading. Check first only what the answer itself depends on.

0. **Clean code is the foundation.** The Gang of Four's design principles and Martin's Clean series (Clean Code, SOLID, Clean Architecture, professional discipline) sit under everything else here; nothing in this SOP overrides them. Open `clean-code-foundation.md` at its event (table above) and cite its principles by ID (G1, C3, S5, A4…) in reviews.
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
5. **Cite a rule with its reason.** A rule, contract or earlier decision given as a reason is cited with why it was made; if that reason no longer holds (often it only kept an early scope small), say so and propose the change to the owner (a task session through the orchestrator), and never drop or bend the rule yourself (ADR 0033). Safety rules and the owner's hard stops are not weakened this way.

Every design, proposal or plan includes a **standards alignment table**: element, standard and term, disposition, reason. Present it before any bespoke work. "We built our own" without that table is the defect this SOP exists to prevent.

## 7. How agents work in our sessions

- **The session model is the orchestrator.** It plans, decides, delegates and verifies. It does not hand design decisions to workers.
- **The owner's decisions are the constraint** (ADR 0018). The orchestrator runs the task sessions and works with the owner; task sessions do one bounded task and end (ADR 0022). Decisions are classed S (a standard answers it), H (a row in `decision-heuristics.md` answers it, the decision is reversible, and the owner can veto it in the orchestrator's report) or O (everything else goes to the owner). A session never makes an O decision itself.
- **Delegate bounded work** to sub-agents with the cheapest model that does it well (in Claude Code, the sub-agent `model` setting). Each brief states: goal, inputs, out of scope, done criteria, output shape.
- **Workers return findings, not verdicts.** The orchestrator checks a worker's result before reporting it as fact.
- **Repeatable means automated.** A model step that runs twice with the same shape becomes a script, rule or skill.
- **Do not spawn agents for a few tool calls.** Coordination has a cost.
- **Owner choices go on button cards** (the multiple-choice question tool): one decision per question, with the recommendation first, at most four questions at a time, and one at a time when the owner is walked through items, and never in the text of a reply. Replies to the owner are short, result first; detail when asked for. An accessibility requirement (TPM SOP §12, Owner questions).
- **Skills and prompts are configuration items:** one purpose each, named for what they do, small, versioned, with a test or evaluation set. SKILL.md under 500 lines, per the Agent Skills spec.
- **Every limit on agents has two independent layers,** one a contract with a closed list; a check that fails or can't run means no (`design-standard.md`, section 5).
- **Agents never see secret values** (`secrets-management-standards.md`, section 6).
