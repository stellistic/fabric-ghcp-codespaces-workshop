"""Resolve the organizer's private, checkout-bound synthetic workshop assignment."""

import hashlib
import json
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

import yaml

from workshop.config import Config, UniqueLoader
from workshop.live import LiveError, _uuid
from workshop.report_definition import MAX_BYTES

ASSIGNMENT_FILE = "workshop.local.yaml"
CONFIG_FILE = "demo.local.yaml"
SCAFFOLD_FILE = "workshop-report.local.json"


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            ["git", "-C", str(root), *args], stdin=subprocess.DEVNULL, capture_output=True,
            text=True, timeout=10, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        raise LiveError("could not validate the workshop checkout") from None


def private_file(root: Path, name: str, limit: int) -> Path:
    path = root / name
    try:
        valid = not path.is_symlink() and path.is_file() and path.stat().st_size <= limit
    except OSError:
        valid = False
    if not valid or _git(root, "check-ignore", "-q", "--", name).returncode:
        raise LiveError(f"expected a bounded, ignored regular file for {name}; do not use a symlink")
    return path


@dataclass(frozen=True)
class Assignment:
    revision: str
    run: str
    capacity_id: str
    tenant_id: str
    workspace_id: str
    scaffold_sha256: str

    def scaffold(self, root: Path) -> dict:
        path = private_file(root, SCAFFOLD_FILE, MAX_BYTES)
        try:
            data = path.read_bytes()
            if hashlib.sha256(data).hexdigest() != self.scaffold_sha256:
                raise LiveError("the report scaffold fingerprint differs from the assignment")
            value = json.loads(data)
        except (OSError, ValueError):
            raise LiveError("could not read the assigned native report scaffold") from None
        if not isinstance(value, dict):
            raise LiveError("the assigned report scaffold is not a JSON object")
        return value


def load_assignment(root: Path, path: Path, config: Config, *,
                    run: str | None = None, capacity: str | None = None) -> Assignment:
    if path.absolute() != root / CONFIG_FILE:
        raise LiveError("the workshop assignment requires the checkout's ignored demo.local.yaml")
    private_file(root, CONFIG_FILE, 16384)
    assignment_path = private_file(root, ASSIGNMENT_FILE, 4096)
    try:
        data = yaml.load(assignment_path.read_text(encoding="utf-8"), Loader=UniqueLoader)
        if not isinstance(data, dict) or set(data) != {"version", *Assignment.__dataclass_fields__}:
            raise ValueError
        version = data.pop("version")
        if type(version) is not int or version != 1:
            raise ValueError
        for field in ("capacity_id", "tenant_id", "workspace_id"):
            _uuid(data[field])
        for field, pattern in (("revision", r"[0-9a-f]{40}"), ("run", r"[a-z][a-z0-9_]{0,19}"),
                               ("scaffold_sha256", r"[0-9a-f]{64}")):
            if not isinstance(data[field], str) or re.fullmatch(pattern, data[field]) is None:
                raise ValueError
        assignment = Assignment(**data)
    except (OSError, ValueError, TypeError, yaml.YAMLError, LiveError):
        raise LiveError("invalid workshop assignment; use only the organizer's supplied file") from None
    if (config.fabric.tenant_id, config.fabric.workspace_id) != (assignment.tenant_id, assignment.workspace_id):
        raise LiveError("the assignment tenant or workspace does not match demo.local.yaml")
    if (run and run != assignment.run) or (capacity and capacity != assignment.capacity_id):
        raise LiveError("the requested run or capacity conflicts with the workshop assignment")
    head = _git(root, "rev-parse", "--verify", "HEAD")
    if (head.returncode or head.stdout.strip() != assignment.revision
            or _git(root, "diff", "--no-ext-diff", "--quiet", "HEAD", "--").returncode):
        raise LiveError("use the reviewed workshop checkout with no tracked changes")
    return assignment
