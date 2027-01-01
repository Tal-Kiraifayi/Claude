# 0029. Pattern before wording

- Status: Accepted (owner, 2027-01-01, on a card: "Yes, add it")
- Date: 2027-01-01
- Decider: owner

## Context

A wording question went to the owner for a message that the industry's established pattern would not have at all. The design standard asks for a standards alignment table, but does not say that user-facing behaviours and messages are elements that need a row, and the register had no entry for user interface patterns or for data across versions. The wording was settled before the pattern was named.

## Options considered

1. **Two register rows, one line each in the definition of done and the anti-patterns.** Chosen. Smallest change; no growth of the always-loaded SOP page.
2. **Try it in one project for a release first.** Not chosen: the owner chose to add it to the standards.
3. **Do nothing.** Not chosen: the gap recurs whenever a message is designed.

## Decision

Disposition: **Adapt** comply-or-explain (SOP section 2) to user-facing text.

The rule, in the owner's words: "No text comes to you until we've named the situation, its cause, the industry pattern with its source, and what the reader can do. If all they can do is close the message, the design changes instead."

- `standards-register.md`, section 3: rows "User interface patterns and messages" and "Data and messages across versions".
- `design-standard.md`: one line in section 10 (definition of done) and one row in section 11 (anti-patterns).

## Alignment

| Element | Standard | Disposition | Reason |
|---|---|---|---|
| Messages and notices | Platform guidelines, public design systems, NN/g, WCAG 2.2, WAI-ARIA | Adopt | Patterns exist; use them before wording |
| Stored data across versions | Tolerant Reader, RFC 6709, Protocol Buffers, Avro | Adopt | Same |
| Gate before the owner sees text | Comply or explain (SOP section 2) | Adapt | Extends "each element" to user-facing text |

## Consequences

- Fewer wording cards; a message with no reader action becomes a design change.
- A small extra check per message before a card is written.
- The rule has no trigger of its own for a mere wording change: nothing opens `design-standard.md` then, so such a change is caught only when the register is opened. A trigger on the always-loaded page needs the owner's word; none is added here.
- The new register sources are listed in `education/reading-index.html` (areas "User interface patterns and messages" and "Data and messages across versions").

## Measure

| Measure | Source | Baseline | Target |
|---|---|---|---|
| Texts sent back by the owner for design reasons | The decision log | 1 | 0 |

Review at the next release review.
