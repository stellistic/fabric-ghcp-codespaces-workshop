[Workshop home](../../README.md) | [Previous: Lab 0](../00-prerequisites/README.md)

# Lab 1: investigate and land the data in Fabric

Can the vendor's description be trusted for monthly production reporting?
You'll compare the claims with the actual files, decide which joins are safe,
then have Copilot create a Lakehouse and stage the verified inputs in Fabric.
Finish [Lab 0](../00-prerequisites/README.md) before starting.

## Find the evidence in your Codespace

1. Return to your [Lab 0 browser Codespace](../00-prerequisites/README.md).
   Open **Explorer** and look at the first row of one
   [fictional CSV](../../data/landing/plant), then open the
   [vendor dictionary](../../fixtures/vendor-dictionary.json). The dictionary
   is a claim, not proof.
2. Open **Copilot → Agent** and paste the [discovery prompt](../../docs/participant-prompts.md#1-investigate-the-extracts).
   Expand the tool request before choosing **Allow Once**. It should read
   the local synthetic kit, run `make discover`, and write only ignored local
   evidence. Skip a request to change source data, sign in, or reach Fabric.
3. Expand the completed tool call and open `results/discovery.json` in
   **Explorer** or with **Quick Open**. If Explorer hides ignored files, type
   that exact path in Quick Open. Compare one reported finding with the CSV
   header or the affected keys yourself. Only then consult the canonical
   dictionary.

![Earlier browser rehearsal showing the prompt, two raw-header mismatches, and the discovery command in Copilot Agent](images/discovery-in-chat.png)

Record one evidence item, one rejected join and one open business question
in a private copy of the [investigation template](../../templates/investigation.md).

**Acceptance:** 13 tables, 12,279 rows; production has 25 exact duplicate rows
and six blank `ActualUnits`; the vendor omits `OperatorTeam` and invents
`RunDurationMinutes`; customer dimension has one duplicate key; six orders
reference absent customer 999. Reject the raw customer join until uniqueness
and unknown-member handling are resolved. Reject BatchID as a many-to-one join:
the proposed target is not unique. A clean PlantKey join supports a candidate
relationship, not the business interpretation of that relationship.

Discuss why a plausible diagram is insufficient. Product/customer duplicate
rows must not multiply fact values. Unknown members preserve counts but do
not resolve missing business meaning. Missing source fields are not permission
to invent them.

**Scaling boundary:** this validates the provided extract, not a 200+ table
estate. For a real estate, obtain an approved metadata-only inventory, select
one domain/report with its owner, inspect only allowlisted schemas, sample
within approved limits, and expand in reviewed batches. Record coverage and
unknowns explicitly. Never upload an estate-wide export into Copilot by default.
For a staged synthetic Fabric lakehouse, use the browser SQL editor and the
read-only [allowlisted schema query](../../queries/schema-inventory.sql);
workspace item inventory alone does not establish a table's columns or keys.
Any customer allowlist change needs owner review before running a query or
sending its results to an assistant.
Do not use the synthetic model-recovery notebook as a customer discovery
shortcut: its TOM connection can require model write permissions even when
planning. Use an approved read-only metadata/query interface instead; do not
broaden access solely to make inspection convenient.

## Land the verified files in Fabric

1. Set up the live exercise in **your own organization's Fabric environment**.
   Ask the organizer and your Fabric owner for the
   [approved sandbox assignment](../../docs/rehearsal.md#organizer-setup-for-the-live-labs).
   In Codespace **Explorer**, right-click the workshop folder and choose
   **Upload**. Put `demo.local.yaml` and `workshop.local.yaml` next to
   `README.md`. These files stay local and Git-ignored. Keep live writes and
   `sandbox` off for the next check. The Entra tenant must match the one you
   signed into in [Lab 0](../00-prerequisites/README.md#2-sign-in-to-azure-and-fabric-and-run-the-readiness-check).
2. Paste [Check Fabric access](../../docs/participant-prompts.md#check-fabric-access)
   into **Copilot → Agent**. Expand the tool request and allow only
   `make fabric.rehearsal STEP=workspace`. Check that it resolved your assigned
   workspace, reports `capacity_assignment: Verified` and `mutations: 0`.
   If blocked, ask the Fabric owner to check the assignment, capacity health
   and permissions. Do not enable writes while this check is blocked.

   ![Earlier Copilot Agent workspace preflight showing exit zero, verified assignment and zero Fabric mutations; target details redacted](images/verify-copilot-fabric-preflight.png)

3. Only after the organizer explicitly approves sandbox writes for your
   assigned run, open `demo.local.yaml` from **Explorer**. Change only
   `fabric.sandbox` and `security.allow_live_write` to `true`, then save.
   Close the file and remove any configuration attachment from Chat.
   Without scoped write access, stop and tell the organizer what is blocked.
4. Paste [Create the Lakehouse](../../docs/participant-prompts.md#create-the-lakehouse).
   Review the exact assigned workspace, proposed name and one-create scope.
   Use the [approval reply](../../docs/participant-prompts.md#confirm-one-reviewed-action)
   and approve only the matching tool request. Expect one run-owned Lakehouse.
   If a name already exists, stop rather than adopting it.
5. Paste [Stage the files](../../docs/participant-prompts.md#stage-the-files).
   Approve only the upload of the committed synthetic inputs to that
   Lakehouse. Look for **13 byte-verified input files**. If the result is
   uncertain, [check the existing run](../../docs/rehearsal.md#resume-after-an-interruption)
   rather than creating another Lakehouse or submitting the upload again.

Continue to [Lab 2: trusted curation and modeling](../02-curation-model/README.md)
only after the Fabric staging check passes.
