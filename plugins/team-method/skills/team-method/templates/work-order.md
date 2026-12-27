# <Kind>-<Target>_<YYYY-MM-DD>_<HHMM>

| Target | <branch or PR> | Expected head | <sha> | Base commit (task sessions) | <sha> | Supersedes | <file stem or none> |

Owner confirmation (directive only): sending this confirms <items> only.
Goal: <one sentence>; serves the owner's decision of <date>, "<owner's words>".
Standing rules: <paths> at the expected head.
Overlay: <absolute path to the project's overlay>; read its Role-card notes before acting.
Where: <repository-relative location>, branch <name>; the main checkout is not touched. Port for the orchestrator's checks: <n or none>.
Files: <may create or edit>. Everything else is read-only.
Read first: <paths>.
Verified facts:
- <fact> (Fact: <how checked>)
- <hypothesis> (Hypothesis: prove by <…>)
If the work shows a stated fact is false, stop and report.

S1.1 Do: <one action, exact paths and IDs>
     EXACT
     <text that must land verbatim>
     END EXACT
     Accept when: <runnable check>
     Stop if: <condition>

Known limits: <record, do not solve>
Out of scope: <by name>
Done criteria: <checks; N of N runs for checks that vary; committed, by the orchestrator where the kind of work uses no git>
Finish: <commit locally | push your branch and open a draft> unless the card forbids git, write the result; the orchestrator marks ready and merges; run every check script but those that start a server, which the orchestrator runs.
Report: first line = branch, commit, checks N of M, what was not seen; then per step ID: Done | Partial | Stopped, with evidence.
Model and effort: <from routing row <n>; Sonnet, low unless it says otherwise>. Kind of work: team-method:<card>, if one fits.
