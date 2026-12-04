# Agent lifecycle standards

Read this before designing, building, reviewing or operating an agent or a multi-agent system. It extends the agentic engineering standards (`agentic-engineering-standards.md`, same folder) and is built from Microsoft's Cloud Adoption Framework (CAF) for AI agents and the Azure Architecture Center orchestration guide. Version 1.1, 2026-12-04 (1.1 maps each section to its ITIL practice and adds OWASP).

Disposition (per the SOP's comply-or-explain rule): **Adopt** CAF AI agents, with each section mapped to the ITIL 4 practice that already owns that work. Where the section title names an ITIL practice, that practice's normal process applies, extended for agents.

Scale every item by risk. Risk is the agent's **autonomy level** times the **impact of an incorrect action** (CAF). A read-only helper gets the baseline; an agent that changes state, spends money or touches other people's data gets the full treatment.

## 1. Before building: is it worth it?

From CAF organizational readiness. Score each candidate strong or weak on all three.

| Lens | Strong | Weak |
|---|---|---|
| Business impact | Tied to a stated goal; benefit measured; short rollout | Benefit nobody quantified; long process redesign |
| User desirability | Clear users; removes a daily pain; little resistance | Unclear who benefits; threatens roles or habits |
| Technical feasibility | Risks known and mitigated; wrong actions reversible or contained; needs reasoning over variable input | Unknown risks; irreversible actions (payments, commitments); fixed steps that a workflow does cheaper |

ROI, four parts, written before the pilot starts:
1. **Baseline:** measure the current process first. No baseline, no improvement claim.
2. **Total cost:** build plus run: consumption, integration, and the effort to govern and monitor it.
3. **Net value:** separate money saved from time freed. Freed time is only value if it is used.
4. **Stop criteria:** a pilot without them never ends. Decide expand, improve or retire from the measured result.

## 2. Ownership (ITIL service owner; service configuration management)

- Every agent has one **accountable owner** and a **risk classification**, recorded in an inventory. The agent, its skills, prompts and decision tables are configuration items (for our work: listed in the repository's README or an `agents` list).
- The owner accepts the residual risk and approves the acceptance criteria.
- A personal helper that becomes something others depend on needs formal ownership before it is relied on.

## 3. Development standards

| Area | Standard |
|---|---|
| Knowledge access | Only what existing data rules allow. New kinds of access need approval. |
| Action permissions | Routine actions run within approved permissions. Consequential actions need restrictions or human approval, by impact. Grant what the agent's job needs, not what the platform allows. |
| Model selection | Any model that meets policy (provider, data location) may be used; no per-model approval. Pick the cheapest model that passes the eval set. |
| Memory | Keep only what the task needs, no longer than the business need or retention rule. Persist long-running state externally, scoped to the minimum. |
| Runtime safeguards | Threat model against the OWASP Top 10 for LLM Applications. A baseline that stays on (prompt-injection defence, OWASP LLM01, content checks at input, tool call, tool response and output). Stronger guards where input is untrusted or actions are consequential. Exceptions need written justification and a compensating control. |
| Frameworks and protocols | A short preferred list (MCP for tools, Agent Skills for instructions). Use A2A or other protocols only when interoperability is actually needed. |

## 4. Orchestration rules

From the Azure Architecture Center orchestration guide.

- **Complexity ladder:** direct model call, then single agent with tools, then multi-agent. Single agent with tools is the usual default. Go multi-agent only for a security or compliance boundary, several owning teams, known growth, or a single-agent test that failed.
- **Name the pattern per stage:** Sequential, Concurrent, Group chat (maker-checker is a form of it), Handoff, Magentic. Different stages may use different patterns.
- **Prefer deterministic routing** when agents are defined in code.
- **Caps:** every loop (tool calls, maker-checker rounds, handoffs) has an iteration limit and a defined fallback (escalate to a human, or return the best result with a warning).
- **Validate before passing on:** check each agent's output before the next agent uses it; retry, ask, or halt. Surface errors; never hide them.
- **Context:** pass only what the next agent needs. Compact (summarize or prune) between agents and watch accumulated size.
- **Reliability:** timeouts, retries, circuit breakers on agent dependencies, graceful degradation, checkpoints to resume, no shared single point of failure (for example one rate-limited model endpoint for parallel agents).
- **Security:** least privilege per agent, authenticated links between agents, audit trail, and security trimming so no agent returns data the user may not see.

## 5. Testing and evaluation

- **Evaluation** (does it achieve its purpose): every production agent has acceptance thresholds approved by its owner. Action-taking agents also prove they pick the right action and respect approval boundaries.
- **Testing** (does it behave under expected and unexpected conditions): baseline scenario tests for all; adversarial and misuse testing (red teaming) for agents that touch sensitive data or take consequential actions.
- Score model output with rubrics or a model judge, not exact match. Test each agent alone and the whole workflow together.

## 6. Release and change (ITIL change enablement, release management, deployment management)

- Releases are controlled and repeatable, through the normal release process.
- Classify agent changes the ITIL way: pre-approved, low-risk changes are **standard changes**; anything that widens permissions or changes policy is a **normal change** with a change authority; urgent containment is an **emergency change**.
- **Re-evaluate before release** when a change can alter behaviour: model replacement, instruction or skill change, expanded permissions. Effort proportional to impact.
- Keep enough version history to see what changed and restore the last approved configuration.
- **Retirement:** triggered by lost ownership, unacceptable risk, or value below cost. Disable execution, revoke permissions, apply retention to stored data, and have the owner confirm it is done.

## 7. Monitoring (ITIL monitoring and event management)

- Telemetry depth scales with risk. Minimum: usage and failures. Consequential actions: enough records to investigate and assign accountability.
- Monitor quality, not just uptime: a healthy-looking agent can give wrong answers or take wrong actions. Track latency, token use and rate-limit (429) errors per agent.

## 8. Incident response (ITIL incident management and problem management)

Extend normal incident management. Priority is impact times urgency, as usual; for agents, impact is the consequence of the agent's actions, not service availability. Recurring agent incidents go to problem management.

- **Classify:** wrong actions and unauthorized access are incidents; routine quality misses go through normal support.
- **Suspend:** define in advance the conditions that stop an agent or cut its permissions, and who can pull that switch. High-impact failures may justify automatic containment.
- **Recover:** name who approves restoring the agent, and require evidence that the cause is fixed.

## 9. Cost (ITIL service financial management; FinOps)

- Spending thresholds by criticality: tight limits for experiments, higher limits with escalation for critical agents.
- Report cost per agent against budget.
- Measure **cost per successful task**, not cost per call. Optimize without dropping below the acceptance criteria.
- Rising cost or falling success rate triggers a review; agents that no longer justify their cost are optimized or retired.

## 10. Azure landing zones

For agents hosted in Azure: they follow the existing landing zone. No separate management groups. Agent resources live in workload landing zone subscriptions; AI-specific rules go into Azure Policy at the platform level. Shared agent infrastructure can serve several workloads without becoming a platform resource.

## Sources

- CAF, AI agent adoption strategy (decision tree): https://learn.microsoft.com/azure/cloud-adoption-framework/ai-agents/executive-strategy
- CAF, Organizational readiness for AI agents: https://learn.microsoft.com/azure/cloud-adoption-framework/ai-agents/organizational-readiness
- CAF, Architecture and governance for AI agents: https://learn.microsoft.com/azure/cloud-adoption-framework/ai-agents/architecture-governance
- CAF, Operational standards for AI agents: https://learn.microsoft.com/azure/cloud-adoption-framework/ai-agents/operational-standards
- Azure Architecture Center, AI agent orchestration patterns: https://learn.microsoft.com/azure/architecture/ai-ml/guide/ai-agent-design-patterns
