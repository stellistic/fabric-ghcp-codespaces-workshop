[Workshop home](../README.md) | [Lab 0: prerequisites](../labs/00-prerequisites/README.md)

# What to ask Copilot Chat

Paste **one box at a time** into **Copilot → Agent** in the browser Codespace.
Use the instructions in the lab to check the answer before continuing. These
are sample requests you can copy as written or put in your own words. You
don't need to add IDs, commands, or approval hashes to the prose.

For live work, your organizer supplies the private assignment files once.
Expand each tool request. Check the target, what the command does, and (where
applicable) that its approval value matches the plan you reviewed. Approve only
that action with **Allow Once** if prompted. Your tool permission is not
permission to change Fabric. Do not paste configuration, credentials or logs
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

## 1. Investigate the extracts

```text
I need to know whether these fictional files can support a monthly production
report. Start with the CSV headers, keys and vendor dictionary. What are two
things the files disagree with? Show me one join that could change a number
in the report, and one question I should ask the business owner. Run the
workshop's discovery check and show me the evidence. Please don't change the
source files or contact Fabric.
```

## 2. Curate the data and model it

### Offline curation plan

```text
Using what we found, how would you turn these files into data I could trust
for monthly reporting? Tell me what you would keep, clean, quarantine or
join, and how we'd know it worked. Show me which local outputs would change.
Please wait for my review and don't contact Fabric.
```

### Run offline curation

```text
I'd like to try the local curation plan we just reviewed. Use the workshop's
offline checks, and tell me what got quarantined, which key checks passed
and whether the monthly source totals match. Leave the source files untouched.
```

### 2A. Live preflight

```text
I've signed in privately and set up my workshop assignment. Can you check
from this Chat that the intended Fabric workspace and capacity assignment
are reachable? Use the workshop's read-only check, show what passed, and
stop without creating or changing anything.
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

### Reproduce the offline problem

```text
Let's see what a broken Date relationship looks like. Use only a local
synthetic copy and show me which files you'd change before creating it.
After I approve, reproduce the repeated monthly totals and explain why a
correct grand total doesn't rule out a problem. Don't contact Fabric.
```

### Review the offline repair

```text
What is the smallest change that would fix the repeated months in the local
copy? Compare the model and source evidence first. Show me the exact change,
how we could undo it, and how we'll check it. Don't apply it yet.
```

### Verify the offline repair

```text
Apply the local repair I just reviewed, after I confirm the proposed tool
action. Check the monthly numbers again against the independent source
totals. Leave the original data alone and label the result as an offline
simulation, not live DAX.
```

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

## Close out

```text
Help me check that I'm done. Tell me which steps ran offline, which ran in
Fabric, and what I still need to verify myself. For any live work, check that
my jobs ended and the model is healthy. Tell me what I should close or stop.
Don't delete anything or change shared capacity.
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
