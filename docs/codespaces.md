# GitHub Copilot Workshop — browser-first Codespaces

Canonical repository: **[stellistic/fabric-ghcp-codespaces-workshop](https://github.com/stellistic/fabric-ghcp-codespaces-workshop)**.
Participants need repository access; keep client data out of this repository.
The workshop title is **GitHub Copilot Workshop**.

**Start at [Lab 0](../labs/00-prerequisites/README.md)** for the one-page browser
setup, sign-in steps and shareable readiness report. This page is the
troubleshooting and environment reference.

One supervised live Copilot Chat rehearsal passed in the synthetic sandbox;
group readiness and participant access remain separate. Container setup alone
does not prove either. See the [preparation trail](preparation-trail.md).

## What participants need

Only a current web browser: open the workshop repository on **main**, select
**Code → Codespaces → … → New with options**, confirm **main**, and create the
Codespace. Remain in VS Code for the Web.
Agent commands run inside that **remote Codespace**, never on a participant's
laptop. No local Python, Node, Docker, Windows, Power BI Desktop or desktop MCP
installation is mandatory.
Fabric notebook editing/monitoring happens in the Fabric web portal.

The organizer confirms these **separate entitlements/costs**:

| Service | Check before the session |
|---|---|
| GitHub Copilot | Eligible account/plan or organizational seat, in-editor Chat and Agent permissions, applicable AI and MCP policies |
| GitHub Codespaces | Access to the reviewed branch, creation policy, organization/personal compute and storage budget |
| Microsoft Fabric | Correct Entra tenant, existing sandbox workspace/Lakehouse on supported Fabric capacity, item permissions and applicable Fabric/Power BI licenses |

Paying for Copilot does not provide Codespaces compute or Fabric capacity. This
core workshop uses GitHub Copilot as the coding assistant; native Fabric Copilot
and AI Functions are optional/out of scope and are **not prerequisites**.

## Reproducible, credential-free setup

The devcontainer pins Python **3.12 Bookworm** to versioned image
`3.3.3-3.12-bookworm` plus its verified multi-architecture digest, Node **22.23.5**,
uv **0.12.5**, isolated Fabric CLI **1.9.0**, Azure CLI **2.94.1**, and the local npm Copilot CLI
**1.0.114** (resolved from the public npm registry; `package-lock.json` committed).
The Fabric tool environment includes pinned PyGObject **3.50.0** for Bookworm's
libsecret/GLib integration, separate from the workshop's `.venv`.

Post-create runs `uv sync --frozen`, then `npm ci --ignore-scripts` against the
public registry, secure local Fabric settings, version/help checks. It does **not**
login, read auth status, list resources, copy credentials, or execute notebooks.
The Docker build context is `.devcontainer` only, not the repository's local
configuration/state. The image installs the setup and keyring scripts as
root-owned executables under `/usr/local/libexec/fabric-workshop`. The hook runs
as the non-root workspace user, from the checkout root. It never executes the
copy of a lifecycle script on the workspace mount, whose permission bits can
differ from the image's. No host credential mounts or baked tokens are
configured. Review the checkout and lifecycle sources before building or
trusting the repository; rebuild the devcontainer after a lifecycle source
change.

If dependency downloads fail, inspect Codespaces/network policy; do not bypass TLS,
change lockfiles blindly or paste access tokens. After an interrupted setup:

```bash
/usr/local/libexec/fabric-workshop/post-create.sh
uv run --frozen python -m pytest tests/test_live.py --basetemp=.state/pytest-live
```

Keep CLI debug logging disabled. Fabric encrypted-cache fallback is explicitly
**false**; the setup never disables keyring/encryption.

### Organizer automation permission gate

Creating a Codespace in the GitHub browser and managing one through a linked
automation credential are separate authorization paths. In this implementation's
attempted automated rehearsal, repository/machine discovery worked, but the
linked credential's Codespaces listing was denied for missing `codespace` scope;
no Codespace was created or billed. This is not evidence that a participant's
normal browser creation flow is blocked.

For a CLI-managed OAuth login, use GitHub's documented consent flow
`gh auth refresh -h github.com -s codespace` and approve it as the intended
account. An app-injected `GH_TOKEN` takes precedence over stored CLI logins:
refreshing a different keyring account will not amend that credential. Request
the host's supported linked-account permission refresh; do not unset/substitute
tokens, switch identities, transplant caches or retry a denied API until
authorization has actually changed.

## GitHub Copilot login and workspace trust

1. Review the branch, `.devcontainer`, `AGENTS.md`, and `.mcp.json` before
   starting or trusting the Codespace. If you see **Restricted Mode**, open
   **Workspaces: Manage Workspace Trust** and trust only the reviewed workshop
   folder if your organization allows it. Don't trust a parent folder or change
   organization policy to make this work.
2. Open **GitHub Copilot Chat**. If it asks you to sign in, complete the GitHub
   flow privately using the entitled account. A signed-in code editor doesn't
   alone prove Chat or Agent access; verify Chat accepts a prompt and can show
   tool calls. Don't share the account menu or sign-in screen.
3. In a new chat select **Agent** and the session target for this Codespace
   workspace. Prefer **Copilot** if offered. Don't choose **Cloud**, which is a
   different execution environment. Keep normal approvals enabled.
4. Paste the readiness prompt in [the participant guide](participant-prompts.md#0-prove-readiness)
   and check its actual Git command output against the reviewed branch.

Tool approval in Copilot is not Fabric authorization. The optional `npm run
copilot` terminal client and its `/login` have a separate verification path.
They do not count as proof of the in-editor workshop.

### Microsoft Learn MCP

The workspace-root `.mcp.json` preconfigures only the public Microsoft Learn
search and fetch tools for the **Copilot** session. Learners do not need to
install an extension or add the server manually. The server is optional:
review any trust or tool prompt, and approve only the public documentation
query if policy allows. To inspect the configuration, go to
**Chat: Open Customizations → MCP Servers**. Do not send customer metadata,
tenant details or local files to the server.

If your Codespace only offers the legacy **Local** harness, its editor-managed
config uses `.vscode/mcp.json` with a `servers` object instead of `mcpServers`.
If authorized, use **MCP: Add Server** in a local profile with **HTTP** and
`https://learn.microsoft.com/api/mcp`. Do not start both definitions in the
same session. If policy blocks MCP, use the [public Learn
article](https://learn.microsoft.com/en-us/rest/api/fabric/articles/item-management/definitions/report-definition)
and record MCP as unverified. Fabric live MCP is **not configured**: read-only
tools still use the caller's identity and do not on their own restrict reads
to one workspace.

## Fabric login choices

For the **browser Chat lab**, use
[Lab 0's private sign-in](../labs/00-prerequisites/README.md#2-sign-in-to-azure-and-fabric-and-run-the-readiness-check).
Use your approved organizational Entra account. You don't need a workspace
assignment until Lab 1.
Use the alternate encrypted CLI setup below only if the facilitator assigned
the [pre-staged terminal variant](live-fabric.md); it is not the same-Chat
rehearsal and does not prove its sign-in path.

### Alternate terminal path: explicit tenant and encrypted cache

Login is a **manual opt-in**, separate from post-create and offline tests. Obtain
the selected tenant UUID and sandbox identifiers from the organizer. Never copy a
host `~/.azure`, Fabric MSAL cache, GitHub token or service-principal secret into the
Codespace.

Start a private D-Bus/encrypted-keyring shell:

```bash
/usr/local/libexec/fabric-workshop/fabric-terminal.sh
```

Choose a nonempty keyring password (or unlock your existing keyring); this is not
an access token. The helper reads it without echo, passes it through stdin to
GNOME Keyring and unsets it. It does not save/export the password or perform login.
Run all subsequent Fabric commands in this same shell. A new remote terminal does
not inherit that session bus. Keep the password out of prompts/chat/screenshots.

Then use native interactive authentication:

```bash
fab auth login --tenant YOUR_EXACT_TENANT_UUID
```

Select **Interactive with a web browser**, complete the supplied browser flow as
the intended Entra user, and verify the account/tenant in the browser. The CLI
supports `--tenant`. Follow Codespaces'
private port/browser forwarding prompts if presented; never expose authentication
callback ports publicly.

**Rehearsal gate:** this CLI uses MSAL interactive/loopback authentication, whose
callback may be blocked in a browser-only Codespace or by Conditional Access.
The exact browser forwarding and secret-service behavior must pass the live POC.
If the encrypted cache cannot initialize/unlock, browser callback cannot complete,
or policy requires a managed/compliant device, stop the exercise and report
the access blocker. Do not switch to disk plaintext caches, transplant tokens,
capture/copy callback authorization codes, or bypass identity policy.
Escalate to the organizer/tenant administrator for an approved supported flow.

Configure the complete ignored `demo.local.yaml`, then explicitly opt into the
read checks in [live-fabric.md](live-fabric.md):

```bash
uv run --frozen python -m workshop.live --config demo.local.yaml preflight
uv run --frozen python -m workshop.live --config demo.local.yaml inventory
```

Do not invoke these with the shipped defaults and expect access: defaults are
deliberately denied before starting `fab`. Live writes need sandbox configuration
**and** the separate exact-workspace approval flag documented there.

### Separately approved volatile rehearsal sign-in

The [isolated Chat rehearsal](rehearsal.md) has a separate operator-driven
Azure CLI device-code path for synthetic runs where identity policy and the
organizer explicitly allow it. It is not the normal encrypted sign-in, and does
not establish participant authorization. This profile is **plaintext in
memory only**, with no active swap at the time of each guarded command. Stop if
the host cannot verify that boundary. Never run the sign-in from Chat.

## Cross-tenant/cache and teardown warnings

Fabric and GitHub identities are independent. Shared browsers can retain accounts,
and CLI caches can outlive a terminal or Codespace stop. Never infer the active
tenant from a workspace name or from a successful GitHub login. The adapter checks
auth tenant plus workspace UUID/name and Lakehouse membership on every action.
For a tenant switch, finish/reconcile pending work, **log out**, log in with the new
explicit tenant and rerun preflight; do not reuse another participant's state.

At the end:

1. Follow the exact-ID manual notebook/job cleanup in [live-fabric.md](live-fabric.md).
   Stop Spark sessions; deleting a Codespace does not stop Fabric compute.
2. In the encrypted-keyring shell run `fab auth logout`, then close that shell.
   If you used the optional CLI, enter `/logout`, then exit. Follow the
   organizer's sign-out guidance for browser accounts.
3. Never save tokens/auth codes/cache files in workshop evidence or shell history.
   Keep local `.state/` and `results/` private; retain only policy-approved sanitized
   evidence. Stopping a Codespace preserves its disk and credential caches.
4. Stop your exact Codespace through GitHub, and check remaining
   Codespaces storage/compute and Fabric capacity costs with the organizer.

## Official references

- [VS Code Workspace Trust](https://code.visualstudio.com/docs/editing/workspaces/workspace-trust)
- [VS Code Copilot setup](https://code.visualstudio.com/docs/setup/copilot)
- [Agent skills](https://code.visualstudio.com/docs/agent-customization/agent-skills)
- [Copilot MCP configuration](https://code.visualstudio.com/docs/agents/reference/mcp-configuration)
- [Copilot CLI quickstart: Node 22+, terminal, `/login` and trust](https://docs.github.com/en/copilot/get-started/cli-quickstart)
- [Using Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/overview)
- [Creating a Codespace](https://docs.github.com/en/codespaces/developing-in-a-codespace/creating-a-codespace-for-a-repository)
- [Codespaces billing](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces)
- [Fabric CLI](https://microsoft.github.io/fabric-cli/) / [authentication](https://microsoft.github.io/fabric-cli/examples/auth_examples/)
- [MSAL encrypted token cache on Linux](https://github.com/AzureAD/microsoft-authentication-extensions-for-python/wiki/Encryption-on-Linux)
