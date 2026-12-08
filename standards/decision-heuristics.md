# Decision heuristics register

Tier 1 policy (SOP §5) for class H decisions (ADR 0018). Version 1.0, 2026-12-08. Each row is a configuration item: changed only by the owner, versioned here, with its source decisions. The decision desk applies a row only when the decision is **reversible** and the row clearly matches. Every default is logged "default under Hn" and listed in the daily digest, where the owner can veto it. A row vetoed twice is withdrawn for review.

Seeded from the owner's decisions on 2026-12-08, across MC-Doggo-Mod, Hallonia and MEEP. That day the owner took the recommended option in about 14 of 17 decisions (an estimate).

| ID | When | Default | Source decisions (2026-12-08) | Status |
|---|---|---|---|---|
| H1 | A value the owner set by hand (game tuning, thresholds, texts) is in the way of a change | Keep the value. Refactoring that keeps the value is allowed; changing it goes to the owner | Doggo breed numbers ("I manually defined that so mark as c"); owner confirmed the default ("You assumed something I was just about to ask, and did it by default. Good job.") | Active |
| H2 | Choosing between a free or stock tool and a paid one for the same control | The free, vendor-supported option. Paid only when the owner asks | "Let's keep this free. So we'll use the get link solution as recommended." (gitleaks over GitHub Secret Protection) | Active |
| H3 | A security control is off, missing or optional | Turn it on, with no exceptions on public repositories, when it's free and needs no outward action. Never weaken one by default: that is class O | Secret scanning everywhere (ADR 0016); Doggo branch ruleset ("S2 can be yes") | Active |
| H4 | A gate or rule is claimed in a document but not enforced by code | Treat it as a defect: enforce it in code with a test, or mark the claim as not enforced | H-GATE ("a"); Doggo F1 v0.3.0 pre-release ("A"); MEEP mergeq fail-closed | Active |
| H5 | A session made a rule or decision the owner never confirmed, and no standard covers it | Don't apply it further. Queue it for the owner with the session's reasoning | MEEP M1 (cap exceptions, "A"), M2 (empty Codex review, "A"), M3 (D147 reading, "A") | Active |
| H6 | Two or more options all keep the risk bounded: no data loss, no secret exposure, reversible, not outward-facing | The lower-overhead option (less process, fewer sessions, less to host) | The owner's three overrides of the recommendation: IP1 "C" (link instead of hosting images); dog tag "C" (mod required, no workaround); MEEP M4 "C" (one combined ORC/TPM role) | Active |
| — | Anything else, an unclear match, or an irreversible decision | **Escalate to the owner (class O)** through the decision desk | — | — |
