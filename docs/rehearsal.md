[Workshop home](../README.md) | [Copy/paste prompts](participant-prompts.md)

# Live Chat rehearsal: one isolated synthetic run

Participants start with [Lab 0](../labs/00-prerequisites/README.md). This page
is the facilitator and runner reference. The live path creates a run-owned
Lakehouse, four notebooks, Direct Lake model and report in an **existing,
explicitly approved** sandbox. It never adopts a participant's existing item.
For a pre-staged terminal variant, use [the existing adapter](live-fabric.md).

## Organizer setup for the live labs

1. Send the reviewed branch and exact Git revision. Have learners complete
   [Lab 0](../labs/00-prerequisites/README.md) using their own approved
   Microsoft Entra account. That check needs only the learner's tenant ID
   and does not read any of the live exercise files below.
2. With the learner's Fabric owner, identify an existing isolated workspace
   on active capacity in **the learner's Fabric environment**. Confirm the
   license and action-specific minimum access. Supply the two assignment
   files for Lab 1 and the reviewed report export for Lab 3 through an
   approved private channel. The learner uploads them to the Codespace
   checkout root when each lab calls for them, never to Git or Chat.

   | Private file | Organizer preparation |
   | --- | --- |
   | `demo.local.yaml` | Copy [the default configuration](../demo.yaml). Set the approved tenant and exact workspace UUID and name, `approved_data: synthetic-only` and `allow_live_read: true`. Leave both item IDs null and keep `sandbox` and `allow_live_write` false for the Lab 1 workspace check. |
   | `workshop.local.yaml` | Fill [the assignment template](../templates/workshop-assignment.yaml) with the full reviewed commit, a unique lowercase run slug per learner/pair, and the same tenant/workspace plus the exact capacity UUID. Record the SHA-256 of the supplied report file **as bytes**. |
   | `workshop-report.local.json` | Review and hash the native template export described below before issuing the assignment. Supply the exact file for report planning in Lab 3. |

   The assignment is pinned after a successful read-only workspace check.
   Don't switch it in place once the run has started. Do not put credentials,
   earlier run state, or a cache into the files.
3. Keep the same Codespace and tenant from Lab 0. The guarded runner can
   use that sign-in but still requires the separate live assignment.
   In Lab 1, check the exact workspace and capacity assignment from
   **Copilot → Agent** before enabling writes. It does not prove capacity
   health; the Fabric owner checks that separately. Only authorize writes
   with `sandbox: true`, `allow_live_write: true` and separate per-stage
   approval. Lab 3 verifies browser access with the report the learner
   publishes, not a separate test report.

## Commands Copilot invokes

The participant prompts don't need IDs, command flags, or hashes. The runner
loads and verifies the local assignment. These read-only commands are what
Chat runs after the learner requests setup or status:

```bash
make fabric.rehearsal STEP=workspace
make fabric.rehearsal STEP=status
```

For every write, the **proposed tool command** still needs
`APPROVE_WORKSPACE=EXACT_WORKSPACE_UUID`. For hash-reviewed writes also include
`APPROVE_PLAN=EXACT_REVIEWED_SHA256`. Inspect the exact target and plan hash
before approving. Never derive consent from the assignment, user-configured
tool permission, or a stored receipt. The original advanced runner that uses
explicit `RUN` and `CAPACITY` remains available; those flags may not override
an assignment in the same checkout.

| Order | `STEP` | Tool evidence and approval |
| --- | --- | --- |
| 1 | `workspace` | Read-only target check, no Fabric writes. |
| 2 | `lakehouse` | New schema-enabled run Lakehouse, after checking the name does not exist. |
| 3 | `stage` | Upload only absent files and byte-verify all 13; abort on a mismatch. |
| 4 | `notebooks` | Approve one at a time: `NOTEBOOK=bronze`, `silver`, `silver-dims`, `gold`. The runner records the job and reads its guarded notebook verification summary. Check the actual counts, quarantine and key results; `Completed` alone is not data verification. |
| 5 | `model` | Exact 12 Gold tables of that Lakehouse, with no cross-workspace source. |
| 6 | `plan-model` then `configure` | Inspect the ignored model plan, review the relationships and measures, and approve its exact hash. The runner configures, refreshes and verifies the 30-month DAX result against independent raw-source SQL. |
| 7 | `plan-fault` then `fault` | Review the one-edge diff, healthy backup and restoration before approving the hash. The command captures the failing DAX, automatically restores on a known terminal change, and checks DAX again. |
| 8 | `plan-report` then `publish` | Provide the approved native PBIR scaffold described below, then review its hash and publish one report. Check the report binding and readback. |

## Resume after an interruption

Use the **same Codespace, same run slug, same approved workspace and same
established item IDs**. A restart is not a clean slate.

