# 0026. The SOP is a short core; the rest is read on its trigger

- Status: Accepted (owner, 2026-12-26, on a card: "Yes, once cleared")
- Date: 2026-12-26
- Decider: owner

## Context

The SOP is loaded into every session and every sub-agent. It had grown to about 5,500 tokens (characters over four), most of it needed only when something is designed. The owner, 2026-12-26: "I don't want you wasting tokens looking through a bunch of rote rules. I want to make sure that we have a clean code compliant kind of system here that is efficient for you to go through, so you're not spending all your tokens doing checks before you answer my question as well."

## Options considered

1. **A short core with an index of triggers; the sections move word for word to two pages.** Chosen. This is progressive disclosure, as the Agent Skills specification has it, and single responsibility (S1): each page has one reason to be read.
2. **Shorten every section in place.** Not chosen: it would change rules and still load them all.
3. **Turn the SOP into a skill.** Not chosen: Codex and Copilot sessions read the file as well.

## Decision

Disposition: **Adopt** progressive disclosure (Agent Skills specification).

- `agentic-engineering-standards.md` keeps its path and holds sections 1, 2 and 7 and the index. It stays under 2,500 tokens.
- `standards-register.md` holds sections 3 and 12 and the version history; `design-standard.md` holds sections 4 to 6 and 8 to 11. The numbers stay, so "SOP §5" still finds its text.
- Sections 1, 2 and 7 stay in the core word for word, except: section 1 opens with "answer the owner first", and the line on owner questions in section 7 (next point).
- Section 7 and the TPM SOP say the same about owner questions: one decision per question, at most four at a time, never in the text of a reply (owner, 2026-12-26).

- `model-upgrade.md`: the auto-compact window moves with the session to a newer model; effort stays at the default. Context length, not the rules, was the larger cost.

## Consequences

- A session or sub-agent that loads the SOP starts about 3,500 tokens lighter (estimate), once its copy is refreshed: a generated copy, such as the one for Codex, changes only when it is generated again.
- A session that designs something must open one more file. If designs start to miss the alignment table or the definition of done, move that rule back into the core.
