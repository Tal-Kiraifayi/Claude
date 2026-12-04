# 0008. License the repository under CC BY 4.0

- Status: Accepted
- Date: 2026-12-04
- Decider: owner
- Completes: the open license consequence of [0007](0007-public-by-default.md)

## Context

The repository is public (ADR 0007) but had no license, so default copyright applied: people could read it but not reuse it. The content is documentation (standards, SOPs, ADRs, a reading index), not software. The owner decided: "use CC BY 4.0 for the license".

## Decision

The repository is licensed under Creative Commons Attribution 4.0 International (SPDX `CC-BY-4.0`). The full legal code is in `LICENSE`, taken unchanged from GitHub's license API, which carries the Creative Commons text.

## Options considered

| Option | Why not chosen, or why chosen |
|---|---|
| CC BY 4.0 | Chosen. Fits documentation; reuse and adaptation are allowed, including commercially, with attribution. Matches DORA and FinOps, cited in the register. |
| CC BY-SA 4.0 | Share-alike would force adopters to publish their adapted standards under the same terms, a barrier for teams adapting them internally. |
| CC BY-NC 4.0 | Non-commercial would block the consulting and enterprise use this content is meant for. |
| MIT or Apache 2.0 | Software licenses, written for code; their terms (source, binaries, patents) fit prose poorly. Creative Commons in turn advises against its licenses for software. No code here. |

## Consequences

- Anyone may copy, adapt and redistribute the content with attribution to this repository and a note of changes.
- The license covers the owner's own writing only. Standards, books and frameworks cited here keep their own terms (for example KCS is CC BY-NC 4.0, OWASP Top 10 for LLM Applications is CC BY-SA 4.0); this repository paraphrases them and links to the source, per the repository instructions.
- If code is ever added (scripts, tests, rule engines), it needs its own software license. Record that as a new ADR.
