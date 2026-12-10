"""Lab 0: local readiness and, on explicit request, read-only Fabric preflight."""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FABRIC_CHECKS = (
    "fabric-config", "fabric-profile", "entra-session", "fabric-workspace", "capacity-assignment",
)
MANUAL = (
    "Verify Workspace Trust and GitHub Copilot Agent in the Codespace by running the Lab 0 Chat prompt.",
    "If using Microsoft Learn MCP, review its public query and confirm its tool result in Chat.",
    "For the live lane, rerun the workspace preflight from Copilot Agent itself.",
    "For reporting, verify you can open the facilitator's test report in Power BI Viewing mode.",
    "The facilitator must confirm active capacity, licenses, write permissions and separate write approval.",
)


@dataclass(frozen=True)
class Check:
    id: str
    status: str
    detail: str


def _run(root: Path, args: list[str], *, env: dict[str, str] | None = None) -> subprocess.CompletedProcess | None:
    try:
        return subprocess.run(
            args, cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True,
            text=True, errors="replace", timeout=30, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None


def _ignored(root: Path, relative: str) -> bool:
    result = _run(root, ["git", "check-ignore", "-q", "--", relative])
    return result is not None and result.returncode == 0


def _profile(root: Path, tenant: str) -> Path:
    from workshop.chat_auth import RAM, profile_name, require_private_directory, verify_codespace_ram

    verify_codespace_ram()
    return require_private_directory(RAM / profile_name(root, tenant))


def _local_checks(root: Path, revision: str | None) -> list[Check]:
    checks = []
    if os.environ.get("CODESPACES") == "true":
        checks.append(Check("codespace", "PASS", "Running in GitHub Codespaces."))
    else:
        checks.append(Check("codespace", "BLOCKED", "Open the terminal inside the browser Codespace, not locally."))
    head = _run(root, ["git", "rev-parse", "--verify", "HEAD"])
    commit = head.stdout.strip() if head is not None and head.returncode == 0 else ""
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        checks.append(Check("revision", "BLOCKED", "Open the workshop repository root and retry."))
    elif revision is None:
        checks.append(Check("revision", "NOT_CHECKED", f"Checkout {commit[:7]}; compare with the facilitator's SHA."))
    elif commit.startswith(revision):
        checks.append(Check("revision", "PASS", f"Checkout matches the requested revision ({commit[:7]})."))
    else:
        checks.append(Check("revision", "BLOCKED", "Checkout does not match the facilitator's revision."))
    missing = [name for name in ("git", "make", "uv") if shutil.which(name) is None]
    checks.append(Check("local-tools", "BLOCKED" if missing else "PASS",
                        "Missing tools: " + ", ".join(missing) if missing else "Git, Make and uv are present."))
    missing_live = [name for name in ("az", "fab") if shutil.which(name) is None]
    checks.append(Check("live-tools", "BLOCKED" if missing_live else "PASS", (
        "Missing live tools: " + ", ".join(missing_live) if missing_live else "Azure CLI and Fabric CLI are present."
    )))
    python = root / ".venv/bin/python"
    probe = _run(root, [str(python), "-c", "import yaml, nbformat, workshop.cli"]) if python.is_file() else None
    checks.append(Check("workshop-dependencies", "PASS" if probe is not None and probe.returncode == 0 else "BLOCKED",
                        "Workshop dependencies are usable." if probe is not None and probe.returncode == 0
                        else "Wait for Codespace setup to finish; see the setup troubleshooting guide."))
    return checks


def _blocked(checks: list[Check], step: str, detail: str) -> list[Check]:
    checks.append(Check(step, "BLOCKED", detail))
    for name in FABRIC_CHECKS[len(checks):]:
        checks.append(Check(name, "NOT_CHECKED", "Resolve the previous blocker before continuing."))
    return checks


def fabric_checks(root: Path, capacity: str, revision: str | None = None) -> list[Check]:
    from workshop.assignment import ASSIGNMENT_FILE, load_assignment
    from workshop.chat_auth import profile_environment
    from workshop.config import load_config
    from workshop.live import LiveError, _uuid

    config = root / "demo.local.yaml"
    checks: list[Check] = []
    try:
        if config.is_symlink() or not config.is_file() or not _ignored(root, "demo.local.yaml"):
            raise ValueError("local configuration is not safe")
        cfg = load_config(config)
        tenant = _uuid(cfg.fabric.tenant_id)
        _uuid(cfg.fabric.workspace_id)
        local = root / ASSIGNMENT_FILE
        assignment = (load_assignment(root, config, cfg, capacity=capacity)
                      if local.exists() or local.is_symlink() else None)
        if assignment is None:
            _uuid(capacity)
        elif revision is not None and not assignment.revision.startswith(revision):
            raise ValueError("requested revision differs from the assignment")
        if assignment is not None:
            assignment.scaffold(root)
        if (not cfg.security.allow_live_read or cfg.security.allow_live_write or cfg.fabric.sandbox
                or cfg.security.approved_data != "synthetic-only"
                or cfg.fabric.lakehouse_id is not None or cfg.fabric.model_id is not None):
            raise ValueError("prerequisite config must be read-only")
    except (OSError, ValueError, LiveError, TypeError):
        return _blocked(checks, "fabric-config", (
            "Use the reviewed checkout and complete ignored setup pack from the facilitator. "
            "Keep sandbox and live writes false; leave Lakehouse and model IDs null."
        ))
    checks.append(Check("fabric-config", "PASS", "Read-only synthetic configuration and any assignment verified."))
    try:
        profile = _profile(root, tenant)
    except FileNotFoundError:
        return _blocked(checks, "fabric-profile", (
            "The temporary profile is absent. Complete the approved private sign-in; a Codespace stop clears it."
        ))
    except (LiveError, OSError):
        return _blocked(checks, "fabric-profile", "A private, no-swap RAM profile could not be verified. Use offline.")
    checks.append(Check("fabric-profile", "PASS", "The isolated, owner-only RAM profile is available."))
    identity = _run(root, ["az", "account", "show", "--query", "tenantId", "--output", "tsv", "--only-show-errors"],
                    env=profile_environment(profile))
    if identity is None or identity.returncode != 0:
        return _blocked(checks, "entra-session", "No usable Azure CLI account. See the private sign-in instructions.")
    if identity.stdout.strip().lower() != tenant:
        return _blocked(checks, "entra-session", "The Azure CLI account is not in the facilitator-approved tenant.")
    checks.append(Check("entra-session", "PASS", "Azure CLI sees an account for the configured tenant."))
    target_args = [] if assignment else ["--run", "lab0check", "--capacity-id", capacity]
    result = _run(root, [
        sys.executable, "-m", "workshop.chat_auth", "run", "rehearsal", *target_args, "--timeout", "25", "workspace",
    ])
    if result is None or result.returncode:
        detail = result.stderr if result is not None else ""
        if "workspace capacity does not match the approved assignment" in detail:
            checks.append(Check("fabric-workspace", "PASS", "Fabric resolved the configured workspace."))
            return _blocked(checks, "capacity-assignment", "The workspace is not on the expected capacity.")
        reasons = (
            ("HTTP 401", "Fabric rejected authentication. Check sign-in and tenant policy with the facilitator."),
            ("HTTP 403", "The identity could not read the workspace. Ask the facilitator to confirm access."),
            ("HTTP 404", "Fabric could not find the target. Ask the facilitator to check the workspace and capacity."),
            ("HTTP 429", "Fabric rate-limited this read. Wait before retrying."),
            ("authentication expired, missing, or tenant mismatch", "Fabric CLI sign-in is unusable for this tenant."),
        )
        hint = next((msg for text, msg in reasons if text in detail),
                    "Fabric preflight not verified. Ask the facilitator to check sign-in, network and access.")
        return _blocked(checks, "fabric-workspace", hint)
    try:
        receipt = json.loads(result.stdout)
        verified = receipt == {
            "workspace": cfg.fabric.workspace_name, "capacity_assignment": "Verified",
            "run": assignment.run if assignment else "lab0check", "mutations": 0,
        } and type(receipt["mutations"]) is int
    except ValueError:
        verified = False
    if not verified:
        return _blocked(checks, "fabric-workspace", "The workspace read did not return the expected zero-write result.")
    return checks + [
        Check("fabric-workspace", "PASS", "Read the exact workspace in the expected tenant; zero mutations."),
        Check("capacity-assignment", "PASS", "Assignment verified. Ask the facilitator to confirm it is active."),
    ]


def build_report(root: Path, *, fabric: bool, revision: str | None, capacity: str = "") -> dict:
    checks = _local_checks(root, revision)
    offline = all(check.status != "BLOCKED" for check in checks if check.id != "live-tools")
    if fabric and offline and all(check.status != "BLOCKED" for check in checks):
        live_checks = fabric_checks(root, capacity, revision)
        if revision is None and live_checks[0].status == "PASS":
            checks = [Check("revision", "PASS", "Checkout matches the organizer's assigned revision.")
                      if check.id == "revision" else check for check in checks]
        checks.extend(live_checks)
    else:
        checks.extend(Check(name, "NOT_CHECKED", "Run the opt-in Fabric check after setup and private sign-in.")
                      for name in FABRIC_CHECKS)
    live = fabric and offline and all(
        check.status == "PASS" for check in checks if check.id in ("live-tools", *FABRIC_CHECKS)
    )
    return {
        "version": 1,
        "result": ("LIVE_READ_CHECKS_PASSED" if live else "LIVE_CHECKS_BLOCKED" if fabric
                   else "OFFLINE_CHECKS_PASSED" if offline else "SETUP_BLOCKED"),
        "checks": [asdict(check) for check in checks],
        "manual": list(MANUAL),
    }


def write_report(root: Path, report: dict) -> Path:
    folder = root / "results"
    output = folder / "prerequisites.json"
    if folder.is_symlink() or output.is_symlink():
        raise OSError("refuse to write the report through a symlink")
    if not _ignored(root, "results/prerequisites.json"):
        raise OSError("results/prerequisites.json must be git-ignored")
    folder.mkdir(mode=0o700, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=folder, delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(json.dumps(report, indent=2) + "\n")
            handle.close()
            os.replace(temporary, output)
        finally:
            temporary.unlink(missing_ok=True)
    return output


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-revision", help="reviewed commit SHA or 7+ character prefix")
    parser.add_argument("--fabric", action="store_true", help="read the approved sandbox; does not sign in or write")
    parser.add_argument("--capacity-id", help="facilitator-approved capacity UUID for legacy explicit setup")
    args = parser.parse_args(argv)
    if args.capacity_id and not args.fabric:
        parser.error("--capacity-id requires --fabric")
    revision = args.expected_revision.lower() if args.expected_revision else None
    if revision is not None and not re.fullmatch(r"[0-9a-f]{7,40}", revision):
        parser.error("expected revision must be 7–40 hexadecimal characters")
    if args.capacity_id and revision is None:
        parser.error("--expected-revision is required with an explicit capacity ID")
    if Path.cwd().resolve() != ROOT:
        print("Lab 0: run from the workshop checkout root.", file=sys.stderr)
        return 2
    if args.fabric and Path(sys.prefix).resolve() != (ROOT / ".venv").resolve():
        print("Lab 0: use uv run --frozen --no-sync for the Fabric check after setup.", file=sys.stderr)
        return 2
    report = build_report(ROOT, fabric=args.fabric, revision=revision, capacity=args.capacity_id or "")
    print(report["result"])
    for check in report["checks"]:
        print(f"{check['status']:11} {check['id']}: {check['detail']}")
    print("\nManual checks (not tested):")
    for line in report["manual"]:
        print(f"- {line}")
    try:
        write_report(ROOT, report)
    except OSError:
        print("Lab 0: could not save the ignored report safely; use the sanitized output above.", file=sys.stderr)
        return 2
    print("\nSaved results/prerequisites.json.")
    return 1 if report["result"].endswith("BLOCKED") else 0


if __name__ == "__main__":
    raise SystemExit(main())
