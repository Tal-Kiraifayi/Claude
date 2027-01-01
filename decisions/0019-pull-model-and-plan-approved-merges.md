# 0019. Pull model: ready items from an approved plan, worked one after another, merged as standard changes

- Status: Accepted; amended by [0022](0022-flat-session-model.md) (who releases and who merges) and by [0024](0024-pull-work-enforced-by-hooks.md) (work limit by lane; documents-only and tests-only pull requests merge on the gates), and by [0031](0031-change-types-from-impact-and-the-way-applied.md) (a plan-approved merge is a normal change approved in advance, not a standard change)
- Date: 2026-12-08
- Decider: owner

## Context

The owner, 2026-12-08: "I'm not sure how you can add this in, but we need to find a way to where once we've written our execution plans for the whole project, 80% of the work should just be done one work item after another pulled from the backlog, just like my ICs at work would do."

On the same day the line kept stopping on the owner, for three reasons:
1. **Decisions surfaced mid-build.** For example, one project raised a run of 17 decisions during a single piece of restore work.
2. **Every merge needed a per-item go,** even for routine items that passed every gate.
3. **"Ready" had no checked definition.**

ADR 0018 made the owner's decisions the recognised constraint and set up a decision desk. This record keeps the build line moving between those decisions. The owner chose option A ("A").

## Options considered

1. **The full pull model, with merge as a standard change:** approving a plan pre-authorizes the merge of each of its items when every gate passes. Chosen.
2. **The pull model without merge pre-authorization:** merges batched into one daily line. Not chosen, because every item still waits on the owner and 80% isn't reachable.
3. **A pilot on one project first.** Not chosen. Hallonia starts first anyway, then MEEP.

## Decision

Disposition:
- **Adopt** Kanban: pull, WIP limits, explicit policies.
- **Adopt** the Definition of Done (Scrum Guide); **Adapt** a Definition of Ready (common practice, not in the Scrum Guide).
- **Adopt** Theory of Constraints Drum-Buffer-Rope:
  - the owner's decisions are the drum;
  - a buffer of decided, Ready items sits ahead of the builders;
  - work is released only once its decisions are made.
- **Adapt** ITIL change enablement: an approved execution plan is a change model, and each item in it is a standard change.

