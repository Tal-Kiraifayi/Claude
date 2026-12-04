# Microsoft guidance: heuristics for AI use and governance

The heuristics we take from Microsoft's published guidance on AI agents, MLOps and GenAIOps, each with its source and where it lands in our standards. All sources were read in full on 2026-12-04 unless marked otherwise. Paraphrased, not quoted.

Status labels: **Adopted** means it is already in a standard; **Noted** means it informs judgement but is not a rule yet.

## The headline: extend what exists

Microsoft's agent guidance repeatedly tells organizations to **extend existing frameworks rather than build separate systems for AI**: existing landing zones, governance, security, incident management, release processes, financial management and responsible AI policies. Agents are a new kind of workload, not a new kind of organization.

That is the same position as the owner's commentary (see `owner-commentary.md`) and the reason for our comply-or-explain rule. Microsoft arrives at it from governance; we arrive at it from design patterns and ITIL. Both reject reinventing the wheel for AI.

## 1. Whether to build an agent at all

Source: CAF, [AI agent adoption strategy](https://learn.microsoft.com/azure/cloud-adoption-framework/ai-agents/executive-strategy) (decision tree) and [Organizational readiness](https://learn.microsoft.com/azure/cloud-adoption-framework/ai-agents/organizational-readiness).

| Heuristic | Lands in | Status |
|---|---|---|
| Not every problem needs an agent. Fixed steps go to code or workflow automation; answers from known content go to retrieval; agents are for reasoning over variable input and choosing actions. | SOP section 4, steps 1 to 4 | Adopted |
| Use a prebuilt agent when it meets the need; build only when it doesn't. | SOP section 4, step 3 | Adopted |
| Start multi-agent only for a security or compliance boundary, several owning teams, or known growth. Otherwise run a single-agent test first. | SOP section 4, step 5 | Adopted |
| Agents fail more often from unclear ownership than from technical problems. | Lifecycle section 2 | Adopted |
| The business function that relies on an agent owns its outcomes and accepts its residual risk. | Lifecycle section 2 | Adopted |
| Prioritize by business impact, user desirability and technical feasibility. Feasibility depends heavily on what happens when the agent acts wrongly: reversible or contained is strong; payments and commitments are weak. | Lifecycle section 1 | Adopted |
| A weak candidate follows fixed, predictable steps; conventional automation does that at lower cost and risk. | SOP section 4 | Adopted |
| ROI needs a baseline measured before the agent, total cost including governance and monitoring, net value that separates money saved from time freed, and decisions to expand, improve or retire. Pilots without stop criteria rarely end. | Lifecycle section 1 | Adopted |
| An employee-built agent that becomes business-critical needs formal ownership. | Lifecycle section 2 | Adopted |

## 2. Architecture and governance

Source: CAF, [Architecture and governance for AI agents](https://learn.microsoft.com/azure/cloud-adoption-framework/ai-agents/architecture-governance).

| Heuristic | Lands in | Status |
|---|---|---|
| Agents hosted in Azure follow the existing landing zone. No separate management groups; agent resources live in workload subscriptions; AI-specific rules go into Azure Policy. | Lifecycle section 10 | Adopted |
| Governance is risk-based. Risk is set by the agent's autonomy and the impact of a wrong action. | Lifecycle, opening | Adopted |
| Central functions set mandatory boundaries; platform and workload teams manage agents within them. | Lifecycle section 2 | Noted |
| Centralized visibility does not mean central approval of every agent. Every agent is discoverable in an inventory with an owner and a risk class. | Lifecycle section 2 | Adopted |
| Agent permissions match the actions the agent is authorized to perform, not the maximum its platform allows. A ticket-summarizing agent needs read access, not write. | Lifecycle section 3; foundation S4 | Adopted |
| Agents acting for users respect delegated permissions; autonomous agents get only what their approved activities need. Review permissions periodically. | Lifecycle section 3 | Adopted |
| Extend threat detection to agent-specific threats such as prompt injection. | Lifecycle section 3 (OWASP LLM01) | Adopted |
| Sovereignty: check where agent data is stored and processed, including what goes to models. | Lifecycle section 3 (knowledge access) | Noted |

## 3. Operational standards

Source: CAF, [Operational standards for AI agents](https://learn.microsoft.com/azure/cloud-adoption-framework/ai-agents/operational-standards).

| Heuristic | Lands in | Status |
|---|---|---|
| Standards that restrict too much push builders to unapproved tools; standards that restrict too little leave risk unmanaged. Decide which capabilities need central restriction and leave the rest to teams. | SOP section 2 (comply or explain keeps the balance explicit) | Adopted |
| Allow any model that meets policy, with no per-model approval; prohibit only models that fail known requirements. | Lifecycle section 3 | Adopted |
| Agent memory lasts no longer than the business need or the retention rule. | Lifecycle section 3 | Adopted |
| Keep a baseline of runtime safeguards on; require stronger ones for untrusted input or consequential actions; exceptions need a justification and a compensating control. | Lifecycle section 3 | Adopted |
| Standardize on a short list of frameworks and protocols; require interoperability protocols only where interoperability is actually needed. | Lifecycle section 3 | Adopted |
| An agent can run successfully and still produce wrong results or take wrong actions. Evaluation (does it achieve its purpose) and testing (does it behave under expected and unexpected conditions) are both required. | Lifecycle section 5 | Adopted |
| Every production agent has acceptance thresholds approved by its business owner. | Lifecycle section 5 | Adopted |
| Model replacements, instruction changes and expanded permissions trigger re-evaluation, in proportion to impact. | Lifecycle section 6 | Adopted |
| Retirement disables execution, revokes permissions and applies retention, and the owner confirms it. | Lifecycle section 6 | Adopted |
| Telemetry depth scales with risk; quality monitoring catches wrong answers from agents that look healthy. | Lifecycle section 7 | Adopted |
| A healthy agent can still take harmful actions, so incident severity follows the consequence of the action, not availability. Define who can suspend an agent and who approves restoring it. | Lifecycle section 8 | Adopted |
| Measure cost per successful task. Experimental agents get tight spending limits; rising cost or falling success triggers review. | Lifecycle section 9; SOP section 9 | Adopted |

## 4. Orchestration

Source: Azure Architecture Center, [AI agent orchestration patterns](https://learn.microsoft.com/azure/architecture/ai-ml/guide/ai-agent-design-patterns).

| Heuristic | Lands in | Status |
|---|---|---|
| Use the lowest level of complexity that reliably works: direct model call, then single agent with tools, then multi-agent. If prompt engineering solves it, you don't need an agent. | SOP section 4 | Adopted |
| A single agent with tools is often the right default. | SOP section 4 | Adopted |
| Assign each agent a model that matches the complexity of its task; classification, extraction and formatting often run well on smaller models. | SOP principle 4 (orchestrator and workers) | Adopted |
| Don't use a non-deterministic pattern for an inherently deterministic workflow, or the reverse. | SOP section 5 (tier 0 and 1 before models) | Adopted |
| Don't add agents that bring no real specialization. | SOP section 11 | Adopted |
| Different stages can use different patterns; don't force one workflow into one pattern. | Lifecycle section 4 | Adopted |
| Every loop (tool calls, maker-checker rounds, handoffs) has an iteration cap and a defined fallback. | Lifecycle section 4 | Adopted |
| Validate each agent's output before the next agent uses it; surface errors, never hide them. | Lifecycle section 4; foundation C7 | Adopted |
| Pass only the context the next agent needs; compact between agents; persist long-running state outside the model, scoped to the minimum. | Lifecycle sections 3 and 4 | Adopted |
| Treat orchestrations as distributed systems: timeouts, retries, circuit breakers, graceful degradation, checkpoints, no shared single point of failure. | Lifecycle section 4 | Adopted |
| Don't share mutable state between concurrent agents. | Foundation C13 | Adopted |
| Score non-deterministic output with rubrics or a model judge, not exact match; test each agent alone and the workflow together. | Lifecycle section 5; foundation C9 | Adopted |
| Agent orchestration patterns extend the cloud design patterns rather than replace them. | SOP section 3 register | Adopted |

## 5. MLOps and GenAIOps maturity

Sources: Azure Architecture Center, [MLOps maturity model](https://learn.microsoft.com/azure/architecture/ai-ml/guide/mlops-maturity-model) and [GenAIOps for organizations with MLOps investments](https://learn.microsoft.com/azure/architecture/ai-ml/guide/genaiops-for-mlops); Azure Machine Learning, [GenAIOps maturity levels](https://learn.microsoft.com/azure/machine-learning/prompt-flow/concept-llmops-maturity) (search result only).

| Heuristic | Lands in | Status |
|---|---|---|
| Build capability gradually rather than facing the full complexity of a mature setup up front. Organizations show traits of more than one level at once. | SOP section 8 | Adopted |
| As maturity rises, incidents and errors are more likely to lead to improvements. | SOP section 6 (shift-left) | Adopted |
| GenAIOps complements MLOps rather than replacing it: don't start over. | SOP section 8 | Adopted |
| In generative AI the prompt and the orchestrator are part of what you govern, not just the model. | SOP principle 2; foundation A4 | Adopted |
| Define workload-specific GenAIOps maturity levels, assess them separately from MLOps, with measurable entry and exit criteria covering prompt versioning, evaluation, deployment, monitoring, content safety and token management. | SOP section 8 | Adopted |
| Evaluating prompt and retrieval work needs people trained to evaluate experiments scientifically; involve subject-matter experts early. | Lifecycle section 5 | Noted |
| Put a gateway in front of models for load balancing, authentication, monitoring and progressive rollout. | Patterns: Proxy | Noted |
| Microsoft's GenAIOps maturity guidance is built on Prompt flow, which retires on 2027-04-20; Microsoft points to Agent Framework instead. | SOP section 8 | Adopted |

## Where we deliberately differ

| Microsoft position | Ours | Why |
|---|---|---|
| MLOps level 4: model promotion can be policy-based and automatic | Rule promotion is never fully automatic | Rules are policy; policy changes are ITIL normal changes needing a change authority. See ADR 0004. |
