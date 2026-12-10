import json
import subprocess
from pathlib import Path

import pytest

from workshop import prerequisites as lab0

TENANT = "11111111-1111-4111-8111-111111111111"
WORKSPACE = "22222222-2222-4222-8222-222222222222"
CAPACITY = "33333333-3333-4333-8333-333333333333"
REVISION = "ab" * 20


def test_offline_report_never_runs_identity_or_network_checks(monkeypatch, tmp_path):
    calls = []

    def run(args, **kwargs):
        calls.append(args)
        assert args[0] == "git"
        return subprocess.CompletedProcess(args, 0, REVISION, "")

    monkeypatch.setattr(lab0.subprocess, "run", run)
    monkeypatch.setenv("CODESPACES", "true")
    monkeypatch.setattr(lab0.shutil, "which", lambda name: "/tools/" + name)
    python = tmp_path / ".venv/bin/python"
    python.parent.mkdir(parents=True)
    python.touch()
    monkeypatch.setattr(
        lab0, "_run",
        lambda root, args, **kwargs: (
            subprocess.CompletedProcess(args, 0, "", "") if args[0] == str(python) else run(args, **kwargs)
        ),
    )
    checks = lab0.build_report(tmp_path, fabric=False, revision=REVISION[:7])

    assert checks["result"] == "OFFLINE_CHECKS_PASSED"
    assert [item["status"] for item in checks["checks"] if item["id"] == "fabric-workspace"] == ["NOT_CHECKED"]
    assert calls and all(args[0] == "git" for args in calls)
    assert "Copilot Agent" in str(checks["manual"])


@pytest.fixture
def live_config(tmp_path):
    root = Path(__file__).resolve().parents[1]
    (tmp_path / "demo.local.yaml").write_text(
        (root / "demo.yaml").read_text().replace("tenant_id: null", f"tenant_id: {TENANT}")
        .replace("workspace_id: null", f"workspace_id: {WORKSPACE}")
        .replace("workspace_name: null", "workspace_name: Workshop sandbox")
        .replace("allow_live_read: false", "allow_live_read: true"),
    )
    return tmp_path


@pytest.mark.parametrize(("status", "expected"), [
    ("absent", "fabric-profile"),
    ("wrong-tenant", "entra-session"),
    ("workspace-denied", "fabric-workspace"),
    ("verified", None),
])
def test_live_checks_distinguish_sign_in_from_workspace_access(monkeypatch, live_config, status, expected):
    calls = []

    def run(root, args, **kwargs):
        calls.append(args)
        if args[0] == "git":
            return subprocess.CompletedProcess(args, 0, "", "")
        if args[:3] == ["az", "account", "show"]:
            return subprocess.CompletedProcess(args, 0, TENANT if status != "wrong-tenant" else WORKSPACE, "")
        assert "workspace" in args and "publish" not in args
        if status == "workspace-denied":
            return subprocess.CompletedProcess(args, 1, "", "workshop rehearsal: Fabric HTTP 403; no changes retried")
        return subprocess.CompletedProcess(
            args, 0, json.dumps({
                "workspace": "Workshop sandbox", "capacity_assignment": "Verified", "run": "lab0check", "mutations": 0,
            }), "",
        )

    def profile(root, tenant):
        assert tenant == TENANT
        if status == "absent":
            raise FileNotFoundError("private cache location")
        return root

    monkeypatch.setattr(lab0, "_run", run)
    monkeypatch.setattr(lab0, "_profile", profile)
    checks = {check.id: check for check in lab0.fabric_checks(live_config, CAPACITY)}
    failures = [check.id for check in checks.values() if check.status == "BLOCKED"]
    assert failures == ([expected] if expected else [])
    if status in ("absent", "wrong-tenant"):
        assert checks["fabric-workspace"].status == "NOT_CHECKED"
    assert "login" not in [arg for call in calls for arg in call]
    assert all(value not in str(checks) for value in (TENANT, WORKSPACE, CAPACITY, "Workshop sandbox", "private cache"))


def test_fabric_check_rejects_write_enabled_config_before_sign_in_probe(monkeypatch, live_config):
    path = live_config / "demo.local.yaml"
    path.write_text(path.read_text().replace("sandbox: false", "sandbox: true")
                    .replace("allow_live_write: false", "allow_live_write: true"))
    monkeypatch.setattr(lab0, "_ignored", lambda *args: True)
    monkeypatch.setattr(lab0, "_profile", lambda *args: pytest.fail("must not inspect sign-in"))
    outcome = lab0.fabric_checks(live_config, CAPACITY)
    assert outcome[0].status == "BLOCKED"
    assert all(check.status == "NOT_CHECKED" for check in outcome[1:])


def test_report_never_follows_a_symlink_to_another_directory(tmp_path):
    alternate = tmp_path / "alternate"
    alternate.mkdir()
    (tmp_path / "results").symlink_to(alternate, target_is_directory=True)

    with pytest.raises(OSError, match="symlink"):
        lab0.write_report(tmp_path, {"result": "test"})
    assert not list(alternate.iterdir())


def test_fabric_cannot_start_from_an_unreviewed_revision(monkeypatch, tmp_path):
    monkeypatch.setattr(lab0, "ROOT", tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(lab0, "build_report", lambda *args, **kwargs: pytest.fail("must not run preflight"))

    with pytest.raises(SystemExit) as error:
        lab0.main(["--fabric", "--capacity-id", CAPACITY])
    assert error.value.code == 2


def test_assignment_preflight_needs_no_capacity_or_run_input(monkeypatch, live_config):
    from workshop import assignment

    calls = []

    def run(root, args, **kwargs):
        calls.append(args)
        if args[0] == "git":
            return subprocess.CompletedProcess(args, 0, "", "")
        if args[0] == "az":
            return subprocess.CompletedProcess(args, 0, TENANT, "")
        assert "--run" not in args and "--capacity-id" not in args
        return subprocess.CompletedProcess(
            args, 0, json.dumps({
                "workspace": "Workshop sandbox", "capacity_assignment": "Verified", "run": "team01", "mutations": 0,
            }), "",
        )

    (live_config / assignment.ASSIGNMENT_FILE).touch()
    monkeypatch.setattr(assignment, "load_assignment", lambda *args, **kwargs: assignment.Assignment(
        REVISION, "team01", CAPACITY, TENANT, WORKSPACE, "a" * 64,
    ))
    monkeypatch.setattr(assignment.Assignment, "scaffold", lambda *args: {})
    monkeypatch.setattr(lab0, "_run", run)
    monkeypatch.setattr(lab0, "_profile", lambda root, tenant: root)

    checks = lab0.fabric_checks(live_config, "")
    assert all(check.status == "PASS" for check in checks)
    assert calls and CAPACITY not in repr(calls)


def test_sanitized_report_is_replaced_and_remains_private(monkeypatch, tmp_path):
    monkeypatch.setattr(lab0, "_ignored", lambda root, relative: relative == "results/prerequisites.json")
    report = {"result": "SETUP_BLOCKED"}
    path = lab0.write_report(tmp_path, report)
    assert json.loads(path.read_text()) == report

    lab0.write_report(tmp_path, {"result": "OFFLINE_CHECKS_PASSED"})
    assert json.loads(path.read_text()) == {"result": "OFFLINE_CHECKS_PASSED"}
    assert path.stat().st_mode & 0o777 == 0o600
    assert list(path.parent.iterdir()) == [path]
