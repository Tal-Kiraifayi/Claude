# 0011. Publish the reading index with GitHub Pages

> Renumbered from 0009 on 2026-12-05, at the owner's request ("Resolve dupe adr pls"). Two writers took 0009 on the same evening; [0009](0009-ai-tpm-role-sop.md) merged first, so this record moved to the next free number. Its content is unchanged.

- Status: Accepted
- Date: 2026-12-05
- Decider: owner

## Context

The Standards Reading Index was published only as a private Claude artifact. Sharing it needs the owner to change its sharing by hand, and viewers may need a Claude account. The owner asked to "make it shareable". The repository is already public (ADR 0007) and licensed CC BY 4.0 (ADR 0008).

## Decision

Serve the repository with GitHub Pages from `main`, root folder, with no build step (`.nojekyll`). The index is public at https://tal-kiraifayi.github.io/Claude/education/reading-index.html. The site root redirects to it. `education/reading-index.html` is a complete HTML document so it renders the same on Pages and as an artifact.

## Options considered

| Option | Outcome |
|---|---|
| GitHub Pages from the existing source | Chosen. Vendor-hosted and free for public repositories; no account needed to view; republishes on push, so the page cannot drift from the source. |
| Share the Claude artifact | Kept as an option for the owner. It needs a manual sharing change and a second publish step on every update. |
| Jekyll or a static site generator | Not needed: there is one page. Revisit if more pages are published. |

## Consequences

- One source, one public URL; the artifact is a convenience copy, not the reference.
- Everything in the repository is reachable through the Pages host as raw files. That adds no exposure, since the repository is already public.
- Google Fonts loads from the page; viewers' browsers contact Google for fonts.
