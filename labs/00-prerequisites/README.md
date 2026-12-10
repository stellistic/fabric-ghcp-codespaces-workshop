[Workshop home](../../README.md) | [Next: investigate the data](../01-discovery/README.md)

# Lab 0: can I join the workshop?

Do this before the workshop, on the same browser and network you plan to use.
You need the workshop GitHub repository, a GitHub account entitled to Copilot
Agent, and Codespaces access. The **offline lane** uses only fictional data and
does not require a Microsoft sign-in. The **live lane** additionally needs the
facilitator's approved Microsoft Entra account and synthetic Fabric workspace.
Nothing needs to be installed on your laptop.

## 1. Open the reviewed browser Codespace

1. In your web browser, open the repository link the organizer sent. Sign in
   to GitHub with your enrolled account and check the branch against the
   organizer's release instructions. Select **Code → Codespaces**.
   Use **New with options** under **…** if
   you need to confirm the branch or machine before creating it. Codespaces
   usage may be metered. Wait for setup to finish.

   ![GitHub Code menu with Codespaces and New with options highlighted](images/01-open-codespaces.png)

   ![Codespace creation form with the branch, machine type and Create codespace button highlighted](images/02-create-codespace.png)

2. If you see **Restricted Mode**, open the Command Palette from the **View**
   menu and run **Workspaces: Manage Workspace Trust**. After reviewing the
   workshop repo, trust only its folder, and only if your organization allows it.
   If the dialog that opens when you create a terminal already offers
   **Trust Folder & Continue**, review that exact folder before selecting it.
   If policy blocks it, stop; do not trust a parent folder or change policy.

   ![Real Workspace Trust prompt with Trust Folder and Continue highlighted](images/03-review-workspace-trust.png)

3. Open **Terminal → New Terminal** in the browser editor. This is the remote
   Codespace terminal, not your laptop terminal. From the workshop folder:

   ```bash
   python3 -m workshop.prerequisites
   ```

   If given a reviewed commit, add `--expected-revision` followed by the
   facilitator's Git SHA (at least 7 characters). Wait for
   `OFFLINE_CHECKS_PASSED` before opening the next lab. This checks the
   environment and imports; it does not log in, install dependencies or call
   a network service. If setup is blocked, use the
   [Codespaces troubleshooting guide](../../docs/codespaces.md).

   ![Codespace terminal showing OFFLINE_CHECKS_PASSED, Fabric not checked, and the saved report path](images/04-run-offline-check.png)

## 2. Verify GitHub Copilot in this workspace

1. Open **Copilot Chat**. If it asks you to sign in, complete GitHub sign-in
   privately with the account that has your Copilot seat.
2. In a new session choose **Copilot** as the session target for this
   Codespace and **Agent** as the mode. Do not choose **Cloud** or run the
   standalone Copilot CLI in the terminal. If the required target or command
   tool is missing, report that explicitly rather than claiming readiness.
