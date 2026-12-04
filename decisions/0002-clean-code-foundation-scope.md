# 0002. Clean code foundation: scope and named exceptions

- Status: Accepted
- Date: 2026-12-04
- Decider: owner

## Context

The owner asked for a foundation "deeply steeped in the principles of clean code by the Gang of Four". That phrase covers two bodies of work. Some Clean Code rules (function size, argument counts, comments) are disputed in current practice, chiefly by John Ousterhout's *A Philosophy of Software Design*.

## Options considered

1. GoF principles only.
2. Martin's Clean series only.
3. Both, with Martin's rules applied strictly.
4. Both, with Martin's rules as the default and Ousterhout's deep modules and design-intent comments as named exceptions.

## Decision

Option 4. The foundation covers GoF chapter 1 (G1 to G5) and Martin's Clean series with SOLID (C, S, A and P principles). A deep module, or a design-intent comment on an interface, is an accepted Adapt that the reviewer records by name.

## Consequences

- One function or module may be larger than Clean Code suggests when splitting would scatter one idea; the review says so explicitly.
- Still open: the foundation is based on Clean Code's first edition (2008). The second edition (2025) has not been reviewed against it.
