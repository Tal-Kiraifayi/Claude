# 0035. Personal data in repositories

- Status: Accepted (owner, 2027-01-01, on a button)
- Date: 2027-01-01
- Decider: owner

## Context

The standing rule was "No personal data, secrets or local paths in a public repository". It said nothing about private repositories, so the rule has to say when one may hold personal data, and who may read it.

## Decision

The owner approved this text, word for word: "Personal data and local paths never go into a public repository. A private one may hold personal data only if its README says it is made for it: whose, what kind, which people and AI services may read it, how it is deleted. Secrets never go into any repository. Before each push: still private, secret scan clean. Agents read it only when your task names it, and copy nothing elsewhere."

- The rule stands in one place, `ai_role_TPM.md`, section 4. There "your task" reads "the owner's task", because agents read that page; nothing else is changed. Other pages point to it.
- The always-loaded SOP page gains one row that opens it, before personal data is read or written and before each push.

**Our reading:** "Before each push: still private" is about a repository that holds personal data. A push to a public repository needs the secret scan and the privacy scan.

## Alternatives

1. Keep the old rule: not chosen; it leaves private repositories without a rule.
2. No personal data in any repository: not chosen; it leaves no place for it.

## Standard

Disposition: **Adapt** NIST SP 800-53 Rev 5: PT-3 (the purposes for processing personal data are stated), AC-6 (least privilege) and SI-12 (retention). Tailored: the README is the only record of purpose, readers and deletion.

## Consequences

- A private repository whose README doesn't say so holds no personal data. Being private is not enough.
- 0007 and 0016 keep their text; their status lines point here.
- Deleting a file leaves it in git's history. The README's "how it is deleted" has to cover the history too.
- An AI app's own session record on the device keeps what the session read. Our reading: it is no copy in the sense of the rule, because the app makes it, but the data is there. So the README's "how it is deleted" has to cover these records too.
- Risk: a private repository is made public later, and its history with it. The check before each push doesn't see a change made between pushes.
- Layers ([0034](0034-layered-controls.md)): the state of this limit's layers and its review date are kept in the private approval record.

## How it is checked

| Check | How | State |
|---|---|---|
| The repository is still private | Read its visibility on the forge before the push | By hand; not automated yet |
| The README names whose data, what kind, who may read it and how it is deleted | Read it before the push | By hand; not automated yet |
| The README names the AI service that is about to read | Look before reading, not only before a push. Not named: stop | By hand; not automated yet |
| No secrets | The secret scan (secrets standard, section 7), over the commits that are about to leave, before the push. It fails or can't run: no push | A pre-push hook where the project has set it up; otherwise by hand |
| No personal data or local paths in a public repository | The privacy scan (`ai_role_TPM.md`, section 4) | Automated where the project has set it up |
| Agents read it only when the owner's task names it, and copy nothing elsewhere | Only when the owner's task, quoted in the brief, names it; the reviewer looks at where results went | By hand; not automated yet |

## Remediation plan

One revert of this change brings the old line back.

## Measure

Pushes that put personal data where the rule doesn't allow it (source: incident records; target 0). Review at the next release review.
