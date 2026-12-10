# Capture checklist for the browser rehearsal

Use the exact fresh Codespace and Power BI report authorized for the synthetic
run. Capture only what is needed. No participant identity, device code, login
page, MFA, tenant metadata, signed URL, secret, customer data or unrelated tab
may appear in published images.

The repository includes reviewed, annotated captures of
[Copilot readiness](../../labs/00-prerequisites/README.md),
[read-only Fabric preflight](../../labs/01-discovery/README.md#land-the-verified-files-in-fabric),
and [report viewing and filtering](../../labs/03-reporting/README.md#verify-the-saved-report).
The [discovery](../../labs/01-discovery/README.md),
[curation/model](../../labs/02-curation-model/README.md) and
[report planning](../../labs/03-reporting/README.md#test-the-fault-restore-the-model-and-publish)
pages also include excerpts from the earlier live browser rehearsal. These
are selected real captures; they do not prove the revised self-guided
assignment and notebook evidence path has passed a fresh browser rehearsal.

| Checkpoint | Box or callout | What it proves |
| --- | --- | --- |
| First Codespace opening | Branch name or reviewed revision | Participants started from the intended code. |
| Before/after workspace trust | Restricted Mode badge, reviewed folder choice, then trusted mode | Only the reviewed workshop folder was trusted. |
| Copilot Chat ready | Agent selector, in-workspace target, active input | Signed-in Chat is usable; this is not Fabric sign-in. |
| Customizations | Skill activation and Microsoft Learn tool name | The browser agent used repo skills and the docs server. |
| CLI sign-in | Sanitized status for both CLIs, no command with the tenant ID or any login transcript | Both CLIs report sign-in to the selected tenant; workspace access is not checked. |
| Read-only discovery or tool approval | Prompt, proposed command, one-time approval | Chat invoked the tool; it was not typed by the operator in a terminal. |
| Live preflight and execution | Safe status, notebook stages, counts and reconciliation | Chat ran against the synthetic target, separately from human sign-in. |
| Fault and restore | Repeated total, one-edge change, restored comparison | A correct total alone did not prove month filtering worked. |
| Saved report | Viewing mode, three cards, history and sites; plant selected and cleared in separate captures | A saved bound definition became an interactive report. |

Take real captures via the approved Computer Use or browser-native capture path.
Keep raw files private. Crop unrelated UI, cover sensitive pixels with opaque
redaction, then annotate with a short numbered box or arrow. Review the rendered
pixels and remove nonessential metadata before adding PNGs and descriptive alt
text to the guide. Use safe before/after screens instead of recording login.
Label operator actions, agent calls and demo-only illustrations separately.
Leave a checkpoint marked unverified if it was not safely captured.
