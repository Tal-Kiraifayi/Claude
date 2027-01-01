# 0031. A change gets its type from its impact and from the way it is applied

- Status: Accepted (owner, 2027-01-01, on three buttons; their words are under Decision; plan `change-types@2027-01-01`); amends [0019](0019-pull-model-and-plan-approved-merges.md) in one word (a plan-approved merge is a normal change, approved in advance)
- Date: 2027-01-01
- Decider: owner

(0027 and 0028 are taken on other branches.)

## Context

The owner, 2027-01-01, typed on a button that asked for two code clean-ups rated on the four factors: "I'm noticing that we're not using it, so we should probably add it where we need to in the SOP to give it shape and ontology and design pattern, which is that when we're using the system to triage the impact of that change, we should also be considering the way that it's being applied. So I'm referring to the project management principle of standard changes versus change management changes. And I think we need to establish the standards and then the ontology of how to talk about those so that we can be consistent in our process."

ITIL's change types were already in seven of our pages, each with its own half of a definition, and none was joined to the owner's four factors.

**What the owner most likely means (our reading):** ITIL's standard change, authorized in advance, against the normal change, which goes through change management each time. Project management has the same split under other names (below).

### What the standards say

| Source | What it gives | Opened? |
|---|---|---|
| ITIL 4, change enablement | A change is "the addition, modification, or removal of anything that could have a direct or indirect effect on services". Purpose: assess risk, authorize, manage the schedule | The practice guide is paid and was not opened. Quoted by [AWS](https://docs.aws.amazon.com/wellarchitected/latest/change-enablement-in-the-cloud/change-enablement-in-itil4.html), opened |
| The three types | Standard: low risk, pre-authorized, common, by a known procedure. Normal: everything else, assessed and authorized. Emergency: as soon as possible; approval may come faster or afterwards | Secondary, opened: [ServiceNow](https://www.servicenow.com/docs/r/xanadu/it-service-management/change-management/change-types.html), [Splunk](https://www.splunk.com/en_us/blog/learn/change-management.html) |
| Change authority | A person, a team or an automated mechanism, chosen by risk | Secondary, opened: [ITSM.tools](https://itsm.tools/change-enablement/). No official wording found |
| Change model, change schedule, post-implementation review | Used as in ITIL 4 | From memory; the opened pages name them without defining them |
| How a change becomes standard | A "proven history of success"; proposed from a change that did not fail; the template is watched, and retired or withdrawn for a time after failures. No number of successes is given | One public [process guide](https://watech.wa.gov/sites/default/files/2024-12/ITSM%20-%20Change%20-%20Process%20Guide.pdf) (Washington State, on ServiceNow), opened |
| Remediation plan | Remediation is the umbrella, back-out one form of it. Before authorizing, the change authority "needs to ensure that there is a plan to revert to the initial state", and the plan is tested. "No change should be approved without having explicitly addressed the question of what to do if it is not successful"; what can't be backed out needs another way to remedy it | Secondary, opened: [Advisera](https://advisera.com/20000academy/blog/2017/06/13/what-is-the-remediation-procedure-and-back-out-in-the-itiliso-20000-change-management-process/) (also names it a requirement of ISO 20000), [Master of Project](https://blog.masterofproject.com/itil-remediation-plan). Whether ITIL 4 still uses the term officially: not confirmed |
| ITIL Version 5 | The names of the 34 practices are unchanged, the practice guides may differ a lot | Secondary, opened: [ITSM.tools](https://itsm.tools/itil-version-5-vs-itil-4-key-changes/). Nothing public found on whether the three types changed |
| PMBOK, integrated change control | Changes to a project's baselines go through one control system, often with a board. It may allow automatic approval of defined categories, which are still recorded, and needs a way for emergencies | The 2000 edition's section 4.3, opened as a [copy](https://www.cin.ufpe.br/~if717/Pmbok2000/pmbok_v2/wbs_4.3.html); the current edition was not |
| PRINCE2, issues | A request for change alters an approved baseline; the change authority decides on it, within a budget if it has one | Secondary, opened: [PRINCE2 wiki](https://prince2.wiki/theme/change); the manual was not |
| ISO/IEC 20000-1:2018 | Requires a change management process (clause 8.5.1, from memory) | Not opened: the publisher's page refused the request |
| DORA, [streamlining change approval](https://dora.dev/capabilities/streamlining-change-approval/) | Review by peers during development. No evidence that formal external approval goes with fewer failed changes; heavy approval slows delivery. The regular path should be fast enough for emergencies | Opened |

**In short:** project change control asks whether the agreed scope may change; ITIL asks whether a change may go into a running service, and how. Our merges are the second kind. Our execution plan is the first: what leaves the plan goes back to the owner.

### Today's practice, typed

| Kind of change | Type | The yes comes from | How it is applied | How it is undone | What enforces it |
|---|---|---|---|---|---|
| 1. Documents only | Standard | Standing approval (ADR 0024) | Merge after the quality gates | Revert | Merge gate; its list only once ADR 0028 is in force, until then the session |
| 2. Tests only | Standard | The same | The same | Revert | The same; whether a test is stricter, the session judges |
| 3. Small behaviour fix | Standard on a list that names it, else normal | Standing approval per project | The same, with the full server test | Revert | The same; "small", the session judges |
| 4. Refactoring without a behaviour change | Normal | The plan, or a button | The same | Revert | CI, reviews |
| 5. Feature in an approved plan | Normal | The approved plan | The same | Revert; after a release, a new release | Merge gate records the plan |
| 6. Release | Normal | A button | Release script, from a tag | Only by publishing an older or a new release, so the owner decides, at once if it is broken; players may have it already | Release script |
| 7. Decision record | Normal | A button; writing down the owner's own words needs no second one | Merge | Revert, or a record that supersedes it | Review only |
| 8. SOP rule | Normal, high consequences | A button | Merge; sessions load it at their next start | Revert | Review only |
| 9. What agents may do | Normal, high consequences | The owner's own words | Settings, hooks, rules | The setting back | Permission system; partly prose |
| 10. Dependency update | Normal | A button | Merge, full test | Revert | CI |
| 11. New game version | Normal, one-way | A button, after a report (ADR 0017) | One-way move of the test world | The instance before it stays beside it | Version check at start |
| 12. Revert of a broken default branch | Emergency | The yes to the change it undoes, by its remediation plan | Merge of a revert | Revert of the revert | CI, merge gate |
| 13. Security fix | Normal; in a plan when heuristic H8 fits. Revoking a leaked secret: emergency | The plan, a button, or the secrets standard | Merge; revocation at the issuer | Revert; for a revocation, a new key | Security review |
| 14. Board update | Standard | The owner's exception for board rows | Direct push | Revert | Board rules; a script reads the rows |
| 15. Setting on a PC | Normal, live at once | The named plan, or the owner names the setting | On the machine | The old value, recorded first | Permission system; partly prose |
| 16. A session moves to a newer model | Standard | ADR 0023 | Clean handover | Start on the older model | Decision table in `model-upgrade.md` |

**Where practice and type disagree:**

1. **Seven behaviour fixes were merged as standard changes on a list that named none.** They were normal changes without authorization. The owner kept them afterwards and approved a wider list. On that list, by our reading, four of the seven would be standard; one shows players a new sentence, so it is in doubt and goes to the owner; two change scripts and stay normal.
2. **Plan-approved merges were called standard changes** (ADR 0019). A standard change is one kind, done the same way each time. A feature is new each time: it is a normal change that the owner approved early, with its plan. Nothing changes in the path.
3. **"Fixes for something broken go at once"** was practised without an authority: no page said who may revert without a yes.
4. **No rule said what ends a standing approval after a failure.** Only ADR 0019 had one, for a whole project.
5. **No page asked for a remediation plan before the yes.** "One revert" stood on many buttons out of habit, not by a rule.
6. **Refactoring has no list,** though ten steps of one went in the same way without an undo (see below).

## Options considered

1. **One decision table: the owner's factors and the way of applying go in; type, authority and path come out.** Chosen.
2. **A second matrix for the way of applying, beside the owner's.** Not chosen: two tables can contradict each other, and the owner would read two results.
3. **Only define ITIL's types in the glossary.** Not chosen: the word would still be picked by the session that merges, as in the seven fixes.
4. **ITIL's single level of risk instead of the four factors.** Not chosen: the owner's factors are decided, and keep "likely" and "bad" apart.
5. **A change advisory board of several agents.** Not chosen: DORA found no gain from outside approval, and the owner's decisions are already the constraint.

## Decision

- `standards/change-enablement.md` is the one page on change types. The other pages point to it.
- The owner's rules on the four factors stand there unchanged; our readings stand apart from them. The change type is a column of the result.
- **No change is applied without a remediation plan,** written and rated before the change is authorized (section 1). The emergency undo carries out that plan and is not rated again; an undo in no plan is a new change. The limits the owner set for a merge (last state that passed its tests, no new code, automatic tests first) hold for every emergency undo, and publishing stays with the owner.
- New in it: how to rate (section 2), the emergency row, 10 clean changes before agents propose a standard change, suspension at the first failure.

**The owner's matrix** (2027-01-01, as the decision log holds it). Typed, on rating ideas: "a Eisenhower style matrix", "assess it based on 4 factors, which is importance, urgency, risk, and consequences". All four high: "that's an automatic no, but you can suggest the idea for us to implement, and you would just classify it as a 4 high". Important, not urgent, low risk, low consequence: "if you suggested it, I would more than likely just go with it" (still asked each time). Then on a button, for the other combinations, "Yes, use them (Recommended)". The option, as the log records it (not in quotes there): high risk and high consequence: agents never try it, only suggest it; otherwise, if important: its own button; everything else: a small weekly batch; anything that changes what agents are allowed to do always counts as high consequence; nothing is ever tried without asking.

**The yes at the start of a piece** (row 4; owner, 2026-12-29, on a button, for two projects). Question: may the yes "come when a piece of work starts, so it merges by itself once every check has passed?" Answer: "Yes, at the start (Recommended)": "You approve the piece from a short description. It then merges after its review, the automatic reviews and all tests, and I list it so you can have it undone. I still ask first about anything players would notice that wasn't in the description, and about publishing, new rules and security decisions. You'd no longer see each finished change before it goes in." It covers the one piece named.

The words of the options the owner picked for this record:

| Question | Owner's answer |
|---|---|
| The change types as a whole. Asked with it: after 10 clean changes of one kind agents may propose it as standard; at the first failure it goes back to the owner's button | "Yes, all of it (Recommended)": "Every button from now on names the type, how it's applied and how it's undone. Your matrix stays word for word. Undo: one revert." |
| Emergency: undo a merge that broke a project's main version first and tell right after; only back to the last state that passed its tests, never a repair with new code; automatic tests still run before it | "Yes, undo only (Recommended)": "You hear at once what broke and what was undone. Within a day you get the cause. The real repair goes the normal way." |

**The weekly batch covers finished changes too** (owner, 2027-01-01, on a button: "Yes, one batch a week (Recommended)": "One button a week with the list. A change that blocks other work counts as important and gets its own button."). The matrix was first made for ideas (heuristic H7).

**The remediation plan** (owner, 2027-01-01, typed, asked whether an emergency undo or stop that is itself high risk with high consequences may go first): "I would think if you're using the change process and hygiene correctly, that an emergency undo or stop wouldn't be a high-risk procedure that we don't already know about, because we shouldn't be making this kind of a change without a rollback plan." So the question falls away: the case was a symptom, and the missing rule the cause.

**An important change on a standing list needs no button of its own** (our reading, open at first; confirmed by the owner, 2027-01-01, on a button: "The list wins (Recommended)": "It merges after review and all tests and is listed for you. Only changes with low risk and low consequences can use a list.").

**Why 10 (an estimate).** With no failure in n changes, the true failure rate is, with 95% confidence, below 45% for n = 5, 26% for n = 10 and 14% for n = 20. Ten is enough here because a failure costs one revert and every change still passes the quality gates; twenty would keep the owner as the constraint for longer. One project made ten steps of a refactoring in three days, so ten is soon reached. To be checked against the measures.

## Alignment

| Element | Standard and term | Disposition | Reason |
|---|---|---|---|
| Three types | ITIL change enablement: standard, normal, emergency change | Adopt | Known terms, already used here |
| Who authorizes | Change authority (ITIL, PRINCE2) | Adopt | Always the owner; in advance for rows 1, 3 and 4 |
| Impact | ITIL risk assessment; likelihood and consequence (ISO 31000, from memory); Eisenhower matrix | Adapt | The owner's four factors, decided |
| Routing | Decision table, first match (DMN) | Adopt | As our other tables. The last row also reaches the owner |
| Standing approval with its list | Standard change, change model; automatic approval of defined categories (PMBOK) | Adopt | The list is enforced once ADR 0028 is in force |
| From normal to standard | Proven history, proposal, withdrawal (public process guide) | Adapt | No source gives a number; ours is an estimate |
| Way back | Remediation plan, back-out plan (ITIL, ISO/IEC 20000-1) | Adopt | "Rollback plan", the owner's word, is an alias |
| Emergency | Emergency change; post-implementation review | Adapt | Only plans authorized before, and CI stays in front of a revert; ITIL leaves the extent open |
| Approval | DORA: peer review, no outside board | Adopt | Fresh reviewer and Codex are the peers |
| Plan against change | Integrated change control (PMBOK) | Adopt, in meaning | What leaves an approved plan goes back to the owner |

## Consequences

- Each button names the type, the factors, the way it is applied and the undo. That is four more facts to read, within 60 words.
- Most of the table's facts are still judged by the session; the merge gate will check only the list, and that only once ADR 0028 is in force. A wrong "low" is the weak spot, so what is unknown counts as high.
- Nothing checks yet that a remediation plan is there: the reviewer and the session look for it. A merge from before this rule has none in writing; for it the owner's yes to "undo only" stands in: one revert.
- "Standard change" becomes narrower: reports count plan-approved merges as normal changes.
- The plugin's version and the SOP's version history are also touched on other open branches; whoever merges second sets them again.

## Measures

Baseline: the merge records of one project, 2026-12-25 to 2027-01-01, 144 merges that name their approval (Fact: the counts. The mapping to types is ours).

| Measure | Source | Baseline | Target |
|---|---|---|---|
| Share of changes by type | `Approved-Plan` trailers | Standing approvals 78 (54%), 7 of them beyond the list; plans 26 (18%); a yes of their own 40 (28%) | Own yes falls; beyond the list 0 |
| Yes answers for single changes, per day | The same | 5 (40 in 8 days) | Falls |
| Merged changes undone, by type | Commits titled "Revert" that undo a merged change | 0 (two such commits undid work inside a branch, before its merge) | No rise; a standard change undone suspends its kind |
| Changes authorized without a remediation plan | Pull requests and buttons, counted at each release review | Not measured | 0 |
| Emergencies without a post-implementation review | Retrospectives | None recorded | 0 |

Review at the next release review.

**Undo:** revert the commit. The sentences come back to their pages; no record depends on the new page.
