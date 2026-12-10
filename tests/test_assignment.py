import subprocess
from hashlib import sha256

import pytest
import yaml

from workshop.assignment import load_assignment
from workshop.config import Config, FabricConfig, SecurityConfig
from workshop.live import LiveError

TENANT = "11111111-1111-4111-8111-111111111111"
WORKSPACE = "22222222-2222-4222-8222-222222222222"
CAPACITY = "33333333-3333-4333-8333-333333333333"
SCAFFOLD = b'{"definition": {"parts": []}}\n'


@pytest.fixture
def assigned(tmp_path):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(tmp_path), *args], text=True).strip()

    git("init", "-q")
    (tmp_path / ".gitignore").write_text("*.local.yaml\nworkshop-report.local.json\n")
    git("add", ".gitignore")
    git("-c", "user.name=Verifier", "-c", "user.email=verifier@example.invalid", "commit", "-qm", "approved")
    assignment = {
        "version": 1, "revision": git("rev-parse", "HEAD"), "run": "team01", "capacity_id": CAPACITY,
        "tenant_id": TENANT, "workspace_id": WORKSPACE, "scaffold_sha256": sha256(SCAFFOLD).hexdigest(),
    }
    cfg = Config(1, "synthetic-core", 20261001, FabricConfig(TENANT, WORKSPACE, "Sandbox", None, None, False),
                 SecurityConfig("synthetic-only", True, False))
    (tmp_path / "demo.local.yaml").touch()
    (tmp_path / "workshop.local.yaml").write_text(yaml.safe_dump(assignment))
    (tmp_path / "workshop-report.local.json").write_bytes(SCAFFOLD)
    return tmp_path, assignment, cfg


def test_assignment_matches_config_and_resolves_validated_scaffold(assigned):
    root, _, cfg = assigned
    result = load_assignment(root, root / "demo.local.yaml", cfg)
    assert result.run == "team01" and result.capacity_id == CAPACITY
    assert result.scaffold(root) == {"definition": {"parts": []}}
    (root / "workshop-report.local.json").write_bytes(SCAFFOLD + b" ")
    with pytest.raises(LiveError, match="fingerprint"):
        result.scaffold(root)


@pytest.mark.parametrize(("field", "value"), [
    ("tenant_id", CAPACITY), ("workspace_id", CAPACITY), ("run", "../other"),
    ("revision", "1" * 40), ("capacity_id", ""), ("version", True),
])
def test_assignment_rejects_bad_values_without_echoing_them(assigned, field, value):
    root, document, cfg = assigned
    (root / "workshop.local.yaml").write_text(yaml.safe_dump(document | {field: value}))
    with pytest.raises(LiveError, match="assignment|checkout") as error:
        load_assignment(root, root / "demo.local.yaml", cfg)
    assert not value or str(value) not in str(error.value)


def test_assignment_cannot_be_overridden_or_run_with_modified_tracked_files(assigned):
    root, _, cfg = assigned
    with pytest.raises(LiveError, match="conflicts"):
        load_assignment(root, root / "demo.local.yaml", cfg, run="other")
    (root / ".gitignore").write_text("*.local.yaml\n")
    with pytest.raises(LiveError, match="checkout"):
        load_assignment(root, root / "demo.local.yaml", cfg)


def test_assignment_rejects_symlink_even_when_ignored(assigned):
    root, _, cfg = assigned
    path = root / "workshop.local.yaml"
    moved = path.rename(root / "copied.local.yaml")
    path.symlink_to(moved)
    with pytest.raises(LiveError, match="ignored|symlink"):
        load_assignment(root, root / "demo.local.yaml", cfg)
