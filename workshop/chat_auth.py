"""Operator opt-in to an isolated, volatile Azure CLI profile in a synthetic Codespace."""

import argparse
import hashlib
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

from workshop.assignment import ASSIGNMENT_FILE, load_assignment
from workshop.config import load_config
from workshop.live import ROOT, LiveError, _uuid

RAM = Path("/dev/shm")


def verify_ram(mountinfo: str, swaps: str) -> None:
    mount_types = [
        after.split()[0] for line in mountinfo.splitlines()
        if (parts := line.split(" - ", 1)) and len(parts) == 2
        for before, after in [parts]
        if len(before.split()) > 4 and before.split()[4] == str(RAM) and after.split()
    ]
    if mount_types != ["tmpfs"] or len(swaps.splitlines()) != 1 or not swaps.startswith("Filename"):
        raise LiveError("RAM profile requires a verified /dev/shm tmpfs and no active swap")


def verify_codespace_ram() -> None:
    if sys.platform != "linux" or os.environ.get("CODESPACES") != "true" or RAM.resolve() != RAM:
        raise LiveError("the volatile profile is for an approved Linux Codespace only")
    try:
        verify_ram(Path("/proc/self/mountinfo").read_text(), Path("/proc/swaps").read_text())
    except OSError:
        raise LiveError("could not verify RAM profile storage or swap status") from None


def require_private_directory(path: Path) -> Path:
    info = path.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o700:
        raise LiveError("expected an owner-only private RAM profile directory")
    return path


def profile_name(root: Path, tenant: str) -> str:
    suffix = hashlib.sha256(f"{root.resolve()}\n{tenant}".encode()).hexdigest()[:24]
    return f"ghcp-fabric-{os.getuid()}-{suffix}"


def profile_environment(profile: Path) -> dict[str, str]:
    excluded = ("AZURE_", "ARM_", "FAB_", "FABRIC_", "POWERBI_", "XDG_", "MSAL_")
    env = {key: value for key, value in os.environ.items() if not key.startswith(excluded)}
    return env | {
        "HOME": str(profile),
        "AZURE_CONFIG_DIR": str(profile / "azure"),
        "XDG_CONFIG_HOME": str(profile / ".config"),
        "XDG_CACHE_HOME": str(profile / ".cache"),
        "XDG_DATA_HOME": str(profile / ".local/share"),
        "XDG_STATE_HOME": str(profile / ".local/state"),
        "AZURE_CORE_COLLECT_TELEMETRY": "false",
        "AZURE_CORE_LOGIN_EXPERIENCE_V2": "off",
        "NO_COLOR": "1",
    }


def _login(profile: Path, tenant: str) -> None:
    if not (sys.stdin.isatty() and sys.stderr.isatty()):
        raise LiveError("run operator login privately in a terminal; do not invoke it from Chat")
    profile.mkdir(mode=0o700)  # Never adopt or overwrite an existing profile.
    env = profile_environment(require_private_directory(profile))
    try:
        result = subprocess.run(
            ["az", "login", "--use-device-code", "--tenant", tenant, "--allow-no-subscriptions", "--output", "none"],
            env=env, check=False, timeout=600,
        )
        if result.returncode:
            raise LiveError("Azure sign-in failed; do not retry without resolving the policy or identity issue")
        result = subprocess.run(
            ["az", "account", "show", "--query", "tenantId", "--output", "tsv"], env=env,
            capture_output=True, text=True, check=False, timeout=30, stdin=subprocess.DEVNULL,
        )
        if result.returncode or result.stdout.strip().lower() != tenant:
            raise LiveError("Azure CLI account does not match the approved tenant")
        for arguments in (
            ["config", "set", "debug_enabled", "false"],
            ["config", "set", "encryption_fallback_enabled", "false"],
            ["config", "set", "check_cli_version_updates", "false"],
            ["auth", "login", "--azure-cli"],
        ):
            result = subprocess.run(
                ["fab", *arguments], env=env, check=False, timeout=30, stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            if result.returncode:
                raise LiveError("the pinned Fabric CLI could not initialize the approved isolated Azure session")
    except (LiveError, OSError, subprocess.TimeoutExpired, KeyboardInterrupt):
        shutil.rmtree(require_private_directory(profile))
        raise
    print("Isolated sign-in completed for Azure CLI and Fabric CLI.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, help="workshop target configuration (default: demo.local.yaml)")
    actions = parser.add_subparsers(dest="action", required=True)
    login = actions.add_parser("login", help="operator only, in a private terminal")
    login.add_argument("--tenant", help="sign in for Lab 0 without a workshop workspace configuration")
    login.add_argument("--approve-volatile-cache", action="store_true", required=True)
    clear = actions.add_parser("clear", help="operator only; remove this exact volatile profile")
    clear.add_argument("--tenant", help="clear the profile for an explicit Lab 0 tenant")
    run = actions.add_parser("run", help="execute a named workshop Fabric runner, never a login")
    run.add_argument("module", choices=("live", "rehearsal"))
    run.add_argument("args", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    try:
        if sys.platform != "linux" or os.environ.get("CODESPACES") != "true" or RAM.resolve() != RAM:
            raise LiveError("the volatile profile is for an approved Linux Codespace only")
        config_path = (args.config or Path("demo.local.yaml")).absolute()
        explicit_tenant = getattr(args, "tenant", None)
        if explicit_tenant is not None:
            if args.config is not None:
                raise LiveError("choose either an explicit tenant for sign-in or a workshop configuration")
            tenant = _uuid(explicit_tenant)
        else:
            if config_path.is_symlink():
                raise LiveError("use a real, ignored local configuration file")
            config = load_config(config_path)
            if not config.security.allow_live_read or config.security.approved_data != "synthetic-only":
                raise LiveError("configure approved synthetic-only reads before using the volatile profile")
            tenant = _uuid(config.fabric.tenant_id)
            assignment = ROOT / ASSIGNMENT_FILE
            if args.action == "login" and (assignment.exists() or assignment.is_symlink()):
                load_assignment(ROOT, config_path, config)
        profile = RAM / profile_name(ROOT, tenant)
        if args.action == "clear":
            if profile.exists() or profile.is_symlink():
                shutil.rmtree(require_private_directory(profile))
            print("No volatile profile remains for this checkout and tenant.")
            return 0
        verify_codespace_ram()
        os.umask(0o077)
        if args.action == "login":
            _login(profile, tenant)
            return 0
        if any(arg == "--config" or arg.startswith("--config=") for arg in args.args):
            raise LiveError("pass the configuration only to chat_auth, before run")
        env = profile_environment(require_private_directory(profile))
        os.execve(sys.executable, [
            sys.executable, "-m", f"workshop.{args.module}", "--config", str(config_path), *args.args,
        ], env)
    except (OSError, ValueError, LiveError, subprocess.TimeoutExpired, KeyboardInterrupt) as exc:
        detail = str(exc) if isinstance(exc, LiveError) else "profile unavailable; ask the operator to check setup"
        print(f"workshop auth: {detail}", file=sys.stderr)
        return 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
