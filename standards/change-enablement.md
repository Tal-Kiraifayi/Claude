# Change enablement: what type a change is, who authorizes it, how it is applied

Open before a change is merged, applied or put on a button. Version 1.1, 2027-01-01 (ADR 0031). Terms: [glossary.md](glossary.md).

Disposition: **Adopt** ITIL change enablement. **Adapt** its risk assessment to the owner's four factors.

## 1. First a remediation plan, then one table

**No change is applied without a remediation plan** (also: rollback plan): how to get back, or how to contain the damage, if the change fails. It is written and rated before the change is authorized, and stands in the pull request or on the button.
- For a merge, usually one line: "one revert, nothing to convert".
- For a one-way change (data conversion, release, version move): how to get back or contain, and that it was tried.
- Without one the change isn't ready, whoever asks.

Then the change is triaged by its **impact** (section 2) and **the way it is applied** (section 3). Section 4 gives its type: no session picks it.

## 2. Impact: the owner's four factors

Each is high or low. **Importance:** what it brings. **Urgency:** whether waiting costs something. **Risk:** how likely it is to go wrong. **Consequences:** how bad that is.

The owner's rules (2027-01-01):
- All four high: an automatic no, only suggested.
- Risk and consequences both high: agents never try it, only suggest it.
- Otherwise important: its own button.
- Everything else: a small weekly batch.
- Anything that changes what agents are allowed to do always counts as high consequence.
- Nothing is tried without asking.

How we read them:
- For a standard change, the yes to the exact list is the asking.
- An important change on a standing list needs no button (row 3 before row 5). Confirmed by the owner, 2027-01-01: "The list wins (Recommended)": "It merges after review and all tests and is listed for you. Only changes with low risk and low consequences can use a list."

How to rate (ADR 0031):
- A change that has no quick remediation plan, or is live at once, has high consequences.
- A factor nobody can rate is high. When two raters differ, the higher counts.
- Changes that merge together are rated as one, by the highest.

## 3. The way it is applied: five facts

| Fact | Yes when |
|---|---|
| Change model | This kind of change has written steps, was done that way before, and has tests |
| Quick remediation plan | By its plan (section 1), one revert or command brings everything back, as it has for this kind before |
| On the list | The exact list of a standing approval covers all of it. The session checks this, and doubt means no. Once ADR 0028 is in force, the merge gate checks what a script can |
| Live at once | Applying it reaches players or a running system. A merge doesn't, when a release stands in between |
| Broken now | The default branch, a release or a running system fails now, a secret is exposed, or an agent does harm |

A fact nobody can show counts as the answer that leads to the owner.

## 4. The decision table

The first matching row wins.

| # | When | Change type | Change authority | Path |
|---|---|---|---|---|
| 1 | Broken now, and the change only carries out a plan named in section 5, within its limits | Emergency | Owner, with that plan | **Fix first, tell at once, review after** |
| 2 | Risk and consequences are both high | Normal, not authorized | Owner | **Only suggested.** If something is broken now, tell at once |
| 3 | On the list, with a change model and a quick remediation plan; not live at once; risk and consequences both low | Standard | Owner, in advance, for that list | **Merges by itself,** listed for a veto |
| 4 | An item of an approved execution plan, or, in the projects whose own rules name that yes, the one named piece the owner approved from its description; it does only what that says; quick remediation plan; no release, not live at once | Normal | Owner, with the plan or piece | **Merges by itself,** listed for a veto |
| 5 | Important | Normal | Owner | **Its own button** |
| 6 | Anything else | Normal | Owner | **The small weekly batch** |

- Rows 1, 3 and 4 never widen what agents are allowed to do. Rows 3 and 4 never cover a standard, policy, heuristic or decision record, even as a documents-only change.
- Row 4 keeps the exceptions of [ADR 0019](../decisions/0019-pull-model-and-plan-approved-merges.md). For a piece, publishing, new rules, security decisions and what players would notice beyond the description still go to the owner. A plan item that row 4 leaves out counts as important.
- "By itself" means without a button, not without the quality gates. Work pulled while the owner is away stays a draft for the morning card, documents and tests too (ADR 0024).
- A yes covers only what its button named: one change ([TPM SOP](ai_role_TPM.md), section 1), one piece or one list.
- The weekly batch holds ideas and finished changes. A change that blocks other work counts as important.
- The table never overrides an invariant or the no-change window (TPM SOP, section 4).

