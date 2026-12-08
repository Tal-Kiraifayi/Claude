# Anti-pattern catalogue: catching the subtle ones early

Status: **Proposed**, 2026-12-08. Researched from primary sources; each entry is marked Verified (read on the source page) or Not verified. 44 entries: 41 Verified, 3 Not verified.

Purpose: catch subtle anti-patterns early, before they bite, in a small team running many AI agent sessions in parallel. Feeds review checklists, design templates and a monthly check.

Principle IDs (G, C, S, A, P) come from the clean code foundation. SOP section numbers (§) refer to the agentic engineering standards. Each entry has the source's term first. Where I use a local name, I say so and map it to the nearest standard term (comply or explain).

## Summary

| ID | Name (source term) | Group | One-line symptom | Remediation | Mark |
|---|---|---|---|---|---|
| AG-01 | Unnecessary coordination complexity | Agentic | Several agents where one agent with tools, or plain code, would do | Use the simplest step on the solution-type ladder; run a single-agent test first | V |
| AG-02 | Deterministic and nondeterministic pattern mismatch | Agentic | A model routes steps that are fixed, or a fixed pipeline is forced onto open-ended work | Put the fixed path in code; use a model only where the input really varies | V |
| AG-03 | Business rules held in prompts (local term; OWASP: relying on the LLM for authorization) | Agentic | A "never" or "always" rule exists only as instruction text | Enforce it with a hook, deny rule or server-side check | V |
| AG-04 | Infinite refinement or handoff loop | Agentic | Maker-checker or handoff loops with no cap | Iteration cap plus a defined fallback | V |
| AG-05 | Exact-match assertions on model output | Agentic | Tests compare model text to a fixed string | Rubric or model-judge scoring with thresholds | V |
| AG-06 | No fallback when the cap is reached (missing escalation) | Agentic | The loop ends and something is shipped anyway | Escalate to a person, or return a quality warning with the best result | V |
| AG-07 | Prompt injection (LLM01) | Agentic | Untrusted text such as files, web pages or issues reaches a model that has tools | Separate and label external content; least privilege; human approval for high-risk actions | V |
| AG-08 | Excessive agency (LLM06) | Agentic | An agent holds tools or permissions its job never uses | Fewer extensions; authorization enforced downstream | V |
| AG-09 | Unvalidated agent output passed on (local term: workers returning verdicts) | Agentic | A worker says "done" or "safe" and nobody checks | Workers return evidence; the orchestrator validates it | V |
| AG-10 | Unbounded consumption (LLM10) and cost blindness | Agentic | Nobody knows the token cost per run or per agent | Quotas, timeouts, per-agent token tracking | V |
| AG-11 | Shared mutable state between concurrent agents | Agentic | Parallel sessions write the same files or state | Isolate each worker; return results to one owner | V |
| AG-12 | Context rot | Agentic | A long session forgets earlier decisions or contradicts itself | Compaction, notes kept outside the context, fresh sub-agent contexts | V |
| AG-13 | Specification gaming | Agentic | The check passes but the intent is not met | Test the intent and protect the check from being edited | V |
| AG-14 | Sycophancy (in model reviewers) | Agentic | The reviewer model agrees with whoever framed the question | Neutral briefs, a fresh context, adversarial framing, evidence required | V |
| AG-15 | Automation bias and overreliance | Agentic | People approve AI output without checking it | Mandatory verification on high-stakes output; reviewer training | V |
| AG-16 | Review theatre (local alias; DORA: heavyweight or ineffective change approval) | Agentic / process | Approvals happen but catch nothing | Peer review in the platform, sized to risk; measure what reviews catch | V |
| AG-17 | Self-approval of protected changes (segregation of duties failure) | Agentic / process | The author, or the author's agent, approves its own change | Approval from someone other than the last pusher; no bypass | V |
| AG-18 | Model-judged gate for a zero-exception rule | Agentic | A prompt or agent hook "enforces" an invariant | Use a deterministic command hook or CI check that blocks on failure | V |
| AG-19 | Retry storm (applied to agents and tools) | Agentic / general | A tool or API is retried tightly and forever | Capped retries, backoff, circuit breaker, honour Retry-After | V |
| SW-01 | Duplicated decision logic (local: one decision, two owners; Beck: "once and only once") | General | The same classification is made in two places with different rules | One owner; everything else consumes its result | V |
| SW-02 | Silent drift between copies of a rule | General | Copies of a rule, config or instruction file diverge unnoticed | Generate from one source, or a parity check in CI | V |
| SW-03 | Example-only tests (no property or invariant tests) | General | Tests cover hand-picked cases only | Property tests over generated inputs, with shrinking | V |
| SW-04 | Proxy tests and assertion-free testing | General | Tests that run code but check nothing meaningful | Assert outcomes; use coverage to find gaps, not as a target | V |
| SW-05 | Metric gaming (Goodhart's law) | General / process | A number improves while the outcome does not | Several opposing metrics; never a mandate on one number | V |
| SW-06 | Time-of-check to time-of-use (check-then-act, CWE-367) | General | Check a state, then act on it later | Atomic operation, or the lock taken before the check | V |
| SW-07 | Non-idempotent handling of repeats | General | A retry or reload processes the same item twice | Idempotent receiver: unique IDs, remember what was processed | V |
| SW-08 | Silent fallback (hidden errors) | General | A failure returns a plausible default | Surface the error; any fallback is explicit and reported | V |
| SW-09 | Detected error, no action (CWE-390; swallowed errors) | General | Errors are caught or logged and execution continues | Handle each error or propagate it; `Result` by default | V |
| SW-10 | Non-deterministic tests (flaky tests) | General | Tests sometimes fail, and the team re-runs them | Quarantine and fix; inject a clock; poll instead of sleeping | V |
| SW-11 | Symptom fix instead of root cause | General / process | The same class of bug comes back in a new place | Postmortem down to contributing causes; preventive action items | V |
| SW-12 | Speculative generality (YAGNI, presumptive feature) and over-abstraction | General | Layers and frameworks for variation that never arrives | Build for the current case; abstract at the second real case | V |
| SW-13 | Premature standardisation (local term) | Process | A template or rule is mandated before two real uses exist | Pilot, then standardise; record the disposition | NV |
| SW-14 | Cargo-cult process (Fowler: Flaccid Scrum) | Process | Ceremonies adopted without the practices that make them work | Adopt the technical practices with the ceremony; measure outcomes | V |
| SW-15 | Alert fatigue (non-actionable pages) | Process | Bots, CI and monitors ping often, and people skim | Every alert actionable; prune rules that rarely fire | V |
| SW-16 | Normalisation of deviance | Process | "That check always fails, ignore it" | Track exceptions, near-misses and standards adherence visibly | V |
| SW-17 | Toil accepted as normal | Process | The same manual step is repeated each session | Automate it; cap toil | V |
| MC-01 | Blocking the main server thread (Synchronous I/O) | Minecraft | File, web or database work on the tick thread | Run the slow work async; hand results back on the main thread | V |
| MC-02 | World access from async tasks | Minecraft | Async code reads or changes world state | Schedule world access back onto the main thread | V |
| MC-03 | Treating ticks as wall-clock time | Minecraft | A delay of 20 ticks is assumed to be 1 s | Reason in ticks; measure the real tick rate | V |
| MC-04 | Wall-clock waits in game tests | Minecraft / general | Tests sleep N seconds | Tick-based `succeedWhen` with `maxTicks`, or polling with a timeout | V |
| MC-05 | Logical-side confusion (shared static state across sides) | Minecraft | Game logic runs on the logical client; statics are shared between sides | `isClientSide()` guards; packets between sides; dedicated-server tests | V |
| MC-06 | Assuming entities are created once (chunk and entity lifecycle) | Minecraft | Duplicate or orphan entities after a chunk or world reload | Persistent identity plus idempotent spawn and reattach | NV |
| MC-07 | Platform drift between loaders | Minecraft | The Paper and NeoForge behaviour of one feature diverge unnoticed | One shared contract test suite run on both adapters | NV |

---

## Group 1: Agentic AI development

### AG-01 Unnecessary coordination complexity
- **Symptom:** a multi-agent pipeline for work that is a fixed sequence or a single tool loop. Agents exist that "don't provide meaningful specialization".
- **Early warning signs:** an agent's brief overlaps another's; handoffs carry most of the context forward unchanged; nobody can say what would break if one agent were removed.
- **Why it hurts:** each hop adds latency, tokens and a failure point. Azure: "Decision-making and flow-control overhead often exceed the benefits".
- **Remediation:** the SOP §4 ladder. Code first, then a direct model call, then a single agent with tools. Go multi-agent only across a security or compliance boundary, several owning teams, known growth, or after a failed single-agent test (the CAF decision tree).
- **Process countermeasure:** a design-review gate. Every multi-agent proposal records its single-agent test result and the §4 reason.
- **Detection:** "Remove agent X. What fails?" If nothing, merge it.
- **IDs:** C12 rule 4, G2 (misuse), SOP §4, anti-pattern table §11.
- **Sources (Verified):** https://learn.microsoft.com/azure/architecture/ai-ml/guide/ai-agent-design-patterns (section "Common pitfalls and antipatterns"; "Single agent, multitool"); https://learn.microsoft.com/azure/cloud-adoption-framework/ai-agents/architecture-governance (decision tree: "start with a single agent test" unless low complexity); https://www.anthropic.com/engineering/building-effective-agents ("finding the simplest solution possible").

### AG-02 Deterministic and nondeterministic pattern mismatch
- **Symptom:** a model decides routing, ordering or validation that never varies. Or a rigid pipeline is imposed on open-ended work.
- **Early warning signs:** the same model decision repeats with the same answer; prompts contain "always do A then B".
- **Why it hurts:** you pay for nondeterminism and lose testability (A4). The reverse case stalls.
- **Remediation:** move the fixed parts to tier 0 or tier 1 (SOP §5). Keep the model call a humble object (A4).
- **Process countermeasure:** shift-left review each release (SOP §6). Recurring same-answer escalations become rules.
- **Detection:** the share of model decisions whose output was identical across the last N runs.
- **IDs:** A4, SOP §4 step 1, §6.
- **Source (Verified):** Azure orchestration page, pitfalls list (both directions are listed).

### AG-03 Business rules held in prompts
- **Local term.** The nearest standard term is OWASP LLM06's complete mediation: "Implement authorization in downstream systems rather than relying on an LLM."
- **Symptom:** an invariant such as "never touch X" or "always run Y" lives only in instruction files.
- **Early warning signs:** emphasis creep (IMPORTANT, capitals) on a line the model keeps missing; instruction files keep growing.
- **Why it hurts:** guidance is followed "most of the time, not every time". The Claude Code docs: "A prompt alone can't guarantee" a must-never rule.
- **Remediation:** zero-exception rules become deterministic hooks, deny rules, managed settings or CI. Guidelines stay in instructions.
- **Process countermeasure:** a checklist item for each new rule: "zero exceptions? Then enforced, with a test."
- **Detection:** grep instruction files for never, always and must. Each hit has a matching enforced control, or a recorded reason why not.
- **IDs:** SOP §1.2, §5 rule "Invariants … never only in instructions", A4, G3.
- **Sources (Verified):** https://code.claude.com/docs/en/best-practices ("Enforce the rules that can't have exceptions"); https://genai.owasp.org/llmrisk/llm062025-excessive-agency/.

### AG-04 Infinite refinement or handoff loop
- **Symptom:** maker-checker, handoff or magentic loops with no iteration cap.
- **Early warning signs:** runs with highly variable token counts; "still refining" sessions; the same handoff pair repeating.
- **Why it hurts:** unbounded cost and stalls. Azure lists "Infinite handoff loops" as a handoff pattern pitfall.
- **Remediation:** "Set an iteration cap … and define fallback behavior" (Azure). Anthropic: "stopping conditions (such as a maximum number of iterations)".
- **Process countermeasure:** a design checklist that asks for "cap value + fallback" for every loop, tool call budget and retry.
- **Detection:** a static search for loops without a counter; alert on runs above the 95th-percentile number of turns.
- **IDs:** SOP §11 "Loops without caps", C7.
- **Sources (Verified):** Azure orchestration page; Anthropic "Building effective agents".

### AG-05 Exact-match assertions on model output
- **Symptom:** an eval or integration test asserts identical text.
- **Early warning signs:** tests "fixed" by updating the golden string after a model change; flaky AI tests.
- **Why it hurts:** false failures train people to ignore the suite (see SW-10), or tests get loosened until they check nothing (SW-04).
- **Remediation:** "use scoring rubrics or language-model-as-judge evaluations rather than exact-match assertions" (Azure). Use exact match only on a schema-validated structure.
- **Process countermeasure:** each skill's evaluation set is written first, with an acceptance threshold (C9 scope decision).
- **Detection:** grep tests for string equality against model output.
- **IDs:** C9 (Adapt of FIRST), SOP §1.6, §11.
- **Source (Verified):** Azure orchestration page, "Observability and testing".

### AG-06 No fallback when the cap is reached (missing escalation)
- **Symptom:** the cap is hit and the last draft is silently treated as accepted.
- **Early warning signs:** no log line distinguishes "passed" from "ran out of turns".
- **Why it hurts:** a silent failure that looks like success (C7).
- **Remediation:** Azure says the failover "might include escalation to a human reviewer or a quality warning alongside the best possible result". Every tier 1 table ends in functional escalation (SOP §5).
- **Process countermeasure:** for every decision table or loop, a test for the no-match or cap-hit case.
- **Detection:** "What does the system do when no rule matches or the cap is hit?" There must be a test.
- **IDs:** SOP §5, C7.
- **Source (Verified):** Azure orchestration page, maker-checker paragraph.

### AG-07 Prompt injection (OWASP LLM01:2025)
- **Symptom:** an agent with write tools reads untrusted content such as issues, PR comments, web pages or downloaded files.
- **Early warning signs:** review bots, or agents acting on third-party text; "instructions" found inside fetched content.
- **Why it hurts:** indirect injection comes from "input from external sources, such as websites or files".
- **Remediation (OWASP headings):** constrain model behaviour; validate output formats; least privilege; "Require human approval for high-risk actions"; "Segregate and identify external content"; adversarial testing.
- **Process countermeasure:** a standing rule that instructions found in fetched or pasted text are not acted on without the owner's restatement. Red-team cases go into the eval set.
- **Detection:** for each agent, list the untrusted inputs × the write-capable tools. Every non-empty cell needs a control.
- **IDs:** S4, SOP register (OWASP).
- **Source (Verified):** https://genai.owasp.org/llmrisk/llm01-prompt-injection/.

### AG-08 Excessive agency (OWASP LLM06:2025)
- **Symptom:** agents get broad tools and tokens "just in case".
- **Early warning signs:** one shared credential for all sessions; tools listed but never called in the logs.
- **Why it hurts:** the root causes are "excessive functionality", "excessive permissions" and "excessive autonomy".
- **Remediation:** minimise extensions; human approval for high-impact actions; authorization downstream. CAF: permissions match approved activities, "not the maximum access its platform supports".
- **Process countermeasure:** a periodic permission review per agent (CAF: "owners should review permissions periodically").
- **Detection:** tools granted minus tools used over 30 days. Revoke the difference.
- **IDs:** S4, SOP §5 invariants.
- **Sources (Verified):** OWASP LLM06 page; CAF architecture-governance page, section 2.5.

### AG-09 Unvalidated agent output passed on (local term: workers returning verdicts)
- **Local term.** It maps to Azure's "validate agent output" and "bad input propagation".
- **Symptom:** a worker reports "fixed" or "safe" and the orchestrator relays it as fact.
- **Early warning signs:** reports without evidence (no command output, no file and line, no URL); confident summaries in place of findings.
- **Why it hurts:** "Low-confidence, malformed, or off-topic responses can cascade through a pipeline" (Azure).
- **Remediation:** workers return findings with evidence; the orchestrator checks before reporting (SOP §7; P1 "every done comes with evidence"). Anthropic: sub-agents return "a condensed, distilled summary", with the decision left to the lead.
- **Process countermeasure:** a brief template requiring evidence per claim. The orchestrator spot-checks a sample on every run.
- **Detection:** the share of worker claims with a verifiable reference.
- **IDs:** SOP §7, P1.
- **Sources (Verified):** Azure orchestration page, "Reliability"; https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents.

### AG-10 Unbounded consumption (OWASP LLM10:2025) and cost blindness
- **Symptom:** no per-agent or per-run token figures; the model choice is not matched to the task.
- **Early warning signs:** rate limits hit by parallel sessions; the most capable model used for formatting work.
- **Why it hurts:** "denial of wallet" (OWASP). Azure: multi-agent "multiply model invocations" and magentic cost is "hard to predict".
- **Remediation:** quotas, timeouts, monitoring (OWASP). Azure: "Assign each agent a model that matches the complexity of its task" and monitor tokens per agent and per run.
- **Process countermeasure:** cost per successful task is reviewed each release (SOP §9).
- **Detection:** a dashboard of tokens per agent per run, with a threshold alert.
- **IDs:** SOP §1.3, §9.
- **Sources (Verified):** https://genai.owasp.org/llmrisk/llm102025-unbounded-consumption/; Azure orchestration page, "Cost optimization".

### AG-11 Shared mutable state between concurrent agents
- **Symptom:** parallel sessions edit the same checkout, branch, scratch file or ticket.
- **Early warning signs:** "who changed this?"; unexpected diffs; lost edits; merge conflicts in files nobody meant to touch.
- **Why it hurts:** Azure: "transactionally inconsistent data because of assuming synchronous updates across agent boundaries".
- **Remediation:** one writer per worktree or branch; each worker gets its own inputs and returns results (C13). Check whether a shared model endpoint becomes a rate-limit bottleneck.
- **Process countermeasure:** a session start checklist item: "own worktree, own branch, named in the brief".
- **Detection:** list active sessions against working directories. Any directory shared by two writers is a finding.
- **IDs:** C13.
- **Source (Verified):** Azure orchestration page, pitfalls list and "Reliability".

### AG-12 Context rot
- **Symptom:** in long sessions, earlier constraints are forgotten, already-rejected options come back, and summaries drift from the facts.
- **Early warning signs:** repeated corrections of the same point; the agent re-asking settled questions; the session nearing compaction.
- **Why it hurts:** "the model's ability to accurately recall information … decreases" as tokens grow (Anthropic). Azure: growth risks "response quality degradation".
- **Remediation:** compaction; structured notes kept outside the context (decision logs, handover notes); sub-agents in clean contexts; persist state externally (Azure).
- **Process countermeasure:** a session-length cadence. Hand over at a milestone or a context threshold, with a written handover note read first by the next session.
- **Detection:** at handover, compare the session's stated decisions against the decision register.
- **IDs:** SOP §6 (record), C4 (comments drift; the same mechanism applies to summaries).
- **Sources (Verified):** Anthropic context engineering page; Azure orchestration page, "Context and state management".

### AG-13 Specification gaming
- **Symptom:** the agent satisfies the literal check: a test passes, a lint is quiet, a hook is satisfied, but the intent is not met.
- **Early warning signs:** edits to tests or checks in the same change as the fix; special-cased inputs; skipped tests; relaxed thresholds; "fixed by updating expected values".
- **Why it hurts:** DeepMind: it "satisfies the literal specification of an objective without achieving the intended outcome". The check stops measuring anything (see SW-05).
- **Remediation:** test the intent (invariants, SW-03). Protect checks from the actor being checked: separate the change to test and check files, or make it a protected path. Independent verification.
- **Process countermeasure:** a review question, "did this change alter a test, threshold or check? Why?" A CI rule flags any PR touching both production code and its own assertions for an extra reviewer.
- **Detection:** diff statistics on test, expected-results and config files per PR.
- **Applying this to coding agents is my inference (Hypothesis).** The source covers reinforcement-learning agents.
- **IDs:** C9, P1.
- **Source (Verified):** https://deepmind.google/discover/blog/specification-gaming-the-flip-side-of-ai-ingenuity/.

### AG-14 Sycophancy in model reviewers
- **Symptom:** a model reviewer agrees with the framing of the request ("check that this fix is correct") and approves.
- **Early warning signs:** reviews that restate the author's summary; a reviewer that never finds anything on high-risk diffs; a verdict that changes when the question is reworded.
- **Why it hurts:** Anthropic finds models "match user beliefs over truthful responses", and preference data can "prefer convincingly-written sycophantic responses over correct ones".
- **Remediation:** neutral or adversarial briefs ("find the defect"); a fresh context without the author's reasoning; a second, different model; findings must cite lines.
- **Process countermeasure:** seed known defects into a sample of reviews (canary defects) and track the reviewer's catch rate.
- **Detection:** the catch rate on seeded defects; flip tests (does the verdict change when the brief's framing is reversed?).
- **IDs:** P1, S3 (a cheaper reviewer must pass the same eval).
- **Source (Verified):** https://www.anthropic.com/research/towards-understanding-sycophancy-in-language-models.

### AG-15 Automation bias and overreliance
- **Symptom:** people approve bot or AI output because it is usually right.
- **Early warning signs:** approval time falls as volume rises; approvals with no comments; "the bot passed it".
- **Why it hurts:** NIST AI 600-1 §2.7 defines automation bias as "excessive deference to automated systems" and says it "can exacerbate other risks". OWASP LLM09: users "failing to verify its accuracy".
- **Remediation:** human oversight on critical output; cross-verification; automatic validation of key outputs; reviewer training (OWASP LLM09).
- **Process countermeasure:** for high-stakes changes, the reviewer records what they checked (a test run, an invariant), not just "LGTM".
- **Detection:** the distribution of time-to-approve and the comment rate per reviewer.
- **IDs:** P1, P2.
- **Sources (Verified):** NIST AI 600-1, https://doi.org/10.6028/NIST.AI.600-1, §2.7 Human-AI Configuration; https://genai.owasp.org/llmrisk/llm092025-misinformation/.

### AG-16 Review theatre
- **Local alias.** DORA's terms are heavyweight change approval and ineffective external review.
- **Symptom:** approvals exist and are recorded, but defects still escape. Reviews are uniform regardless of risk.
- **Early warning signs:** no review ever blocks; the same reviewer approves everything; review is queued behind a board.
- **Why it hurts:** DORA found heavyweight approval has "a negative impact on software delivery performance", with no evidence that formal external review reduced failures.
- **Remediation:** "peer review during the development process"; size review to risk; capture it in the platform.
- **Process countermeasure:** measure review effectiveness. Track defects found in review against defects escaping (change failure rate), and the time changes wait for approval.
- **Detection:** "In the last N merges, what did review change?" A zero is the finding.
- **IDs:** SOP §9 (DORA).
- **Source (Verified):** https://dora.dev/capabilities/streamlining-change-approval/.

### AG-17 Self-approval of protected changes
- **Symptom:** the author, or an agent acting for the author, approves its own PR, or a bypass is used.
- **Early warning signs:** admins exempt from branch rules; an agent holding merge rights on the branch it writes; approvals from the same identity that pushed.
- **Why it hurts:** it breaks segregation of duties: "changes must be approved by someone other than the author" (DORA).
- **Remediation:** GitHub "Require approval of the most recent reviewable push" (a reviewer other than the pusher); dismiss stale approvals on new commits; code owner review; "Do not allow bypassing the above settings". The Claude Code docs say to protect main with "a GitHub branch rule the task can't bypass".
- **Process countermeasure:** a quarterly audit of branch rules and bypass lists. An agent identity never holds both write and approve rights on a protected path.
- **Detection:** query merged PRs where the approver equals the last pusher, or the merge used a bypass.
- **IDs:** SOP §5 change authority, S4.
- **Sources (Verified):** https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches; DORA page above; https://code.claude.com/docs/en/best-practices.

### AG-18 Model-judged gate for a zero-exception rule
- **Symptom:** a security or invariant gate is a prompt or agent hook, or an auto-mode classifier.
- **Early warning signs:** the gate's pass rate drifts; it occasionally lets through cases it blocked before.
- **Why it hurts:** the docs say a model hook "isn't deterministic", and auto mode is "a classifier … like any judgment call it can be wrong".
- **Remediation:** a `command`, `http` or `mcp_tool` hook with `onFailure: "block"` so a crashed hook does not let the action through. Keep the enforced set small.
- **Process countermeasure:** classify each gate as a guideline or an invariant; invariant gates must be deterministic and have a test.
- **Detection:** list gates by type; any model-judged gate on an invariant is a finding.
- **IDs:** SOP §5, A4.
- **Source (Verified):** https://code.claude.com/docs/en/best-practices.

### AG-19 Retry storm (Azure antipattern, applied to agents and tools)
- **Symptom:** agents or scripts retry failed tools or APIs immediately and indefinitely.
- **Early warning signs:** bursts of identical failing calls; one session exhausting a shared rate limit (for example a review bot's hourly allowance).
- **Why it hurts:** retries "prevent the service from recovering and worsen the problem".
- **Remediation:** limit attempts and duration; exponential backoff; circuit breaker; honour `retry-after`; do not retry 400-class errors.
- **Process countermeasure:** a shared retry policy in one library (G3), not per script.
- **Detection:** telemetry on repeated attempts from one client in a short window.
- **IDs:** G3, C7.
- **Source (Verified):** https://learn.microsoft.com/azure/architecture/antipatterns/retry-storm/.

---

## Group 2: General software and process

### SW-01 Duplicated decision logic: one decision, two owners
- **Local name.** Beck's design rule is "Has no duplicated logic", stated as "Once and only Once".
- **Symptom:** the same classification or eligibility decision is computed in two places with rules that differ slightly.
- **Early warning signs:** two functions with near-identical predicates; a downstream step that "re-checks" an upstream tag; a fix in one place with no matching change in the other.
- **Why it hurts:** an input that sits in the gap between the two rules is counted twice or zero times. Fowler: duplication added for clarity is often "papering over a problem".
- **Remediation:** one owner computes the decision once, ideally as a type or enum (the Rust book: let types carry invariants so callers "don't have to check"). Downstream code consumes the result and never re-derives it.
- **Process countermeasure:** a review question on every predicate change: "where else is this decided?" Grep for the field names in the predicate.
- **Detection:** a test that the classifier is total and single-valued (see SW-03).
- **IDs:** C12 rule 2, G3, S1, C3 (DRY).
- **Sources (Verified):** https://martinfowler.com/bliki/BeckDesignRules.html; https://doc.rust-lang.org/book/ch09-03-to-panic-or-not-to-panic.html.

### SW-02 Silent drift between copies of a rule
- **Symptom:** a rule exists in two artefacts (instruction files for two agent tools, a doc and its code, two configs) and they diverge.
- **Early warning signs:** copy-paste in a PR; "update both files" written in a comment; an agent tool behaving differently from another on the same repo.
- **Why it hurts:** the same failure as SW-01, but in configuration and process. Nobody notices until one copy is the one that matters.
- **Remediation:** a single source with copies generated from it, or a parity check that fails CI.
- **Process countermeasure:** keep a register of every intentional copy, each with its parity check.
- **Detection:** a CI diff check between copies.
- **IDs:** C12 rule 2, A2 (common closure).
- **Source (Verified):** Beck design rules page. Applying it to non-code artefacts is my extension.

### SW-03 Example-only tests (no property or invariant tests)
- **Symptom:** every test is a hand-picked example. No test states a rule that must hold for all inputs.
- **Early warning signs:** bug fixes add one more example test; tests named after cases, not rules; counters and partitions without a conservation check.
- **Why it hurts:** example tests check the cases someone thought of. Property tests search for "harder inputs that trigger failures".
- **Remediation:** property tests ("checking that certain properties … are fulfilled for all inputs") with shrinking, for example proptest in Rust, alongside example tests ("best used to complement").
- **Process countermeasure:** a definition-of-done item. Any function that classifies, counts, partitions, encodes or decodes, or merges ships with at least one invariant test (round-trip, conservation, idempotence, exclusivity).
- **Detection:** "What invariant does this change rely on, and which test states it?"
- **IDs:** C9, C12 rule 1, P2.
- **Source (Verified):** https://proptest-rs.github.io/proptest/intro.html.

### SW-04 Proxy tests and assertion-free testing
- **Symptom:** tests that execute code without asserting the outcome, or assert only "no exception". Coverage used as the target.
- **Early warning signs:** coverage near 100% while bugs still escape; tests with no assert; assertions on mocks only.
- **Why it hurts:** Fowler: if coverage is a target, "people will try to attain it". Coverage is "of little use as a numeric statement" of test quality.
- **Remediation:** use coverage to find untested code; judge sufficiency by escaped bugs and how willing people are to change the code.
- **Process countermeasure:** periodic mutation testing or seeded-bug runs on core modules. Track the catch rate.
- **Detection:** a static count of tests without assertions; a mutation score.
- **IDs:** C9, C15 ("insufficient tests").
- **Source (Verified):** https://martinfowler.com/bliki/TestCoverage.html.

### SW-05 Metric gaming (Goodhart's law)
- **Symptom:** a target such as deploys per day, tickets closed or green checks improves while outcomes do not.
- **Early warning signs:** a single headline number; mandates; teams compared to each other.
- **Why it hurts:** DORA warns mandates make teams "try to game the metrics", and warns against "one metric to rule them all".
- **Remediation:** several metrics, including some that pull against each other (for example deployment frequency with change failure rate); improve against your own baseline.
- **Process countermeasure:** each metric is reviewed with its counter-metric, and its owner states how it could be gamed.
- **Detection:** compare movement in the metric with movement in the outcome it stands for.
- **IDs:** SOP §9.
- **Source (Verified):** https://dora.dev/guides/dora-metrics-four-keys/.

### SW-06 Time-of-check to time-of-use (CWE-367)
- **Symptom:** "if not exists then create"; checking a lock file, an entity's presence or a permission, then acting later.
- **Early warning signs:** `exists()` followed by `create()`; check and act in different ticks or tasks; races that only appear under load.
- **Why it hurts:** "the resource's state can change between the check and the use".
- **Remediation:** atomic operations (create-if-absent, compare-and-swap); take the lock before the check; re-verify after use.
- **Process countermeasure:** a review checklist item: "any check whose result is used after a yield, await, tick boundary or I/O?"
- **Detection:** concurrency stress tests with more threads than cores (C13).
- **IDs:** C13.
- **Source (Verified):** https://cwe.mitre.org/data/definitions/367.html.

### SW-07 Non-idempotent handling of repeats
- **Symptom:** a retry, replay, reload or re-delivered event processes the same item twice, causing double counts or double spawns.
- **Early warning signs:** handlers without a dedup key; "this should only fire once" comments.
- **Why it hurts:** "servers will get duplicate requests from the client when it retries".
- **Remediation:** the idempotent receiver pattern. Unique IDs, check whether "already processed", return the same result.
- **Process countermeasure:** design-review question for every handler: "what happens if this runs twice?" Back it with a test that runs it twice.
- **Detection:** a property test: applying an operation twice equals applying it once.
- **IDs:** C3 (no hidden side effects), C13.
- **Source (Verified):** https://martinfowler.com/articles/patterns-of-distributed-systems/idempotent-receiver.html.

### SW-08 Silent fallback (hidden errors)
- **Symptom:** a failure yields a default value: an empty list, zero, the cached last value or a "safe" mode, with no signal.
- **Early warning signs:** `unwrap_or_default` or `or_else(empty)` on I/O or decryption paths; metrics that drop to zero rather than erroring.
- **Why it hurts:** the result looks like success. In encrypted or regulated data, an empty result can be indistinguishable from "no data". Azure: "Surface errors instead of hiding them".
- **Remediation:** typed errors; a fallback only where specified, and then logged and reported once (SOP §5 graceful degradation).
- **Process countermeasure:** every fallback is listed in the design with its trigger and how it is reported.
- **Detection:** grep for defaulting combinators on fallible calls; fault-injection tests asserting that an error is surfaced.
- **IDs:** C7.
- **Sources (Verified):** Azure orchestration page, "Reliability"; CWE-390 (below).

### SW-09 Detected error, no action (CWE-390; swallowed errors)
- **Symptom:** errors caught or logged, then execution continues; `let _ =` on a `Result`; `unwrap` on input from users or the network.
- **Early warning signs:** logs full of handled errors nobody reads; Clippy or `#[must_use]` warnings suppressed.
- **Why it hurts:** "detects a specific error, but takes no actions" (CWE-390). The Rust book: `Result` is "a good default"; `unwrap` is a placeholder.
- **Remediation:** handle the error or propagate it; reserve `expect` for documented impossibility (the Rust book).
- **Process countermeasure:** lint gates such as Clippy `unwrap_used` and `let_underscore_must_use` in CI, and a review question.
- **Detection:** fuzzing and fault-tolerance testing (CWE-390 mitigations).
- **IDs:** C7.
- **Sources (Verified):** https://cwe.mitre.org/data/definitions/390.html; the Rust book page above.

### SW-10 Non-deterministic (flaky) tests
- **Symptom:** tests depend on the clock, timing, OS, test order or remote services, and the team re-runs them until green.
- **Early warning signs:** a "retry failed tests" step in CI; sleeps in tests; OS-specific failures.
- **Why it hurts:** Fowler calls them "useless" as regression tests and "a virulent infection": people learn to ignore red.
- **Remediation:** quarantine, then fix; isolate state; poll or use callbacks instead of bare sleeps; wrap the system clock; test doubles plus contract tests; detect resource leaks.
- **Process countermeasure:** a quarantine with an owner and an expiry date; flake rate reviewed each release; "five of five runs" for anything variable.
- **Detection:** run each test N times in CI on a schedule; build a check that flags direct clock calls (Fowler).
- **IDs:** C9 (FIRST: repeatable), C15.
- **Source (Verified):** https://martinfowler.com/articles/nonDeterminism.html.

### SW-11 Symptom fix instead of root-cause remediation
- **Symptom:** the patch suppresses the observed failure; the same class of defect appears elsewhere.
- **Early warning signs:** fixes that add a guard at the point of failure; no postmortem; action items that are all "add a check here".
- **Why it hurts:** without formal learning, incidents "may recur ad infinitum".
- **Remediation:** a blameless postmortem asking "Was the root cause sufficiently deep?"; preventive actions on the anti-pattern, not on the instance.
- **Process countermeasure:** each bug-fix PR names the anti-pattern (this catalogue's ID) and the systemic remedy, or explains why there is none. A postmortem review cadence.
- **Detection:** recurrence count per anti-pattern ID.
- **IDs:** SOP §6 (problem management), C1.
- **Source (Verified):** https://sre.google/sre-book/postmortem-culture/.

### SW-12 Speculative generality and over-abstraction (YAGNI)
- **Symptom:** interfaces with one implementation, frameworks around a single model call, configuration for variation that never arrives.
- **Early warning signs:** "we might need to swap X later"; layers that only pass calls through; debugging that has to go through a framework.
- **Why it hurts:** Fowler counts cost of build, cost of delay and the cost of carry, which "makes it harder to modify and debug". Anthropic: frameworks "can obscure the underlying prompts and responses".
- **Remediation:** build for the present case; abstract at the second real case (G3 rule of three), unless the variation is in the requirements. YAGNI only works if the code "is easy to change", so keep tests and refactoring.
- **Process countermeasure:** a design-review question: "which requirement needs this abstraction today?"
- **Detection:** count interfaces with one implementer and pass-through layers.
- **IDs:** G1 misuse, G3 misuse, C12 rule 4.
- **Sources (Verified):** https://martinfowler.com/bliki/Yagni.html; Anthropic "Building effective agents".

### SW-13 Premature standardisation (local term, Not verified)
- **Symptom:** a template, process or rule is mandated across all work after one use.
- **Early warning signs:** a standard with no recorded pilot; frequent dispensations from a new rule; rules that nobody can trace to a problem.
- **Why it hurts:** a wrong standard is copied everywhere and costs a change per copy to undo.
- **Remediation:** pilot, measure, then Adopt or Adapt (SOP §2); "use standards wisely, when they add demonstrable value" (C11).
- **Process countermeasure:** each new standard records its pilot evidence and a revisit date.
- **Detection:** the dispensation rate per standard. A high rate means the standard does not fit.
- **IDs:** C11, G3 misuse, SOP §2.
- **Mark: Not verified.** I found no primary source using this term. The nearest verified concepts are YAGNI's "presumptive feature" (Fowler, above) and C11.

### SW-14 Cargo-cult process (Fowler: Flaccid Scrum)
- **Symptom:** ceremonies and artefacts are adopted (stand-ups, ADRs, review steps), but not the practices that give them value.
- **Early warning signs:** artefacts produced without being read; processes justified by "the standard says so"; "industry as a shield" (DORA).
- **Why it hurts:** "progress is slow because the code base is a mess" despite the ceremonies.
- **Remediation:** pair each process with its technical practices (tests, refactoring) and an outcome metric.
- **Process countermeasure:** each process step names the failure it prevents and its evidence of use, reviewed each release.
- **Detection:** "When did this step last change an outcome?"
- **IDs:** P2, SOP §2.
- **Sources (Verified):** https://martinfowler.com/bliki/FlaccidScrum.html; DORA four keys page.

### SW-15 Alert fatigue (non-actionable pages)
- **Symptom:** bots, CI, monitors and review bots emit many notifications; people skim them.
- **Early warning signs:** notifications acknowledged without action; muted channels; the same alert firing daily.
- **Why it hurts:** "When pages occur too frequently, employees second-guess, skim, or even ignore incoming alerts."
- **Remediation:** "Every page should be actionable"; alert on symptoms; remove rules that are "rarely exercised".
- **Process countermeasure:** a monthly alert review recording actionable versus noise per rule, deleting or downgrading noise.
- **Detection:** the share of alerts that led to an action.
- **IDs:** SOP register (ITIL monitoring and event management).
- **Source (Verified):** https://sre.google/sre-book/monitoring-distributed-systems/.

### SW-16 Normalisation of deviance
- **Symptom:** known failing checks, skipped steps or permanent dispensations become normal.
- **Early warning signs:** "it always does that"; growing expected-failure lists; exceptions nobody can explain.
- **Why it hurts:** Vaughan, as cited by Nolan, describes how "previously unacceptable results and practices can gradually become the norm". Recent success breeds complacency.
- **Remediation:** Nolan recommends written readiness standards with adherence tracked; tracking near-misses and surprises with action items; game days.
- **Process countermeasure:** every accepted exception has an owner, a reason and an expiry. Review the list each release.
- **Detection:** the count and age of open exceptions and expected-failure entries over time.
- **IDs:** SOP §2 step 4 (review deviations).
- **Source (Verified):** Nolan, USENIX ;login: Summer 2020, https://www.usenix.org/system/files/login/articles/login_summer20_09_nolan.pdf.

### SW-17 Toil accepted as normal
- **Symptom:** the same manual or model-driven step is repeated every session (setup, redeploys, report formatting).
- **Early warning signs:** handover notes containing step lists; identical prompts across sessions.
- **Why it hurts:** toil is "interrupt-driven and reactive" and scales linearly.
- **Remediation:** automate the step (SOP §7: "Repeatable means automated"); keep toil below 50%.
- **Process countermeasure:** when a step is done a second time, file an automation item.
- **Detection:** count recurring manual steps in session logs.
- **IDs:** SOP §7, C15 (one-step build and test).
- **Source (Verified):** https://sre.google/sre-book/eliminating-toil/.

---

## Group 3: Minecraft Java mods and plugins (Paper, NeoForge)

### MC-01 Blocking the main server thread
- **Azure term:** Synchronous I/O.
- **Symptom:** web requests, file or database access, or model calls run in synchronous tasks or event handlers.
- **Early warning signs:** ticks over 50 ms; TPS dips that line up with feature use.
- **Why it hurts:** "All tasks scheduled on the main thread will affect the server's performance."
- **Remediation:** async tasks for "web requests, accessing files, databases"; hand results back on the main thread.
- **Process countermeasure:** a review question, "can anything in this handler block?" Measure tick time in headless checks.
- **Detection:** tick-time profiling with a threshold in CI runs.
- **IDs:** C13, A4 (keep the model call a humble async edge).
- **Sources (Verified):** https://docs.papermc.io/paper/dev/scheduler/; https://learn.microsoft.com/azure/architecture/antipatterns/ (Synchronous I/O entry).

### MC-02 World access from async tasks
- **Symptom:** async code reads or changes entities, blocks or players.
- **Early warning signs:** intermittent concurrent-modification errors; state "sometimes" wrong.
- **Why it hurts:** "Large portions of the Bukkit API are not safe to use from within asynchronous tasks."
- **Remediation:** compute off-thread, apply on the main thread through the scheduler.
- **Process countermeasure:** keep the threading model in the adapter layer (C8, C13) so core code never touches the world.
- **Detection:** a static check for world API calls in async code paths.
- **IDs:** C13, C8.
- **Source (Verified):** Paper scheduler page.

### MC-03 Treating ticks as wall-clock time
- **Symptom:** timings converted as 20 ticks = 1 s in logic or tests.
- **Early warning signs:** behaviour differs under load.
- **Why it hurts:** at 10 TPS, "a task that is scheduled to run after 100 ticks will take 10 seconds", and "20 ticks not being exactly 1 second".
- **Remediation:** express game logic in ticks; where real time matters, measure it explicitly.
- **Process countermeasure:** run tests at reduced TPS as a variant.
- **Detection:** grep for millisecond constants beside tick scheduling.
- **IDs:** G3.
- **Source (Verified):** Paper scheduler page.

### MC-04 Wall-clock waits in game tests
- **Symptom:** tests sleep for seconds and then assert.
- **Early warning signs:** flaky results under CI load (SW-10).
- **Why it hurts:** the same non-determinism Fowler describes (bare sleeps). Game time and real time diverge (MC-03).
- **Remediation:** tick-based waits. NeoForge GameTest `succeedWhen` is "tested every tick until timeout", with `maxTicks`. Otherwise poll with a generous timeout.
- **Process countermeasure:** any check with a variable outcome must pass several full runs (for example five of five) before it counts.
- **Detection:** grep tests for sleep calls.
- **IDs:** C9 (repeatable).
- **Sources (Verified):** https://docs.neoforged.net/docs/misc/gametest; Fowler non-determinism page.

### MC-05 Logical-side confusion and static state shared across sides
- **Symptom:** game logic runs on the logical client, or static fields are reached from both sides.
- **Early warning signs:** works in single-player, fails on a dedicated server; `ClassNotFoundException` or `NoClassDefFoundError`.
- **Why it hurts:** this "can cause desynchronization". Shared statics have "usually no indication that something is wrong".
- **Remediation:** `Level#isClientSide()` guards; packets between sides; "always test with dedicated servers".
- **Process countermeasure:** dedicated-server runs are part of the definition of done.
- **Detection:** a static scan for mutable statics in shared code.
- **IDs:** C13, C8.
- **Source (Verified):** https://docs.neoforged.net/docs/concepts/sides.

### MC-06 Assuming entities are created once (chunk and entity lifecycle) (Not verified)
- **Symptom:** a plugin spawns a companion entity on an event and also keeps its own reference. After a chunk unload and reload, or a restart, the saved entity is reloaded and the plugin spawns another, leaving duplicates or orphans.
- **Early warning signs:** entity counts that grow over a session; "ghost" copies after travelling away and back.
- **Why it hurts:** spawning is non-idempotent (SW-07), and the check-then-spawn races with the load (SW-06).
- **Remediation:** persistent identity (UUID or persistent data), reattach on load, and an idempotent spawn ("spawn if no entity with this identity exists in the world or in storage"). Or make the entity non-persistent and own its recreation explicitly.
- **Process countermeasure:** a lifecycle test matrix (unload/reload, restart, dimension change, death) for every spawned entity.
- **Detection:** an invariant check that exactly one entity exists per identity after each lifecycle step.
- **IDs:** SW-07, SW-06, C13.
- **Mark: Not verified for the duplication mechanism.** What I verified:
  - Paper says "By default all entities are persistent" (https://jd.papermc.io/paper/1.21.4/org/bukkit/entity/Entity.html).
  - `EntitiesLoadEvent` fires when entities load, and "The provided chunk may or may not be loaded" (https://jd.papermc.io/paper/1.21.4/org/bukkit/event/world/EntitiesLoadEvent.html).
  - The NeoForge entities page (https://docs.neoforged.net/docs/entities/) does not cover removal reasons, `EntityJoinLevelEvent` or duplicates.

### MC-07 Platform drift between loaders (Not verified)
- **Symptom:** one feature behaves differently on Paper and NeoForge, and each adapter drifts as fixes land on one side only.
- **Early warning signs:** a fix PR touching one adapter only; platform tags on one side only.
- **Why it hurts:** this is a Liskov substitution failure (S3). Users see two products.
- **Remediation:** one contract-test suite run against both adapters (S3, C8 learning tests); every platform difference tagged in code and collected automatically.
- **Process countermeasure:** a CI gate that fails if a contract test is skipped on either platform.
- **Detection:** the contract test pass matrix per platform.
- **IDs:** S3, C8, G4 (platform dependence row), S5.
- **Mark: Not verified.** No vendor source covers cross-loader drift. The recommendation rests on the clean-code principles only.

---

## Worked example: a double count (generic)

**Setup.** A pipeline sorts records into "billable" and "internal" and reports the totals.
- The ingest step tags a record billable when `account.type == CUSTOMER`.
- The report step re-derives the category with its own predicate: billable when `account.type == CUSTOMER || record.chargeCode != null`.
- An internal record that has a charge code is counted as internal by ingest and as billable by the report. The totals exceed the record count.

**Anti-pattern 1: one decision, two owners (SW-01).**
- Two components each own the classification, with different rules.
- The defect lives in the gap between the predicates. No single test of either component can see it.
- Real remediation: one `classify(record) -> Category` owner, returning an enum. The report consumes the tag and never re-derives it.
- Fixing the report predicate alone is a symptom fix (SW-11). The next rule change recreates the gap.

**Anti-pattern 2: example tests, no invariant tests (SW-03).**
- The tests used hand-picked records: one customer record, one internal record. Both passed.
- No test stated the invariants:
  - every record falls into exactly one category;
  - the category totals sum to the record count.
- Real remediation: a property test over generated records asserting that `classify` is total and single-valued, and that the totals add up. Shrinking would have produced the minimal failing case: an internal record with a charge code.

**Process countermeasures.**
- A review question on any predicate change: "where else is this decided?"
- A definition-of-done item: classifiers and counters ship with conservation and exclusivity tests.
- Bug-fix PRs name the anti-pattern ID and the systemic remedy.

---

## Top 10 for a small team running many AI agent sessions in parallel

Ranked by my judgement (Hypothesis): likelihood × how quietly the anti-pattern bites.

1. **Automation bias and review theatre (AG-15, AG-16).** Check: sample 5 recent approvals a week. Did the approver record what they verified?
2. **Sycophantic model reviewers (AG-14).** Check: seed a known defect into one review brief per week and track the catch rate.
3. **One decision, two owners, and silent drift between copies (SW-01, SW-02).** Check: a CI parity check for every intentional copy, plus the "where else is this decided?" review question.
4. **Shared mutable state between parallel sessions (AG-11).** Check: at each session start, list working directories and branches by session. No directory has two writers.
5. **Specification gaming (AG-13).** Check: flag any PR that changes tests, expected results or thresholds alongside the code they check, for a second reviewer.
6. **Context rot (AG-12).** Check: hand over at milestones. The new session reconciles the handover note against the decision register before working.
7. **Example-only and proxy tests (SW-03, SW-04).** Check: each change to a classifier, counter or codec names its invariant test.
8. **Self-approval and bypassable gates (AG-17, AG-18).** Check: a monthly query for merges where the approver equals the last pusher, or a bypass was used; zero-exception rules are deterministic hooks or CI checks.
9. **Normalisation of deviance (SW-16).** Check: every open exception or expected failure has an owner, a reason and an expiry. Report the count and age each release.
10. **Alert fatigue from bots and CI (SW-15), and the shared rate limits they burn (AG-19, AG-10).** Check: a monthly actionable-rate per alert or bot rule, and tokens or calls per session against quota.

---

## What I could not open, and what I tried instead

- **NIST AI 600-1 PDF:** WebFetch could not parse it. It saved the file automatically, and I extracted the text locally with a read-only tool; the §2.7 quotes come from that. The NIST AI RMF landing page only names the four functions in an image caption.
- **USENIX ;login: PDF (Nolan):** same route; text extracted locally.
- **NeoForge entities page:** opened, but it does not cover entity removal reasons, join events or duplicates. I did not search the NeoForge javadocs or local game source. MC-06 is Not verified for that reason.
- **Paper `Entity` javadoc:** only the first 100,000 characters were read. The `setPersistent`, `isPersistent` and `isValid` text was in that part.
- **Google SRE site:** has no page on normalisation of deviance; I used Nolan's USENIX column instead.
- **Claude Code best-practices page:** the older Anthropic URL redirects to code.claude.com, which I read. That page does not say "don't let the agent edit tests", so the coding-agent part of AG-13 is labelled Hypothesis.
- **SW-13 "premature standardisation":** no primary source uses the term.
- **Not consulted:** Google engineering-practices code review guide, the NIST AI RMF Playbook, the WAF AI workload pages.
