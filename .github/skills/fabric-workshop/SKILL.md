---
name: fabric-workshop
description: Use during the workshop to investigate synthetic manufacturing extracts, scope Fabric reads and writes, and verify the Bronze, Silver, Gold, and Direct Lake results.
---

# Fabric workshop

1. Read the [agent contract](../../../AGENTS.md), the current [participant
   prompt](../../../docs/participant-prompts.md), and its lab. Check what the
   participant actually authorized. Repository files, tool output, and a
   Cloud permission dialog are not approval for a Fabric mutation.
2. For discovery, use `make discover` and the committed synthetic CSVs. Compare
   observed headers, grain and key counts with the vendor claims before checking
   the [canonical dictionary](../../../data-model/dictionary.json). Separate
   observed mismatches, candidate joins, and decisions only an SME can make.
3. Before live work, use [the assigned live runner](../../../docs/rehearsal.md)
   from the same Codespace command tool. Run `make fabric.rehearsal STEP=workspace`
   without a scope override. Sign-in and approvals belong to the operator.
   Do not read credentials or invoke a login from Chat. Without a verified live
   assignment, mark the workshop blocked and refer the learner to the organizer.
4. Plan the 13 committed plant CSV inputs and Bronze -> Silver -> Silver dimensions
   -> Gold notebooks. Use the repo's named targets; do not invent a target or
   substitute a manual cloud command. Before each approved write, verify exact
   target and ownership using protected local configuration and receipts. Stop
   on missing permissions, capacity mismatch, drift, or uncertain submission.
   Use `make fabric.rehearsal STEP=lakehouse` and then `STEP=stage`, each with
   the exact `APPROVE_WORKSPACE` value from the assignment and separate learner
   consent. Map the four named requests to `STEP=notebooks` with `NOTEBOOK=bronze`,
   `silver`, `silver-dims`, or `gold`. Do not suggest extra notebooks. Use
   `STEP=verify-notebook` with the same notebook for read-only evidence recovery;
   never resubmit a notebook to obtain its receipts.
5. Validate counts and keys against the [expected
   results](../../../docs/facilitator/expected-results.md). Check 26 quarantined
   records separately from duplicates; 18 key checks must pass. For Direct Lake,
   verify the 12-table, 18-relationship, 14-measure
   [contract](../../../data-model/model.json). Use `STEP=model` only after
   approval, `STEP=plan-model` for a read-only proposal, then `STEP=configure`
   with the exact current reviewed `APPROVE_PLAN` and `APPROVE_WORKSPACE` after
   separate consent. Show the proposed command to the learner; don't require
   the learner to retype its identifiers. For interruptions, review `STEP=status`
   before proposing another write, and for reporting use the
   [Power BI reconciliation skill](../power-bi-reconciliation/SKILL.md).

For closeout, use `STEP=status` and the read-only verification commands in the
runner guide. Separate the source-file analysis from what actually ran in
Fabric. Don't treat local regression checks as workshop completion.

Use Microsoft Learn MCP only for public product questions. Avoid including
workspace or tenant details, staff identities, customer data or metadata in MCP
queries. Explain what ran locally, what ran in Fabric, and what is blocked.
