# Owner commentary

The owner's own words that set the direction of these standards, kept as given. They were dictated, so read through dictation slips rather than correcting them. Each entry notes what it led to. Newest at the bottom.

## Professional philosophy

The owner's standing beliefs, which every standard here has to fit:

1. **Clean code and craftsmanship.** Martin's Clean series and the Gang of Four's *Design Patterns*. Readable, small, single-purpose units; names that say what things do; tests and verification as part of done; leave it better than you found it. This applies to IaC, scripts, pipelines and runbooks as much as to application code. Use established patterns by name; no clever code where clear code will do.
2. **Constraints first, then DevOps.** Goldratt's Theory of Constraints, then *The Phoenix Project*. Find the constraint and the unplanned work before reaching for tooling. Every added tool or layer of abstraction is a cost that has to earn its place.
3. **Eisenhower matrix plus triage.** Sort by urgency, importance and severity; stabilize what is bleeding first; then propose.
4. **Kaizen and Ikigai.** Small, continuous, sustainable improvements; no big-bang rewrites. Pick the metrics that measure the result, and name the weak side of the fit.
5. **Sisu.** Don't give up without trying reasonable mitigation. Someone has to discover and document things first so others can learn them.

## Commentary log, 2026-12-04

**1.** "Clean Code, Modern DevOps, and Full Stack standards applied to agentic generative design purposing patterns that can be reliably reused and combined like we developed in design patterns"

Led to: the first pattern catalogue, which was then rejected (entry 2).

**2.** "I think we are reverting to reinventing customized wheels using vibe slop patterns rather than curated intelligence heuristic decisions using a smart model to think and orchestrated the cheaper smart hands workers.

We standardized to design patterns and landing zones etc. But no one seems to think about curating the logic vs organic black box prompt engineering."

Led to: the tiered decision model (code, curated rules, cheap worker models, a planner model); curated logic as a principle; the curation loop. The first catalogue was replaced because it invented 18 new names for existing things.

**3.** "Lets also make an updated standards doc to cover this as sop for general use in all our code sessions"

Led to: the agentic engineering standards (SOP), loaded into every session.

**4.** The MLOps maturity model (Azure Architecture Center).

Led to: SOP section 8, maturity levels with exit criteria.

**5.** The CAF AI agent adoption strategy (decision tree) and the Azure AI agent orchestration patterns.

Led to: SOP section 4 (solution type) and the agent lifecycle standard.

**6.** "Let's use standardization mechanics. Let's try to keep using things that align with ITIL and such established standards, but also let's make sure that we are also keeping in line with best practices. We shouldn't be reinventing wheels. If there is established terminology and patterns for how something is done, we should be discussing that and why we aren't repurposing or why we are refactoring if it's actually unacceptable in the currently manifested ways. So those are also things that need to be considered in the rigor of our solutioning."

Led to: comply or explain (Adopt, Adapt, Deviate with an ADR); the standards register; ITIL, KCS and DORA terms replacing the ones the SOP had invented.

**7.** "Also make an education index that people can see for themselves if they wish to check"

Led to: the Standards Reading Index (`education/reading-index.html`).

**8.** "The core foundation here needs to be deeply steeped in the principles of clean code by the Gang of Four. And I need you to go deep into each of those principles. If you need to run each of them by me, and I can emphasize any specific additional context if there's any ambiguity."

Led to: the clean code foundation (31 principles) and the 23 patterns. Decisions taken on review:

| Question | Decision |
|---|---|
| Scope | Both the GoF principles and Martin's Clean series with SOLID |
| Contested Clean Code rules | Martin by default; deep modules and design-intent comments as named exceptions |
| TDD | Three laws for logic; validation-first for IaC; evaluation sets first for skills and prompts |
| Next | All 23 patterns in depth |

**9.** "We need to go ahead and let's create a new project for this. And we will call this Agentic Best Practice and Standards. We can call the first repository Claude, and these SOPs and heuristics will be specific to what we develop and use with you. Make sure to include the insights and heuristic best practices for ai use and governance from my msft resources and my own commentary"

Led to: this repository, `insights/microsoft-guidance.md`, and this file.

**10.** "Make repos public until I say private This is going to be shared anyway"

Led to: this repository going public, and ADR 0007.

**11.** "use CC BY 4.0 for the license"

Led to: `LICENSE` and ADR 0008.

**12.** "make it share able" (the reading index)

Led to: the index served publicly with GitHub Pages, and ADR 0011 (numbered 0009 until it was renumbered on 2026-12-05).

**13.** (2026-12-06, on the hosted review bot's hourly limit) "Yes, lets do 1 2 3 to maximize coderabbit free tier. Lets pass this best practice as new update to SOP for all TPM ORC going forward."

The three options the owner answered, as put to them: (1) keep pull requests as drafts until their fix rounds are done, then mark them ready once; (2) push each fix round as one push; (3) treat the hosted review bot as an extra, not a merge requirement, where other independent review ran.

Led to: the automated review budget in `ai_role_TPM.md`, section 8.

**14.** (2026-12-06, on who agents act as) First: "what if we did a service principle for each project that was the back up breakglass". Then, after the research: "You're right. Like break glass was absolutely the wrong terminology to use, and there should be a different process to do a break glass account, which I don't think we need to worry about for the time being. As far as what I'm seeing here, let's go back to the Microsoft documentation online, and specifically let's look at the best practices around the well-architected framework and the AI ops documentation that I've shared in other sessions to consider how we should be doing this according to modern standards." To the package that followed (a per-project app identity for agents and automation; break-glass stays human; timing with the workstation work): "yes". To replacing the CI review job's stored subscription token with federation: "keep the token, document in md alt solution if wanted later".

Led to: section 6 of `secrets-management-standards.md` (identity for agents and automation), ADR 0015, and `insights/claude-code-action-federated-auth.md`.

**15.** (2026-12-25, on sessions left on an older model) "Also, I noticed that when models update, like when we got access to Opus 5.6, a lot of conversations were not being moved to it. So I'd like to also start looking into how to automatically upgrade to the most recent model when that becomes available, but to do it in a smart way, which means assessing how soon you can auto-compact and then going to the new model so that we're not wasting tokens. Also, that should probably go into SOP somewhere."

Then, when asked whether to copy the older model's effort and compaction settings to the newer one: "We should probably just make it SOP that whenever a new session starts, that it always starts on the most recent mossel, but the effort always stays at the whatever the default designation is."

Led to: `standards/model-upgrade.md`, `scripts/model_switch_gauge.py` and ADR 0023.
