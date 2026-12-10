import json
import subprocess

import pytest

from workshop import prerequisites as lab0

TENANT = "11111111-1111-4111-8111-111111111111"
OTHER_TENANT = "22222222-2222-4222-8222-222222222222"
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
    checks = lab0.build_report(tmp_path, revision=REVISION[:7])

    assert checks["result"] == "OFFLINE_CHECKS_PASSED"
    assert [item["status"] for item in checks["checks"] if item["id"] == "fabric-cli-session"] == ["NOT_CHECKED"]
    assert calls and all(args[0] == "git" for args in calls)
    assert "Copilot Agent" in str(checks["manual"])


@pytest.mark.parametrize(("status", "expected"), [
    ("absent", "fabric-profile"),
    ("wrong-azure-tenant", "entra-session"),
    ("wrong-fabric-tenant", "fabric-cli-session"),
    ("fabric-not-logged-in", "fabric-cli-session"),
    ("fabric-malformed", "fabric-cli-session"),
    ("verified", None),
])
def test_sign_in_checks_only_probe_existing_sessions(monkeypatch, tmp_path, status, expected):
    calls = []

    def run(root, args, **kwargs):
        assert root == tmp_path
        assert kwargs["env"]["AZURE_CONFIG_DIR"] == str(tmp_path / "azure")
        calls.append(args)
        if args[:3] == ["az", "account", "show"]:
            return subprocess.CompletedProcess(args, 0, OTHER_TENANT if status == "wrong-azure-tenant" else TENANT, "")
        assert args == ["fab", "auth", "status", "--output_format", "json"]
        if status == "fabric-malformed":
            return subprocess.CompletedProcess(args, 0, "raw FABRIC_AUTH_TOKEN", "raw diagnostic")
        return subprocess.CompletedProcess(
            args, 0, json.dumps({
                "status": "Success",
                "result": {"data": [{
                    "logged_in": status != "fabric-not-logged-in",
                    "tenant_id": OTHER_TENANT if status == "wrong-fabric-tenant" else TENANT,
                    "token_fabric_powerbi": "FABRIC_AUTH_TOKEN",
                }]},
            }), "raw diagnostic",
        )

    def profile(root, tenant):
        assert tenant == TENANT
        if status == "absent":
            raise FileNotFoundError("private cache location")
        return root

    monkeypatch.setattr(lab0, "_run", run)
    monkeypatch.setattr(lab0, "_profile", profile)
    monkeypatch.setattr(lab0, "_local_checks", lambda *args: [lab0.Check("local-tools", "PASS", "Tools available.")])
    report = lab0.build_report(tmp_path, revision=None, tenant=TENANT)
    assert report["result"] == ("ENTRA_SIGN_IN_CHECKS_BLOCKED" if expected else "ENTRA_SIGN_IN_CHECKS_PASSED")
    checks = {check["id"]: check["status"] for check in report["checks"]}
    failures = [name for name, result in checks.items() if result == "BLOCKED"]
    assert failures == ([expected] if expected else [])
    if status in ("absent", "wrong-azure-tenant"):
        assert checks["fabric-cli-session"] == "NOT_CHECKED"
        assert all(args[0] != "fab" for args in calls)
    if status == "verified":
        assert checks["entra-session"] == checks["fabric-cli-session"] == "PASS"
        assert [args[0] for args in calls] == ["az", "fab"]
    serialized = json.dumps(report)
    assert all(value not in serialized for value in (TENANT, OTHER_TENANT, "FABRIC_AUTH_TOKEN", "raw diagnostic"))


def test_report_never_follows_a_symlink_to_another_directory(tmp_path):
    alternate = tmp_path / "alternate"
    alternate.mkdir()
    (tmp_path / "results").symlink_to(alternate, target_is_directory=True)

    with pytest.raises(OSError, match="symlink"):
        lab0.write_report(tmp_path, {"result": "test"})
    assert not list(alternate.iterdir())


def test_sign_in_report_requires_valid_tenant_before_probing(monkeypatch, tmp_path):
    monkeypatch.setattr(lab0, "ROOT", tmp_path)
    monkeypatch.setattr(lab0.sys, "prefix", str(tmp_path / ".venv"))
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(lab0, "build_report", lambda *args, **kwargs: pytest.fail("must not run preflight"))

    with pytest.raises(SystemExit) as error:
        lab0.main(["--tenant", "not-a-uuid"])
    assert error.value.code == 2


def test_missing_cli_blocks_before_probing_sessions(monkeypatch, tmp_path):
    monkeypatch.setattr(lab0, "_local_checks", lambda *args: [lab0.Check("live-tools", "BLOCKED", "Missing fab.")])
    monkeypatch.setattr(lab0, "sign_in_checks", lambda *args: pytest.fail("must not probe missing CLI"))
    report = lab0.build_report(tmp_path, revision=None, tenant=TENANT)
    assert report["result"] == "SETUP_BLOCKED"
    assert all(check["status"] == "NOT_CHECKED" for check in report["checks"] if check["id"] in lab0.SIGN_IN_CHECKS)


def test_sanitized_report_is_replaced_and_remains_private(monkeypatch, tmp_path):
    monkeypatch.setattr(lab0, "_ignored", lambda root, relative: relative == "results/prerequisites.json")
    report = {"result": "SETUP_BLOCKED"}
    path = lab0.write_report(tmp_path, report)
    assert json.loads(path.read_text()) == report

    lab0.write_report(tmp_path, {"result": "OFFLINE_CHECKS_PASSED"})
    assert json.loads(path.read_text()) == {"result": "OFFLINE_CHECKS_PASSED"}
    assert path.stat().st_mode & 0o777 == 0o600
    assert list(path.parent.iterdir()) == [path]
