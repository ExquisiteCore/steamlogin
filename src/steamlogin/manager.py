from __future__ import annotations

from collections.abc import Mapping, MutableMapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .paths import SteamPaths
from .process import SteamProcess
from .registry import WindowsSteamRegistry
from .vdf import parse_vdf, write_vdf


@dataclass(frozen=True)
class SteamAccount:
    steam_id: str
    account_name: str
    persona_name: str
    most_recent: bool
    remember_password: bool
    allow_auto_login: bool


class SteamLoginManager:
    def __init__(self, paths: SteamPaths, registry: Any | None = None, process: Any | None = None):
        self.paths = paths
        self.registry = registry if registry is not None else WindowsSteamRegistry()
        self.process = process if process is not None else SteamProcess(paths)

    @classmethod
    def from_system(cls) -> "SteamLoginManager":
        paths = SteamPaths.discover()
        return cls(paths)

    def list_accounts(self) -> list[SteamAccount]:
        _, users = self._read_loginusers()
        accounts: list[SteamAccount] = []
        for steam_id, user in users.items():
            if not isinstance(user, Mapping):
                continue
            account_name = str(user.get("AccountName", ""))
            if not account_name:
                continue
            accounts.append(
                SteamAccount(
                    steam_id=str(steam_id),
                    account_name=account_name,
                    persona_name=str(user.get("PersonaName", "")),
                    most_recent=_as_bool(user.get("MostRecent", user.get("mostrecent", "0"))),
                    remember_password=_as_bool(user.get("RememberPassword", "0")),
                    allow_auto_login=_as_bool(user.get("AllowAutoLogin", "0")),
                )
            )
        return accounts

    def current_account(self) -> SteamAccount | None:
        for account in self.list_accounts():
            if account.most_recent:
                return account
        return None

    def switch_account(self, account_name: str) -> None:
        data, users = self._read_loginusers()
        target_name, target_user = self._find_user(users, account_name)
        if target_user is None:
            raise ValueError(f"Steam account not found: {account_name}")

        self.process.stop()
        self.registry.set_current_user(target_name)
        for user in users.values():
            if not isinstance(user, MutableMapping):
                continue
            user["AllowAutoLogin"] = "1"
            user.setdefault("WantsOfflineMode", "0")
            user.setdefault("SkipOfflineModeWarning", "1")
            if user is target_user:
                user["RememberPassword"] = "1"
                _set_recent(user, True)
            else:
                _set_recent(user, False)
        self._write_loginusers(data)
        self._disable_user_chooser()
        self.process.start()

    def login_new(self) -> None:
        self.process.stop()
        self.registry.set_current_user("")
        if self.paths.loginusers_vdf.exists():
            data, users = self._read_loginusers()
            for user in users.values():
                if isinstance(user, MutableMapping):
                    _set_recent(user, False)
            self._write_loginusers(data)
            self._disable_user_chooser()
        self.process.start()

    def start(self) -> None:
        self.process.start()

    def stop(self) -> None:
        self.process.stop()

    def _read_loginusers(self) -> tuple[dict[str, Any], MutableMapping[str, Any]]:
        path = self.paths.loginusers_vdf
        if not path.exists():
            raise FileNotFoundError(f"Steam login users file not found: {path}")
        data = parse_vdf(path.read_text(encoding="utf-8"))
        users = data.get("users")
        if not isinstance(users, MutableMapping):
            raise ValueError(f"Steam login users file has no users block: {path}")
        return data, users

    def _write_loginusers(self, data: Mapping[str, Any]) -> None:
        path = self.paths.loginusers_vdf
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(write_vdf(data), encoding="utf-8")

    def _disable_user_chooser(self) -> None:
        path = self.paths.config_vdf
        if not path.exists():
            return
        data = parse_vdf(path.read_text(encoding="utf-8"))
        if _set_key_recursive(data, "AlwaysShowUserChooser", "0"):
            path.write_text(write_vdf(data), encoding="utf-8")

    @staticmethod
    def _find_user(users: Mapping[str, Any], account_name: str) -> tuple[str, MutableMapping[str, Any] | None]:
        wanted = account_name.casefold()
        for user in users.values():
            if not isinstance(user, MutableMapping):
                continue
            actual = str(user.get("AccountName", ""))
            if actual.casefold() == wanted:
                return actual, user
        return account_name, None


def _as_bool(value: Any) -> bool:
    return str(value).strip().casefold() in {"1", "true", "yes"}


def _set_recent(user: MutableMapping[str, Any], enabled: bool) -> None:
    value = "1" if enabled else "0"
    user["MostRecent"] = value
    if "mostrecent" in user:
        user["mostrecent"] = value


def _set_key_recursive(node: Any, key: str, value: str) -> bool:
    if not isinstance(node, MutableMapping):
        return False
    changed = False
    if key in node:
        node[key] = value
        changed = True
    for child in node.values():
        if _set_key_recursive(child, key, value):
            changed = True
    return changed
