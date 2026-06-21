from pathlib import Path

import pytest

from steamlogin.manager import SteamLoginManager
from steamlogin.paths import SteamPaths
from steamlogin.vdf import parse_vdf


LOGINUSERS = '''
"users"
{
    "76561198000000001"
    {
        "AccountName" "alice"
        "PersonaName" "Alice"
        "RememberPassword" "1"
        "AllowAutoLogin" "1"
        "MostRecent" "0"
        "WantsOfflineMode" "0"
        "SkipOfflineModeWarning" "1"
        "Timestamp" "1710000000"
    }
    "76561198000000002"
    {
        "AccountName" "bob"
        "PersonaName" "Bob"
        "RememberPassword" "1"
        "AllowAutoLogin" "1"
        "MostRecent" "1"
        "WantsOfflineMode" "0"
        "SkipOfflineModeWarning" "1"
        "Timestamp" "1720000000"
    }
}
'''

CONFIG = '''
"InstallConfigStore"
{
    "Software"
    {
        "Valve"
        {
            "Steam"
            {
                "WebStorage"
                {
                    "Auth"
                    {
                        "AlwaysShowUserChooser" "1"
                    }
                }
            }
        }
    }
}
'''


class FakeRegistry:
    def __init__(self):
        self.values = {}

    def set_current_user(self, account_name):
        self.values["AutoLoginUser"] = account_name
        self.values["AutoLoginUser_steamchina"] = account_name
        self.values["RememberPassword"] = 1


class FakeSteamProcess:
    def __init__(self):
        self.calls = []

    def stop(self):
        self.calls.append("stop")

    def start(self):
        self.calls.append("start")


def make_manager(tmp_path: Path):
    steam_dir = tmp_path / "Steam"
    config_dir = steam_dir / "config"
    config_dir.mkdir(parents=True)
    loginusers = config_dir / "loginusers.vdf"
    config = config_dir / "config.vdf"
    steam_exe = steam_dir / "steam.exe"
    loginusers.write_text(LOGINUSERS, encoding="utf-8")
    config.write_text(CONFIG, encoding="utf-8")
    steam_exe.write_text("", encoding="utf-8")
    registry = FakeRegistry()
    process = FakeSteamProcess()
    manager = SteamLoginManager(
        SteamPaths(steam_dir=steam_dir, steam_exe=steam_exe),
        registry=registry,
        process=process,
    )
    return manager, registry, process, loginusers, config


def test_switch_account_updates_registry_loginusers_config_and_restarts(tmp_path):
    manager, registry, process, loginusers, config = make_manager(tmp_path)

    manager.switch_account("alice")

    text = loginusers.read_text(encoding="utf-8")
    users = parse_vdf(text)["users"]
    assert users["76561198000000001"]["AccountName"] == "alice"
    assert users["76561198000000001"]["MostRecent"] == "1"
    assert users["76561198000000001"]["RememberPassword"] == "1"
    assert users["76561198000000001"]["AllowAutoLogin"] == "1"
    assert users["76561198000000002"]["MostRecent"] == "0"
    assert registry.values["AutoLoginUser"] == "alice"
    assert registry.values["AutoLoginUser_steamchina"] == "alice"
    assert registry.values["RememberPassword"] == 1
    assert '"AlwaysShowUserChooser" "0"' in config.read_text(encoding="utf-8")
    assert process.calls == ["stop", "start"]


def test_login_new_clears_autologin_and_restarts(tmp_path):
    manager, registry, process, loginusers, _ = make_manager(tmp_path)

    manager.login_new()

    assert registry.values["AutoLoginUser"] == ""
    assert registry.values["AutoLoginUser_steamchina"] == ""
    users = parse_vdf(loginusers.read_text(encoding="utf-8"))["users"]
    assert users["76561198000000001"]["MostRecent"] == "0"
    assert users["76561198000000002"]["MostRecent"] == "0"
    assert process.calls == ["stop", "start"]


def test_list_accounts_and_current_account(tmp_path):
    manager, _, _, _, _ = make_manager(tmp_path)

    accounts = manager.list_accounts()

    assert [account.account_name for account in accounts] == ["alice", "bob"]
    assert [account.persona_name for account in accounts] == ["Alice", "Bob"]
    assert manager.current_account().account_name == "bob"


def test_switch_unknown_account_raises_without_restarting(tmp_path):
    manager, _, process, _, _ = make_manager(tmp_path)

    with pytest.raises(ValueError, match="charlie"):
        manager.switch_account("charlie")

    assert process.calls == []
