# Facilitator runbook

The audience is IT, data and analytics practitioners who already have Fabric
data but need to understand many source tables, challenge vendor dictionaries
and ERDs, curate trusted stars/measures and troubleshoot wrong monthly figures.
The method is reusable; this dataset is **fictional manufacturing**, not a
clinical model. Business and clinical interpretation always needs an SME.

## Run of show

| Time | Activity and exit evidence |
|---|---|
| 10:00–10:15 | Requirements and the outcome/context/investigate/evidence/approve/execute/verify/iterate loop; define one domain/report and business owner |
| 10:15–10:40 | Show how GitHub Copilot helped prepare this workshop: real task briefs, source diffs, failing/passing checks and [preparation trail](../preparation-trail.md); do not live-regenerate everything |
| 10:40–11:00 | Review [Lab 0 readiness reports](../../labs/00-prerequisites/README.md) for Copilot Agent and sign-in to Azure CLI and Fabric CLI |
| 11:00–11:40 | [Discovery and staging lab](../../labs/01-discovery/README.md): challenge the dictionary, verify joins and approve Copilot's first Lakehouse creation and file upload in Fabric |
| 11:40–12:00 | [Curation lab](../../labs/02-curation-model/README.md): approve and verify the Fabric notebooks one at a time |
| 12:00–13:00 | Lunch; optional bounded local/read-only task or already-approved synthetic task with an owner and timeout; no unattended production writes |
| 13:00–13:25 | Complete model/curation acceptance, inspect quarantine and verify 18 joins; discuss unresolved definitions |
| 13:25–14:05 | [Monthly reporting lab](../../labs/03-reporting/README.md): capture red, review scoped diff, approve, repair and prove monthly green |
| 14:05–14:40 | Finish publishing and verify the live report in Power BI. Only if complete, optionally apply the read-only method to one approved customer domain/report |
| 14:40–15:00 | Independent challenge, exit checks, SME definitions, evidence handoff, stop Spark sessions and exact-item cleanup |

## Readiness and signoff

Keep the completed copy of
[approved-environment.md](../../templates/approved-environment.md) outside Git.
Initial status is **pending** unless an actual dated rehearsal supplies evidence.
Passing local gates is not evidence that Fabric access or Codespaces works for
participants.

| Gate | Evidence and responsible role | Initial status |
|---|---|---|
| Local materials | Maintainer runs `make gates` and complete fault/repair replay | See committed preparation trail; replay for each release |
| Data handling | Security/data owner approves synthetic assets, metadata scope and Copilot policy | Pending |
| Identity and Conditional Access | Identity owner witnesses sign-in from remote Linux Codespace, correct tenant/account and revocation path | Pending |
| Network | Network owner validates required GitHub/npm/PyPI/Fabric/Power BI endpoints, proxies/private links and browser sign-in without bypassing policy | Pending |
| Product access | Organizer confirms GitHub Copilot Chat and Agent entitlement, Codespaces policy/budget, Fabric and Power BI licensing | Pending |
| Sandbox | Platform owner selects existing capacity and isolated workspace/lakehouse/model per pair/person; no shared overwrite target | Pending |
| One-user POC | Complete the browser path including model, fault/restore, report and Viewing without building through a facilitator terminal | Original synthetic run passed; confirm the current self-guided revision |
| Group rehearsal | Platform owner measures launch/runtime/throttling at intended attendance and records safe parallelism | Pending |
| Real domain/report | Data owner supplies approved metadata and source reconciliation; SME agrees grain, measures, month/calendar and filters | Pending |

### One-user proof of concept

Use the [Codespaces guide](../codespaces.md), [prompts](../participant-prompts.md),
[screenshot checklist](chat-evidence.md) and [assigned live runner](../rehearsal.md).
Start on the reviewed branch with a fresh pinned devcontainer. Verify local
tools, Copilot Agent and CLI sign-in in Lab 0, then prompt the **Chat panel** to run the
approved Fabric commands. A command typed into the terminal by the operator
is not evidence of agent execution. Authenticate interactively
as the approved account without putting tokens in prompts or terminal history.
Confirm the exact tenant/workspace/lakehouse/model, then run read-only preflight
and inventory. Exercise one separately authorized synthetic notebook publish/run
and fetch its job status. Complete all core notebook/model checks, monthly SQL
versus actual DAX, and cleanup. Record what worked, the tested versions,
elapsed times and any policy failures; **do not declare a group ready from a
local mock test**.

### What to send participants before the workshop

