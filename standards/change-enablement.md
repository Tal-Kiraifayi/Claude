# Change enablement: what type a change is, who authorizes it, how it is applied

Open this page before a change is merged or applied, and before a change goes to the owner on a button. Version 1.0, 2027-01-01 (ADR 0031). Terms: [glossary.md](glossary.md).

Disposition: **Adopt** ITIL change enablement (change types, change authority, change model, post-implementation review). **Adapt** its risk assessment: the owner's four factors replace a single level of risk.

## 1. Two questions, one table

Every change is triaged by its **impact** (section 2, four factors) and by **the way it is applied** (section 3, five facts). Section 4 turns the answers into a change type, a change authority and a path. The type is a result: no session picks it.

## 2. Impact: the owner's four factors

Each is high or low. **Importance:** what the change brings. **Urgency:** whether each day of waiting costs something. **Risk:** how likely it is to go wrong. **Consequences:** how bad it is if it does.

The owner's rules (2027-01-01):
- All four high: an automatic no, only suggested.
- Risk and consequences both high: agents never try it, only suggest it.
- Otherwise important: its own button.
- Everything else: a small weekly batch.
- Anything that changes what agents are allowed to do always counts as high consequence.
- Nothing is tried without asking. (For a standard change the asking is done once: the owner says yes to the exact list.)

How to rate (ADR 0031):
- A change without a quick, proven undo, or one that reaches players or a live system as it is applied, has high consequences.
- A factor nobody can rate is high. When two raters differ, the higher counts.
- Changes that merge together are rated as one, by the highest.

## 3. The way it is applied: five facts

| Fact | Yes when |
|---|---|
| Change model | This kind of change has written steps, has been done that way before, and has tests that show it works |
| Quick, proven undo | One revert or one command brings everything back, no data has to be converted, and it has worked for this kind before |
| On the list | The exact list of a standing approval covers all of it. The merge gate decides what it can check; the session holds the rest against the list, and doubt means no |
| Live at once | Applying it reaches players or a running system. A merge alone doesn't, when a release stands in between |
| Broken now | The default branch, a release or a running system fails at this moment, or a secret is exposed |

A fact nobody can show counts as the answer that leads to the owner.

## 4. The decision table

The first matching row wins.

| # | When | Change type | Change authority | Path |
|---|---|---|---|---|
| 1 | Risk and consequences are both high | Normal, not authorized | Owner | **Only suggested.** If something is broken now, tell the owner at once |
| 2 | Broken now, and the change is a containment from section 5 | Emergency | Owner, in advance, for that list | **Fix first, tell at once, review after** |
| 3 | On the list, with a change model and a quick, proven undo; not live at once; risk and consequences both low | Standard | Owner, in advance, for that list | **Merges by itself,** listed in the report for a veto |
| 4 | An item of an approved execution plan, or a piece the owner approved from its description, and it does only what that says | Normal | Owner, with the plan | **Merges by itself,** listed in the report for a veto |
| 5 | Important | Normal | Owner | **Its own button** |
| 6 | Anything else | Normal | Owner | **The small weekly batch** |

- Rows 2 to 4 never cover a change to what agents are allowed to do. Row 4 keeps the exceptions of [ADR 0019](../decisions/0019-pull-model-and-plan-approved-merges.md).
- "By itself" means without a button, never without the quality gates.
- A yes on a button covers that one change, as the [TPM SOP](ai_role_TPM.md) says in section 1.
- The weekly batch of row 6 is one button a week with the list. It holds ideas and finished changes alike. A change that blocks other work counts as important (row 5).
- The table gives no permission that an invariant withholds (for example settings the owner must name). The change schedule is the no-change window (TPM SOP, section 4).

## 5. Emergency change

Containments on the list:

| Containment | Authority |
|---|---|
| Revoke or contain a leaked secret | In force: [secrets standard](secrets-management-standards.md), section 8 |
| Stop an agent that does harm, or cut its permissions | In force where the agent's design names the condition and who may do it ([agent lifecycle](agent-lifecycle-standards.md), section 8) |
| Revert the merge that broke the default branch, only back to the last state that passed its tests, never with new code | In force: the owner, 2027-01-01 (ADR 0031) |

- CI and the merge gate come before a revert, the other reviews and the owner's look after it.
- **Tell at once:** what broke, what was undone, what is still broken.
- **Post-implementation review within a day:** the cause, why no check caught it, and whether it was an emergency. The real repair is a change of its own and goes through the table.

## 6. How a standard change comes to be, and how it ends

1. **Done as a normal change,** each time with the owner's yes.
2. **Proposed after 10 clean ones in a row, done the same way** (10 is an estimate; reason in ADR 0031). Clean: not undone, no urgent repair, nothing beyond its description. The owner may say yes earlier; agents don't ask earlier. A kind with high consequences is never proposed.
3. **Approved on a button** that shows the exact list, how it is applied and undone, and what the check can't tell. That yes is the standing approval.
4. **Suspended at the first failure:** one was undone, needed an urgent repair, or fell outside the list. That kind goes back to the button at once, and a post-implementation review follows.
5. **Decided by the owner on a button:** the same list with the cause mended, a narrower list, or withdrawn. After a withdrawal the count starts at zero. Two vetoes of the same kind also bring it here.

## 7. On the button

The button names the change type, the four factors, how it is applied and how it is undone, in at most 60 words. Example:

> Clean-up: the job rules move into one table. **Normal change,** on no standing list. Important, not urgent; risk low, consequences low. Applied: one merge, after review and the full server test. Players notice nothing. Undone: one revert.
> - **Yes, merge it (Recommended)**
> - **Not now**

When the change is a text or a message that users read, the situation, its cause, the industry pattern with its source and what the reader can do are named first, in the design (ADR 0029; [design standard](design-standard.md), section 10). Only then is the button written.

## 8. How the table is tested

One case or more per row; a change to the table changes its cases too. I, U, R, C are the four factors; H high, L low.

| Case | I U R C | Facts that decide | Row |
|---|---|---|---|
| A wrong line number in a document | L L L L | On the list, change model, undo | 3, standard |
| A stricter test | L L L L | The same | 3, standard |
| A change of a board row | L L L L | The same | 3, standard |
| A fix for a stall players see; the list names documents, tests and comments only | H L L L | Not on the list | 5, normal |
| The same fix; the list names small fixes too | H L L L | On the list, change model, undo | 3, standard |
| A fix in the release script; the list names small fixes to the game only | L L L L | Not on the list | 6, normal |
| A refactoring that gathers rules into one table | H L L L | On no list | 5, normal |
| A refactoring that names log sentences once | L L L L | On no list | 6, normal |
| Both refactorings in one merge | H L L L | On no list | 5, normal |
| A feature of an approved plan | H L L L | In the plan | 4, normal |
| A plan item that also widens a permission | H L L H | Changes what agents may do | 5, normal |
| A new rule for agents | H L L H | The same | 5, normal |
| A release, by the tested steps | H L L H | Live at once | 5, normal |
| A one-way move to a new game version, tested first | H L L H | No undo | 5, normal |
| The same, not tested | H L H H | No undo | 1, only suggested |
| A dependency update | L L L L | On no list | 6, normal |
| The default branch is broken; revert the change that did it | H H L L | Broken now, a containment in force | 2, emergency |
| The default branch is broken; mend it with new code | H H L L | No containment, on no list | 5, normal |
| A leaked key is revoked | H H L H | Broken now, a containment in force | 2, emergency |
| Converting stored data in a hurry | H H H H | No undo | 1, only suggested |
| A kind of change nobody can rate | H H H H | Nothing known | 1, only suggested |
