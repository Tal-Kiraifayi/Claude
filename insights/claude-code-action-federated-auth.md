# Claude Code GitHub Action without a stored token (alternative, not adopted)

Status: **an alternative on file.** Researched on 2026-12-06. The owner chose to keep the subscription token for now: "keep the token, document in md alt solution if wanted later". Use this page if that changes. Re-read the sources first, because the action and the console change.

## The problem it solves

An AI review job that runs the Claude Code GitHub Action (`anthropics/claude-code-action`) usually authenticates with a long-lived credential stored as a CI secret: a Claude subscription OAuth token from `claude setup-token`, valid for one year, or an API key. That is a stored secret in a pipeline, against the Azure Well-Architected Framework SE:09. The secrets management standard (section 6) records it as an exception.

## The alternative: Anthropic workload identity federation

Anthropic exchanges the workflow's GitHub OIDC token for a short-lived Anthropic access token bound to a Console service account. The token lasts 60 to 86,400 seconds, one hour by default. Anthropic's page says there are "no static secrets to mint, store in CI, rotate, or leak". The action supports it directly. Verified 2026-12-06 against the sources below.

| Step | What |
|---|---|
| Console (organization admin role) | Workload identity, then **Connect workload**, then GitHub Actions. This creates a federation issuer (`https://token.actions.githubusercontent.com`, JWKS by discovery), a service account, and a federation rule (`fdrl_...`) |
| Rule scoping, public repository | Pin the rule to the exact subject the job runs under, with no trailing wildcard. For a job that declares an environment, that is `repo:<owner>/<repo>:environment:<name>`: one rule and one service account per environment. Add a `repository_owner` claim. Use a wildcard prefix only when one rule must match several triggers, and then add a `ref` claim. A trailing `*` also matches `pull_request` runs, including runs from forks, and `repo:<owner>/*` matches every repository |
| Workflow | `permissions: id-token: write`. Action inputs `anthropic_federation_rule_id` and `anthropic_organization_id`; optionally `anthropic_service_account_id`, `anthropic_workspace_id`, `anthropic_oidc_audience`. These are identifiers, not credentials: repository variables, not secrets |
| Migration | Remove `claude_code_oauth_token` and `anthropic_api_key` from the step. A static credential set alongside the federation inputs wins, and federation is then not used. Find every workflow that uses the stored token, move each one to federation, and verify each one's own result (standard section 5). Revoke the old token only after that |
| Fork pull requests | The action skips them unless `allow_fork_prs` is `"true"` (default `"false"`) |
| Known limit | `classify_inline_comments` needs `anthropic_api_key`. Under federation it is skipped, and unconfirmed inline comments are posted directly |

**Billing changes.** The federated token acts as a Console service account in a workspace, with that workspace's rate limits and usage attribution, the same as an API key. Usage is billed through the Console organization's API billing, not a Claude subscription. The Claude API has no free tier, so credits are bought in the Console. Pricing: https://platform.claude.com/docs/en/about-claude/pricing.

**Why it was considered.** Anthropic's legal and compliance page says subscription OAuth sign-in is for ordinary use of Claude Code by plan purchasers. It says builders of products or services should use API key or cloud-provider authentication. Neither page forbids the action's subscription-token use. The fit for a CI reviewer is a judgement call.

## Other federated routes

All of these work through GitHub OIDC with no stored credential. Each bills per token through that cloud account.

| Route | Action input | Needs |
|---|---|---|
| Amazon Bedrock | `use_bedrock: "true"` | IAM OIDC provider and role, the Bedrock invoke permissions, and the Anthropic use-case form once per account |
| Google Vertex AI (Agent Platform) | `use_vertex: "true"` | A Workload Identity pool and provider, a service account with `roles/aiplatform.user`, and model access in Model Garden (24 to 48 hours) |
| Microsoft Foundry | `use_foundry: "true"` | An Entra tenant and subscription; an app registration or user-assigned managed identity with a federated credential for the repository; the Foundry User role on a Foundry resource with a Claude deployment; `azure/login@v2`. Billed through the Azure Marketplace in Claude Consumption Units. This is the route that aligns with an Azure landing zone |

## Sources (read 2026-12-06)

- Anthropic, workload identity federation: https://platform.claude.com/docs/en/manage-claude/workload-identity-federation
- Anthropic, GitHub Actions provider: https://platform.claude.com/docs/en/manage-claude/wif-providers/github-actions
- The action's inputs: https://github.com/anthropics/claude-code-action/blob/main/action.yml and `docs/setup.md` in the same repository
- Claude Code, GitHub Actions: https://code.claude.com/docs/en/github-actions
- Claude Code, cloud providers for GitHub Actions: https://code.claude.com/docs/en/github-actions-cloud-providers
- Claude Code, Microsoft Foundry: https://code.claude.com/docs/en/microsoft-foundry
- Claude Code, legal and compliance: https://code.claude.com/docs/en/legal-and-compliance
- Microsoft Learn, Claude models billing in Foundry: https://learn.microsoft.com/azure/foundry/foundry-models/concepts/claude-models-billing
