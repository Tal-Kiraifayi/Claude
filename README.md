# Claude

The engineering standards, SOPs and heuristics for work done with Claude. First repository of the **Agentic Best Practice and Standards** project. A personal standards repository; not affiliated with or endorsed by Anthropic.

The premise: agent work deserves the same standardization that design patterns and landing zones brought to code and cloud. Curate the logic instead of leaving it in black-box prompts. Let a capable model think and orchestrate while cheaper models and plain code do bounded work. Use established standards and their terms, and explain any departure.

## Read in this order

| File | What it is |
|---|---|
| [standards/clean-code-foundation.md](standards/clean-code-foundation.md) | The base layer: GoF design principles and Martin's Clean series, 31 principles with IDs |
| [standards/gof-patterns.md](standards/gof-patterns.md) | All 23 GoF patterns, applied to code, scripts, IaC and agents |
| [standards/agentic-engineering-standards.md](standards/agentic-engineering-standards.md) | The SOP loaded into every session: principles, comply or explain, how agents work, and which page to open when |
| [standards/design-standard.md](standards/design-standard.md) | Read before designing: solution type, tiered decisions, layered controls on agents, curation, maturity, measures, definition of done, anti-patterns |
| [standards/standards-register.md](standards/standards-register.md) | The established standard for each concern, the sources and the SOP's version history |
| [standards/change-enablement.md](standards/change-enablement.md) | Read before a change is merged, applied or put to the owner: one table gives its type (standard, normal, emergency), who authorizes it and how it goes in |
| [standards/glossary.md](standards/glossary.md) | The one glossary: our terms with the standard term for each, and the context cue for every word that has several meanings |
| [standards/agent-lifecycle-standards.md](standards/agent-lifecycle-standards.md) | Read before building or running an agent: worth-it check, ownership, orchestration rules, testing, change, monitoring, incidents, cost |
| [standards/secrets-management-standards.md](standards/secrets-management-standards.md) | Read before creating, handing over, rotating or revoking a secret, or when one leaks: where secrets live, inventory, lifecycle and cryptoperiods, verification, agent-session rules, leak response, emergency access, project onboarding |
| [standards/ai_role_TPM.md](standards/ai_role_TPM.md) | The AI TPM role SOP, the orchestrator's method: how one orchestrator briefs task sessions that end, its loop, work-order template, audits, learning loop, reporting and escalation, with a project overlay |
| [plugins/team-method/](plugins/team-method/) | The `team-method` Claude Code plugin: the TPM SOP as a skill, six project-neutral worker role cards, templates and a merge gate. Install: `claude plugin marketplace add Tal-Kiraifayi/Claude`, then `claude plugin install team-method@agentic-standards`. Each project adds an overlay ([template](plugins/team-method/skills/team-method/templates/overlay.md)). |
| [insights/microsoft-guidance.md](insights/microsoft-guidance.md) | Heuristics from Microsoft's CAF and Azure Architecture Center guidance on agents, MLOps and GenAIOps, mapped to where each lands |
| [insights/owner-commentary.md](insights/owner-commentary.md) | The owner's direction in their own words, and what each part led to |
| [decisions/](decisions/) | Architecture decision records |
| [Standards Reading Index](https://tal-kiraifayi.github.io/Claude/education/reading-index.html) | Every standard cited here, linked to its publisher. Public page; source in [education/reading-index.html](education/reading-index.html) |

## How to change a standard

1. Change the file here. Bump its version line.
2. Record any decision as a new ADR in `decisions/`; supersede, don't rewrite.
3. If you changed `standards/ai_role_TPM.md`, `clean-code-foundation.md` or `gof-patterns.md`, run `scripts/sync-team-method.sh` in the same change; CI checks the plugin copies ([ADR 0010](decisions/0010-team-method-plugin.md)).
4. If a cited source changes, update `education/reading-index.html` in the same change. GitHub Pages republishes it on push.
5. Every principle is open to review by its ID (for example "C3: emphasize…").

## Status

Proposed standards under review by the owner, principle by principle. Public repository.

## License

[CC BY 4.0](LICENSE): copy, adapt and share it, including commercially, with attribution to this repository and a note of what you changed. The license covers this repository's own writing; the standards and books it cites keep their own terms. See [ADR 0008](decisions/0008-license-cc-by-4.md).

Code (scripts, CI workflows) is under the [MIT License](LICENSE-CODE); each code file says so in an `SPDX-License-Identifier: MIT` line. See [ADR 0012](decisions/0012-mit-for-code.md).
