[Workshop home](../README.md) | [Lab 0: prerequisites](../labs/00-prerequisites/README.md)

# Golden prompts for Copilot Chat

Paste **one box at a time** into **Copilot → Agent** in the browser Codespace.
Use the instructions in the lab to check the answer before continuing. Copy
these prompts as written or adapt the goal, the evidence you want to see,
and what must not change. You don't need to add IDs, commands, or approval
hashes to the prose.

Before live work in Lab 1, use the approved assignment files for your
organization's Fabric sandbox. Lab 0 does not require these files.
Expand each tool request. Check the target, what the command does, and (where
applicable) that its approval value matches the plan you reviewed. Approve only
that action with **Allow Once** if prompted. This button permits a tool call;
it does not replace your explicit approval of the Fabric action. Do not paste
configuration, credentials or logs
into Chat or attach them to a public documentation query. If the assigned
target or earlier evidence cannot be verified, stop rather than guessing.

## 0. Prove readiness

```text
I'm in the workshop Codespace. Can you check that you can run a Git command
here and show me the actual revision? Load the workshop skill and, if
Microsoft Learn is available, look up the public Fabric report definition
format. Don't include anything about my workspace or account in that query.
This is just a setup check; don't sign in or contact my Fabric workspace.
```

### Confirm one reviewed action

Use this reply when Chat has shown a plan and is waiting for your decision.
If the proposed command then asks for tool permission, review it and choose
**Allow Once** only if it matches. If it differs, skip it and ask for a new plan.

```text
I've reviewed the target and the plan you just showed me. Go ahead with
that single action on my assigned workshop run. If anything has changed
since I reviewed it, stop and show me what changed before doing anything.
Don't move on to the next step yet.
```

## 1. Investigate the extracts

```text
I need to know whether these fictional files can support a monthly production
report. Start with the CSV headers, keys and vendor dictionary. What are two
things the files disagree with? Show me one join that could change a number
in the report, and one question I should ask the business owner. Run the
workshop's discovery check and show me the evidence. Please don't change the
source files or contact Fabric.
```

### Check Fabric access

```text
I've signed in privately and set up the workshop assignment for our Fabric
sandbox. Before we create anything, can you check from this Chat that the
intended workspace is reachable and on the assigned capacity? Use the
workshop's read-only check, tell me what passed, and stop without changing
anything.
```

### Create the Lakehouse

```text
I need a place to land the synthetic files. Show me where you'd create one
Lakehouse for my assigned workshop run. Wait for my approval. If there is a
name collision or the target can't be verified, stop. Don't upload files yet.
```

### Stage the files

```text
Show me the upload plan for the workshop CSVs in my new Lakehouse. Once I've
approved the upload, copy only the synthetic inputs and check that all 13
arrived unchanged. Stop before running a notebook.
```

## 2. Curate the data and model it

### Bronze notebook

```text
I'd like to see what landed as raw data. Show me the plan to run only Bronze
in my workshop Lakehouse and wait for approval. After it runs, verify the
actual table and row counts. Don't run Silver, and don't resubmit Bronze just
to recover its output.
```

### Silver notebook

```text
Bronze has been checked. Show me what the Silver notebook will clean up and
what it will quarantine in my run. Wait for approval before running just that
notebook. Check the real output and tell me whether the rejects match what
we expected. Stop before building the dimensions.
```

### Silver dimensions notebook

```text
Can you prepare the missing Silver dimensions for my run? Show me the plan
and wait for approval before running the Silver dimensions notebook. Check
that product, customer and plant each have unique keys. Stop before Gold.
```

### Gold notebook

```text
The Silver checks passed. Show me the plan to build the Gold tables for my
run and wait for approval before running that notebook. Check the table
counts, relationship keys and the actual production total. Stop before
creating the model.
```

### Create and plan the live model

```text
I want one Direct Lake model for monthly reporting over the Gold tables we
verified. Show me the target and wait for approval before creating just
that model. Then show me the relationships and measures you'd add and the
exact plan I need to review. Don't apply that plan yet.
```

### Apply and verify the live model

```text
Apply only the model plan I just reviewed. Show me the target and the
reviewed plan in the proposed command, and wait for approval before writing.
After refreshing the model, compare the live DAX with the independent
source totals month by month. Stop if anything doesn't match.
```

## 3. Diagnose and repair the monthly report

### Plan the live Date fault

```text
Can you show me how one inactive Date relationship could make every month
look the same? Use only my synthetic run's healthy model. Verify the current
monthly results and show me the one relationship you'd change, how you'd
restore it, and the exact plan for review. Don't change anything yet.
```

### Run the reviewed live fault and restore

```text
Use only the one-relationship fault plan I just reviewed, including its
restore. Show me the exact proposed command and wait for my approval.
Then capture what broke, restore the original model and prove the months
match the source again. If recovery is uncertain, stop. Don't publish.
```

## 4. Publish and inspect the live report

### Prepare the report plan

```text
I'd like one report over my restored model. Use the native five-visual
template my organizer provided. Show me that it's the reviewed template,
which model the report will use, and what the visuals will show. Give me the
exact publication plan to review, but don't publish yet.
```

### Publish the reviewed report

```text
Publish the one report from the plan I just reviewed. Let me confirm the
proposed command first. Verify the saved report points to my restored model,
then give me the link so I can check it in the browser. If a check fails after
the report was saved, reconcile that report; don't create another copy.
```

## Resume after an interruption

```text
My Codespace stopped during the workshop. Can you check the same assignment
and saved receipts, tell me the last verified step, and show me the next safe
check? Don't create items, replay a notebook, or change the model while
recovering the status.
```

### Verify an existing notebook run

```text
The notebook says it completed, but I haven't seen its data checks. Can
you read the evidence for the run we already started and tell me whether
the results match? Don't run the notebook again. If the evidence is missing,
show me where to check the existing job in Fabric and stop there.
```

### Verify an existing report

```text
Copilot may have saved the report before the check failed. Can you verify
the report that this run already created and confirm it points to my restored
model? Give me its link if verified. Don't create or change any report.
```

## Close out

```text
Help me check that I'm done. Summarize what you actually changed in my
Fabric workspace and what the checks proved. Tell me what I still need to
verify in Power BI. Check that my jobs ended and the model is healthy, and
tell me what I should close or stop. Don't delete anything or change shared
capacity.
```

## Fabric terms

| Term | In this workshop |
| --- | --- |
| Workspace | The Fabric container that holds this exercise's items. |
| Lakehouse | The place where we stage the files and store the resulting tables. |
| Bronze / Silver / Gold | Raw landed data / cleaned data / tables shaped for reporting. |
| Direct Lake semantic model | The relationships and measures Power BI uses over OneLake tables. |
| DAX | The language used to define and query measures such as Actual Units. |
| PBIR | The report definition, including its layout, visuals and model connection. |
