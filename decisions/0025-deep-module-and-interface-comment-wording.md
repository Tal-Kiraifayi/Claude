# 0025. Sharpen the deep-module and interface-comment exceptions (C3, C4)

- Status: Proposed
- Date: 2026-12-25
- Decider: owner

## Context

Issue #3: the second edition (2021) of John Ousterhout's *A Philosophy of Software Design* adds a direct comparison with *Clean Code*, and the named exceptions in C3 and C4 (ADR 0002) could be sharpened from it.

What was read: the written discussion "A Philosophy of Software Design vs Clean Code" by Robert C. Martin and John Ousterhout, held between September 2024 and February 2025 and published at https://github.com/johnousterhout/aposd-vs-clean-code. It states no licence, so this repository quotes it briefly, with attribution and the link. Ousterhout's book page (https://web.stanford.edu/~ouster/cgi-bin/book.php) says the second edition has subsections on the length of methods and the role of comments.

What was not read: the book's own text. Nothing here is attributed to the book's chapters.

What the discussion shows (Verified against the public source):
- Method length: Ousterhout says decomposition "can be taken too far". Martin says "I'd rather err on the side of decomposition" and gives a test for a poor extraction: "The implementation is not more deeply detailed than the interface." Martin calls the gap one of "relative weighting".
- Comments: Ousterhout says interfaces cannot be defined without comments. Martin agrees for public APIs, sees "little need to comment interfaces that are internal to the team", and wants implementation comments only "when the code is nonobvious".

## Options considered

1. **Leave C3 and C4 as they are.** Not chosen: the exceptions have no test and do not say which part both authors accept.
2. **Sharpen them now from the published discussion.** Chosen.
3. **Wait until the book's text is read.** Not chosen: it would hold a small wording change behind a paid source, and the discussion already holds both authors' positions in their own words.

## Decision

Option 2. ADR 0002's decision stands: Martin's rules are the default, and the deep module and the design-intent comment are named Adapts. Disposition: **Adapt**. It is wording for C3; for C4 it also changes what a reviewer asks for (below).
- C3 gains a test, taken from Martin's own words and acceptable to both authors: an extraction is not worth making when its implementation is not more deeply detailed than its interface, that is, the split exposes as much as it hides and its parts are only ever called together. The exception does not widen the One Thing Rule; only the size rule is relaxed.
- C4 says where the exception stands on agreed ground (an interface comment on a public or cross-team interface) and where it is contested (an interface internal to a team). Here the exception is kept, as welcome, not required. The default comment rule is unchanged. **This changes an expectation:** until now an interface comment was welcome everywhere; a public or cross-team interface is now expected to have one, and a reviewer may ask for it.
- The two places that repeat the Adapts (the foundation's Decisions table, and the reading index) agree, and the discussion is added to the foundation's sources and the reading index.

## Consequences

- C3 and C4 stand under "Named exception (decided)", so the new text comes into the standard only with the owner's yes: this record becomes Accepted in the same pull request, before it is merged.
- A reviewer can apply the C3 exception with a test and record it by name.
- The C4 exception states how far it is agreed. A team that wants no internal-interface comments is not in breach.
- The foundation's version line is not changed by this record; the orchestrator decides the bump together with other open changes.

## Not verified

- The second edition's own wording on method length and comments (the book was not read).
- Martin's statement that he integrated some of these ideas into the second edition of *Clean Code* (2025). The review of that edition against this foundation is still open (issue #2) and is not done here.
