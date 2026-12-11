[Workshop home](../../README.md) | [Next: investigate the data](../01-discovery/README.md)

# Lab 0: can I join the workshop?

Do this before the workshop, on the same browser and network you plan to use.
You need the workshop GitHub repository, a GitHub account entitled to Copilot
Agent, Codespaces access, and an approved Microsoft Entra account in the
organization whose Fabric environment you'll use. Nothing needs to be
installed on your laptop. Lab 0 checks the browser tools and sign-in only;
you don't need setup files, a Fabric workspace, a capacity ID, or a test report.

## 1. Open a browser Codespace from main

1. In your web browser, open the repository link the organizer sent. Sign in
   to GitHub with your enrolled account. Select **main** in the repository's
   branch picker. Then select **Code → Codespaces → … → New with options**.

   ![GitHub repository with main selected and Code, Codespaces, and New with options highlighted](images/01-open-codespaces.png)

2. Confirm **Branch** says **main**, choose the organizer-approved machine
   type, and select **Create codespace**. Usage may be metered. Wait for
   VS Code in your browser and for Codespace setup to finish.

   ![Codespace creation form with main selected and the machine type and Create codespace button highlighted](images/02-create-codespace.png)

3. If you see **Restricted Mode**, open the Command Palette from the **View**
   menu and run **Workspaces: Manage Workspace Trust**. After reviewing the
   workshop repo, trust only its folder, and only if your organization allows it.
   If the dialog that opens when you create a terminal already offers
   **Trust Folder & Continue**, review that exact folder before selecting it.
   If policy blocks it, stop; do not trust a parent folder or change policy.

   ![Real Workspace Trust prompt with Trust Folder and Continue highlighted](images/03-review-workspace-trust.png)

## 2. Sign in to Azure and Fabric and run the readiness check

This is separate from GitHub sign-in. Use your own approved organizational
account and follow your organization's identity policy.

1. **Find your tenant ID without Entra admin access.** Open
   [Fabric or Power BI](https://app.powerbi.com/) in a new tab and sign in
   with the work account you'll use for the labs. In the top-right, select
   **Help & Support (?) → About Microsoft Fabric** (or **About Power BI**).

   ![Fabric Help pane highlighting the question mark and About Microsoft Fabric](images/lab0-find-tenant-id-help.png)

   In **Tenant URL**, copy only the 36-character value after `ctid=`,
   including its hyphens, not the whole URL. Use the ID for the organization
   where you'll do the workshop, not a subscription, workspace, or capacity
   ID. If you can't open Fabric or don't see **Tenant URL**, ask the
   organizer or your Fabric workspace owner for the tenant ID.

   ![Fabric About dialog highlighting the masked tenant ID after ctid= in Tenant URL](images/lab0-copy-entra-tenant-id.png)

   Screenshots adapted from [Microsoft Learn: Find your Fabric home region](https://learn.microsoft.com/en-us/fabric/admin/find-fabric-home-region)
   ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)); cropped and annotated.
2. Select **Terminal → New Terminal** in the browser Codespace, not on your
   laptop. In the workshop folder, replace `YOUR_ENTRA_TENANT_ID` with the
   lowercase tenant ID and run this **in the terminal, not in Chat**. The
   wrapper signs in to Azure CLI with Entra, then signs in to Fabric CLI
   using that Azure session. Use it only if your organization permits
   device-code sign-in and the temporary owner-only plaintext cache in RAM
   with no active swap. If the terminal isn't ready, see the
   [Codespaces troubleshooting guide](../../docs/codespaces.md).

   ```bash
   uv run --frozen --no-sync python -m workshop.chat_auth login --tenant YOUR_ENTRA_TENANT_ID --approve-volatile-cache
   ```

3. Open the official Microsoft device sign-in page as instructed by Azure CLI.
   Enter the displayed code there, choose your approved Entra account, and
   complete MFA privately. Wait for **Isolated sign-in completed for Azure CLI
   and Fabric CLI**. Never share the code, account screen, credentials, or
   sign-in URL. If policy, MFA, device compliance, or permissions block you,
   stop and tell the facilitator the error category only. Do not retry with
   a personal account or bypass policy.
4. Close the sign-in terminal and open a **new Codespace terminal** so the
   sign-in output and code are no longer visible. Run this with the same
   tenant ID. It checks the Codespace, Git checkout, tools, dependencies,
   and both CLI sessions in one pass:

   ```bash
   uv run --frozen --no-sync python -m workshop.prerequisites --tenant YOUR_ENTRA_TENANT_ID
   ```

   If the organizer gave you a reviewed commit, add `--expected-revision`
   followed by that Git SHA (at least 7 characters). Look for
   `ENTRA_SIGN_IN_CHECKS_PASSED` and `PASS` for both `entra-session` and
   `fabric-cli-session`. Note the short SHA on the `revision` line for the
   next step. This does not check workspace access, capacity, licensing, or
   Power BI permissions.

## 3. Verify GitHub Copilot in this workspace

1. Open **Copilot Chat**. If prompted, sign in privately with the GitHub
   account that has your Copilot seat.
2. In a new chat, choose **Copilot** as the session target for this
   Codespace and **Agent** as the mode. Do not choose **Cloud** or use the
   standalone Copilot CLI. If the target or command tool is missing, report
   that blocker.
3. Paste the [readiness prompt](../../docs/participant-prompts.md#0-prove-readiness).
   Confirm that Chat actually runs `git rev-parse HEAD` and that the result
   starts with the short SHA shown in your terminal.

   **Microsoft Learn MCP is optional.** The repo preconfigures it for the
   **Copilot** session; you don't need to install or add anything. Review
   any server trust prompt. If your organization permits it, choose
   **Allow Once** for the public documentation query. Do not include
   private files or tenant, account, or workspace details. If the server
   is absent or blocked, open the
   [public Learn article](https://learn.microsoft.com/en-us/rest/api/fabric/articles/item-management/definitions/report-definition)
   and continue.

![Optional Microsoft Learn MCP request showing the public query and Allow Once button](images/05-review-copilot-tool.png)

![Copilot readiness result highlighting the Git revision and workshop skill](images/06-verify-copilot-readiness.png)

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
| `SETUP_BLOCKED` | Verify the reviewed checkout and wait for Codespace setup. If Copilot Agent is unavailable, stop and tell the organizer what is blocked. |
| `ENTRA_SIGN_IN_CHECKS_BLOCKED` | Share the first blocked check with the organizer. Don't work around sign-in or policy restrictions. |
| `ENTRA_SIGN_IN_CHECKS_PASSED` | Complete the Copilot readiness prompt if you haven't, then start [Lab 1](../01-discovery/README.md). |

**If your Codespace stopped:** the temporary sign-in can be lost. Reopen
the same Codespace and repeat the private sign-in in step 2 if needed. If
you've already started live work, follow the
[resume checklist](../../docs/rehearsal.md#resume-after-an-interruption).

**If you signed in with the wrong account:** clear the temporary profile for
that tenant from a private terminal, then sign in again with the approved
account. This removes the local profile; it does not sign you out of the
browser.

```bash
uv run --frozen --no-sync python -m workshop.chat_auth clear --tenant YOUR_ENTRA_TENANT_ID
```

The Codespaces and Copilot images show the actual browser interfaces.
Browser tabs, account identifiers, and sign-in screens are omitted.
