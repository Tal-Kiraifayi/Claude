# 0035. A plan names the owner's captured answer, and the merge gate compares the two

- Status: Accepted (owner, 2027-01-01, on a button: "Yes, build it (Recommended)"); amends [0028](0028-merge-gate-enforces-the-scope-of-a-plan.md) (the record of a plan); first use of [0034](0034-layered-controls.md)
- Date: 2027-01-01
- Decider: owner

## Context

ADR 0028 lets the merge gate enforce the record of a plan. ADR 0034 asks for a contract with a closed list as one layer of every limit. This record makes the plan's record such a contract: it may allow what the owner's answer allowed, and a list of paths stays closed whatever it says.

## Decision

- **The answer is captured, not copied out.** Whoever runs the orchestrator saves each answered button as one line of JSON (question, options, answer, notes, id) in a file beside the plan records. The id is made from the content. The format is in the header of `plan_scope.py`; how the line is captured is the project's own.
- **A plan names its answer** in the required field `answer_id`. Its question, answer, list and notes must be the captured words; the list is the text of the option the owner chose.
- **Where a kind is allowed, `owner_only` is required** and covers decision records, rule files for agents, `.claude` and `.github`.
- **Documents and tests never cover** main code, a workflow or a rule file. The gate tries sample paths against the record, and never counts a file under `src/main/` as either.
- **Any doubt means no:** an answer that is missing, changed, unreadable or marked "not captured" merges nothing.
- **One schema.** The fields join the record of ADR 0028; there is no second format.

| Element | Standard and term | Disposition | Reason |
|---|---|---|---|
| The plan's record as a contract | Design by contract (Meyer): precondition and invariant | Adapt | As in ADR 0034 |
| An id made from the content | Content addressing, as git names its objects | Adopt | A changed line no longer fits its id |
| Canonical JSON for the id | RFC 8785 (JSON Canonicalization Scheme) | Adapt: sorted keys, no spaces, UTF-8 | The line holds texts, lists and true or false, no fractions; the language's own writer is enough |
| One object per line | JSON Lines | Adopt | It grows by appending |

## Consequences

- A plan in use needs a captured answer before its next merge. A plan from before this rule needs one confirmation by the owner.
- The list must stand in the text of the option the owner chooses. An answer typed freely authorizes one change, not a standing plan.
- A project that uses the plugin keeps the answers file beside its plan records (`answers_path` at the top of `merge-gated.sh`).

**Why the rule exists, and when to look at it again** (ADR 0033): a yes counts for what the owner read. Look again when the forge can record the owner's approval itself.

**Measure:** plans in use whose words equal a captured answer, counted at each release review. Target: all.

**Undo:** revert the merge, and take `answer_id` and `notes` out of the records in the same step.
