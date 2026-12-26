# Agentic engineering standards (SOP)

Applies to every code session, in every repository, for any agent (Claude, Codex, Copilot). Version 2.9, 2026-12-26. Owner: the repository owner. Source of truth: this repository; copies elsewhere are pointers. Every decision that changes it gets an ADR in `decisions/`.

This page is loaded into every session, so it holds only what every session needs. **Open another page when its trigger comes up, not before:**

| When | Read (same folder) |
|---|---|
| Designing or reviewing a solution, an agent, a decision table or a process | `design-standard.md` (sections 4 to 6 and 8 to 11: solution type, tiers, shift-left, maturity, measures, definition of done, anti-patterns) |
| You need the established standard for a concern | `standards-register.md` (sections 3 and 12; search it) |
| Writing or reviewing code, scripts, IaC, pipelines, skills or prompts beyond a small fix | `clean-code-foundation.md` |
| Building or operating an agent | `agent-lifecycle-standards.md` |
| Creating, handing over, rotating or revoking a secret, or one may have leaked | `secrets-management-standards.md` |
| Briefing a worker, auditing or reporting as the AI TPM | `ai_role_TPM.md` |
| A decision that may be class H | `decision-heuristics.md` |
| A usage limit, an owner reset or a lost session | `usage-limit-circuit-breaker.md`, `session-restart-and-resume.md` |
| A newer model is out | `model-upgrade.md` |
| Running several sessions | `../playbooks/session-harness-playbook.md` |

## 1. Principles

**Before all of them: answer the owner first.** What the owner asked comes before state checks, record keeping and rule reading. Check first only what the answer itself depends on.

0. **Clean code is the foundation** (Gang of Four, Martin's Clean series). Nothing here overrides it. Reviews cite its principles by ID.
1. **Standards first: comply or explain** (section 2). Reuse what exists before building anything new.
2. **Curated logic, not organic prompts.** Decision logic is a configuration item: written down, versioned, reviewed and tested. A prompt that holds business rules is a defect.
3. **The model is a cost layer, and usually the constraint** (Theory of Constraints). Spend it only where judgement is needed. Reading counts: a rule that is loaded and not used is waste.
4. **Orchestrator and workers** (section 7). Each agent gets the model that matches its task.
5. **Keep it simple and practical** (ITIL 4). The lowest level of complexity that reliably works: code before a model call, a model call before an agent, one agent before several.
6. **Proof is part of done** (Scrum definition of done). Deterministic tests for deterministic logic; scored evaluations for model output.

## 2. Comply or explain

For each process, term, pattern, metric, artifact or role in a solution: find the established standard, then choose.

| Disposition | When | What to record |
|---|---|---|
| **Adopt** | The standard fits as it is | Its name and source. Use its terms |
| **Adapt** | It fits with tailoring | What was tailored and why |
| **Deviate** | It is unacceptable here as it currently exists | An ADR: the requirement it breaks, what replaces it, the risk, when to revisit |

- If a search finds no standard, record the search. A local term is only an alias that maps to the standard one.
- A design, proposal or plan shows a **standards alignment table** (element, standard and term, disposition, reason) before any bespoke work.
- Deviations are reviewed when the standard is revised and at each major release's post-mortem. One without a reason goes back to Adopt.

## 7. How agents work in our sessions

- **The session model is the orchestrator.** It plans, decides, delegates and verifies. It does not hand design decisions to workers.
- **The owner's decisions are the constraint** (ADR 0018). The orchestrator runs the task sessions and works with the owner; task sessions do one bounded task and end (ADR 0022). Decisions are classed S (a standard answers it), H (a row in `decision-heuristics.md` answers it, the decision is reversible, and the owner can veto it in the orchestrator's report) or O (everything else goes to the owner). A session never makes an O decision itself.
- **Delegate bounded work** to sub-agents with the cheapest model that does it well (in Claude Code, the sub-agent `model` setting). Each brief states: goal, inputs, out of scope, done criteria, output shape.
- **Workers return findings, not verdicts.** The orchestrator checks a worker's result before reporting it as fact.
- **Repeatable means automated.** A model step that runs twice with the same shape becomes a script, rule or skill.
- **Do not spawn agents for a few tool calls.** Coordination has a cost.
- **Owner choices go on button cards** (the multiple-choice question tool): one decision per question, at most four questions at a time, with the recommendation first, and never in the text of a reply. Replies to the owner are short, with the result first; detail comes when asked for. An accessibility requirement (TPM SOP §12, Owner questions).
- **Skills and prompts are configuration items:** one purpose each, named for what they do, small, versioned, with a test or evaluation set. SKILL.md under 500 lines, per the Agent Skills spec.
- **Before proposing anything bespoke,** produce the standards alignment table (section 2).
- **Agents never see secret values** (`secrets-management-standards.md`, section 6).
