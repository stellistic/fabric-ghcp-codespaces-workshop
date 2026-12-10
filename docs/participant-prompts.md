[Workshop home](../README.md) | [Lab 0: prerequisites](../labs/00-prerequisites/README.md)

# Participant prompts: Copilot Chat in Codespaces

Paste **one block at a time** into **Copilot → Agent** in your browser
Codespace. Expand the tool request before choosing **Allow Once**. Check the
command, target and whether it reads or writes. Allowing a tool does not
authorize Fabric changes: live writes also need the facilitator's scope and
any reviewed plan hash. Skip unexpected requests. Keep the local config,
device codes, tokens and logs out of your prompts and attachments.

## 0. Prove readiness

```text
Use the fabric-workshop skill and read AGENTS.md. Run git rev-parse HEAD using
your command tool in this Codespace checkout. If Microsoft Learn MCP is available,
look up the public Fabric report item definition format; send no local context or
IDs. Show the revision and which tools ran. Do not sign in, write files or access
a Fabric tenant.
```

**Check:** see actual Git tool output, not a guessed commit. See
[Lab 0](../labs/00-prerequisites/README.md) for the terminal and identity checks.

## 1. Investigate the extracts

```text
Use the fabric-workshop skill. Read the fictional CSV headers and vendor
claims, then run make discover. Show two header mismatches, one join problem
that could distort a KPI, and one question for the business owner. Compare
with the canonical dictionary only after logging observations. Do not edit
the source, change the oracle, or contact Fabric.
```

**Check:** 13 tables. Explain why the raw customer join can multiply orders
and why an inner join also loses unmatched orders. See [Lab 1](../labs/01-discovery/README.md).

## 2. Pick an exercise lane

### Offline: practice curation

```text
Propose an offline Bronze, Silver and Gold plan for the fictional extracts.
Once I approve the offline plan, run make curate and make source.months.
Verify the counts, key checks and totals. Do not contact Fabric or change
the source data.
```

**Check:** 26 rejected rows, separately from duplicate copies, and
1,032,704 total units. Then use the [offline reporting lab](../labs/03-reporting/README.md).
It simulates the Date fault and does not run live DAX. Skip the live-only
checkpoints below.

### 2A. Live preflight

