# 0010. One shared team-method plugin; projects keep only overlays

- Status: Proposed
- Date: 2026-12-05
- Decider: owner

## Context

[ADR 0009](0009-ai-tpm-role-sop.md) made one AI TPM role SOP with project overlays. The working parts were still per project:
- One project carried six worker role cards in its own private plugin. The cards mixed the generic role (tools, model, turn cap, worktree, report shape) with that project's facts.
- The other project had no cards, and was about to copy the first project's.

The owner, 2026-12-05: "Extract the shared team-method plugin for both projects".

## Options considered

1. Each project keeps its own cards. Rejected: copies drift, and the method is split across projects.
2. Cards stay generic, and the brief carries every project fact each time. Rejected: the facts would be retyped in every brief. The method's own rule is that work which runs twice becomes a template.
3. One plugin in this repository holds the method skill, six project-neutral cards, templates and a merge gate. Each card reads the project's overlay first; the overlay's "Role-card notes" carry the project's facts.

## Decision

Option 3. The plugin is `team-method` in the `agentic-standards` marketplace, at `.claude-plugin/marketplace.json` and `plugins/team-method/`.

| Element | Standard and term | Disposition | Reason |
|---|---|---|---|
| Packaging, marketplace | Claude Code plugins and plugin marketplaces | Adopt | Installed once, it loads in every session |
| The method as instructions | Agent Skills (SKILL.md) | Adopt | Loaded on demand |
| Role cards | Claude Code sub-agent definitions | Adopt | They pin model, effort, tools and turn cap |
| Method plus project values | ITIL 4 tailoring; the overlay is the tailoring record (SOP section 16) | Adapt | The overlay is configuration data the cards read, not code |
| Templates | The SOP's own artifacts: work order (section 6), routing table (7.2), dispatch log (7.1), lessons register and retrospective (10), overlay (16) | Adopt | One starting point per artifact, so no project re-invents it |
| Merge gate | ITIL 4 change enablement (change authority, a change pinned to what was approved); fail-safe defaults (Saltzer and Schroeder) | Adopt | Merges only at the approved head, after the checks finish and with no open thread. It fails closed. |
| Copies of the standards inside the plugin | Single source of truth, with generated copies checked in CI | Adapt | An installed plugin can read only its own folder. `scripts/sync-team-method.sh` writes the copies, and `--check` fails CI when one differs, is missing, or a stray file exists. |
| Read-only enforcement for the reviewer and researcher | SOP section 4: invariants enforced by tool | **Deviate** | The cards deny Edit, Write and NotebookEdit but keep Bash, because their checks need `git log`, `git show` and `gh api`. "Shell commands only read" is advisory. Plugin agents ignore `hooks` and `permissionMode`, so a per-card allow-list is not available. **Risk:** a read-only worker could write through the shell. **Mitigation:** it works in no worktree of its own, and its report is checked. **Revisit:** when plugin agents can carry a command allow-list, or the risk shows in an audit. |
| Licence of the two scripts | ADR 0008 (CC BY 4.0 covers writing; code needs its own decision) | **Open, for the owner** | The plugin declares CC-BY-4.0. ADR 0008 says code needs its own licence decision. The scripts are small, but they are code. |

## Consequences

- `standards/` stays the source of truth. After editing `ai_role_TPM.md`, `clean-code-foundation.md` or `gof-patterns.md`, run `scripts/sync-team-method.sh` in the same change. CI fails otherwise.
- The SOP gains three rules with this change:
  - a documentation worker with no shell writes in the dispatcher's worktree, and the dispatcher commits;
  - replying to or resolving a review thread on a public repository needs the owner's go, unless a confirmed project rule names who answers and resolves threads;
  - the starter routing table names the design-judgement refactorer row.
- A project's own cards retire once it has switched its routing table to `team-method:` cards and moved its card-specific facts into its overlay.
- The plugin is public, so cards and templates hold no project facts, names or paths.
- Two ADRs carry the number 0009 on `main`: 0009-ai-tpm-role-sop and 0009-reading-index-on-github-pages, made by two writers on the same evening. The owner decides whether one is renumbered. This ADR takes 0010, the next free number.
