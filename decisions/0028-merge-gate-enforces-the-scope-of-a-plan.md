# 0028. The merge gate enforces the scope of the owner's yes, not only the name of the plan

- Status: Accepted (owner, 2027-01-01, on a button: "Yes, switch it on (Recommended)"); amends [0019](0019-pull-model-and-plan-approved-merges.md) (merges on a recorded approval); amended by [0037](0037-a-plan-names-the-captured-answer.md) (the plan names the captured answer)
- Date: 2027-01-01
- Decider: owner

(0027 is taken by a draft on another branch.)

## Context

The owner gave a standing approval for small fixes in Hallonia, on 2026-12-29: "Only comments, stricter tests, clearer test and script messages, and wrong wording in documents. Nothing a player would notice." The orchestrator then merged seven changes of behaviour on that plan's name (#536, #538, #541, #549, #555, #559, #563). On 2027-01-01 the owner called the missing check a failing of the SOP.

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

- **The owner sees the list that is enforced** (owner, 2027-01-01, on a button). A card for a lasting yes shows the exact list of what it allows, and that list is what the gate enforces.
- **The record** is one TOML table per plan: repository, date, the question, the answer and the list as the button showed them, and that list for the machine: the kinds of change (documents, tests, comments, behaviour), the paths of documents, of tests and of the behaviour that may change, the paths that are the owner's alone with everything below them, and an end if there is one. A record without its list is refused, so a yes from before this rule merges nothing until the owner has seen its list. The format is in the header of `plan_scope.py`.
- **Where the record comes from:** the gate reads it from GitHub, from one agreed repository and path, at the commit its default branch is at. Both stand at the top of `merge-gated.sh`; no option and no variable points elsewhere, and another place is a change to the script, by pull request. The repository is given by the id GitHub has for it, because it is private and the script public: without access the id leads nowhere. The gate prints place and commit to the caller, and writes the trailer `Approved-Records: <file name>@<commit>` into the merge commit. The trailer leaves out owner and repository, because the records may be private and the merge commit public: who has access can find the commit, who hasn't learns no name. A file on the machine is never taken, and a clone's own idea of `origin/main` is not either, because both can be changed by the session that merges. Tests replace the `gh` command, as they do for every other gate; there is no switch for a local file, so a test double opens nothing that is not open already.
- **The record changes by pull request,** and the reviewer holds kinds and paths against the list.
- **The decision** is `plan_scope.py`: it reads the change from git, and gives a kind to each file that the merge will change in the base. It builds the merge result itself (`git merge-tree`), because the base may have moved a file to the owner's folder since the branch left; a conflict is refused. Comments are told from code in Java, Python, shell and Rust by comparing the whole file without its comments.
- **The enforcement** is `merge-gated.sh --plan`: it refuses before it waits for any check, and right before the merge it refuses if the pull request's base has changed or the plan has ended or been withdrawn meanwhile.
- **Behaviour needs its own paths,** as documents and tests do: a plan that allows behaviour names where, so that a yes for what a companion does is not a yes for a release script. Everywhere is written out as `**`.
- **Default deny:** whatever is not proved to be a document, a test or a comment counts as behaviour; whatever cannot be read is refused, and the owner decides. A binary, emptied, removed or moved file counts as behaviour, and so does a shell script that may read itself (`$0`) or a Python file with inline metadata (PEP 723).
- **Allowed but not proved is marked `JUDGE`:** behaviour on a plan that allows it, every changed test, and every new document. The session that merges holds these against the list.
- **No kind for messages.** A message in code is a text like an address or a command, and the tag fix of #536 was exactly such a text. Messages in tests pass as tests; others go to the owner.

| Element | Standard and term | Disposition | Reason |
|---|---|---|---|
| Rule kept as reviewed data, apart from the script | Policy as code | Adopt | Curated, versioned logic (SOP, principle 2) |
| `plan_scope.py` decides, `merge-gated.sh` enforces | Policy decision point and policy enforcement point (XACML; NIST SP 800-162) | Adopt | Each part can be tested and changed alone |
| No match means no; `owner_only` beats every kind | Default deny; deny overrides (XACML combining algorithm) | Adopt | Fails closed |
| Merge on a standing approval with its exact list | Standard change (ITIL 4 change enablement) | Adopt | The owner authorized the list in advance; the gate checks what a script can |
| Merge of an item of an approved execution plan | Normal change, authorized with the plan (ITIL 4) | Adopt | Same gate and record; that the change is that item, and no more, stays for the session to check |
| Path patterns | `*` and `**` of gitignore | Adapt: only these two | `*` stays in its folder, as readers expect. A slash at the start or the end, which gitignore allows, is refused with the right spelling |
| Record format | TOML | Adopt | The language's own reader, comments allowed, a plan named twice is an error |
| Rule engine | Open Policy Agent | Deviate: plain Python | One rule; revisit when a third gate needs records |
| Path rules | CODEOWNERS, labels | Deviate: paths in the record | See options 3 and 4; revisit if sessions get accounts of their own |

## Consequences

- Each plan still in use needs a record, with a list the owner has seen, before its next merge. A plan without one merges nothing.
- Some changes within the owner's words of 2026-12-29 are refused: a clearer message in a script, a comment in a build file. They cost a button, not a wrong merge.
- The gate does not prove that a document is true, that a test is stricter (a test switched off is only marked `JUDGE`), that a fix is small, that the record matches the button, or that a merge without `--plan` has the owner's yes.
- **Still open:** the session that merges works with the owner's full login. It can push a wider record to the agreed repository, change its own copy of the script, or merge without the gate. The trailer `Approved-Records` and the commit it names show the first to whoever has access, and a review of merges looks each one up; nothing here prevents it. Prevention needs agents with an account of their own that can read the records and not write them, which is the owner's to set up.
- Comments that other programs read are known only in the two forms above. A preprocessor's comments in Java (`//? if`), or a script whose comments another script reads, pass as comments. So does a comment that moves the lines of a script which looks at its own line numbers (`$LINENO`, a traceback).
- **Merge queues are not supported:** with one, GitHub merges later than the gate looks. None of our repositories has one; a repository that gets one needs the check as a required check of the queue first.
- Between the last look at the base and the merge lie a few seconds that GitHub gives no way to close: a merge can be pinned to a head, not to a base.
- Measure: merges on a plan whose files fall outside its list, or whose `Approved-Records` commit is not on the default branch of the agreed repository, counted at each release review from the trailers. Before: 7. Target: 0. Refusals that the owner then allows are counted too; the same one three times is a candidate for a new kind.
