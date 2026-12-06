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
| Packaging | Claude Code plugins and plugin marketplaces | Adopt | Installed once, it loads in every session |
| The method as instructions | Agent Skills (SKILL.md) | Adopt | Loaded on demand |
| Role cards | Claude Code sub-agent definitions | Adopt | They pin model, tools and turn cap |
| Method plus project values | Template Method (GoF): the method fixes the steps, and the overlay supplies the project's | Adapt | The overlay is data, not a subclass |
| Copies of the standards inside the plugin | Single source of truth, with generated copies checked in CI | Adapt | An installed plugin can read only its own folder. `scripts/sync-team-method.sh` writes the copies, and `--check` fails CI when one differs. |

## Consequences

- `standards/` stays the source of truth. After editing `ai_role_TPM.md`, `clean-code-foundation.md` or `gof-patterns.md`, run `scripts/sync-team-method.sh` in the same change. CI fails otherwise.
- A project's own cards retire once it has switched its routing table to `team-method:` cards and moved its card-specific facts into its overlay.
- The plugin is public, so cards and templates hold no project facts, names or paths.
