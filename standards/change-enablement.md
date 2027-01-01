# Change enablement: what type a change is, who authorizes it, how it is applied

Open before a change is merged, applied or put on a button. Version 1.0, 2027-01-01 (ADR 0031). Terms: [glossary.md](glossary.md).

Disposition: **Adopt** ITIL change enablement. **Adapt** its risk assessment: the owner's four factors replace a single level of risk.

## 1. Two questions, one table

Every change is triaged by its **impact** (section 2) and by **the way it is applied** (section 3). The type is a result of section 4: no session picks it.

## 2. Impact: the owner's four factors

Each is high or low. **Importance:** what the change brings. **Urgency:** whether each day of waiting costs something. **Risk:** how likely it is to go wrong. **Consequences:** how bad it is if it does.

The owner's rules (2027-01-01):
- All four high: an automatic no, only suggested.
- Risk and consequences both high: agents never try it, only suggest it.
- Otherwise important: its own button.
- Everything else: a small weekly batch.
- Anything that changes what agents are allowed to do always counts as high consequence.
- Nothing is tried without asking.

How we read them:
- For a standard change the asking is done once: the yes to the exact list.
- **Reading, for the owner to confirm:** an important change on a standing list merges without its own button (row 3 before row 5).

How to rate (ADR 0031):
- A change without a quick, proven undo, or one that reaches players or a live system as it is applied, has high consequences.
- A factor nobody can rate is high. When two raters differ, the higher counts.
- Changes that merge together are rated as one, by the highest.

## 3. The way it is applied: five facts

| Fact | Yes when |
|---|---|
| Change model | This kind of change has written steps, was done that way before, and has tests |
| Quick, proven undo | One revert or command brings everything back, without converting data, and has worked for this kind before |
| On the list | The exact list of a standing approval covers all of it. The session holds the change against the list, and doubt means no. Once ADR 0028 is in force, the merge gate checks what a script can |
| Live at once | Applying it reaches players or a running system. A merge doesn't, when a release stands in between |
| Broken now | The default branch, a release or a running system fails now, a secret is exposed, or an agent does harm |

A fact nobody can show counts as the answer that leads to the owner.

## 4. The decision table

The first matching row wins.

| # | When | Change type | Change authority | Path |
|---|---|---|---|---|
| 1 | Risk and consequences are both high (a leaked secret goes to row 2) | Normal, not authorized | Owner | **Only suggested.** If something is broken now, tell the owner at once |
| 2 | Broken now, and the change is a containment from section 5 | Emergency | Owner, in advance, for that list | **Fix first, tell at once, review after** |
| 3 | On the list, with a change model and a quick, proven undo; not live at once; risk and consequences both low | Standard | Owner, in advance, for that list | **Merges by itself,** listed in the report for a veto |
| 4 | An item of an approved execution plan, or the one named piece the owner approved from its description; it does only what that says; quick, proven undo; no release, not live at once | Normal | Owner, with the plan or piece | **Merges by itself,** listed in the report for a veto |
| 5 | Important | Normal | Owner | **Its own button** |
| 6 | Anything else | Normal | Owner | **The small weekly batch** |

- Rows 2 to 4 never widen what agents are allowed to do. Rows 3 and 4 never cover a standard, policy, heuristic or decision record, even as a documents-only change.
- Row 4 keeps the exceptions of [ADR 0019](../decisions/0019-pull-model-and-plan-approved-merges.md). For a piece, publishing, new rules, security decisions and what players would notice beyond the description still go to the owner. A plan item that row 4 leaves out counts as important: its plan waits for it.
- "By itself" means without a button, not without the quality gates. Work pulled while the owner is away stays a draft for the morning card, documents and tests too (ADR 0024).
- A yes covers only what its button named: one change ([TPM SOP](ai_role_TPM.md), section 1), one piece (row 4) or one list (row 3).
- The weekly batch holds ideas and finished changes alike (section 7). A change that blocks other work counts as important (row 5).
- The table never overrides an invariant or the no-change window (TPM SOP, section 4).

