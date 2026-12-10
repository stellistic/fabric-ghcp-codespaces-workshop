[Workshop home](../../README.md) | [Previous: Lab 1](../01-discovery/README.md)

# Lab 2: curate trusted data and model it

Turn the raw files into a star schema: a set of fact tables with measures
such as production units, and dimensions such as plant, date and product.
Keep the same browser Codespace open in **Copilot → Agent**. Finish Lab 1 before
starting. Use only one lane below.

## Offline lane: practice curation with no Fabric account

1. Paste the [offline curation plan prompt](../../docs/participant-prompts.md#offline-curation-plan).
   Review what stays raw, what gets quarantined, and what would be joined.
   The plan should preserve source files and use only ignored local outputs.
2. Paste the [offline curation prompt](../../docs/participant-prompts.md#run-offline-curation)
   when you have reviewed the plan. Expand the tool request, check that it
   runs only the local workshop commands, and choose **Allow Once** if asked.
3. Use **Quick Open** to inspect `results/curation.json`,
   `results/quarantine.csv`, and `results/source-months.json`. Look for
   **26 quarantined records**, **18 passing key checks**, and **1,032,704**
   Actual Units. Duplicate copies are counted separately from quarantines.
   Find one quarantine reason and one key that would have been unsafe to join.
   This is local evidence; it does not prove a Fabric model or refresh.
4. Continue to the [offline reporting exercise](../03-reporting/README.md#offline-lane-reproduce-and-repair).

## Live lane: work in your assigned synthetic sandbox only

You need a passing [Lab 0 live check](../00-prerequisites/README.md#3-live-only-check-microsoft-entra-and-fabric-access)
from Copilot Agent in this Codespace, and separate approval for this sandbox
and its writes. The organizer confirms active capacity and the minimum
permissions. Only if the organizer has explicitly cleared your assigned run
for sandbox writes, open `demo.local.yaml` from **Explorer**, change only
`fabric.sandbox` and `security.allow_live_write` to `true`, and save. Close
that tab and remove any configuration attachment from Chat before sending
the first prompt. If you only have read access, use the offline lane.
No local file, role, or prior tool approval grants permission for a later write.

| Step | What to paste into Copilot Agent, and what to review | What success looks like |
|---|---|---|
| 1. Create a Lakehouse | [Create the Lakehouse](../../docs/participant-prompts.md#create-the-lakehouse). Inspect the exact assigned workspace, proposed name and one-create scope before approving. | One run-owned Lakehouse. Stop rather than adopting a matching name. |
| 2. Stage the files | [Stage the files](../../docs/participant-prompts.md#stage-the-files). Check it writes only the committed synthetic inputs to that Lakehouse. | 13 byte-verified input files. |
| 3. Bronze | [Run Bronze](../../docs/participant-prompts.md#bronze-notebook). Approve only the named notebook. | 13 raw tables, 12,279 rows. |
| 4. Silver | [Run Silver](../../docs/participant-prompts.md#silver-notebook). Review the cleaning and quarantine scope first. | 26 quarantines separate from duplicates. |
| 5. Silver dimensions | [Run Silver dimensions](../../docs/participant-prompts.md#silver-dimensions-notebook). Approve it separately from Silver. | 20 product, 35 customer, and four plant rows, with unique keys. |
| 6. Gold | [Run Gold](../../docs/participant-prompts.md#gold-notebook). Check the last notebook only starts after the others are verified. | 13 output tables, 18 passing relationship key checks, 1,032,704 Actual Units. |
| 7. Create and plan the model | [Create and plan the model](../../docs/participant-prompts.md#create-and-plan-the-live-model). Approve just the run-owned model creation. Inspect the proposed relationships and measures without applying the plan yet. | A saved plan for 12 core tables, 18 one-way many-to-one relationships, and 14 measures. |
| 8. Apply and verify | [Apply the model plan](../../docs/participant-prompts.md#apply-and-verify-the-live-model). Expand the tool request. Its target and full digest must match the plan you just reviewed. Approve once. | Refresh completes and **all 30 months** match the independent source totals. Correct grand total alone is not enough. |

After each notebook open the tool result. Look for both **Completed** and
**data verified**. A job can finish without cell output in its receipt. If
evidence is missing, use the [read-only recovery check](../../docs/rehearsal.md#resume-after-an-interruption)
or open the existing job in Fabric Monitoring. Do not rerun it to retrieve
its output. If a browser or Codespace disconnects, use the same assignment
and receipts, not a new run.

![Earlier browser rehearsal showing a Completed notebook job with no verification output](images/job-status-is-not-evidence.png)

![Earlier browser rehearsal showing a completed model update and refresh, with matching live DAX across 30 months](images/verified-model.png)

Check your results against the [workshop expected counts](../../docs/facilitator/expected-results.md).
Gold's plant/month aggregate is a comparison table, not a thirteenth model
table. Explain why joining facts on `BatchID` is not a substitute for shared
dimensions. Continue to the [live reporting exercise](../03-reporting/README.md#live-lane-test-the-fault-and-publish).

The full-refresh notebooks are for disposable synthetic sandboxes only. Do
not copy their overwrite behavior into production. The alternative portal and
terminal procedures in [the facilitator reference](../../docs/rehearsal.md)
are not part of this participant lane.
