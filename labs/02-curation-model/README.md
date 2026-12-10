[Workshop home](../../README.md) | [Previous: Lab 1](../01-discovery/README.md)

# Lab 2: curate trusted data and model it

Turn the raw files into a star schema: a set of fact tables with measures
such as production units, and dimensions such as plant, date and product.
Keep the same browser Codespace open in **Copilot → Agent**. Finish Lab 1 before
starting: you need one run-owned Lakehouse with all 13 files verified in Fabric.

## Run and verify your Fabric notebooks

Send one prompt at a time. Review each plan for the exact assigned run, then
use the [approval reply](../../docs/participant-prompts.md#confirm-one-reviewed-action)
and verify the tool request before allowing it. An approval for one notebook
doesn't authorize the next one.

| Step | What to paste into Copilot Agent, and what to review | What success looks like |
|---|---|---|
| 1. Bronze | [Run Bronze](../../docs/participant-prompts.md#bronze-notebook). Approve only the named notebook. | 13 raw tables, 12,279 rows. |
| 2. Silver | [Run Silver](../../docs/participant-prompts.md#silver-notebook). Review the cleaning and quarantine scope first. | 26 quarantines separate from duplicates. |
| 3. Silver dimensions | [Run Silver dimensions](../../docs/participant-prompts.md#silver-dimensions-notebook). Approve it separately from Silver. | 20 product, 35 customer, and four plant rows, with unique keys. |
| 4. Gold | [Run Gold](../../docs/participant-prompts.md#gold-notebook). Check the last notebook only starts after the others are verified. | 13 output tables, 18 passing relationship key checks, 1,032,704 Actual Units. |
| 5. Create and plan the model | [Create and plan the model](../../docs/participant-prompts.md#create-and-plan-the-live-model). Approve just the run-owned model creation. Inspect the proposed relationships and measures without applying the plan yet. | A saved plan for 12 core tables, 18 one-way many-to-one relationships, and 14 measures. |
| 6. Apply and verify | [Apply the model plan](../../docs/participant-prompts.md#apply-and-verify-the-live-model). Expand the tool request. Its target and full digest must match the plan you just reviewed. Approve once. | Refresh completes and **all 30 months** match the independent source totals. Correct grand total alone is not enough. |

After each notebook open the tool result. Look for both **Completed** and
**data verified**. A job can finish without cell output in its receipt. If
evidence is missing, use the [prompt to verify the existing run](../../docs/participant-prompts.md#verify-an-existing-notebook-run)
or open the existing job in Fabric Monitoring. Do not rerun it to retrieve
its output. If a browser or Codespace disconnects, use the same assignment
and receipts, not a new run.

![Earlier browser rehearsal showing a Completed notebook job with no verification output](images/job-status-is-not-evidence.png)

![Earlier browser rehearsal showing a completed model update and refresh, with matching live DAX across 30 months](images/verified-model.png)

Check your results against the [workshop expected counts](../../docs/facilitator/expected-results.md).
Gold's plant/month aggregate is a comparison table, not a thirteenth model
table. Explain why joining facts on `BatchID` is not a substitute for shared
dimensions. Continue to the [reporting lab](../03-reporting/README.md).

The full-refresh notebooks are for disposable synthetic sandboxes only. Do
not copy their overwrite behavior into production. The alternative portal and
terminal procedures in [the facilitator reference](../../docs/rehearsal.md)
are not part of the participant workflow.