Complete [Lab 0's private sign-in](../labs/00-prerequisites/README.md#3-live-only-check-microsoft-entra-and-fabric-access)
first. Use the facilitator's run slug and capacity ID; substitute them before
sending. These are scoped identifiers, not credentials. Do not send them to MCP.

```text
Run only make fabric.rehearsal RUN=RUN_SLUG CAPACITY=APPROVED_CAPACITY_ID
STEP=workspace for the configured synthetic target. Verify the workspace
and capacity assignment from this Chat. Show the zero-mutation result without
echoing credentials or file contents. Stop after this read-only check.
```

**Check:** `capacity_assignment: Verified` and `mutations: 0`. The
facilitator checks that the capacity is active and decides when to enable the
write flags in the ignored config. Keep the same run slug throughout.

### 2B. Create the Lakehouse and stage the files

```text
Use my approved synthetic run and the guarded runner in docs/rehearsal.md.
Show the exact target and commands for STEP=lakehouse and STEP=stage.
After I approve, create just the run-owned Lakehouse, stage only the
13 synthetic CSVs and verify their readback. Stop before any notebooks.
```

**Check:** one Lakehouse and 13 byte-verified files. If the command ends
uncertainly, use [resume, don't rerun](rehearsal.md#resume-after-an-interruption).

### 2C. Run and verify the notebooks

Use the same prompt **once per notebook**, replacing `NOTEBOOK_STAGE` with
`bronze`, `silver`, `silver-dims`, then `gold`, in that order.

```text
For my run-owned Lakehouse, propose the documented STEP=notebooks command
for NOTEBOOK=NOTEBOOK_STAGE only. After I approve, run it and report the
exact recorded job state. Compare actual verification output with the
expected results, or report that the facilitator needs to check the exact
job/output. Do not rerun a completed notebook or advance to the next stage.
```

**Check:** four completed jobs **and** verified data. Bronze has 13 tables
and 12,279 rows; Silver includes 26 quarantined rows; Silver dimensions shows
unique product/customer/plant keys; Gold has 18 passing key checks. A job
receipt can say `Completed` without including cell output. Ask the facilitator
to verify that job before moving on; don't submit the job again.

### 2D. Create and plan the model

```text
Use only my verified Gold tables. Show the STEP=model command. After I approve,
create one run-owned Direct Lake model, then use STEP=plan-model to prepare
the read-only configuration plan. Show the table, relationship and measure
scope and the exact plan hash. Stop before configuring the model.
```

**Check:** 12 tables, 18 active many-to-one relationships with one-way
filtering, and 14 measures. Verify the plan applies to your exact run.

### 2E. Apply the reviewed model plan

```text
Apply only the reviewed model plan for my run using STEP=configure and
APPROVE_PLAN=REVIEWED_MODEL_PLAN_SHA. Show the target and wait for approval
before writing. Verify the refresh and compare live DAX to independent
source SQL for all 30 production months. Stop before planning the Date fault.
```

**Check:** no monthly discrepancies; 1,032,704 total Actual Units. A model
definition write or a successful refresh alone is not a data check.

## 3. Live only: diagnose and repair the monthly defect

### 3A. Plan one Date relationship change

```text
Use the power-bi-reconciliation skill. Run STEP=plan-fault to compare the
healthy DAX and source SQL. Save the exact healthy definition and show the
one-edge production-to-Date diff, the restoration plan and the plan hash.
Stop without changing anything live.
```

### 3B. Run the reviewed fault and restore

```text
After I approve, run STEP=fault with APPROVE_PLAN=REVIEWED_FAULT_PLAN_SHA
only on my run-owned synthetic model. Retain the faulty monthly DAX, then
restore and verify as the runner directs. Compare the restored results to
source SQL. Stop if a write or restoration is uncertain. Do not publish.
```

**Check:** faulty months repeat the grand total (a blank row can also appear).
After restore, 30 production months match independently, with **1,032,704**
units total. A correct grand total does not prove the month filter works.

## 4. Live only: publish and inspect the report

### 4A. Prepare the plan

```text
Use the facilitator's approved native PBIR scaffold in my ignored run folder.
Run STEP=plan-report on my restored model. Check all five visual definitions,
resource registration and same-workspace binding. Show the exact report
plan hash and stop without publishing.
```

### 4B. Publish once

```text
Show the STEP=publish command for my run and APPROVE_PLAN=REVIEWED_REPORT_PLAN_SHA.
After I approve, publish once and verify the saved report binding and definition
readback. Return the report for browser viewing. Reconcile any error after
creation; do not publish another copy.
```

**Human checkpoint:** open the saved report in Power BI **Viewing**. Follow
the [annotated select-and-clear exercise](../labs/03-reporting/README.md#verify-the-saved-report).
An API success, a saved file, or a visual stuck on Loading is not a render pass.

## 5. Close out

```text
Summarize each stage and its evidence. Separate offline simulation,
Chat-run Fabric commands and human Viewing checks. Verify all jobs for this
run are terminal and the model is healthy. Identify any operator cleanup.
Do not delete Fabric items, modify shared capacity or reveal auth material.
```

The operator clears the approved temporary profile and stops the **exact**
Codespace. Keep exact receipts and unredacted screenshots out of Git.

## Fabric terms

| Term | In this workshop |
| --- | --- |
| Workspace | The Fabric container that holds this exercise's items. |
| Lakehouse | The place where we stage the CSV files and store the resulting tables. |
| Bronze / Silver / Gold | Raw landed data / cleaned and validated data / tables shaped for reporting. |
| Direct Lake semantic model | The tables, relationships and formulas Power BI uses over OneLake data. |
| DAX | The language used to define and query measures such as Actual Units. |
| PBIR | The report definition, including the layout, visuals and model binding. |
