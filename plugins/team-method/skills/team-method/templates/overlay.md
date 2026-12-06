# <Project> overlay for the team method

The method is the AI TPM role SOP (`standards/ai_role_TPM.md` in the standards repository; the `team-method` plugin carries a copy). This file holds only this project's values and its recorded deviations (SOP section 16).

Status: <Proposed | Confirmed by the owner, date, owner's words>

| Field | This project's value |
|---|---|
| Repositories | Product: <repo, visibility>. Process: <repo, visibility>. Configuration store: <repo, folder> |
| Standing rules | <CLAUDE.md, AGENTS.md, confirmed standards>; which outrank which SOP sections |
| Flow | <Kanban with WIP limit N \| Sprints of N weeks, start day>; backlog location and hierarchy |
| Status words | Decisions: <…>. Evidence: <…> |
| Naming and folders | Work orders: <pattern, folder>. Audits: <…>. Retrospectives: <…>. Decisions: <…> |
| Who drafts work orders | <TPM (default) \| orchestrator>; the role that did not draft runs the pre-send check |
| Stage gates | <the owner's words: draft, prototype, start, merge go> |
| No-change window | <hours, time zone, incident exception \| none> |
| Pull request rules | <draft first, who marks ready, review rules, merge go, pinned head, trailers, force-push> |
| AI reviewers | <first reviewer: where it runs, prompt from the base commit>; <second reviewer: model family, when> |
| Definition of done for items | <checks, evidence type needed, manual cases, documents> |
| Role cards and routing | `team-method:` cards; routing table at <path> |
| Test environments | <servers, ports, data, how a tested build is made> |
| TPM lifecycle | Owner: <…>. Risk: <…>. Permissions configured (SOP section 4): <…>. Acceptance thresholds: <…>. Stop criteria: <…>. Retirement criteria: <…>. Maturity now / target: <…> |

## Role-card notes

What each `team-method:` card must know about this project. The card reads this section before it acts.

| Card | Notes |
|---|---|
| All cards | <where the clean code foundation is; repository visibility; status labels> |
| reviewer | <tags or rules an untagged difference breaks> |
| researcher | <local sources and how to read them read-only> |
| doc-writer | <house style; what a test case must contain> |
| test-writer | <frameworks, where tests live, expected-results file> |
| refactorer | <build and check commands; tags that move with their code> |
| builder | <where platform-free logic lives; how checks run; port rules; what users build that must never be removed> |

## Deviations from the SOP

| SOP rule | This project does | Reason | Revisit |
|---|---|---|---|
| | | | |
