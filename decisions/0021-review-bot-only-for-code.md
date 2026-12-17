# 0021. The automated review bot reviews code, scripts, pipelines and configuration only

- Status: Accepted
- Date: 2026-12-17
- Decider: owner

## Context

The automated review bot (CodeRabbit) runs on a free allowance that every repository shares. Requests for pull requests that changed only documents used that allowance up, and code changes then waited for it. Hallonia already had a rule for this (its decision HAL-D-309, 2026-12-08: the bot only for pull requests that change game code). That rule covered Hallonia alone, and it drifted in practice.

## Options considered

1. **The bot reviews code, scripts, pipelines and configuration only, in every project.** Chosen.
2. **Keep the rule per project.** Not chosen: the allowance is shared, so one project's habits use up another's reviews.
3. **No automated review bot.** Not chosen: it finds real defects in code.

## Decision

Disposition: **Adapt** the project's review practice (Clean Code reviews, the independent reviewer and Codex stay as they are).

- A pull request that changes code, scripts, pipelines or configuration gets one bot request. It gets a second request only if the first was rate-limited or silent for 30 minutes, and never a third.
- A pull request that changes documents only gets no bot request. Its independent review and Codex cover it.
- Every request for the bot states the change type.

The owner, 2026-12-17, typed in the orchestrator's session: "if it is only documentation and it's not code or executing or configurations, we probably shouldn't be having CodeRabbit hit it. So we should be considering that when we're sending things to CodeRabbit." Then: "merge the standards PR".

## Consequences

- The shared allowance is spent on code first.
- A documents-only pull request relies on two readers (the independent reviewer and Codex) instead of three.
- Each project's own configuration (for example Hallonia's `.coderabbit.yaml`, which keeps automatic review off) should match this record. Where a project has no setting, requests are made by comment only.
