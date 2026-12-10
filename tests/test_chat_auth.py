import os
from pathlib import Path

import pytest

from workshop import chat_auth
from workshop.live import LiveError

MOUNTINFO = "26 20 0:23 / /dev/shm rw,nosuid,nodev - tmpfs shm rw,size=65536k\n"
SWAPS = "Filename Type Size Used Priority\n"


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
