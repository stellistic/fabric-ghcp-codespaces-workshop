"""Lab 0: local readiness and, on explicit request, Entra sign-in status."""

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
SIGN_IN_CHECKS = ("fabric-profile", "entra-session", "fabric-cli-session")
MANUAL = (
    "Verify Workspace Trust and GitHub Copilot Agent in the Codespace by running the Lab 0 Chat prompt.",
    "If using Microsoft Learn MCP, review its public query and confirm its tool result in Chat.",
    "Workspace, capacity and report access are not checked in Lab 0.",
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
    for name in SIGN_IN_CHECKS[len(checks):]:
        checks.append(Check(name, "NOT_CHECKED", "Resolve the previous blocker before continuing."))
    return checks


def sign_in_checks(root: Path, tenant: str) -> list[Check]:
    from workshop.chat_auth import profile_environment
    from workshop.live import LiveError

    checks: list[Check] = []
    try:
        profile = _profile(root, tenant)
    except FileNotFoundError:
        return _blocked(checks, "fabric-profile", (
            "The temporary profile is absent. Complete the approved private sign-in; a Codespace stop clears it."
        ))
    except (LiveError, OSError):
        return _blocked(checks, "fabric-profile", "A private, no-swap RAM profile could not be verified. Stop here.")
    checks.append(Check("fabric-profile", "PASS", "The isolated, owner-only RAM profile is available."))
    env = profile_environment(profile)
    identity = _run(root, ["az", "account", "show", "--query", "tenantId", "--output", "tsv", "--only-show-errors"],
                    env=env)
    if identity is None or identity.returncode != 0:
        return _blocked(checks, "entra-session", "No usable Azure CLI account. See the private sign-in instructions.")
    if identity.stdout.strip().lower() != tenant:
        return _blocked(checks, "entra-session", "The Azure CLI account is not in the selected tenant.")
    checks.append(Check("entra-session", "PASS", "Azure CLI is signed in to the selected tenant."))
    result = _run(root, ["fab", "auth", "status", "--output_format", "json"], env=env)
    if result is None or result.returncode:
        return _blocked(checks, "fabric-cli-session", "Fabric CLI did not confirm sign-in. Check sign-in and policy.")
    try:
        status = json.loads(result.stdout)
        sessions = status["result"]["data"]
        verified = (status["status"] == "Success" and isinstance(sessions, list) and len(sessions) == 1
                    and sessions[0]["logged_in"] is True and sessions[0]["tenant_id"] == tenant)
    except (ValueError, TypeError, KeyError):
        verified = False
    if not verified:
        return _blocked(checks, "fabric-cli-session", "Fabric CLI did not confirm sign-in to the selected tenant.")
    return checks + [Check("fabric-cli-session", "PASS", "Fabric CLI is signed in to the selected tenant.")]


def build_report(root: Path, *, revision: str | None, tenant: str | None = None) -> dict:
    checks = _local_checks(root, revision)
    local_ready = all(check.status != "BLOCKED" for check in checks)
    if tenant is not None and local_ready:
        sessions = sign_in_checks(root, tenant)
        checks.extend(sessions)
        outcome = ("ENTRA_SIGN_IN_CHECKS_PASSED"
                   if all(check.status == "PASS" for check in sessions)
                   else "ENTRA_SIGN_IN_CHECKS_BLOCKED")
    else:
        checks.extend(
            Check(name, "NOT_CHECKED", "Check sign-in after the local tools and private login are ready.")
            for name in SIGN_IN_CHECKS
        )
        outcome = "OFFLINE_CHECKS_PASSED" if local_ready else "SETUP_BLOCKED"
    return {
        "version": 1,
        "result": outcome,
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
    parser.add_argument("--tenant", help="check the existing Azure and Fabric CLI sign-in for this Entra tenant UUID")
    args = parser.parse_args(argv)
    revision = args.expected_revision.lower() if args.expected_revision else None
    if revision is not None and not re.fullmatch(r"[0-9a-f]{7,40}", revision):
        parser.error("expected revision must be 7–40 hexadecimal characters")
    if Path.cwd().resolve() != ROOT:
        print("Lab 0: run from the workshop checkout root.", file=sys.stderr)
        return 2
    tenant = args.tenant
    if tenant is not None:
        if Path(sys.prefix).resolve() != (ROOT / ".venv").resolve():
            print("Lab 0: use uv run --frozen --no-sync for the sign-in check after setup.", file=sys.stderr)
            return 2
        from workshop.live import LiveError, _uuid

        try:
            tenant = _uuid(tenant)
        except LiveError:
            parser.error("--tenant must be a nonzero lowercase directory (tenant) UUID")
    report = build_report(ROOT, revision=revision, tenant=tenant)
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
