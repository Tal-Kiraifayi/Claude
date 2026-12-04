# 0006. This repository is the source of truth for the standards

- Status: Accepted; the visibility consequence is superseded by [0007](0007-public-by-default.md)
- Date: 2026-12-04
- Decider: owner

## Context

The standards were first written in a synced personal folder so they could be edited from a phone, and loaded into every session from there. The owner then asked for a project, "Agentic Best Practice and Standards", with this repository, "Claude", for the SOPs and heuristics specific to work done with Claude.

## Options considered

1. Keep the synced folder as the source and mirror it here (two copies that drift).
2. Make this repository the source; leave pointers where the old copies were; load the standards into sessions from the local clone.

## Decision

Option 2. The standards live here, versioned, with decisions as ADRs. Sessions load the SOP from the local clone through the user-level instructions. The old files are replaced by one-line pointers.

## Consequences

- Changes are versioned and reviewable; phone edits go through GitHub's web or mobile editor and reach sessions after a pull on the machine.
- Risk: a machine without the clone silently loads no SOP. Mitigation: the user-level instructions name the clone path, so a missing clone is easy to spot.
- The repository is private. Making it public is the owner's decision, and needs a privacy review first.
