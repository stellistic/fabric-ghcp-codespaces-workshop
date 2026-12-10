[Workshop home](../../README.md) | [Previous: Lab 0](../00-prerequisites/README.md)

# Lab 1: discover data and challenge a dictionary

Can the vendor's description be trusted for monthly production reporting?
You'll compare the claims with the actual files and decide which joins are safe.
This lab is offline for everyone; no Fabric sign-in is needed.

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

**Checkpoint:** use the canonical dictionary for comparison, but retain
contradictory evidence and unresolved definitions. Continue to
[trusted curation and modeling](../02-curation-model/README.md).
