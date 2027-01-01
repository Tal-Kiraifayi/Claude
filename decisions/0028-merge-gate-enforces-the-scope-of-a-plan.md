# 0028. The merge gate enforces the scope of the owner's yes, not only the name of the plan

- Status: Proposed; amends [0019](0019-pull-model-and-plan-approved-merges.md) (merge as a standard change)
- Date: 2027-01-01
- Decider: owner

(0027 is taken by a draft on another branch.)

## Context

The owner allowed a standing plan for small fixes in Hallonia, on 2026-12-29: "Only comments, stricter tests, clearer test and script messages, and wrong wording in documents. Nothing a player would notice." The orchestrator then merged seven changes of behaviour on that plan's name (#536, #538, #541, #549, #555, #559, #563). On 2027-01-01 the owner called the missing check a failing of the SOP.

Root cause:
1. ADR 0019 says that anything outside the approved plan needs the owner's go, but that line lived in prose only.
2. The gate recorded the plan's name and said itself that it did not check the plan. The name looked like proof in every merge commit.
3. The owner's words were in a long notes file that nothing opened at the moment of the merge.
4. Every other gate (checks, reviews) asks whether a change is good, none whether it was allowed, so good changes passed.
5. This breaks the SOP's own rule that invariants are enforced in code, never only in instructions to a model (design standard, section 5).

## Options considered

1. **A record per plan, and a check of the real diff against it in the gate.** Chosen.
2. **The gate only prints the owner's words.** Not chosen: shown is not gated, which is how the gate itself began.
3. **CODEOWNERS with required reviews.** Not chosen: it works by path, and a comment and a code change share a path; all sessions also use the owner's one account.
4. **Labels for the kind of change.** Not chosen: the session that merges would set the label, so it is the same claim as the plan's name.
5. **Open Policy Agent.** Not chosen: a new tool and language for one rule, and telling comments from code would still be our own code.

## Decision

- **The record** is one TOML table per plan: repository, date, the owner's exact words, the kinds of change allowed (documents, tests, comments, behaviour), the paths that are documents and tests, paths that are the owner's alone, and an end if there is one. The file is kept under version control wherever the owner's words may be kept; its place is given to the gate. It changes by pull request, and the reviewer holds the kinds against the words, so that the session that merges cannot widen its own permission. The format is in the header of `plan_scope.py`.
- **The decision** is `plan_scope.py`: it reads the change from git, from the commit where the branch left its base to the approved head, and gives each file a kind. Comments are told from code in Java, Python, shell and Rust by comparing the whole file without its comments.
- **The enforcement** is `merge-gated.sh --plan`: it refuses before it waits for any check.
- **Default deny:** whatever is not proved to be a document, a test or a comment counts as behaviour; whatever cannot be read is refused, and the owner decides.
- **No kind for messages.** A message in code is a text like an address or a command, and the tag fix of #536 was exactly such a text. Messages in tests pass as tests; others go to the owner.

| Element | Standard and term | Disposition | Reason |
|---|---|---|---|
| Rule kept as reviewed data, apart from the script | Policy as code | Adopt | Curated, versioned logic (SOP, principle 2) |
| `plan_scope.py` decides, `merge-gated.sh` enforces | Policy decision point and policy enforcement point (XACML; NIST SP 800-162) | Adopt | Each part can be tested and changed alone |
| No match means no; `owner_only` beats every kind | Default deny; deny overrides (XACML combining algorithm) | Adopt | Fails closed |
| A plan that allows kinds of change | Standard change, change model (ITIL 4 change enablement) | Adopt | Already so in ADR 0019; the scope is now checked |
| Record format | TOML | Adopt | The language's own reader, comments allowed, a plan named twice is an error |
| Rule engine | Open Policy Agent | Deviate: plain Python | One rule; revisit when a third gate needs records |
| Path rules | CODEOWNERS, labels | Deviate: paths in the record | See options 3 and 4; revisit if sessions get accounts of their own |

## Consequences

- Each plan still in use needs a record before its next merge. A plan without one merges nothing.
- Some changes within the owner's words are refused: a clearer message in a script, a comment in a build file. They cost a button, not a wrong merge.
- The gate does not prove that: a changed test is stricter and not weaker; a document is true; a fix is small, on a plan that allows behaviour (those files are marked `JUDGE`); the record says what the owner said; or a merge without `--plan` has the owner's yes.
- Measure: merges on a plan whose files fall outside its words, counted at each release review from the `Approved-Plan` trailers. Before: 7. Target: 0. Refusals that the owner then allows are counted too; the same one three times is a candidate for a new kind.
