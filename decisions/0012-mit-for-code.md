# 0012. MIT for code; CC BY 4.0 stays for writing

- Status: Accepted
- Date: 2026-12-05
- Decider: owner
- Completes: the open code-licence consequence of [0008](0008-license-cc-by-4.md)

## Context

[ADR 0008](0008-license-cc-by-4.md) licensed the repository under CC BY 4.0 for its writing, and said that code, if ever added, needs its own software licence recorded as a new ADR. [ADR 0010](0010-team-method-plugin.md) added code: two shell scripts and a CI workflow. The owner, 2026-12-05: "Mit for anything not writing for now".

## Decision

| Kind of file | Licence (SPDX) | Where the terms are |
|---|---|---|
| Writing: standards, SOPs, ADRs, insights, the reading index, skills, role cards, templates | `CC-BY-4.0` | `LICENSE` |
| Code: scripts, CI workflows, and any future tests, tools or rule engines | `MIT` | `LICENSE-CODE` |

Each code file carries `SPDX-License-Identifier: MIT` in its header, so a file copied out on its own keeps its terms. The `team-method` plugin holds both kinds of file and declares `CC-BY-4.0 AND MIT`.

## Options considered

| Option | Why not chosen, or why chosen |
|---|---|
| MIT for code | Chosen by the owner. Short, permissive, widely understood; adopters can reuse the scripts with the notice kept. |
| CC BY 4.0 for code too | Creative Commons advises against its licences for software; it says nothing about source, binaries or warranty in software terms. |
| Apache 2.0 | Adds a patent grant and notice rules. More than two small scripts need now. |

## Consequences

- "For now" in the owner's words: revisit if the code grows beyond small tooling (for example a rule engine or a package others depend on). Apache 2.0 is the first alternative.
- A new code file gets the SPDX line in the same change. A reviewer flags a code file without one.
