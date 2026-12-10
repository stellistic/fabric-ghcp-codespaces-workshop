import os
from pathlib import Path

import pytest

from workshop import chat_auth
from workshop.live import LiveError

MOUNTINFO = "26 20 0:23 / /dev/shm rw,nosuid,nodev - tmpfs shm rw,size=65536k\n"
SWAPS = "Filename Type Size Used Priority\n"
TENANT = "11111111-1111-4111-8111-111111111111"


@pytest.mark.parametrize("mounts,swaps", [
    (MOUNTINFO.replace("tmpfs", "ext4"), SWAPS),
    (MOUNTINFO, SWAPS + "/swap.img file 256 0 -2\n"),
    (MOUNTINFO, ""),
])
def test_never_uses_disk_backed_or_swappable_profile(mounts, swaps):
    with pytest.raises(LiveError, match="RAM profile"):
        chat_auth.verify_ram(mounts, swaps)


def test_isolated_environment_ignores_inherited_profile(monkeypatch, tmp_path):
    monkeypatch.setenv("AZURE_CONFIG_DIR", "/unapproved")
    monkeypatch.setenv("XDG_CONFIG_HOME", "/unapproved")
    monkeypatch.setenv("AZURE_CLOUD_NAME", "AzureOther")
    monkeypatch.setenv("FAB_API_ENDPOINT_FABRIC", "unapproved.invalid")
    env = chat_auth.profile_environment(tmp_path)
    assert env["HOME"] == str(tmp_path)
    assert env["AZURE_CONFIG_DIR"] == str(tmp_path / "azure")
    assert env["XDG_CONFIG_HOME"] == str(tmp_path / ".config")
    assert "AZURE_CLOUD_NAME" not in env
    assert "FAB_API_ENDPOINT_FABRIC" not in env


def test_profile_refuses_existing_symlink_and_public_directory(tmp_path):
    check = chat_auth.require_private_directory
    directory = tmp_path / "profile"
    directory.mkdir(mode=0o700)
    assert check(directory) == directory
    os.chmod(directory, 0o755)
    with pytest.raises(LiveError, match="private"):
        check(directory)
    alias = tmp_path / "alias"
    alias.symlink_to(directory, target_is_directory=True)
    os.chmod(directory, 0o700)
    with pytest.raises(LiveError, match="private"):
        check(alias)


def test_scope_profile_seed_is_bound_to_checkout_and_tenant():
    root = Path("/workspaces/workshop")
    tenant = "workshop-sandbox"
    name = chat_auth.profile_name(root, tenant)
    assert name != chat_auth.profile_name(root / "other", tenant)
    assert name != chat_auth.profile_name(root, "other")


def test_tenant_login_does_not_read_workshop_assignment(monkeypatch, tmp_path):
    monkeypatch.setattr(chat_auth.sys, "platform", "linux")
    monkeypatch.setenv("CODESPACES", "true")
    monkeypatch.setattr(chat_auth, "ROOT", tmp_path)
    monkeypatch.setattr(chat_auth, "RAM", tmp_path)
    monkeypatch.setattr(chat_auth, "verify_codespace_ram", lambda: None)
    monkeypatch.setattr(chat_auth.os, "umask", lambda mode: None)
    monkeypatch.setattr(chat_auth, "load_config", lambda *args: pytest.fail("Lab 0 must not load a workspace"))
    monkeypatch.setattr(chat_auth, "load_assignment", lambda *args: pytest.fail("Lab 0 must not load an assignment"))
    calls = []
    monkeypatch.setattr(chat_auth, "_login", lambda path, tenant: calls.append((path, tenant)))

    assert chat_auth.main(["login", "--tenant", TENANT, "--approve-volatile-cache"]) == 0
    assert calls == [(tmp_path / chat_auth.profile_name(tmp_path, TENANT), TENANT)]


def test_invalid_tenant_does_not_start_login(monkeypatch, tmp_path):
    monkeypatch.setattr(chat_auth.sys, "platform", "linux")
    monkeypatch.setenv("CODESPACES", "true")
    monkeypatch.setattr(chat_auth, "RAM", tmp_path)
    monkeypatch.setattr(chat_auth, "_login", lambda *args: pytest.fail("must not start login"))

    assert chat_auth.main(["login", "--tenant", "invalid", "--approve-volatile-cache"]) == 1


def test_tenant_login_profile_does_not_replace_live_configuration(monkeypatch, tmp_path):
    root = chat_auth.ROOT
    config = tmp_path / "demo.local.yaml"
    monkeypatch.setattr(chat_auth.sys, "platform", "linux")
    monkeypatch.setenv("CODESPACES", "true")
    monkeypatch.setattr(chat_auth, "RAM", tmp_path)
    monkeypatch.setattr(chat_auth, "verify_codespace_ram", lambda: None)
    monkeypatch.setattr(chat_auth.os, "umask", lambda mode: None)
    profile = tmp_path / chat_auth.profile_name(root, TENANT)
    profile.mkdir(mode=0o700)
    calls = []
    monkeypatch.setattr(
        chat_auth.os, "execve", lambda program, args, env: calls.append((args, env["AZURE_CONFIG_DIR"])),
    )
    args = ["--config", str(config), "run", "rehearsal", "workspace"]

    assert chat_auth.main(args) == 1
    assert not calls

    config.write_text(
        (root / "demo.yaml").read_text().replace("tenant_id: null", f"tenant_id: {TENANT}")
        .replace("workspace_id: null", "workspace_id: 22222222-2222-4222-8222-222222222222")
        .replace("workspace_name: null", "workspace_name: Workshop sandbox")
        .replace("allow_live_read: false", "allow_live_read: true"),
    )
    chat_auth.main(args)
    assert calls == [(
        [chat_auth.sys.executable, "-m", "workshop.rehearsal", "--config", str(config), "workspace"],
        str(profile / "azure"),
    )]


def test_clear_tenant_profile_leaves_other_profiles_alone(monkeypatch, tmp_path):
    monkeypatch.setattr(chat_auth.sys, "platform", "linux")
    monkeypatch.setenv("CODESPACES", "true")
    monkeypatch.setattr(chat_auth, "RAM", tmp_path)
    monkeypatch.setattr(chat_auth, "load_config", lambda *args: pytest.fail("Lab 0 must not load a workspace"))
    profile = tmp_path / chat_auth.profile_name(chat_auth.ROOT, TENANT)
    neighbor = tmp_path / chat_auth.profile_name(chat_auth.ROOT, "22222222-2222-4222-8222-222222222222")
    profile.mkdir(mode=0o700)
    neighbor.mkdir(mode=0o700)

    assert chat_auth.main(["clear", "--tenant", TENANT]) == 0
    assert not profile.exists()
    assert neighbor.is_dir()
