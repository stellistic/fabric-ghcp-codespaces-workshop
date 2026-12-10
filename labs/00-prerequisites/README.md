[Workshop home](../../README.md) | [Next: investigate the data](../01-discovery/README.md)

# Lab 0: can I join the workshop?

Do this before the workshop, on the same browser and network you plan to use.
You need the workshop GitHub repository, a GitHub account entitled to Copilot
Agent, Codespaces access, and an approved Microsoft Entra account in the
organization whose Fabric environment you'll use. Nothing needs to be
installed on your laptop. Lab 0 checks the browser tools and sign-in only;
you don't need setup files, a Fabric workspace, a capacity ID, or a test report.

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
   `OFFLINE_CHECKS_PASSED` before continuing to the Copilot and sign-in checks
   below. This is a local tools check, not a workshop mode or a Fabric pass.
   It does not log in, install dependencies or call a network service.
   If setup is blocked, use the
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

## 3. Verify Azure CLI and Fabric CLI sign-in

This is separate from GitHub sign-in. Use your own approved organizational
account and follow your organization's identity policy.

1. Get your organization's **Directory (tenant) ID**, not a subscription,
   workspace or capacity ID. If you have portal access, open the
   [Microsoft Entra admin center](https://entra.microsoft.com/), select your
   organization's directory, and go to **Microsoft Entra ID → Overview**.
   If you can't see the tenant ID, ask your identity administrator for it.
   Use it only in the terminal commands below, not in Copilot Chat.
2. In your Codespace, select **Terminal → New Terminal**. Replace
   `YOUR_ENTRA_TENANT_ID` with the tenant ID in lowercase. Run this
   **in the terminal, not in Chat**. The wrapper signs into Azure CLI with
   Entra, then signs into Fabric CLI using that Azure CLI session. Use it
   only if your organization permits device-code sign-in and the temporary
   owner-only plaintext cache in RAM with no active swap.

   ```bash
   uv run --frozen --no-sync python -m workshop.chat_auth login --tenant YOUR_ENTRA_TENANT_ID --approve-volatile-cache
   ```

3. Open the official Microsoft device sign-in page as instructed by Azure CLI.
   Enter the displayed code there, choose your approved Entra account, and complete
   MFA privately. Wait for **Isolated sign-in completed for Azure CLI and Fabric CLI**. Never share the code,
   account screen, credentials, or sign-in URL. If you see a Conditional Access,
   MFA, compliant-device, or permissions block, stop and give the facilitator
   only the error category. Do not retry with a personal account or bypass policy.
4. Close the sign-in terminal and open a **new Codespace terminal** so the
   sign-in output and code are no longer visible. Run this with the same
   tenant ID:

   ```bash
   uv run --frozen --no-sync python -m workshop.prerequisites --tenant YOUR_ENTRA_TENANT_ID
   ```

   Look for `ENTRA_SIGN_IN_CHECKS_PASSED` and `PASS` for both
   `entra-session` and `fabric-cli-session`. This checks the sign-in status of
   both CLIs for the selected tenant. It does not check workspace access,
   capacity, licensing or Power BI permissions.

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
| `OFFLINE_CHECKS_PASSED` | Local tools passed. Finish the Copilot check and the two CLI sign-in checks above. |
| `ENTRA_SIGN_IN_CHECKS_BLOCKED` | Share the first blocked check with the organizer. Don't work around sign-in or policy restrictions. |
| `ENTRA_SIGN_IN_CHECKS_PASSED` | If the Copilot readiness prompt also passed, you're ready for [Lab 1](../01-discovery/README.md). |

**If your Codespace stopped:** the temporary sign-in can be lost. Reopen
the same Codespace and repeat step 3's private sign-in if needed. If you've
already started live work, follow the
[resume checklist](../../docs/rehearsal.md#resume-after-an-interruption).

**If you signed in with the wrong account:** clear the temporary profile for
that tenant from a private terminal, then sign in again with the approved
account. This removes the local profile; it does not sign you out of the
browser.

```bash
uv run --frozen --no-sync python -m workshop.chat_auth clear --tenant YOUR_ENTRA_TENANT_ID
```

The annotated images on this page are from a real Codespace trial. Browser
tabs, identifiers and sign-in screens are omitted.
