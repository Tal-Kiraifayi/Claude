# Glossary

The one place that defines our terms, for every agent and project (ADR 0030). Open it when a term is unclear, and before you define a term or write a rule page, a brief template or a record format; never at a session's start. Search it for the word.

Shape: a SKOS concept scheme kept as tables: the **exact term** is the preferred label, a shared word or other name an alternative label. "SOP" is [agentic-engineering-standards.md](agentic-engineering-standards.md), "TPM SOP" [ai_role_TPM.md](ai_role_TPM.md), "playbook" the [session harness playbook](../playbooks/session-harness-playbook.md).

## 1. Rules of use

1. **One concept, one entry, one exact term.** Other pages use the term and don't define it again. No two concepts share an exact term.
2. **A word may have several meanings when its immediate context shows which one.** Each meaning has its own row in section 2, with its **context cue**: what stands beside the word when it means this. The cue stands in the same sentence; for a heading, table cell or list item, the row, the column heading or the introducing line counts too.
3. **The exact term is always written out** in a record that a script reads, a permission, its scope, and a question to the owner. A cue is not enough there.
4. **A reader who can't tell the meaning within the sentence has found a defect of the text,** not made a mistake. Add the cue or write the exact term.
5. **A project adds aliases, never definitions:** one table "Aliases" in its overlay (local word, exact term) and a link to this page.
6. **A new term or meaning:** search the standards register and the field first (comply or explain), then write one sentence and, for a shared word, the cue. If it carries authority (an approval, scope, duty or invariant), the owner decides.
7. **History keeps its words.** Decision records, append-only records and the owner's quoted words are not rewritten; this page maps them. The rules hold for new and changed text.

## 2. Words with several meanings

