---
name: power-bi-reconciliation
description: Use for the monthly Actual Units regression, bounded Date-relationship fault and restore, and Power BI PBIR publication and visual check in this workshop.
---

# Power BI reconciliation and publication

- Follow the [agent contract](../../../AGENTS.md) and [reporting lab](../../../labs/03-reporting/README.md).
  `make report.check` without actual DAX results is a local simulator. For live
  evidence compare [independent SQL](../../../queries/monthly-source.sql) and
  [monthly DAX](../../../queries/monthly.dax) over the approved synthetic data.
  Check each of 30 months, coverage and integer totals, not just the grand total.
  Retain blank months as evidence; do not discard them to pass a check.
- Offline sequence: review the scope, use `make report.fault` and
  `make report.check` (expect failure), then `make report.plan`. Show the
  exact saved plan digest and wait for review. Apply only that digest with
  `make report.repair` and `APPROVE_PLAN`, then check again. Do not treat
  offline simulation as live DAX.
- Compare grain, duplicate joins, date coverage, measure filter context and
  relationship activity. Propose only the production-to-Date edge change on the
  run-owned synthetic model. Record the original definition and scope, prove the
  restoration path, and obtain exact reviewed approval before any live change.
  Stop on unexpected drift. Restore the healthy definition, then check real
  DAX again; a completed update or refresh is not proof of restored numbers.
  In the live assigned path use `make fabric.rehearsal STEP=plan-fault` and
  then `STEP=fault` with the reviewed `APPROVE_PLAN` and exact
  `APPROVE_WORKSPACE` after separate learner consent. For an interrupted
  restore use the recovery instructions in [the runner guide](../../../docs/rehearsal.md).
- Use a reviewed native PBIR definition for the exact run's model. Preserve
  the report/page/visual shape and registered resources from the source
  definition; never guess `$schema` versions or transplant private exports into
  Git. Use `STEP=plan-report` to check the assigned scaffold and restored model.
  Recheck workspace, binding, name collision, and receipt before `STEP=publish`
  with exact reviewed approvals. If an item may already be saved, use
  read-only `STEP=verify-report`; do not publish another copy.
- Hand the saved report off for **native Power BI Viewing mode** inspection.
  Look for the three KPI cards, monthly trend and plant breakdown, then select
  and clear the plant and check the values. Separate a saved definition,
  successful queries and visible/interactive rendering in your result.
