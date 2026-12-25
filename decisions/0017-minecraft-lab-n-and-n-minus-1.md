# 0017. Minecraft mod build and test standard: a blue-green lab world (N and N−1), rolled on the owner's approval

- Status: Accepted
- Date: 2026-12-08
- Decider: owner

## Context

The owner's Minecraft projects (Hallonia, MC-Doggo-Mod) each chose their own game version. Doggo adopted "latest stable release or the one before", while Hallonia's test world stayed on 26.3, so the two were about to drift apart. Each project also tests on copies of one real played world (the owner's lab base world, kept private and never committed), because a lived-in world gives representative results.

Minecraft converts a world forward when a newer version opens it, and a converted world can't be opened by the older version. A version upgrade is therefore a one-way change to the shared test fixture, not a per-project setting.

The owner, 2026-12-08: "Decision is going to be that there will be 2 lab instances using the same [lab base world]. The prior save of a prior version, and then on update day, when that version is automatically upgraded in the new client, that one will be saved and then pushed to the second lab instance, and will always maintain an N1 and an N instance effectively. And then N1 will get deprecated when a new primary version comes out. And to initiate that process, I have to give the OK in the executor thread to approve it, but the executor should be every day checking as a scheduled task to see if there's a new version and to check for differences and regressions if there is, to present that to me as a report to make an educated decision before kicking off, basically creating a new modern one and then rolling the environments."

(The world's name is redacted. "The executor thread" is the harness orchestrator (Executive Coordination) session.)

The owner, 2026-12-08, confirming the blue-green framing: "Yes this should be the build test standard for all Mc mods we do".

**Scope:** this is the build and test standard for every Minecraft mod project the owner runs, current (Hallonia, MC-Doggo-Mod) and future. A new Minecraft project adopts it at onboarding; a project that can't must record a Deviate with its own decision record.

## Options considered

1. **One lab world, two instances (N and N−1), rolled on the owner's approval after a version check and report.** Chosen. (Amended 2026-12-23: the check runs at each orchestrator start, not daily; see "Version check" below.)
2. **Each project picks its own version** (Doggo's original ADR 0002). Rejected. The projects drift apart, joint testing needs two worlds, and the world conversion is one-way anyway.
3. **One lab instance only, upgraded in place.** Rejected. A mod not yet ready for the new version loses its test world on upgrade day.
4. **Roll automatically once every mod passes on the new version.** Rejected. The upgrade is one-way and changes everyone's fixture, so it is a normal change under ITIL change enablement and needs the owner's authorization.

## Decision

Disposition: **Adopt** ITIL service configuration management (the lab world is a configuration item with versioned baselines) and change enablement (the roll is a normal change). The two-instance scheme is an **Adapt** of blue-green deployment, applied to a test fixture.

- **Two lab instances on the same lab base world:**
  - **Lab N:** the current version;
  - **Lab N−1:** the previous version's save.
  - Every Minecraft project targets Lab N on `main`. Lab N−1 stays available to a project that hasn't yet moved.
  - **Both run at the same time, on different ports.** Clarified by the owner, 2026-12-09, on a decision-desk card, verbatim: "n-1 is not deleted after 72 hrs . N-s is. This would mean there is always a n-l lab and n lab concurrently on the different ports that we blue green swap" [sic: "N-s" is N−2, "n-l" is n−1]. A roll swaps which port holds N and which holds N−1. Lab N−1 is never deleted; only the old N−1, which becomes N−2, is archived and later deleted (step 6 below).
  - **Started on demand (amended 2026-12-23).** The owner, 2026-12-23, on a card about memory for the lab servers: "Start each on demand (Recommended)". Each lab server is started only for a run that needs it and stopped after; it is not left running. Both instances stay ready on their own ports, so "at the same time" now means both are available at any moment, not both running. Reason: the lab PC has 31.2 GB, about 11 GB was free during test runs, and Lab N and Lab N−1 on Paper and NeoForge are four servers at 2–4 GB each.
- **Version check, at each orchestrator start (amended 2026-12-23):** the owner, 2026-12-17, on the audit card about scheduled jobs: "None; check at each start". There is no timer: each orchestrator runs the check when it starts. The check is `tools/mc_version_check.py`, with its steps in `tools/mc-version-check.md`, in the Roaming-Prime-Orchestration-Role repository. That file holds the current "Lab N" and "Lab N-1" lines, and whoever rolls the lab updates them in the same change. As first written (2026-12-08), this was a daily check scheduled by Executive Coordination, a session since retired. It asks:
  - Is there a new stable Minecraft release?
  - Are Paper and NeoForge builds for it available?
  - What changed (release notes, loader changes)?
  - Does each project build and pass its checks against the new version? Status of this clause: Confirmed by the owner, 2026-12-08, on a decision-desk card: "Yes, part of the roll (Recommended)". Each project's build and checks on the new version are part of the report before a roll; the owner still decides the roll.

  When something is new, the session presents a report to the owner through the decision desk (the owner-facing desk session, ADR 0018, recorded in this repository's decisions/ alongside this record; until it merges, see that pull request): differences, regressions, and which projects are ready or blocked. With nothing new, it records a one-line "no change".
- **The roll is the owner's call:** it starts only on the owner's OK, never from a report, a peer session or a schedule. Under the decision-desk model (ADR 0018) the OK is given in one of two ways:
  - typed by the owner in the harness orchestrator (Executive Coordination) session; or
  - given on a decision-desk card and relayed to the harness orchestrator with the owner's words quoted.

  On the OK:
  1. Copy Lab N's world.
  2. The new client and server open the copy, so it is converted forward once.
  3. Save the converted world as the new baseline snapshot.
  4. Today's Lab N becomes Lab N−1 on its port, and it is stopped after the runs that need it (see the on-demand amendment).
  5. The old N−1 is stopped and archived first (step 6), which frees its port; the new snapshot then starts there as Lab N (the blue-green swap).
  6. The old N−1 (now N−2) is deprecated and retired from testing. The owner, 2026-12-08: "You're going to want to archive the prior n-2 copy until the new n copy is confirmed working." So it's archived until the new Lab N is confirmed working. Then, the owner, 2026-12-08: "Delete after 72 hrs from confirming." The archive is deleted 72 hours after the new Lab N is confirmed working. The deletion is part of the roll the owner approved, so it needs no second go; Executive Coordination records the confirmation time and the deletion.
- **Snapshots are named by version.** At most one archived N−2 exists, and only from the roll until 72 hours after the new Lab N is confirmed working. A new roll does not start while an archived N−2 is still held: it waits until that archive is deleted, so at most one archive ever exists (Confirmed by the owner, 2026-12-08, on a decision-desk card: "Yes, at most one archive (Recommended)").
- **Projects follow the lab.** A project may preview the next version on a `dev/` branch, but "verified" always means verified on a lab instance.

## Standards alignment

| Element | Standard | Disposition | Reason |
|---|---|---|---|
| Lab world and its snapshots | ITIL service configuration management (configuration item, baseline) | Adopt | The world is a shared fixture; each version's snapshot is a baseline |
| The roll | ITIL change enablement (normal change) | Adopt | One-way and affects every project, so it needs the owner's authorization |
| Lab N and Lab N−1 | Blue-green deployment | Adapt | Tailored in four ways (the fourth added 2026-12-23): applied to a test fixture, not a production service; the "green" instance is made by a one-way conversion, so there is no switch back, and N−1 stays available instead; the previous-previous instance (N−2) is archived, then deleted 72 hours after the new Lab N is confirmed; and both instances are kept ready but started only on demand, not left running |
| Version check and report | ITIL monitoring and event management | Adopt | A check at each orchestrator start that reports only when something changed (amended 2026-12-23; first a daily scheduled check) |

## Consequences

- Hallonia and Doggo share one version policy and one fixture, so joint compatibility testing needs no extra world.
- Doggo's ADR 0002 ("latest stable or N−1") is to be superseded by this record. The change in the MC-Doggo-Mod repository is a tracked follow-up (a Codex PR, through the Doggo TPM/ORC session). Its upstream check becomes an input to the version check's report.
- The version check depends on orchestrators starting. If none starts, or the check fails, no roll happens; that is the safe state, and the orchestrator reports the gap once. (Amended 2026-12-23; first written as a dependency on a scheduled task in the Executive Coordination session.)
- Each roll costs one world conversion and one new snapshot. Extra disk use is one archived world copy, held for at most the changeover plus 72 hours.
- Revisit if a project on a different loader or release cadence joins, or if the owner stops using the lab base world.
