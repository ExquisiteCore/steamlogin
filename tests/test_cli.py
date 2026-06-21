import pytest

from steamlogin import cli


class FakeAccount:
    def __init__(self, account_name, persona_name, steam_id, most_recent):
        self.account_name = account_name
        self.persona_name = persona_name
        self.steam_id = steam_id
        self.most_recent = most_recent


class FakeManager:
    def __init__(self):
        self.calls = []

    def list_accounts(self):
        return [
            FakeAccount("alice", "Alice", "76561198000000001", False),
            FakeAccount("bob", "Bob", "76561198000000002", True),
        ]

    def current_account(self):
        return self.list_accounts()[1]

    def switch_account(self, account_name):
        self.calls.append(("switch", account_name))

    def login_new(self):
        self.calls.append(("login-new",))

    def start(self):
        self.calls.append(("start",))

    def stop(self):
        self.calls.append(("stop",))


def run_cli(argv, capsys):
    manager = FakeManager()
    exit_code = cli.main(argv, manager_factory=lambda: manager)
    output = capsys.readouterr()
    return exit_code, output, manager


def test_cli_list_marks_current_account(capsys):
    exit_code, output, _ = run_cli(["list"], capsys)

    assert exit_code == 0
    assert "  alice" in output.out
    assert "* bob" in output.out


def test_cli_switch_delegates_to_manager(capsys):
    exit_code, _, manager = run_cli(["switch", "alice"], capsys)

    assert exit_code == 0
    assert manager.calls == [("switch", "alice")]


def test_cli_reports_manager_errors(capsys):
    class ErrorManager(FakeManager):
        def login_new(self):
            raise ValueError("broken")

    exit_code = cli.main(["login-new"], manager_factory=ErrorManager)
    output = capsys.readouterr()

    assert exit_code == 1
    assert "broken" in output.err