- Share the reviewed repo branch and commit, Codespaces billing/access
  expectations, and the Lab 0 link. Ask participants to run it from their
  planned browser and network, then return only the sanitized JSON and manual
  status for Workspace Trust and Copilot Agent. Confirm the browser
  sign-in route is approved for the learner's tenant and device.
  `ENTRA_SIGN_IN_CHECKS_PASSED` verifies the two CLI sessions, not Fabric access.
  No assignment files or test report are needed for Lab 0.
- For Lab 1, coordinate an isolated sandbox in the learner's Fabric
  environment and a unique run slug. Supply the
  [private assignment files](../rehearsal.md#organizer-setup-for-the-live-labs)
  through an authorized channel. Keep new runs separate from any facilitator demo.
- Check workspace and capacity assignment before the first live write.
  Confirm Contributor or the action-specific minimum permissions, license and capacity health
  separately. Route missing Copilot seat/trust to GitHub administrators,
  device-code/MFA/Conditional Access to the identity owner, and workspace
  or report access to the Fabric owner. Mark blocked participants incomplete
  until they can perform the live work. Watching a facilitator's live demo is
  useful, but it does not count as a participant completing the lab.

### Group rehearsal and capacity

Prepare the private assignments and approved report scaffold for the live
labs. Participants prompt Copilot to stage the 13 inputs in
Lab 1. Give each pair/person a separately approved isolated sandbox; names
alone are not sufficient isolation. Use the same immutable dataset and reviewed
notebook version.
Measure concurrent Spark sessions, cold-start delay, notebook duration, capacity
utilization, memory pressure, queued work and throttling at intended attendance.
Choose a measured stagger/parallelism limit and record it; do not guess an SKU,
resize capacity, or grant broader roles to make a demo work. Stop Spark sessions
after each exercise and again at exit.

## If a participant is blocked

Mark the affected lab blocked and route the issue to the owner. For a queued
job or an uncertain result, preserve the receipts and
[resume the same live run](../rehearsal.md#resume-after-an-interruption) from
the first unverified checkpoint. Don't skip verification, reset the sandbox,
or run an alternate simulator as completion.

The exit check requires verified, participant-prompted changes in the assigned
Fabric sandbox and a saved report that renders and filters. An optional
customer-domain exercise has its own approval and acceptance criteria. Core
work never requires Fabric-native Copilot.

## Troubleshooting boundaries

| Symptom | Safe response |
|---|---|
| Copilot Chat or Agent tools unavailable | Check Workspace Trust, GitHub account entitlement, the in-workspace target and organization policy. Do not count a CLI or Cloud session as panel execution. |
| Wrong tenant/account, expired session | Stop; log out and repeat approved sign-in with tenant selection; rerun read-only preflight; never reuse someone else's token |
| CA/device/network/private-link denial | Record the policy/error category without tokens and mark Lab 0 blocked; involve the identity/network owner, never bypass controls |
| Config rejected | Review the complete ignored override; canonical UUIDs, exact workspace name and explicit booleans are required; do not disable guards |
| Permission denied | Compare the action-specific access matrix; ask the owner for the minimum approved item permissions, not blanket Admin/Member |
| Fabric notebook missing tables | Verify default lakehouse UUID and execution order; use pre-staged catch-up, not a customer's current workspace |
| Source totals differ | Recount source, quarantine and duplicates before changing a measure; do not modify an acceptance constant to pass |
| Grand total right, months wrong | Inspect Date table coverage, active relationship, cardinality/filter direction and DAX filter removal; reconcile every month |
| Concurrent overwrite or model drift | Stop the write, preserve snapshots and isolate targets; re-plan and obtain fresh scoped approval |
| Throttling/slow Spark | Stop nonessential sessions, stagger within measured limits and retain job IDs; no capacity or tenant changes |

## Evidence and media

Use real task briefs, Git diffs and deterministic check output. Ask before any
recording, screenshot or sharing. Capture only approved synthetic screens;
exclude identities, account menus, URLs with tenant IDs/tokens, notifications and
other tabs. Keep captures ignored/outside Git until reviewed. The inherited
105 screenshots and ten recordings were **not bulk-copied**: they can contain
stale tenant/event UI and identities. Reuse an individual source image/clip only
after a facilitator verifies its instructional relevance and redacts it; no
recapture of unrelated screenshots is necessary for this Markdown-first kit.

## Exit and cleanup

Ask participants to explain one rejected join, one SME question, the approved
diff and why totals alone miss a Date defect. Collect the approved evidence
record, not credentials. Stop every Spark session in the Fabric notebook UI.
Review only owned item IDs from ignored state and the approved environment
record; delete exact disposable items manually under owner approval as described
in the live guide. Never delete a shared workspace/capacity or broaden RBAC.
Log out of Copilot/Fabric in shared environments, close/delete billable Codespaces
according to the organizer's policy, and retain only approved evidence.
