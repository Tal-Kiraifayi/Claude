# GitHub Agentic Workflows: the "agent factory" pattern (informational)

Status: **informational, on file for reuse.** Researched 2026-12-16 against the project's own documentation (release v1.4.8, 2026-12-05). Not adopted as a standard. Use it when a project has repeatable repository work that needs judgement, and re-read the sources first: the project releases weekly.

The owner's words (2026-12-16): "document and make a general markdown about this new feature process, and we can go ahead and keep this as informational for ourselves to apply to other projects as the pattern works".

## What it is

GitHub Agentic Workflows (`github/gh-aw`, from GitHub Next and Microsoft Research) is repository automation written as a Markdown file. YAML frontmatter at the top sets the trigger, permissions, tools and AI engine; the Markdown body tells the agent what to do. `gh aw compile` turns the file into a hardened GitHub Actions workflow (`.lock.yml`). Its own summary: "Actions + Agent + Safety".

"Agent factory" is the project's name for its own reference library, **Peli's Agent Factory**: over 100 agentic workflows the team built and ran on its own repository (triage, CI diagnosis, documentation, tests, security). It's described as experimental and used as a pattern catalogue, not a product tier.

Status: on v1.x with a weekly prerelease-to-stable cadence. The README says to use it "with caution, and at your own risk". Some features are marked experimental or preview, and Gemini is deprecated.

## How it works

| Part | What it does |
|---|---|
| `.github/workflows/<name>.md` | The source: frontmatter plus the agent's instructions. Only frontmatter changes need a recompile; the body is read at run time |
| `.github/workflows/<name>.lock.yml` | The compiled Actions workflow. Commit both files |
| Agent job | Runs the engine read-only, inside a Docker sandbox behind a domain allowlist (the Agent Workflow Firewall) |
| Safe outputs | The agent only *requests* writes (issue, pull request, comment, label and others). Separate jobs with scoped permissions validate and apply them |
| Threat detection | Runs between the agent and the writes; screens for prompt injection, secret leaks and malicious patches |
| Custom steps and jobs | `pre-steps`, `steps`, `pre-agent-steps`, `post-steps` and `jobs:` hold deterministic work. Custom jobs run before the agent by default and can pass files to it through artifacts or job outputs. **They are trusted code, outside the sandbox** |

**Engines and sign-in:**

| Engine | Selected by | How it signs in |
|---|---|---|
| Copilot (default) | `engine: copilot` | `COPILOT_GITHUB_TOKEN` (a fine-grained token with Copilot Requests), or org-billed AI Credits through `copilot-requests: write` |
| Claude Code | `engine: claude` | `ANTHROPIC_API_KEY`, or Anthropic workload identity federation. A Claude subscription token is refused, and the run fails |
| Codex | `engine: codex` | `OPENAI_API_KEY` or `CODEX_API_KEY`, or federation variants |

Claude under federation is the alternative already on file in `claude-code-action-federated-auth.md`.

**Triggers:**
- `schedule` takes fuzzy times (`daily`, `weekly on monday`, `every 2h`), which are spread out per repository, or cron with a time zone.
- Also `workflow_dispatch`, issues, pull requests, comments, `workflow_run`, and `slash_command` (`/name` in an issue or comment).
- Gates: `roles`, `skip-if-match`, `stop-after`, `manual-approval`, `cooldown`.

**Runners:**
- The agent job runs on Linux; `ubuntu-24.04` and `ubuntu-22.04` are supported.
- Windows is contradictory in the documents. One page allows `windows-latest` through WSL2, with Linux still recommended. Another says self-hosted runners "must be Linux with Docker support. macOS and Windows are not supported."
- Plan on Linux for anything the agent does.

**Cost:**
- Actions minutes, plus inference.
- A typical run is 1 to 15 minutes of agent time, plus about 1.5 minutes of setup per job.
- Copilot bills AI Credits (1 AIC = $0.01, best-effort estimate). Claude and Codex bill through the provider.
- Caps: `max-ai-credits` (default 1,000, hard cap 10,000), `max-daily-ai-credits`, `max-turns` (default 500) and `timeout-minutes` (default 20).
- A step can write `noop` to skip the agent when there is nothing to do.

## When to use it

Use the SOP's solution-type ladder (section 4) first.

| Use it for | Don't use it for |
|---|---|
| Scheduled checks that need reading and judgement: "has the vendor published a new version, and what changed?" | Fixed, predictable steps: a plain Actions workflow or a script does it with no model |
| Triage, summaries, drafting a pull request for a human to review | Anything needing a Windows desktop application, a person's sign-in, or a licence tied to one machine |
| Repeatable upkeep across many repositories (imports let one workflow be shared) | Merging, releasing or changing policy without a person. Keep those with the change authority |

## Standards alignment

| Element | Standard and term | Disposition | Reason |
|---|---|---|---|
| Workflow runtime | GitHub Actions | Adopt | The compiled lock file is a normal Actions workflow |
| Agent writes | ITIL change enablement: standard change | Adapt | A safe output inside a fixed `max` per type is a pre-approved write; merging stays a normal change |
| Rollout | Safe rollout ladder (report only, then `staged: true`, then shadow, then direct writes) | Adopt | The project's own guidance; matches "climb one level at a time" (SOP section 8) |
| Decision tiers | SOP section 5 | Adopt | Deterministic `steps`/`jobs` are tier 0; the agent is tier 2 or 3; safe outputs bound what it may change |
| Prompt in the Markdown body | SOP principle 2, curated logic | Adapt | The body is versioned and reviewed like code; rules that must hold go in frontmatter limits and safe-output caps, not in prose |
| Secrets | `secrets-management-standards.md` | Adopt | Engine keys live in Actions secrets; prefer federation where the engine offers it |

## Starting a new one

1. Install the extension: `gh extension install github/gh-aw`. Prerequisites: `gh` signed in with the `repo` and `workflow` scopes, and Actions enabled. Works on Linux, macOS, or Windows through WSL.
2. `gh aw init` in the repository, then `gh aw new <name>` (or `gh aw add-wizard` from a sample).
3. Write the frontmatter: trigger, the narrowest `permissions`, `network` allowlist, `safe-outputs` with a `max` for each type, credit and turn caps. Keep `strict: true`; public repositories refuse workflows compiled with it off.
4. `gh aw compile --validate --strict --zizmor`, then commit the `.md` and the `.lock.yml`.
5. Try it before it writes anything: `gh aw trial` (or `--dry-run`), then `staged: true` in the repository.
6. Watch it with `gh aw logs` and `gh aw audit <run-id>`; they report AI Credits, tool use and firewall logs.

## Review checklist

- [ ] Custom steps and jobs read untrusted event text (issue titles, comments) as data, never as commands. They run outside the sandbox.
- [ ] Permissions, network allowlist and safe-output `max` values are the smallest that work.
- [ ] Credit, turn and time caps are set.
- [ ] No `strict: false`, disabled firewall or disabled detection without a recorded reason.
- [ ] Actions and runtimes are pinned.
- [ ] Self-hosted runners: isolated hosts only, and never on a public repository where outside pull requests could run code on them.

## Sources

- Repository and README: https://github.com/github/gh-aw
- Documentation: https://github.github.com/gh-aw/ (quick start, how it works, frontmatter, engines, safe outputs, triggers, network, threat detection, billing, cost management, safe rollout, self-hosted runners)
- Peli's Agent Factory: https://github.github.com/gh-aw/blog/2026-01-12-welcome-to-pelis-agent-factory/

First applied to: the owner's Visio stencil project (Tal-Kiraifayi/Visio-Templates-and-Stencils), to watch for Azure icon releases.