| Piece | Rule |
|---|---|
| **Decision sweep** | When an execution plan or epic is written, the decision desk (ADR 0018) walks every class O decision it implies with the owner, in one batch, before items become Ready. Decisions that surface later are exceptions and are counted. |
| **Definition of ready** | An item is Ready only when all of these hold: spec IDs (or the project's requirement IDs) and acceptance criteria; every class O decision made and quoted; owner-set values listed (H1); it fits one pull request; a "done when" check exists; its dependencies are done or named. |
| **Pull loop** | Each builder (an orchestrator session, Codex, or another agent) takes the top Ready item, works it to done, then takes the next. **WIP limit: one item per builder** (amended, see below: limits by lane). Parallel builders take only items with no dependency on each other and no shared files. |
| **Merge as a standard change** (amended, see below: documents-only and tests-only pull requests) | The owner's approval of an execution plan, recorded with the plan's version, pre-authorizes the merge of each of its items once every gate passes: CI, the review bot, Codex, and the project's merge gate (for example mergeq or merge-gated.sh). No per-item go. |
| **Exceptions that still need the owner's go** (amended, see below) | A change to a security control, a hook, a secret path or permissions (a defect fix that only brings code back in line with an existing security requirement is part of the item: see the amendment of 2026-12-09 below); owner data or money; a gate override; anything outside the approved plan; a change to a standard, policy or heuristic; anything a project rule says needs the owner's own word. |
| **Freeze once asked** | Once a PR's merge question goes out (or the PR is on a desk card), the PR is frozen until it merges or the owner holds it. Later changes go to a follow-up PR. Exception: an update-branch with an unchanged patch-id, no conflict and green checks keeps its go. |
| **Exceptions don't stop the line** | A question found mid-build puts that item on hold, goes to the decision desk, and the builder takes the next Ready item. |
| **Definition of done** | The project's own definition, plus: the merge is recorded against the plan version that authorized it. |

**Rollout:** Hallonia first, then MEEP. Under MEEP's Regulated tier, its merge gate records the plan approval and version each merge relies on.

## Measures (SOP §9)
| Measure | Target |
|---|---|
| Share of items finished without reaching the owner | 80% or more |
| Decisions surfaced mid-build, per epic | Down after each decision sweep |
| Lead time per item; time items sit blocked | Down |
| DORA (deployment frequency, lead time, change failure rate, time to restore) | Change failure rate doesn't rise as per-item goes drop |

## Consequences
- The owner approves plans and answers decision sweeps, rather than approving each merge.
- A plan's quality now carries more weight. A vague plan produces items that fail the definition of ready, and they show up as blocked, not as surprise questions.
- The change failure rate is the safeguard. If it rises, pre-authorization is suspended for that project until a review, the same as a withdrawn rule under SOP §6.
- **This ADR Adapts the TPM SOP's "one merge go covers one PR at one head".** A plan-approved merge is a standard change, and its pin is the approved plan version plus the PR head; no per-item go. The TPM SOP is to be aligned (stacked PR #25 does it).
- Standing rule 2 (typed by the owner in the harness orchestrator, 2026-12-08): "Standing rule 2: items on Hallonia's and MEEP's approved plans merge without a per-PR go when their definition of done is met, every gate is green, the head is frozen and nothing deviates from the plan. Records-only PRs merge once the decision desk confirms the quotes are verbatim and checks are green. Deviations, security/hook/permission changes, my data or money, gate overrides and anything outside the plan still need my go. List every such merge in the daily digest."
- **Permission path verified 2026-12-08 (n = 5: one plan merge and four records-only merges, no refusal).** With Standing rule 2 typed in the harness orchestrator, the first plan merge and four records-only merges (two of them in a project's private process repo) completed with no refusal from the app's permission check. The 80% measure counts from that date. Whether the gates are sufficient is still open; it is measured by the change failure rate.
  - **Known limit:** plan membership is checked differently per project. One project checks it against a pinned plan commit; the other checks it against the decision desk's recorded list, which isn't pinned in the repo.
  - A head that moved only by an update-branch keeps its go when the patch-id is unchanged, there is no conflict and checks are green (the owner's update-only rule).
- **Amendment, 2026-12-09 (owner, on the decision desk's card, relayed by the desk).** Question: "Standing rule for the future: a defect fix that brings code back in line with an existing security requirement, and changes no control, policy or permission, counts as part of the plan item (no card). Security controls, policies and permissions still come to you." Answer: "Yes, make it standing (Recommended)". Card text: "Fewer cards; still listed in the digest". It narrows the security exception above for items of Hallonia's and MEEP's approved plans only (H7). Each use is listed in the daily digest. Source case: a review finding in a plan item, where a secret could be left unwiped in freed memory; the fix restored the project's existing memory rule.
- **Amendment, 2026-12-25 (owner, on button cards; see [ADR 0024](0024-pull-work-enforced-by-hooks.md)).** Two changes. (1) The limit on work running at once is by lane: up to 4 task sessions on documents, tests, Python and refactors, and 1 on Minecraft server runs; a row that waits for a server run or for the owner holds no slot. One item per task session still holds. (2) A pull request that changes only documents or tests merges without a card once every gate passes, and is listed in the orchestrator's report so the owner can veto. The exceptions list is unchanged. Reading (ADR 0024, for the owner to confirm): a document that changes a standard, policy, heuristic or decision record still needs the owner's go. The owner's words are quoted in ADR 0024.
- Revisit after the first epic run under this model on each project.
