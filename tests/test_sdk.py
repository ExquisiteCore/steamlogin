from steamlogin import SteamAccount, SteamLoginSDK, SteamPaths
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
    }
    "76561198000000002"
    {
        "AccountName" "bob"
        "PersonaName" "Bob"
        "RememberPassword" "1"
        "AllowAutoLogin" "1"
        "MostRecent" "1"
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
        self.current_user = None

    def set_current_user(self, account_name):
        self.current_user = account_name


class FakeProcess:
    def __init__(self):
        self.calls = []

    def stop(self):
        self.calls.append("stop")

    def start(self):
        self.calls.append("start")


def make_steam_dir(tmp_path):
    steam_dir = tmp_path / "Steam"
    config_dir = steam_dir / "config"
    config_dir.mkdir(parents=True)
    (steam_dir / "steam.exe").write_text("", encoding="utf-8")
    (config_dir / "loginusers.vdf").write_text(LOGINUSERS, encoding="utf-8")
    (config_dir / "config.vdf").write_text(CONFIG, encoding="utf-8")
    return steam_dir


def test_public_sdk_exports_core_types():
    assert SteamLoginSDK.__name__ == "SteamLoginSDK"
    assert SteamAccount.__name__ == "SteamAccount"
    assert SteamPaths.__name__ == "SteamPaths"


def test_sdk_for_paths_lists_current_and_switches_account(tmp_path):
    steam_dir = make_steam_dir(tmp_path)
    registry = FakeRegistry()
    process = FakeProcess()

    sdk = SteamLoginSDK.for_paths(steam_dir, registry=registry, process=process)

    assert [account.account_name for account in sdk.accounts()] == ["alice", "bob"]
    assert sdk.current().account_name == "bob"

    sdk.switch("alice")

    users = parse_vdf((steam_dir / "config" / "loginusers.vdf").read_text(encoding="utf-8"))["users"]
    assert users["76561198000000001"]["MostRecent"] == "1"
    assert users["76561198000000002"]["MostRecent"] == "0"
    assert registry.current_user == "alice"
    assert process.calls == ["stop", "start"]


def test_sdk_login_new_delegates_to_manager(tmp_path):
    steam_dir = make_steam_dir(tmp_path)
    registry = FakeRegistry()
    process = FakeProcess()

    sdk = SteamLoginSDK.for_paths(steam_dir, registry=registry, process=process)
    sdk.login_new()

    users = parse_vdf((steam_dir / "config" / "loginusers.vdf").read_text(encoding="utf-8"))["users"]
    assert users["76561198000000001"]["MostRecent"] == "0"
    assert users["76561198000000002"]["MostRecent"] == "0"
    assert registry.current_user == ""
    assert process.calls == ["stop", "start"]
