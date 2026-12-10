# GitHub Copilot Workshop

Use **GitHub Copilot as an agentic assistant** to investigate data, review a
curation plan, and diagnose a repeated-month reporting defect. **Microsoft Fabric
is the target data platform**, not the assistant. Fabric/Power BI Copilot and
Fabric AI Functions are separate, optional products, not core prerequisites.

The participant surface is **GitHub Copilot Chat in Agent mode** in the browser
Codespace. Nothing needs installing on participant laptops. Copilot's command
tools run in the Codespace; Spark and semantic-link code run **in Fabric**.

## Start here

Open this repository from the organizer's link in your browser and check that
you are on the reviewed release or branch. Start with [Lab 0](labs/00-prerequisites/README.md);
you do not need the desktop app. Then follow one path all the way through:

- **Offline**: Codespaces and GitHub Copilot Agent only. Practice on the
  synthetic files with no Microsoft sign-in or Fabric account.
- **Live**: GitHub Copilot Agent runs Fabric in your organizer-assigned
  synthetic sandbox. You sign in privately and review every write. If the
  access check fails, use the offline path rather than widening access.

1. In [Lab 0: prerequisites](labs/00-prerequisites/README.md), check the
   browser Codespace, Copilot Agent and, for the live lane only, Fabric access.
2. Use the [copy/paste prompts](docs/participant-prompts.md) for
   [discovery and dictionary verification](labs/01-discovery/README.md).
3. Build [trusted curation and a model](labs/02-curation-model/README.md).
4. [Investigate and repair monthly reporting](labs/03-reporting/README.md).
5. Optionally apply the read-only method to **one approved domain/report**, recording
   [customer application evidence](templates/customer-application.md).

Facilitators: [runbook and timed agenda](docs/facilitator/runbook.md),
[approved-environment record](templates/approved-environment.md),
[expected results](docs/facilitator/expected-results.md),
[preparation trail](docs/preparation-trail.md).

## Reproducible offline path

These are the offline commands for Copilot Chat or independent verification in
the remote terminal after the devcontainer setup completes:

```bash
make gates
make offline
make report.fault
make report.check       # expected nonzero: repeated monthly totals
make report.plan        # review results/repair-plan.json; copy its SHA256
# After independently reviewing the one-relationship diff:
make report.repair APPROVE_PLAN=<reviewed-sha256>
make report.check       # all 30 production months and the total must match
```

`make offline` reads only committed synthetic fixtures and writes ignored local
evidence. It does **not** call GitHub Copilot, authenticate, provision, or contact
Fabric. The fault is an explicitly labeled, narrow **offline Date-filter
simulator**, not a general DAX engine. The optional live path uses the same
source/month acceptance criteria and an actual DAX query.

## Architecture and contracts

| Contract or boundary | Purpose |
|---|---|
| [demo.yaml](demo.yaml) | Client-agnostic, offline-safe defaults; no tenant or workspace selected |
| [data-model](data-model/README.md) | Typed source dictionary, grain, relationships, rules and SME questions |
| [data/landing](data/landing) | 13 fictional K-Corp CSVs: 12,279 raw rows; optional synthetic PDFs |
| [workshop](workshop) | Strict config, observation, Python reference curation, independent SQL oracle, guarded live adapter |
| [notebook sources](tools/notebooks/src) | Reviewable percent-format source; [generated notebooks](notebooks) execute in Fabric |
| [queries](queries) | Independent source SQL and core-only DAX checks |
| `results/`, `.state/` | Ignored evidence, snapshots, reviewed plans and created item IDs |

This is a **13-table teaching exercise**, not a claim to govern a 200+ table
estate. Eight dimensions and four facts form the core model: **12 model tables,
18 relationships, 14 measures**. Gold also contains the SQL checkpoint
`agg_plant_month`. The illustrative anomaly table is bronze-only.
Utility extraction is a [separate appendix](docs/appendix-utilities.md);
core tables, DAX and reporting never depend on it.

The learning loop is: **outcome -> context -> investigate -> evidence and
proposed plan -> approve scoped changes -> execute with tools -> independently
verify -> iterate**. Evidence does not establish business or clinical meaning;
definitions require an SME. Nothing here diagnoses a real customer's report.

## Access, costs and readiness

You need repository access, an organization-approved GitHub Copilot entitlement
with in-editor Chat and Agent access, and Codespaces access/budget. **These do not grant Fabric
capacity, Fabric/Power BI licenses, data access, or native Copilot entitlement.**
The offline path needs no Fabric account. For optional Fabric work, an owner
pre-stages an approved, isolated sandbox on an existing supported capacity.
See the [assigned live rehearsal](docs/rehearsal.md) for the private setup pack
and guarded commands, and [the access matrix](docs/live-fabric.md) for
action-specific permissions.

**One supervised browser Codespaces rehearsal passed with Copilot Chat in Agent
mode.** Copilot invoked the live Fabric build, model, Date fault/restore, and
report publish. An operator handled sign-ins and verified the Power BI report.
This proves the path for that synthetic sandbox, not your organization's
Conditional Access, permissions, or group capacity. Lab 0 checks your own
setup. See the [preparation trail](docs/preparation-trail.md) for the gates.

Use [AGENTS.md](AGENTS.md) as the safety contract. Copy `demo.yaml` to ignored
`demo.local.yaml` only after environment approval; overrides are complete files,
not implicit merges. Keep customer records, metadata exports, credentials, raw
screenshots and logs out of Git.

## Reuse and rights

This workshop adapts an owner-supplied synthetic workshop baseline, preserving
its deterministic K-Corp seeder, notebook source/build approach and acceptance
counts. K-Corp and all examples are fictional. Person-like plant labels have
been replaced with explicit fictional roles and notification addresses use
`example.invalid`. Provenance and reuse boundaries are in
[ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md). See [LICENSE](LICENSE) for content rights;
product subscriptions and third-party dependency licenses are separate.

Canonical repository:
[stellistic/fabric-ghcp-codespaces-workshop](https://github.com/stellistic/fabric-ghcp-codespaces-workshop).
