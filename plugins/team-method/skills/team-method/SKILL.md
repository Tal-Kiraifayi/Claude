---
name: team-method
description: Project-neutral team method for running a project with Claude Code sessions. Use before planning work, writing a directive or brief, briefing a task session, using a role card, checking a deliverable, running an audit or retrospective, merging, or standing the method up on a new project. Holds the AI TPM role SOP, starter templates, and a merge gate. Project values live in the project's overlay, never here.
---

# Team method

One method for every project; each project adds only an overlay of its own values. The method is the AI TPM role SOP. Its source of truth is `standards/ai_role_TPM.md` in the standards repository; [reference/ai_role_TPM.md](reference/ai_role_TPM.md) is a generated copy, never edited here.

## Read the file that matches what you are about to do

| About to | Read |
|---|---|
| Stand the method up on a project | SOP section 0, then [templates/overlay.md](templates/overlay.md) |
| Plan, or decide who does what | SOP sections 1, 3 and 12 (one orchestrator, task sessions that end), and the project's overlay |
| Take an ask through the loop | SOP section 5 |
| Check what must never happen, and how it is enforced | SOP section 4 |
| Report to the owner or another session | SOP section 11 |
| Write a directive or brief | SOP section 6 and [templates/work-order.md](templates/work-order.md) |
| Brief a task session | SOP sections 6 and 7; the routing table the overlay names ([starter](templates/routing-table.md)) |
| Check a deliverable or a report | SOP section 8 |
| Audit what was built against what was asked | SOP section 9 |
| Record a lesson or a retrospective | SOP section 10; [templates/lessons-register.md](templates/lessons-register.md), [templates/retrospective-day.md](templates/retrospective-day.md) (the board replaces a dispatch log: playbook section 3a) |
| Merge (the orchestrator does it, never a task session), on the owner's go for that pull request at that head, or on plan approval (ADR 0019) | `bash scripts/merge-gated.sh <owner/repo> <pr> <approved-sha> [--check-only] [--plan <plan>@<version> --clone <folder>]` from this skill's folder. For a plan-approved merge add `--plan`: the merge commit then carries `Approved-Plan`, `Approved-Head` and `Approved-Records` trailers and the MERGED line ends with the plan; before that, `plan_scope.py` looks the plan up in the records (a TOML file, format in its header), prints the question, the answer and the list the owner saw, and refuses when there is no record, its words, kinds and paths are not those on the card the owner said yes to (`answer_id`, ADR 0037; the card's form is in the header too), it is for another repository, it has ended, the pull request conflicts with its base, or a changed file is outside the kinds it allows (ADR 0028). The records and the captured answers are read from GitHub, from the one place set at the top of the script, never from a local file or another repository; who uses this plugin for other projects sets that place first. The change is read from a local clone with both commits fetched (`--clone` or `MERGE_GATE_CLONE`); Python 3.11 and git 2.38 are needed. Files marked `JUDGE` are allowed but not proved: run `--check-only` first and hold them against the list yourself. It waits while checks are pending (`GATE_TIMEOUT`, default 600 seconds; `GATE_INTERVAL`, default 20; `GATE_READ_TIMEOUT` per read, default 60) and refuses at once on a failed or cancelled check |
| Design or review code | [reference/clean-code-foundation.md](reference/clean-code-foundation.md), [reference/gof-patterns.md](reference/gof-patterns.md) |

## Role cards in this plugin

`team-method:reviewer`, `team-method:researcher`, `team-method:doc-writer`, `team-method:test-writer`, `team-method:refactorer`, `team-method:builder`. Each card describes a kind of task session or sub-agent: its tools, turn cap and method. Its model and effort follow SOP section 7.2: Sonnet at low effort, and the brief names any other. A card reads the project's overlay first; the overlay's "Role-card notes" carry the project's specifics. A brief gives the overlay's path, the base commit and the branch.

## Rules that hold without reading further

- A confirmed project standard outranks this method inside its project; the overlay records the difference.
- The brief names the model and effort (SOP section 7.2), and the launch passes them. A card starts on its front matter, Sonnet at low effort, so pass any other model or effort at launch, and check in the result that it ran on it. A project's confirmed model rule wins through its routing row.
- The checker is never the maker. A task session's result is a finding until the orchestrator has checked it. A task session commits locally, where its card allows git, and never pushes, opens or merges a pull request.
- Merge only through the merge gate, by the orchestrator, on the owner's go for that pull request at that head, or on plan approval (ADR 0019).
- Replying to or resolving review threads on a public repository needs the owner's go, unless a confirmed project rule says who does it (SOP section 4; the overlay names the rule).
- Escalate by SOP section 12: the owner decides scope, policy, money, access, anything public or irreversible, pending decisions, gaps in the spec, missing stage gates, and how it feels to use; anything unresolved goes to the owner too.
