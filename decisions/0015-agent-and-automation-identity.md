# 0015. Agents and automation get their own identities

- Status: Accepted; amended by [0034](0034-layered-controls.md) (interactive agent sessions keep the owner's GitHub login)
- Date: 2026-12-06
- Decider: owner

## Context

Every agent session and CI job in the owner's projects authenticated as the owner: the sessions with the owner's forge sign-in, and a CI review job with a long-lived vendor token stored as a CI secret. This had four effects:
- The forge could not tell a session's action from the owner's, so controls such as an "owner reviewed" label were rules, not proof.
- One leaked sign-in reached every repository.
- Rotating that sign-in broke every session at once.
- The audit trail put everything under one name.

Current Microsoft guidance says otherwise:
- The Well-Architected Framework (SE:05, SE:09) and the Cloud Adoption Framework's security considerations for DevOps platforms say automation never uses a user account. Each application and environment gets its own least-privilege identity, federated rather than holding a stored secret.
- Microsoft Entra Agent ID treats agents as identities distinct from users. Their access is either delegated (acting for a person) or autonomous. A local agent on a person's device cannot hold a credential, so it acts for the signed-in person.

The projects have no Entra tenant, and Entra identities cannot sign in to a forge account held by a person.

## Options considered

1. **Adopt the model and carry it with the forge's own identities.**
   - A local agent session uses a forge app's user token: delegated, and attributed to the person and the app.
   - A CI job uses its own job token, federation, or an environment-scoped secret where no federation exists.
   - An unattended action uses a forge app installation token per project.
2. **Create an Entra tenant and use Entra Agent ID now.** Rejected for now. The projects have no resources that Entra protects, Entra tokens do not sign in to the forge, and the local-agent path is in preview.
3. **Keep the owner's sign-in for everything.** Rejected. It breaks the never-a-user-account rule and leaves the four effects above.
4. **A service principal per project as backup or emergency access.** Rejected as emergency access. Emergency access is for a person locked out of their own account. A non-human identity cannot recover that account, and it adds a standing high-privilege credential. The part of the idea that holds, one non-human identity per project, is option 1.

## Decision

Option 1, chosen by the owner on 2026-12-06 ("yes", to the package as set out; the owner's words are in `insights/owner-commentary.md`, entry 14). Section 6 of the secrets management standard gains the rules for identity for agents and automation.

## Consequences

- Each project gets a forge app as its automation identity, one per environment where it has more than one, with an inventory entry and a yearly access review.
- A CI secret that remains is a recorded exception to SE:09, scoped to an environment. It remains either because its issuer offers no federation or because the owner chose to keep it. On 2026-12-06 the owner kept the Claude Code GitHub Action's subscription token: "keep the token, document in md alt solution if wanted later". That token is a subscription sign-in, so the review job also runs as the plan holder: the decision is an exception both to SE:09 and to "never a person's account for unattended work". The federated alternative, which removes both, is on file in `insights/claude-code-action-federated-auth.md`.
  - Disposition: Deviate from SE:09 for this one secret. Fit failure: the owner chose to keep billing on the existing subscription rather than open pay-as-you-go API billing for the review job; that trade-off was the one put to the owner. Risk: a one-year token that authenticates as the plan holder, readable by any job that names its environment. Compensating controls: the environment scope, the review job reading settings from the user scope only, and rotation at 90 days. Revisit: at each rotation, or when the job's use outgrows the subscription's ordinary-use terms.
- A GitHub App's private key, where no federation exists for the forge, is a stored secret: inventoried, kept in the store of record and rotated, with two keys held during a rotation.
- Until the identities exist, controls that rely on "the person did this" are recorded as rules, not proof.
- Emergency access stays a separate, human process (section 9).
- The standard moves to version 1.2. The reading index gains the sources cited.
