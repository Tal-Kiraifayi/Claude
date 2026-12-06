# Routing table

A decision table (DMN style): first match wins; the last row escalates. Status: Hypothesis (not tried), Trial (being tried), Tested (a dispatch on this row was accepted). A row moves to a cheaper tier only after an accepted dispatch there, and up after two rejected dispatches at its tier.

| # | Work shape | Role card | Model, effort | Status | Evidence |
|---|---|---|---|---|---|
| 1 | Fixed steps: build, deploy, collect results | None: a script | No model | Hypothesis | |
| 2 | Read-only review against named principles | team-method:reviewer | Sonnet | Hypothesis | |
| 3 | Read-only research with sources and Verified marks | team-method:researcher | Sonnet | Hypothesis | |
| 4 | Documents from named sources | team-method:doc-writer | Sonnet | Hypothesis | |
| 5 | Tests whose expected values come from stated rules | team-method:test-writer | Sonnet | Hypothesis | |
| 6 | Mechanical change: move, split, rename | team-method:refactorer | Sonnet | Hypothesis | |
| 7 | Structural change that needs design judgement | team-method:refactorer, called with model opus | Opus | Hypothesis | |
| 8 | New behaviour, or a defect fixed from evidence | team-method:builder | Opus, high | Hypothesis | |
| 9 | Planning, owner decisions, verifying reports | None: the TPM or orchestrator | Top tier | Hypothesis | |
| 10 | No row matches | The dispatcher decides; the TPM adds a row | | | Functional escalation |
