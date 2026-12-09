[Workshop home](../README.md) | [Browser setup](codespaces.md)

# Participant prompts: Copilot Chat in Codespaces

Open **GitHub Copilot Chat** in your browser Codespace and select **Agent** for
the open workspace, not the Cloud execution target. Paste one block at a time.
Expand the tool calls to see what Chat actually ran. Review the command and its
scope before allowing it; never use **Always Allow** for the workshop. Do not
paste device codes, tokens, customer records, or full local configuration into
Chat. Human login, approvals and browser viewing are labeled separately.

## 0. Prove readiness

```text
Use the fabric-workshop skill and read AGENTS.md. Use your command tool to run
git rev-parse --short HEAD from this checkout. Use Microsoft Learn MCP to look up
the public Fabric report item definition format; send no local context or IDs.
Tell me the revision, what the source says about PBIR, and which tools ran. Do not
write files, sign in or access a Fabric tenant.
```

Look for the skill in **Chat: Open Customizations** or the `/` picker and check
that Chat actually used it. Open the tool details and look for the
`microsoft-learn` call and the expected checkout. If policy disables MCP, use
the documentation link in [browser setup](codespaces.md#microsoft-learn-mcp)
and record MCP as unverified. Missing Agent terminal access blocks live work.

## 1. Investigate the extracts

See [Lab 1](../labs/01-discovery/README.md).

```text
Use the fabric-workshop skill. Read the synthetic CSV headers and the vendor
claims, then run make discover and examine the ignored results. Show two
observed header mismatches, one grain or join problem that could alter a KPI,
and one SME question. Compare with the canonical dictionary only after logging
observations. Do not clean the source, change the oracle, or contact Fabric.
```

**Checkpoint:** 13 tables. Verify the missing `OperatorTeam` and unsupported
`RunDurationMinutes` claims, and explain why the raw customer join can inflate
counts. Inspect an actual row/key count before accepting a recommendation.

## 2. Propose the curation and model

See [Lab 2](../labs/02-curation-model/README.md). For the offline lane, stop after
the plan, then ask Chat to `make curate` and `make source.months` with no cloud
access. Continue to the offline fault in Lab 3. For the live lane the organizer
must provide an approved, isolated Lakehouse and scope; complete the separate
[Fabric sign-in](codespaces.md) privately first. For a fresh rehearsal, use
the [isolated live runner](rehearsal.md), which creates its own Lakehouse.
Local setup is not Fabric authorization.

```text
Use the fabric-workshop skill. Based on Lab 1, propose Bronze, Silver and Gold
steps, the data-quality checks, the model grain, and how to prove the metrics.
If I have explicitly authorized live reads and configured my isolated sandbox,
run only the documented preflight (STEP=workspace for the fresh rehearsal)
from this Chat and show the verified scope
without copying config or credentials. Otherwise plan offline only. List exact
actions, prerequisites, ownership checks and stop conditions. Stop for approval.
```

```text
Apply only the curation scope I just approved, using the documented commands.
Before each Fabric write show its target and ask for approval. For a fresh
rehearsal run, use the documented fabric.rehearsal stages to create the
Lakehouse, stage and verify the 13 files, execute Bronze, Silver, Silver
dimensions and Gold in order, then create and configure the Direct Lake
model. Pause to show the model plan hash before applying it. Report the
notebook checks and the independent month comparison, not just HTTP success.
Stop if a prerequisite or approval is missing or a submission is uncertain.
```

**Checkpoint:** four successful notebook runs in the live lane, 26 quarantines
and 18 passing key checks. Reconcile the 12-table, 18-relationship, 14-measure
model separately. Use the [isolated runner](rehearsal.md) for a fresh run or
the [notebook adapter](live-fabric.md) for the pre-staged variant.

## 3. Reproduce and repair the monthly defect

See [Lab 3](../labs/03-reporting/README.md). In the offline lane, use
`make report.fault` and `make report.check`; use `make report.plan`, review the
hash, then separately approve `make report.repair`. In the live lane, use
only the run-owned synthetic model and a reviewed plan and restoration path.

```text
Use the power-bi-reconciliation skill. Compare independent source SQL with the
monthly evidence for this synthetic run. Identify the change to the
production-to-Date relationship that would reproduce the repeated total.
Show the original definition or fixture, exact one-edge diff, how to restore,
and how to verify the result. Stop before changing anything live. Do not
substitute simulated DAX for real DAX or edit any earlier model.
```

```text
Apply only the reviewed, approved fault and restore exercise on the stated
synthetic target. Use STEP=fault with the reviewed hash for the live exercise.
Preserve the failing DAX rows, including a blank if present. Confirm the
restored result against independent SQL. If validation or restoration is
uncertain, stop and show the blocker. Do not publish unless recovery is verified.
```

**Checkpoint:** on the healthy version, each of 30 production months matches
and the total is **1,032,704**. An unchanged grand total is not evidence of
working month filters.

## 4. Publish and inspect the report

This is live only. The organizer must supply an approved reusable five-visual
PBIR definition and a verified healthy model. Follow [the saved report
procedure](../labs/03-reporting/README.md#saved-synthetic-report). If the
definition, guarded publish route, or approval is missing, report the blocker.

```text
Use the power-bi-reconciliation skill. Propose publication of one report on this
run's healthy model. Validate the native PBIR scaffold, resource registrations,
visual field roles and the exact same-workspace binding. Wait for approval.
After approval use STEP=publish and the reviewed hash. Publish once, reconcile its receipt,
and return the saved report for viewing. Saving and readback are not rendering.
```

**Human viewing checkpoint:** in the Power BI browser, verify the three cards,
the monthly trend and the plant visual. Select `SG-01`, check 250,509 Actual
Units against DAX, then clear and check **1,032,704**. A visual stuck on Loading,
an empty export or a 200 response is not a pass.

## 5. Close out

```text
Summarize each stage, the tool calls and acceptance evidence, separating local
simulation, real Fabric and operator visual checks. Verify all jobs for this
run are terminal and the model is healthy. Identify any operator cleanup.
Do not delete Fabric items, modify shared capacity or reveal auth material.
```

The operator clears the approved temporary auth profile and stops the **exact**
Codespace using GitHub's Codespaces controls. The facilitator keeps private
receipts out of Git and uses the [screenshot checklist](facilitator/chat-evidence.md).
