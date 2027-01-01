# 0007. Repositories are public by default

- Status: Accepted; the personal data rule is now in [0035](0035-personal-data-in-repositories.md)
- Date: 2026-12-04
- Decider: owner
- Supersedes: the visibility consequence of [0006](0006-repository-is-source-of-truth.md)

## Context

The repository was created private pending the owner's decision. The owner decided: "Make repos public until I say private. This is going to be shared anyway."

## Decision

This repository is public, and new repositories in this project are created public until the owner says otherwise.

## Consequences

- No personal data, private paths, client names or employer details in any file, commit, issue or pull request (repository instructions, `CLAUDE.md`).
- A privacy scan runs before each push.
- No license file yet, so default copyright applies: others can read but not reuse. Choosing a license is a separate decision (taken in [0008](0008-license-cc-by-4.md)).
- The reading index artifact is private until the owner shares it from its Share menu; its source in `education/` is readable here.
