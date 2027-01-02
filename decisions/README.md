# Decisions

Architecture decision records in the MADR style (https://adr.github.io/). One decision per file, numbered, never renumbered, except once: 0011 was renumbered from a duplicate 0009 on 2026-12-05, with a note in the record. Take the next free number after listing this folder, at the time you merge. A decision that changes is superseded by a new record, not edited away.

| ADR | Decision | Status |
|---|---|---|
| [0001](0001-comply-or-explain.md) | Standards first: comply or explain | Accepted |
| [0002](0002-clean-code-foundation-scope.md) | Clean code foundation covers GoF and Martin's Clean series, with named exceptions | Accepted |
| [0003](0003-tdd-scope.md) | Test-first scope by kind of work | Accepted |
| [0004](0004-no-automatic-rule-promotion.md) | Rule promotion is never fully automatic | Accepted |
| [0005](0005-tiered-decision-model.md) | Tiered decision model adapts ITIL tiered support | Accepted |
| [0006](0006-repository-is-source-of-truth.md) | This repository is the source of truth for the standards | Accepted (visibility superseded by 0007) |
| [0007](0007-public-by-default.md) | Repositories are public by default | Accepted, personal data rule now in 0035 |
| [0008](0008-license-cc-by-4.md) | License the repository under CC BY 4.0 | Accepted |
| [0009](0009-ai-tpm-role-sop.md) | One AI TPM role SOP, with project overlays | Accepted |
| [0010](0010-team-method-plugin.md) | One shared team-method plugin; projects keep only overlays | Accepted |
| [0011](0011-reading-index-on-github-pages.md) | Publish the reading index with GitHub Pages (renumbered from 0009) | Accepted |
| [0012](0012-mit-for-code.md) | MIT for code; CC BY 4.0 stays for writing | Accepted |
| [0013](0013-secrets-management-standard.md) | Secrets management is its own standard | Accepted |
| [0014](0014-secrets-project-tiers.md) | Projects onboard to the secrets standard in two tiers | Accepted |
| [0015](0015-agent-and-automation-identity.md) | Agents and automation get their own identities | Accepted, amended by 0034 |
| [0016](0016-secret-scanning-on-every-repository.md) | Secret scanning and push protection on every repository, checked by every agent | Accepted, option 4 narrowed by 0035 |
| [0017](0017-minecraft-lab-n-and-n-minus-1.md) | Minecraft mod build and test standard: a blue-green lab world (N and N−1), rolled on the owner's approval | Accepted |
| [0018](0018-decision-desk-and-harness-orchestrator.md) | A decision desk for the owner, a harness orchestrator for the sessions, and a heuristics register | Superseded by 0022 |
| [0019](0019-pull-model-and-plan-approved-merges.md) | Pull model: ready items from an approved plan, worked one after another, merged as standard changes | Accepted, amended by 0022, 0024 and 0031 |
| [0020](0020-the-desk-is-watched-and-alerts-go-to-the-owner.md) | The orchestrator watches the decision desk and tells the owner directly when a card holds it up | Accepted, amended by 0022 |
| [0021](0021-review-bot-only-for-code.md) | The automated review bot reviews code, scripts, pipelines and configuration only | Accepted |
| [0022](0022-flat-session-model.md) | A flat session model: one orchestrator, bounded task sessions that end; supersedes 0018, amends 0019 and 0020 | Accepted, point 6 amended by 0024 |
| [0023](0023-model-upgrades.md) | Sessions move to a newer model at the cheapest moment, under a decision table | Accepted |
| [0024](0024-pull-work-enforced-by-hooks.md) | Pulling work is enforced by a hook and a timed pull, with limits by lane and merges of documents and tests on the gates; amends 0019 and 0022 | Accepted |
| [0025](0025-deep-module-and-interface-comment-wording.md) | Sharpen the deep-module and interface-comment exceptions (C3, C4) from the authors' published discussion | Proposed |
| [0026](0026-short-core-sop.md) | The SOP is a short core; its other sections are read on their trigger | Accepted |
| [0028](0028-merge-gate-enforces-the-scope-of-a-plan.md) | The merge gate enforces the scope of the owner's yes, from a record of each plan; amends 0019 | Accepted, amended by 0037 |
| [0029](0029-pattern-before-wording.md) | Pattern before wording: no text goes to the owner until the situation, cause, industry pattern and the reader's action are named | Accepted |
| [0030](0030-one-glossary-and-words-with-several-meanings.md) | One glossary for all standards; a word may have several meanings when its immediate context shows which | Accepted |
| [0031](0031-change-types-from-impact-and-the-way-applied.md) | A change gets its type (standard, normal, emergency) from its impact and from the way it is applied; one table, one page; amends 0019 | Accepted |
| [0032](0032-reuse-before-a-new-record.md) | A new stored record, level set or identifier list names the closest existing one and says why it can't be read from there | Accepted |
| [0033](0033-reassess-rules-when-cited.md) | A rule cited as a reason is cited with why it was made; when that reason no longer holds, the session proposes the change to the owner | Accepted |
| [0034](0034-layered-controls.md) | Every limit on agents has two independent layers, one of them a contract with a closed list; interactive agent sessions keep the owner's one login; amends 0015 | Accepted |
| [0035](0035-personal-data-in-repositories.md) | Personal data never goes into a public repository; a private one may hold it only if its README says it is made for it | Accepted |
| [0036](0036-scan-the-owners-other-threads.md) | Each orchestrator looks through the owner's other threads for requests that belong to our work | Accepted |
| [0037](0037-a-plan-names-the-captured-answer.md) | A plan names the owner's captured answer, and the merge gate compares the two; amends 0028 | Accepted |