## 5. Emergency change

Containments on the list:

| Containment | Authority |
|---|---|
| Revoke or contain a leaked secret | In force: [secrets standard](secrets-management-standards.md), section 8 |
| Stop an agent that does harm, or cut its permissions | In force where the agent's design says when and by whom ([agent lifecycle](agent-lifecycle-standards.md), section 8) |
| Revert the merge that broke the default branch, only back to the last state that passed its tests, never with new code | In force: the owner, 2027-01-01 (ADR 0031) |

- **Open, for the owner:** whether a containment with high risk and high consequences may still go first. Until then row 1 stops it: tell the owner at once and wait, except for a leaked secret.
- CI and the merge gate come before a revert, the other reviews and the owner's look after it.
- **Tell at once:** what broke, what was undone, what is still broken.
- **Post-implementation review within a day:** the cause, why no check caught it, and whether it was one. The real repair goes through the table.

## 6. How a standard change comes to be, and how it ends

1. **Done as a normal change,** each time with the owner's yes.
2. **Proposed after 10 clean ones in a row, done the same way** (an estimate, ADR 0031). Clean: not undone, no urgent repair, nothing beyond its description. The owner may say yes earlier; agents don't ask. A kind with high consequences is never proposed.
3. **Approved on a button** that also shows the exact list and what the check can't tell: the standing approval.
4. **Suspended at the first failure:** undone, urgently repaired, or outside the list. That kind goes back to the button at once; a post-implementation review follows.
5. **Decided by the owner on a button:** the same list with the cause mended, a narrower list, or withdrawn. After a withdrawal the count starts at zero. Two vetoes also bring a kind here.

## 7. On the button

The button names the change type, the four factors, how it is applied and how it is undone, in at most 60 words (a standing approval's exact list not counted). Example:

> Clean-up: the job rules move into one table. **Normal change,** on no standing list. Important, not urgent; risk low, consequences low. Applied: one merge, after review and the full server test. Players notice nothing. Undone: one revert.
> - **Yes, merge it (Recommended)**
> - **Not now**

**The weekly batch** is one card with at most ten items, the oldest first. Above them: how they are applied. Each item is one line: what, type, undo. The owner ticks what may go in (several choices at once, up to four items per question); the rest stays out.

A text that users read goes through "pattern before wording" first (ADR 0029; [design standard](design-standard.md), section 10); only then is its button written.

## 8. How the table is tested

A change to the table changes its cases too. I, U, R, C: the four factors; H high, L low.

| Case | I U R C | Facts that decide | Row |
|---|---|---|---|
| A wrong line number in a document; a stricter test; a board row | L L L L | On the list, change model, undo | 3, standard |
| A fix for a stall players see; the list names documents and tests only | H L L L | Not on the list | 5, normal |
| The same fix; the list names small fixes too | H L L L | On the list, change model, undo | 3, standard |
| A refactoring that gathers rules into one table | H L L L | On no list | 5, normal |
| A refactoring that names log sentences once; a dependency update; a script fix | L L L L | On no list | 6, normal |
| A feature of an approved plan | H L L L | In the plan, undo | 4, normal |
| A plan item that is a release, has no undo or widens a permission | H L L H | Left out of row 4 | 5, normal |
| A new rule for agents, documents only | H L L H | A standard | 5, normal |
| A one-way move to a new game version, not tested | H L H H | No undo | 1, only suggested |
| The default branch is broken; revert the merge that did it | H H L L | A containment in force | 2, emergency |
| The same; mend it with new code | H H L L | No containment, on no list | 5, normal |
| A leaked key is revoked, even when that is risky | H H H H | The secrets standard | 2, emergency |
| A harmful agent loses a permission, as its design says | H H L H | A containment in force | 2, emergency |
| A containment that is itself risky, no secret leaked | H H H H | Open; the stricter reading | 1, only suggested |
| A change nobody can rate | H H H H | Nothing known | 1, only suggested |