3. Paste only the [readiness prompt](../../docs/participant-prompts.md#0-prove-readiness).
   Confirm that Chat actually runs `git rev-parse HEAD` and the revision matches
   your terminal. For Microsoft Learn MCP, review the public-only query and
   choose **Allow Once** if it matches. Do not attach `demo.local.yaml` or
   send tenant, account or workspace details to that server. If Learn is
   blocked, use the linked public docs and mark MCP as not checked.

![Lab 0 Copilot Chat showing the session title, public Microsoft Learn query, and Allow Once](images/05-review-copilot-tool.png)

![Lab 0 Copilot readiness result with the Git revision, workshop skill, and public documentation search highlighted](images/06-verify-copilot-readiness.png)

**Offline lane:** after the workspace command succeeds, go to
[Lab 1](../01-discovery/README.md). Skip steps 3 and 4 below.

## 3. Live only: check Microsoft Entra and Fabric access

These are separate from GitHub sign-in. Do this only with the facilitator's
approval. Obtain the organizer's private setup pack:
`demo.local.yaml`, `workshop.local.yaml`, `workshop-report.local.json`,
and a **Power BI test report link**. Use only your assigned synthetic target.

1. In **Explorer**, right-click the workshop folder and choose **Upload**.
   Put the three assigned files next to `README.md`, not in another folder.
   They are ignored by Git. Check the names and use exactly the files the
   organizer sent. Keep
   `allow_live_read: true`, `allow_live_write: false`, `sandbox: false` and
   `approved_data: synthetic-only`. Both item IDs stay `null`. The facilitator
   can use the [setup instructions](../../docs/rehearsal.md#organizer-setup-and-private-sign-in)
   to prepare the file. Never paste it into Chat or a support ticket.
2. **In the terminal, not in Chat**, start the approved browser rehearsal
   sign-in. Use this only if the organizer and identity policy allow a temporary
   plaintext-in-RAM profile on an owner-only `tmpfs` with no active swap:

   ```bash
   uv run --frozen --no-sync python -m workshop.chat_auth login --approve-volatile-cache
   ```

3. Open the official Microsoft device sign-in page as instructed by Azure CLI.
   Enter the displayed code there, choose your approved Entra account, and complete
   MFA privately. Wait for **Isolated sign-in completed**. Never share the code,
   account screen, credentials, or sign-in URL. If you see a Conditional Access,
   MFA, compliant-device, or permissions block, stop and give the facilitator
   only the error category. Do not retry with a personal account or bypass policy.
4. Open a **new Codespace terminal** so the sign-in output and code are no
   longer visible. Run the checker there. It reads your private assignment
   locally, so you don't have to type tenant, workspace or capacity values.

   ```bash
   uv run --frozen --no-sync python -m workshop.prerequisites --fabric
   ```

   `LIVE_READ_CHECKS_PASSED` means the CLI could use the existing sign-in to
   read the exact workspace and verify capacity assignment, with zero Fabric
   mutations. It does not prove the capacity is active, that you can run Spark
   or write items, or that Chat can access Fabric.

   ![Lab 0 terminal showing LIVE_READ_CHECKS_PASSED, Entra sign-in, read-only Fabric workspace and saved JSON checks](images/07-run-live-terminal-check.png)

5. Hide the terminal after sign-in, then paste the
   [read-only live preflight prompt](../../docs/participant-prompts.md#2a-live-preflight)
   into the same Codespace's Copilot Agent. Check its zero-mutation result before
   continuing. Ask the facilitator to confirm licenses, capacity state, and
   narrowly scoped write permissions. Do not enable writes in Lab 0.

![Lab 0 Copilot Agent preflight showing exit zero, verified capacity assignment and zero Fabric mutations; target details redacted](images/08-verify-copilot-fabric-preflight.png)

## 4. Live reporting only: open Power BI Viewing mode

Open the facilitator's test report in a separate browser tab. Complete any
Microsoft sign-in privately and check that the report renders in **Viewing**
mode. Browser report access is a different check from terminal or Chat access.
If all you see is a sign-in or access request, report that blocker without
requesting broad permissions. See the
[annotated viewing example](../03-reporting/README.md#verify-the-saved-report).

![Power BI ribbon with the Viewing mode selector highlighted](images/09-check-power-bi-viewing.png)

![Rendered test report with the three KPI cards, month chart, and plant chart highlighted](images/10-check-test-report-renders.png)

## Share your result

The checker prints `PASS`, `BLOCKED`, and `NOT_CHECKED`, and saves the same
sanitized results in ignored `results/prerequisites.json` (replaced each run).
It does not store configuration values, account names, tokens, or command
output. Exit `0` means the requested automated checks did not block; `1` means a
check is blocked; `2` means the command or report file needs attention. Confirm
the listed manual checks separately. Share the report through the
facilitator's approved channel, not a public issue or commit.

| Result | Next step |
| --- | --- |
| `SETUP_BLOCKED` | Verify the reviewed checkout and wait for Codespace setup. If Copilot itself is unavailable, ask for the facilitator-led fallback. |
| `OFFLINE_CHECKS_PASSED` | With the Copilot command verified, start Lab 1 offline. Fabric was not checked. |
| `LIVE_CHECKS_BLOCKED` | Use the first blocked check to route the problem. Offline labs can still run if the local and Chat checks passed. |
| `LIVE_READ_CHECKS_PASSED` | Finish the manual checks. Continue live only after the facilitator approves the stage. |

**If your Codespace stopped:** a restart can clear the temporary sign-in.
Use the [resume checklist](../../docs/rehearsal.md#resume-after-an-interruption);
do not create a second copy of the workshop items.

The annotated images on this page are from a real Lab 0 trial. Browser tabs,
account and workspace identifiers, and sign-in screens are omitted. The
terminal images predate the one-time assignment pack; use the commands in
this guide rather than copying the screenshot.
