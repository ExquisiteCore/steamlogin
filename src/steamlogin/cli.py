from __future__ import annotations

import argparse
import sys
from collections.abc import Callable, Sequence

from .manager import SteamLoginManager


def main(argv: Sequence[str] | None = None, manager_factory: Callable[[], SteamLoginManager] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    make_manager = manager_factory or SteamLoginManager.from_system

    try:
        manager = make_manager()
        if args.command == "list":
            for account in manager.list_accounts():
                marker = "*" if account.most_recent else " "
                label = account.persona_name or account.account_name
                print(f"{marker} {account.account_name}\t{label}\t{account.steam_id}")
        elif args.command == "current":
            account = manager.current_account()
            if account is None:
                print("No current Steam account")
                return 1
            print(f"{account.account_name}\t{account.persona_name}\t{account.steam_id}")
        elif args.command == "switch":
            manager.switch_account(args.account_name)
        elif args.command == "login-new":
            manager.login_new()
        elif args.command == "start":
            manager.start()
        elif args.command == "stop":
            manager.stop()
        else:
            parser.error("missing command")
    except (FileNotFoundError, OSError, RuntimeError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="steamlogin", description="Switch remembered Steam accounts.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("list", help="List remembered Steam accounts.")
    subparsers.add_parser("current", help="Show the current remembered Steam account.")
    switch_parser = subparsers.add_parser("switch", help="Switch to a remembered Steam account.")
    switch_parser.add_argument("account_name")
    subparsers.add_parser("login-new", help="Clear auto-login and open Steam login UI.")
    subparsers.add_parser("start", help="Start Steam.")
    subparsers.add_parser("stop", help="Stop Steam processes.")
    return parser