| Word | Exact term | Meaning | Context cue |
|---|---|---|---|
| PO | orchestrator instance | One named orchestrator; the signature on its records | A name follows: "PO <name>", "Signed-by: PO <name>". It doesn't say who holds prime |
| PO | prime orchestrator | The one instance that puts decisions to the owner | "prime" in the sentence: "the PO that holds prime" |
| PO | orchestrator session | Any session in that role | "session" follows: "a PO session", "the PO's session". Bare "the PO", "a PO" and "PO's" have no cue: read them so in old text, write "orchestrator" in new text |
| PO | node | A computer that hosts instances, here orchestrators | "node" follows: "on every PO node" |
| PO | Product Owner | Scrum's accountability for the product's value; here, the owner | Scrum, a Sprint or the Product Backlog in the sentence. A verb is no cue: "the PO decides" can mean either |
| card | button card | A question to the owner on the multiple-choice tool; for a change, the request for its authorization (ITIL: change request) | "button", or the owner, an answer, a yes or "on a card" |
| card | launch card | How to start one instance | "launch", or an instance being started from it |
| card | role card | A worker role's definition | "role" or "worker" before it |
| gate | merge gate | The script that must pass before a merge, and fails closed | "merge gate", or the script's name |
| gate | quality gates | Everything a merge needs: CI, reviews, the merge gate | Plural or "every gate", with merge, CI or review |
| gate | approval | The owner's go for a plan or a merge | "go" or "approval" |
| gate | stage gate | The owner's go between two stages | "stage" before it, or the stages it stands between |
| plan | execution plan | The approved list of work items | "approved", "item", or a name with a version |
| plan | remediation plan | How to get back or contain the damage if a change fails | "remediation", "rollback" or "back-out" before it, or the change it belongs to |
| plan | test plan | The cases to run | "test" before it |
| plan | subscription | What a vendor account pays for | "paid", "free" or "usage" |
| scope | scope of an approval | The kinds of change it permits | The approval, yes, go or ruling it belongs to |
| scope | scope of a task | What a brief includes | "out of scope", "the brief's scope" |
| scope | scope of a credential | What a key or token can reach | The key, token or secret |
| scope | pattern scope | Whether a design pattern works on classes or objects (Gang of Four) | "class" or "object" before it |
| scope | installation scope | Where a tool's setting or plugin applies | "user" or "project" before it |
| change | change | Anything added, modified or removed that could affect a product, a system or how agents work (ITIL) | "a change", or its type before it: "standard", "normal", "emergency" |
| change | diff | The lines a pull request alters | "changed" with lines or files: "changed lines" |
| check | CI check | A job's result on a pull request | "CI", "required", "green" |
| check | acceptance check | The command that shows a task is done | "Accept when", "runnable", "two-sided" |
| check | review | Reading work against what was asked | The verb, with a session or person doing it: "the orchestrator checks the result" |
| check | version check | Comparing the version in use with the newest | "version" before it |
| check | scheduled check | A look at a state at a set time | "scheduled" before it |
| evidence | evidence | What shows that a claim is true | The claim it supports |
| evidence | evidence type | How a claim was established (TPM SOP section 8) | "type" follows |
| evidence | release evidence | The files kept as proof of a release | "release" before it |
| model | AI model | What a session runs on | A model's name, "cheaper", "newest", "model ID" |
| model | change model | The written, repeatable way to do one kind of change | "change" before it |
| standard | established standard | A published norm or an adopted page of ours | "the standard", "a standard", or its name |
| standard | standard change | A change the owner authorized in advance | "change" after it |
| standard | class S | A decision that an established standard already answers (SOP section 7) | "class" or "S". It is not a standard change |
| contract | conduct contract | What agents may do about one limit, as a closed list with conditions, a test and its other layer ([design standard](design-standard.md), section 5). Also: ontology contract (the owner's name) | "conduct" before it, or "limit", "layer" or "closed list" in the sentence |
| contract | interface contract | What a piece of software promises its callers: inputs, results, errors | The interface before it ("loop", "ports", "fragment", "a tool's"), "test" after it, or a caller, module or adapter in the sentence |
| layer | control layer | One of the independent controls that hold the same limit | "limit", "control", "contract" or "independent" |
| layer | architecture layer | A part of a program or system that others build on | The part before it ("storage", "protocol", "platform"), or code or dependencies in the sentence |
| orchestrator | orchestrator | The role of section 3 | What only that role does: it briefs task sessions, checks their results, merges or asks the owner |
| orchestrator | the session that orchestrates | Any session that plans and delegates, a single one too (SOP section 7) | "the session model", "a single session" |
| orchestrator | Codex orchestrator | The orchestrator from another model family | "Codex" before it |
| verified | verified version | A version or build of a product that met its project's own release rule on exactly that build; the rule stands in the project's rule page and names the checks and the play test it takes. It differs between projects on purpose | The word describes the version or build itself: "a verified version", "verified on", `verifiedOn`; or CI or a play test stands in the sentence |
| verified | verified finding | A claim checked at its source, the primary one where possible (the code, the vendor's page, the standard). It says nothing about a run: seen in a run is "Tested", neither is "Hypothesis" | The word is a label on a claim, also when the claim names a version: "Verified", beside "Tested" and "Hypothesis"; or "in the source" follows |
| CaaS | process configuration repository | A private repository with one project's overlay, plans, registers and retrospectives | The project's name, or "each" or "a project's" before it |
| CaaS | homelab CaaS | The homelab's configuration repository | Always written in full |

## 3. Terms

| Term | Meaning | Standard and its term |
|---|---|---|
| Approval | The owner's recorded yes to one action on one target, within its scope. Also: go, merge go | Authorization (ITIL change enablement); agreement (ODRL) |
| Board | One row per piece of work (playbook 3a) | Kanban board; service request records |
| Brief | The written order for one task session (TPM SOP section 6; playbook 5.2) | Work order (ITIL) |
| Change authority | Who authorizes a change. Here always the owner, for one change or in advance | Change authority (ITIL) |
| Change model | The written, repeatable way to do one kind of change: steps, tests, remediation plan | Change model (ITIL) |
| Change type | Standard, normal or emergency; the result of the table in [change-enablement.md](change-enablement.md) | Change types (ITIL) |
| Codex | Reviews with the fresh reviewer before a merge that needs no owner go (TPM SOP section 8); also an external builder | Checker from another model family |
| Compensating control | A control that stands in for one we can't have: about as strong, and more than what is required anyway. A conduct contract is one only together with its other layer | Compensating control (PCI DSS, Appendix B), adapted |
| Conformance audit | Comparing the work built with the work ordered (TPM SOP section 9) | Architecture compliance review (TOGAF), adapted |
| Control | What prevents or detects the breach of a limit: a script, setting, check, alert or reader | Control (NIST SP 800-53; ISO/IEC 27001) |
| Decision class | S, H or O: who may decide (SOP section 7) | Decision rights; class H is a pre-approved decision, as a standard change is a pre-approved change (ITIL), adapted |
| Decision record | One decision, dated, with the owner's words verbatim and the channel; an ADR adds the options and reasons. Also: ruling | Architecture decision record |
| Duty | What must be done before an approval applies | Duty (ODRL) |
| Emergency change | Carrying out, at once, a plan that was authorized before, because something is broken now; told at once, reviewed after | Emergency change (ITIL) |
| Expected head SHA | The state an order was written against | Configuration baseline (ITIL service configuration management) |
| Fail closed | A check that can't run fails (TPM SOP section 4) | Fail-safe defaults (Saltzer and Schroeder) |
| Fresh reviewer | A session that wrote neither the brief nor the change. Adversarial; not an auditor | Checker in maker-checker |
| Heuristic | A tested rule for class H decisions | Decision table rule (DMN) |
| Instance | A named holder of a role; it survives session restarts. Also: alias | Software agent (PROV) |
| Intent ledger | One row per instruction ID | Compliance review checklist (TOGAF) |
| Invariant | A rule that is never broken, enforced outside the model. Also: hard stop | The policy that controls enforce (ISO/IEC 27001) |
| Lane | The capacity pool a board row counts against | Swimlane with a WIP limit (Kanban) |
| Lessons register | What went wrong, with its countermeasure and state (TPM SOP section 10.1) | Known error records (ITIL problem management); KCS articles |
| No-change window | Hours in which nothing reaches the default branch (TPM SOP section 4) | Change freeze (ITIL change schedule) |
| Node | A computer that hosts instances | Node (failover clustering) |
| Normal change | Every change that is neither standard nor emergency: assessed and authorized one by one, on a button or with its plan | Normal change (ITIL) |
| Orchestrator | The role that plans, briefs, checks, keeps the records and merges; one session holds it. Also: AI TPM (the owner's name for the role); harness orchestrator (retired) | The orchestrator of orchestrator-workers (Anthropic); Scrum Master accountability; conformance reviewer |
| Overlay | A project's own values (TPM SOP section 16) | Tailoring record (ITIL 4 expects tailoring) |
| Owner | The person who decides | Product Owner; change authority |
| Phase gate | A milestone the overlay names | Milestone review |
| Post-implementation review | The look back after an emergency change or a failed standard change: cause, missed check, what changes | Post-implementation review (ITIL) |
| Prime | The lease that lets one orchestrator instance put decisions to the owner | Leader lease |
| Prototype run | A trial run before the real one; optional (TPM SOP section 5) | Dry run; known-answer test |
| ReAct | Reason, act, observe, repeat (TPM SOP section 5) | Reason-and-act loop (Yao et al.) |
| Remediation plan | How to get back, or contain the damage, if a change fails; written and rated before the change is authorized. Also: rollback plan, back-out plan | Remediation plan; back-out is one form of it (ITIL; secondary sources, ADR 0031) |
| Relay | Passing on the owner's recorded words; it grants nothing itself | — |
| Routing table | Who does which kind of work, on which model (TPM SOP section 7.2) | Decision table (DMN) |
| Stage gate | The owner's go between two stages (TPM SOP sections 1 and 16) | Phase-gate go or no-go decision |
| Standard change | A low-risk change, done the same way each time and authorized in advance: on the exact list of a standing approval, with a tested change model and a quick remediation plan | Standard change (ITIL) |
| Standing approval | The owner's yes, in advance, to a class of changes, with its exact list. The changes it covers are standard changes; it is not one itself. Also: standing rule, standing yes, lasting yes | Pre-authorization of a change model (ITIL) |
| Stop if | Where the executor stops instead of deciding | Exit criteria (ISTQB) |
| Task session | Does one brief in its own worktree, commits locally, and ends. Also: helper, worker | Worker of orchestrator-workers |
| Two-sided check | A test shown to fail against a deliberately broken target state and pass on the good one (TPM SOP section 6.1) | — |
| Veto | The owner's reversal of a class H default or a listed merge | — |
| Work order | A file with step IDs. Also: directive | Work order (ITIL) |
