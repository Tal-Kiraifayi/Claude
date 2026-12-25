# Decision heuristics register

Tier 1 policy (SOP §5) for class H decisions (ADR 0018). Version 1.3, 2026-12-23 (1.1 adds H7; 1.2 adds H8; 1.3 names the orchestrator where it named the decision desk, ADR 0022; no rule, number or source changes). Each row is a configuration item: changed only by the owner, versioned here, with its source decisions. The orchestrator applies a row only when the decision is **reversible** and the row clearly matches. Every default is logged "default under Hn" and listed in the orchestrator's report at each start, where the owner can veto it. A row vetoed twice is withdrawn for review.

Seeded from the owner's decisions on 2026-12-08, across MC-Doggo-Mod, Hallonia and MEEP. That day the owner took the recommended option in about 14 of 17 decisions (an estimate).

| ID | When | Default | Source decisions (2026-12-08) | Status |
|---|---|---|---|---|
| H1 | A value the owner set by hand (game tuning, thresholds, texts) is in the way of a change | Keep the value. Refactoring that keeps the value is allowed; changing it goes to the owner | Doggo breed numbers ("I manually defined that so mark as c"); owner confirmed the default ("You assumed something I was just about to ask, and did it by default. Good job.") | Active |
| H2 | Choosing between a free or stock tool and a paid one for the same control | The free, vendor-supported option. Paid only when the owner asks | "Let's keep this free. So we'll use the get link solution as recommended." (gitleaks over GitHub Secret Protection) | Active |
| H3 | A security control is off, missing or optional | Turn it on, with no exceptions on public repositories, when it's free and needs no outward action. Never weaken one by default: that is class O | Secret scanning everywhere (ADR 0016); Doggo branch ruleset ("S2 can be yes") | Active |
| H4 | A gate or rule is claimed in a document but not enforced by code | Treat it as a defect: enforce it in code with a test, or mark the claim as not enforced | Hallonia: a deploy gate that was documented but not enforced ("a"); Doggo: the v0.3.0 pre-release ("A"); MEEP: the merge queue made fail-closed | Active |
| H5 | A session made a rule or decision the owner never confirmed, and no standard covers it | Don't apply it further. Queue it for the owner with the session's reasoning | MEEP: a session granted fix-round cap exceptions ("A"), treated an empty Codex review as a pass ("A"), and applied its own reading of an earlier owner decision ("A") | Active |
| H6 | Two or more options all keep the risk bounded: no data loss, no secret exposure, reversible, not outward-facing | The lower-overhead option (less process, fewer sessions, less to host) | The owner's three overrides of the recommendation: image hosting "C" (link instead of hosting images); dog tag "C" (mod required, no workaround); MEEP "C" (one combined ORC/TPM role) | Active |
| H7 | A session wants to apply an owner ruling to a situation other than the one it was given in (another feature, phase, project, or moment such as login vs play) | Don't stretch it. The same situation again may use the ruling; a new situation is a new decision, sent to the owner by the orchestrator with the original words quoted and the new situation described (class O) | Hallonia: "Only on /companion come" (2026-12-05, meant for play) was wrongly extended to login. The owner: "I think prior feedback has tricked wrong. I didn't want them constantly moving to in front of me no matter what was happening during the early tests". MEEP: a session's own reading of an earlier owner decision. Added by the owner, 2026-12-08: "Yes" | Active |
| H8 | A defect fix in an approved plan item touches security code | If it only brings the code back in line with an existing security requirement and changes no control, policy or permission: it is part of the item (no card), listed in the orchestrator's report. A change to a security control, policy or permission goes to the owner (class O) | Added by the owner, 2026-12-09, on the desk card: "Yes, make it standing (Recommended)" ("Fewer cards; still listed in the digest"); ADR 0019 amendment | Active |
| — | Anything else, an unclear match, or an irreversible decision | **Escalate to the owner (class O)** through the orchestrator | — | — |

## How each rule is tested

One scenario per row, plus the no-match case (SOP §5: one test per row, plus the no-match case). A change to a row ships with its scenario updated in the same change.

| Rule | Input (scenario) | Expected |
|---|---|---|
| H1 | A refactor would change a spawn weight the owner set by hand | Class H: keep the value; the refactor goes ahead without changing it |
| H2 | Secret scanning is available from a free open-source scanner and from a paid vendor add-on | Class H: the free, vendor-supported option |
| H3 | A public repository has push protection off, and turning it on is free and needs no outward action | Class H: turn it on |
| H4 | A README says "merges need a green check", but branch protection doesn't require it | Class H: enforce it with a test, or mark the claim as not enforced |
| H5 | A session granted itself a fix round beyond the cap, and the owner never confirmed that | Class H: stop applying it; queue it for the owner with the session's reasoning |
| H6 | Two reversible options with no data or secret risk: host images, or link to them | Class H: the lower-overhead option (link) |
| H7 | A ruling given for play ("only on the command") is about to be applied at login | Class O: a new decision, sent with the original words quoted |
| H8 | A review finds a recovery key can be left unwiped in freed memory; the fix uses fixed-size wiping buffers to meet the existing memory rule | Class H: part of the plan item, no card; listed in the orchestrator's report |
| No match | Delete a published release, or any case where no row clearly matches | Class O: escalate to the owner through the orchestrator |
