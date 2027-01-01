# 0016. Secret scanning and push protection on every repository, checked by every agent

- Status: Accepted; for personal data, [0035](0035-personal-data-in-repositories.md) replaces the remark in option 4
- Date: 2026-12-08
- Decider: owner

## Context

The owner, 2026-12-08: "Let's make it a unified rule across all projects and repos that secret scanning and push protection need to be on for all public repos and private. And that's for you, Codex, and any AI that I'm working with."

The secrets standard already listed secret scanning with push protection as a tier 0 control "where the forge offers it" (section 7), and as onboarding item 2. A read of every repository the owner holds on 2026-12-08 showed the rule was claimed but not enforced:

| Repository | Visibility | Before | After |
|---|---|---|---|
| MC-Doggo-Mod | Public | Off, off | On, on |
| Claude (this repository) | Public | Off, off | On, on |
| Project-Hallonia | Public | On, on | On, on |
| Project-MEEP/meep-v1-poc | Public | On, on | On, on |
| 6 personal private repositories, 1 private repository in the Project-MEEP organization | Private | Not offered | Not offered |

On private repositories under a personal account or a free organization, GitHub refuses the setting ("Secret scanning is not available for this repository", HTTP 422). It needs GitHub Secret Protection, a paid product for organizations.

Codex was writing to MC-Doggo-Mod, a public repository with scanning off, and Codex was running there without deny rules or hooks configured. The standard's own repository was also out of line with the standard.

## Options considered

1. **A rule in the standard plus a check by every agent plus a scheduled audit.** On public repositories, the forge's scanning and push protection are mandatory. On private repositories where the forge doesn't offer them, the CI scanner and the pre-commit hook become mandatory, and the gap is recorded. Chosen.
2. **The rule in agent instructions only.** Rejected. It is the state that let two public repositories run without scanning: claimed, not enforced.
3. **Buy GitHub Secret Protection for the private repositories.** Rejected by the owner, 2026-12-08: "Let's keep this free. So we'll use the get link solution as recommended." ("get link" is dictation for gitleaks.) It would need the repositories in an organization on a paid plan.
4. **Make the private repositories public to get scanning for free.** Rejected. The private repositories hold process, secrets inventories and personal data by design.

## Decision

Disposition: **Adopt** GitHub secret scanning and push protection wherever the forge offers them. **Adapt** for private repositories on a personal account or free organization: the CI secret scan (gitleaks) and the pre-commit hook stand in for the forge's scanning, which isn't offered there.

- **Public repositories:** secret scanning and push protection are on before the first agent commit. No exceptions.
- **Private repositories:** on wherever the forge offers them. Where it doesn't, the server-side secret scan as a required CI check and the pre-commit hook are mandatory, and the project's onboarding line records "forge scanning not offered; CI scan is the control".
- **Every agent, whatever its runtime** (Claude, Codex, Copilot or any other):
  - before its first write to a repository in a session, it reads the setting (metadata only);
  - if a public repository has either control off, it stops writing and reports to the owner;
  - it never turns either control off, and never bypasses push protection. A blocked push is reported, not overridden, even when the agent judges the match a false positive. The owner decides.
- **A scheduled audit** lists every repository the owner holds and fails on any public repository with either control off, and on any private repository without the CI scan. Owner: Executive Coordination's tooling track. Place: to be built. Status: Proposed, 2026-12-08.

## Consequences

- Two public repositories were turned on during this decision (MC-Doggo-Mod, Claude), on the owner's instruction.
- Private repositories rely on the CI scanner. It only sees what is pushed to a pull request or branch it runs on, and the pre-commit hook can be skipped. The owner accepted that residual risk to keep the tooling free.
- Each project's rules file (`AGENTS.md`, `CLAUDE.md`) gains the agent check, so the runtimes without Claude's hooks carry it too.
- Revisit when the forge offers scanning on private personal repositories at no cost, or if a private repository comes to hold something a CI scan can't cover.
