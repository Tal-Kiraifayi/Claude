# Routing table

A decision table (DMN style): first match wins; the last row escalates (SOP section 7.2). Status: Hypothesis (not tried), Trial (being tried), Tested (a task on this row was accepted). A row changes only on evidence; the ladder of rows 2 to 4 is the owner's.

| # | Work shape | Who does it | Model, effort | Status | Evidence |
|---|---|---|---|---|---|
| 1 | Fixed steps: build, deploy, collect results | A script | No model | Hypothesis | |
| 2 | A bounded task with no design decision left | Task session (a `team-method:` card fits the kind of work) | Sonnet, low effort | Hypothesis | |
| 3 | A row 2 task whose check failed once | A new task session, corrected brief | Sonnet, low effort: the one retry | Hypothesis | |
| 4 | A row 2 task whose retry failed too | A new task session | Opus, medium effort | Hypothesis | |
| 5 | Work in a repository set up for an external builder | Codex, through pull requests | Its own | Hypothesis | |
| 6 | Planning, owner decisions, checking results | The orchestrator | Not set here | | |
| 7 | No row matches | The orchestrator decides and adds a row | | | Functional escalation |
