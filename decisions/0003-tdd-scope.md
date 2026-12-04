# 0003. Test-first scope by kind of work

- Status: Accepted
- Date: 2026-12-04
- Decider: owner

## Context

Clean Code's three laws of TDD are written for application code. Our work also includes IaC, pipelines, skills and prompts, where test-first works differently or not at all.

## Options considered

1. Three laws everywhere.
2. Test-first for application code only; tests before merge elsewhere.
3. Three laws for logic; validation-first for IaC; evaluation sets first for skills and prompts.

## Decision

Option 3. Logic (application code, scripts with logic, decision-table rules) follows the three laws. IaC is tested validation-first: what-if or plan reviewed, then policy tests, then a deployment test outside production. Skills and prompts get their evaluation set and acceptance thresholds written before the skill.

## Consequences

- No skill or prompt ships without an evaluation set.
- Non-deterministic output is scored with rubrics or a model judge, an Adapt of Clean Code's "self-validating" test rule.
