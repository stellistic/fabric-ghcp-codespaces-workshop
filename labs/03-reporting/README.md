[Workshop home](../../README.md) | [Previous: Lab 2](../02-curation-model/README.md)

# Lab 3: diagnose repeated monthly figures

The report's grand total can be right even when every month is wrong.
Investigate the Date relationship, test the smallest safe change, and
compare each month against independent source SQL. Keep **Copilot → Agent**
open in the same browser Codespace.

## Test the fault, restore the model, and publish

Start from the healthy, run-owned synthetic model verified in Lab 2, not a
production or previous-run model. Keep the same workspace and receipts. Use
the [approval reply](../../docs/participant-prompts.md#confirm-one-reviewed-action)
only after reviewing the exact scope and restore plan.

Before planning the report (step 3), get the
[approved report template export](../../docs/rehearsal.md#approved-native-report-scaffold)
from the organizer. In **Explorer**, right-click the workshop folder and choose
**Upload**. Put `workshop-report.local.json` next to `README.md` and don't
edit it. Keep it out of Chat and Git; the runner verifies its exact bytes.

| Step | What to paste into Copilot Agent, and what to review | What success looks like |
|---|---|---|
| 1. Review the fault | [Plan the Date fault](../../docs/participant-prompts.md#plan-the-live-date-fault). Compare the baseline against source SQL. Inspect the healthy snapshot and the diff; only the production-to-Date edge may become inactive. | A saved plan and restore path for the exact run-owned model. No model write yet. |
| 2. Run and restore | [Run the reviewed fault and restore](../../docs/participant-prompts.md#run-the-reviewed-live-fault-and-restore). Check the scope and full plan digest in the proposed command, then approve once. | The faulty DAX repeats the grand total (and may include a blank row). The restored DAX has 30 matching months, no blank month, and 1,032,704 units total. There are terminal receipts for the fault and restore. |
| 3. Plan the report | [Prepare the report plan](../../docs/participant-prompts.md#prepare-the-report-plan). Check that the organizer's native scaffold passed its fingerprint and visual-role checks and that the target is the verified restored model. | One plan for a report with three cards, a monthly line chart, and one plant chart. No publish yet. |
| 4. Publish once | [Publish the reviewed report](../../docs/participant-prompts.md#publish-the-reviewed-report). Confirm exact target and reviewed digest in the tool request. | One saved report with verified model binding and a link. If the command errors after creation, [ask Chat to verify the existing report](../../docs/participant-prompts.md#verify-an-existing-report); don't publish another copy. |

![Earlier browser rehearsal highlighting only the production-to-Date relationship change and where to review the plan digest](images/review-date-fault.png)

![Earlier browser rehearsal showing a verified native scaffold and a separate read-only report plan](images/prepare-report-plan.png)

[Independent source SQL](../../queries/monthly-source.sql) and
[monthly DAX](../../queries/monthly.dax) answer the same question through
different paths. Check every month, not just a grand total. Missing, duplicate
or blank months count as failures in the healthy result, even if the total
matches. Preserve the faulty result, including a blank row if present. If
restoration or a write is uncertain, stop; don't continue to report publication.

### Verify the saved report

1. Open the **saved** run-owned link in a new browser tab in Power BI
   **Viewing** mode. Sign in privately if asked. Wait until three KPI cards,
   the monthly Actual Units line and four plant bars have rendered. `1M` is
   a rounded display value; the verified DAX total is **1,032,704**.
2. Select the **SG-01** bar. The cards and line should change to that plant.
   `251K` is rounded; the exact site total is **250,509**.
3. Click the selected bar again or clear the selection in the visual. Check
   that all visuals return to the baseline. Do not edit, save, or republish
   during this viewing check. A saved link or a successful API response is
   not proof that the report renders.

![Power BI ribbon from an earlier rehearsal with the Viewing mode selector highlighted](images/power-bi-viewing.png)

![Actual all-plant report with the three cards, monthly line and plant bars annotated](images/report-all-plants.png)

![Same actual report with SG-01 highlighted and changed cards and monthly line annotated](images/report-sg01.png)

## Finish and close out

Paste the [closeout prompt](../../docs/participant-prompts.md#close-out).
Check Copilot's summary against your actual evidence. Keep only the approved
sanitized results; don't include identities, credentials, or exact resource
IDs in a public issue or commit. Confirm the jobs have ended and the model
is healthy before following [the closeout guide](../../docs/rehearsal.md#closeout).
Stopping a Codespace is not deleting it.

**Optional challenge:** explain the same diagnosis for a different filter
without asking Copilot for the answer first. Use the
[customer application record](../../templates/customer-application.md) only
for an explicitly approved real example; the synthetic totals are not the
acceptance criteria for someone else's model.