## 5. Emergency change

It carries out a plan rated and authorized before; nothing is rated again:

| What is done | The plan |
|---|---|
| Undo the change that broke it | The change's remediation plan (a merge older than ADR 0031: one revert) |
| Stop an agent that does harm, or cut its permissions | The stop that the agent's design names ([agent lifecycle](agent-lifecycle-standards.md), section 8) |
| Revoke or contain a leaked secret | [Secrets standard](secrets-management-standards.md), section 8 |

- **Limits of every undo:** only back to the last state that passed its tests, never with new code, automatic tests first (for a merge also the merge gate). Reviews come after.
- Publishing stays with the owner: a broken release goes there at once.
- An undo or stop in no plan, or whose plan no longer fits (other work stands on the change), is a new change: tell the owner at once, then section 4.
- **Tell at once:** what broke, what was undone, what is still broken.
- **Post-implementation review within a day:** the cause, and why no check caught it. Repairs go through the table.

## 6. How a standard change comes to be, and how it ends

1. **Done as a normal change,** each time with the owner's yes.
2. **Proposed after 10 clean ones in a row, done the same way** (an estimate, ADR 0031). Clean: not undone, no urgent repair, nothing beyond its description. The owner may say yes earlier; agents don't ask. A kind with high consequences is never proposed.
3. **Approved on a button** that also shows the exact list and what the check can't tell: the standing approval.
4. **Suspended at the first failure:** undone, urgently repaired, or outside the list. That kind goes back to the button; a post-implementation review follows.
5. **Decided by the owner on a button:** the same list with the cause mended, a narrower list, or withdrawn (the count restarts at zero). Two vetoes also bring a kind here.

## 7. On the button

The button names type, four factors, how it is applied and undone (the remediation plan in one line), in at most 60 words (a standing approval's exact list not counted). Example:

> Clean-up: the job rules move into one table. **Normal change,** on no standing list. Important, not urgent; risk low, consequences low. Applied: one merge, after review and the full server test. Players notice nothing. Undone: one revert.
> - **Yes, merge it (Recommended)**
> - **Not now**

**The weekly batch** is one card with at most ten items, the oldest first. Above them: how they are applied. One line each: what, type, undo. The owner ticks what may go in (several choices, up to four items per question); the rest stays out.

A text that users read goes through "pattern before wording" before its button is written (ADR 0029; [design standard](design-standard.md), section 10).

## 8. How the table is tested

A change to the table changes its cases. I, U, R, C: the factors; H high, L low.

| Case | I U R C | Facts that decide | Row |
|---|---|---|---|
| A wrong line number in a document; a stricter test; a board row | L L L L | On the list, change model, quick plan | 3, standard |
| A fix for a stall players see; the list names documents and tests only | H L L L | Not on the list | 5, normal |
| The same fix; the list names small fixes too | H L L L | On the list, change model, quick plan | 3, standard |
| A refactoring that gathers rules into one table | H L L L | On no list | 5, normal |
| A dependency update; a script fix | L L L L | On no list | 6, normal |
| A feature of an approved plan | H L L L | In the approved plan | 4, normal |
| A plan item that is a release, is one-way or widens a permission | H L L H | Left out of row 4 | 5, normal |
| A new rule for agents, documents only | H L L H | A standard | 5, normal |
| A move to a new game version; nobody tried the way back | Not rated | No remediation plan | None: not ready |
| The default branch is broken; the revert is in the merge's plan | Rated before | Carries out a plan | 1, emergency |
| The same; the undo is in no plan, or it is mended with new code | H H L L | A new change, on no list | 5, normal |
| A release is broken; the way back is to publish another | H H L H | Publishing | 5, normal, at once |
| A leaked key is revoked; a harmful agent is stopped as its design says | Rated before | Carries out a plan | 1, emergency |
| A data conversion in a hurry, its way back tried | H H H H | Both high | 2, only suggested |
| A change nobody can rate | H H H H | Nothing known | 2, only suggested |
