---
name: team-method
description: Project-neutral team method for running a project with Claude Code sessions. Use before planning work, writing a directive or brief, dispatching a worker role card, checking a deliverable, running an audit or retrospective, merging, or standing the method up on a new project. Holds the AI TPM role SOP, starter templates, and a merge gate. Project values live in the project's overlay, never here.
---

# Team method

One method for every project; each project adds only an overlay of its own values. The method is the AI TPM role SOP. Its source of truth is `standards/ai_role_TPM.md` in the standards repository; [reference/ai_role_TPM.md](reference/ai_role_TPM.md) is a generated copy, never edited here.

## Read the file that matches what you are about to do

| About to | Read |
|---|---|
| Stand the method up on a project | SOP section 0, then [templates/overlay.md](templates/overlay.md) |
| Plan, or decide who does what | SOP sections 1, 3 and 12, and the project's overlay |
| Take an ask through the loop | SOP section 5 |
| Check what must never happen, and how it is enforced | SOP section 4 |
| Report to the owner or another session | SOP section 11 |
| Write a directive or brief | SOP section 6 and [templates/work-order.md](templates/work-order.md) |
| Dispatch a worker | SOP section 7; the routing table the overlay names ([starter](templates/routing-table.md)) |
| Check a deliverable or a report | SOP section 8 |
| Audit what was built against what was asked | SOP section 9 |
| Record a lesson or a retrospective | SOP section 10; [templates/lessons-register.md](templates/lessons-register.md), [templates/retrospective-day.md](templates/retrospective-day.md), [templates/dispatch-log.md](templates/dispatch-log.md) |
| Merge | `bash scripts/merge-gated.sh <owner/repo> <pr> <approved-sha> [--check-only]` from this skill's folder. It waits while checks are pending (`GATE_TIMEOUT`, default 600 seconds; `GATE_INTERVAL`, default 20; `GATE_READ_TIMEOUT` per read, default 60) and refuses at once on a failed or cancelled check |
| Design or review code | [reference/clean-code-foundation.md](reference/clean-code-foundation.md), [reference/gof-patterns.md](reference/gof-patterns.md) |

## Role cards in this plugin

`team-method:reviewer`, `team-method:researcher`, `team-method:doc-writer`, `team-method:test-writer`, `team-method:refactorer`, `team-method:builder`. Each card pins its model, tools and turn cap, and reads the project's overlay first; the overlay's "Role-card notes" carry the project's specifics. A brief gives the overlay's path, the base commit and the branch.

## Rules that hold without reading further

- A confirmed project standard outranks this method inside its project; the overlay records the difference.
- Dispatch through a role card and pass no model at call time, unless the routing table says so. A project's confirmed model rule wins through its routing row (SOP section 7.1).
- The checker is never the maker. A worker's report is a finding until the dispatcher has checked it.
- Merge only through the merge gate, on the owner's go for that pull request at that head.
- Replying to or resolving review threads on a public repository needs the owner's go, unless a confirmed project rule says who does it (SOP section 4; the overlay names the rule).
- Escalate by SOP section 12: the owner decides scope, policy, money, access, anything public or irreversible, pending decisions, gaps in the spec, missing stage gates, and how it feels to use; anything unresolved goes to the owner too.