1. If Codespaces stopped, use GitHub's normal reconnect controls. Confirm the
   reviewed checkout and the **Copilot → Agent** target before resuming. If the
   original chat is unavailable, use a new chat on the same Codespace **only if**
   that target is still available. If it isn't, stop and report the workshop
   run as blocked; do not switch to **Cloud**.
2. Check the sign-in. A stop can clear the temporary RAM profile even though
   `demo.local.yaml` and `.state/` survived. Repeat
   [Lab 0's private sign-in](../labs/00-prerequisites/README.md#2-sign-in-to-azure-and-fabric-and-run-the-readiness-check)
   for the same tenant only if needed. Then run `STEP=workspace` from Chat
   again. Do not assume `capacity_assignment: Verified` means the capacity
   is active.
3. Paste the [resume prompt](participant-prompts.md#resume-after-an-interruption).
   `STEP=status` summarizes the saved checkpoints; it does not turn a saved
   receipt into a current service result. Preserve `.state/live/` and
   `.state/rehearsal/`. If a job or create has an uncertain outcome, reconcile
   the exact resource before any write. Do not remove a receipt, relaunch a
   completed stage, or adopt a same-named item.
4. Resume at the first **unverified** checkpoint, not the beginning. A
   `Completed` job can lack cell output in the runner receipt.
   `STEP=verify-notebook` with the same `NOTEBOOK` reads the existing job
   and its run-bound verification summary; it doesn't submit a new job.
   If the summary is missing or disagrees, open **Monitor** in Fabric, find
   that notebook and exact recorded run, and inspect its completed output.
   The runner does not adopt manual evidence as an automated pass. Preserve
   it for the organizer and stop at this checkpoint if the read is blocked.
   If the model is faulted, restore and verify it before any report action.

If publication was accepted but the runner could not finish readback, use
**`STEP=verify-report`**, not `publish`. It can reconcile a recorded operation
and recheck the existing report definition and authoritative model binding;
it cannot create or edit a report. A saved report still needs the Power BI
Viewing check.

`STEP=verify` reads the healthy model and source/DAX comparisons.
`STEP=restore` is the recovery entry point for the **same reviewed fault hash**.
It stops on drift or an uncertain operation rather than overwriting a model or
starting another fault. Check `.state/rehearsal/WORKSPACE_UUID/RUN_SLUG/` for
the exact receipts and reconcile outstanding writes and jobs before reissuing
any action. Do not remove a lock or receipt as a retry shortcut. The command
does not attempt to clean up remote Fabric items or stop shared capacity.

The [independent source query](../queries/monthly-source.sql) runs against
the unchanged seeded CSVs, not the model. If the rehearsal also requires
relational endpoint evidence, compare the result of
[monthly-fabric.sql](../queries/monthly-fabric.sql) in the approved
Lakehouse's SQL analytics editor. Treat that as a separate verification point.

## Approved native report scaffold

An organizer must supply an approved Fabric `getDefinition` response from a
synthetic, native Power BI report that already renders **one page, three
Cards (Actual Units, Scrap Rate %, Production Attainment %), a monthly line
chart and a by-plant bar or column chart**. Configure the plant chart to
filter the other visuals. Use explicit measures, not raw column aggregation.
Save only an authorized reusable export and retain its registered base
theme; do not copy private or third-party exports into Git.

For the assigned path, supply the checked export as
`workshop-report.local.json` and pin its byte hash in the assignment. The
advanced explicit runner can still load
`.state/rehearsal/WORKSPACE_UUID/RUN_SLUG/native-report.json`. The builder
rejects incompatible layouts and field bindings. It
preserves report and visual bytes, changes the semantic model binding only,
and removes the source `.platform` part. The previously verified one-card
control is not a five-visual scaffold. If no reviewed scaffold is available,
the publish stage is blocked; do not replace it with guessed metadata.

After publication, **operator** opens the saved link in Power BI *Viewing*
mode and checks layout and plant selection per the
[participant checkpoint](../labs/03-reporting/README.md#verify-the-saved-report).
Power BI can expand `definition.pbir`'s connection string on readback.
The runner verifies the exact model ID in the connection and the authoritative
report metadata, with all visuals and other public parts unchanged.
If a readback fails after creation, reconcile the saved item before any retry.
Keep screenshots and exact links private until review and redaction.

## Closeout

Check all owned jobs and operations are terminal and any faulted model is
restored before closing out. The operator clears the volatile profile in the
same Codespace, using the original tenant configuration:

```bash
uv run --frozen python -m workshop.chat_auth clear
```

Open [GitHub Codespaces](https://github.com/codespaces), find your workshop
Codespace by name, and choose **… → Stop codespace**. Confirm that GitHub shows
the instance as stopped. Do not select **Delete**. Stopping does not cancel
Fabric jobs. Leave prior runs and shared capacity alone. Record unsupported
policy or auth requirements separately from technical problems.
