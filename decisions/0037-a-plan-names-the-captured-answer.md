# 0037. A plan names the owner's captured answer, and the merge gate compares the two

- Status: Accepted (owner, 2027-01-01, on a button: "Yes, build it (Recommended)"); amends [0028](0028-merge-gate-enforces-the-scope-of-a-plan.md) (the record of a plan); first use of [0034](0034-layered-controls.md)
- Date: 2027-01-01
- Decider: owner

## Context

ADR 0028 lets the merge gate enforce the record of a plan. ADR 0034 asks for a contract with a closed list as one layer of every limit. This record makes the plan's record such a contract: it may allow what the owner's answer allowed, and a list of paths stays closed whatever it says.

## Decision

- **The card shows what is enforced.** Its question names the plan, "(plan <plan>@<version>)". The option that approves starts with "Yes", and its text holds the closed list as the gate reads it: the repository, an end if there is one, each kind with its paths, and the paths that stay the owner's. The form is in the header of `plan_scope.py`.
- **The answer is captured, not copied out.** Whoever runs the orchestrator saves each answered approval card as one line of JSON (question, options, answer, notes, id) in a file beside the plan records. The id is made from the content. How the line is captured is the project's own.
- **A plan names its answer** in the required field `answer_id`. Its question, answer and list must be the captured words, and its repository, end, kinds and paths, compared one by one, those on the card.
- **Only a chosen "Yes" approves.** Another option or a typed answer backs no plan, and neither does a yes with words added beside it: the card is asked again with them in it.
- **Where a kind is allowed, `owner_only` is required** and covers decision records, rule files for agents, `.claude` and `.github`.
- **No kind's own paths cover** a workflow, a rule file or the decision records at the root; those of documents and tests don't cover main code either. The gate tries sample paths against the record, and never counts a file under `src/main/` as a document or a test.
- **Any doubt means no:** an answer that is missing, changed, unreadable or marked "not captured" merges nothing.
- **One schema.** The fields join the record of ADR 0028; there is no second format.

| Element | Standard and term | Disposition | Reason |
|---|---|---|---|
| The plan's record as a contract | Design by contract (Meyer): precondition and invariant | Adapt | As in ADR 0034 |
| An id made from the content | Content addressing, as git names its objects | Adopt | A changed line no longer fits its id |
| Canonical JSON for the id | RFC 8785 (JSON Canonicalization Scheme) | Adapt: sorted keys, no spaces, UTF-8 | The line holds texts, lists and true or false, no fractions; the language's own writer is enough |
| One object per line | JSON Lines | Adopt | It grows by appending |

## Consequences

- A plan in use needs a captured answer before its next merge. A plan from before this rule needs a new card.
- The card is written before it is asked, with the list in the option's text. Few, wide paths keep it short.
- A changed plan needs a new card, a narrower one too.
- A project that uses the plugin keeps the answers file beside its plan records (`answers_path` at the top of `merge-gated.sh`).

**Why the rule exists, and when to look at it again** (ADR 0033): a yes counts for what the owner read. Look again when the forge can record the owner's approval itself.

**Measure:** plans in use whose words equal a captured answer, counted at each release review. Target: all.

**Undo:** revert the merge, and take `answer_id` out of the records in the same step.
