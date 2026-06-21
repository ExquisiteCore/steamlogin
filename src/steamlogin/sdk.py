from __future__ import annotations

from pathlib import Path
from typing import Any

from .manager import SteamAccount, SteamLoginManager
from .paths import SteamPaths


class SteamLoginSDK:
    """Public SDK facade for Steam account login and switching operations."""

    def __init__(self, manager: SteamLoginManager):
        self._manager = manager

    @classmethod
    def from_system(cls) -> "SteamLoginSDK":
        return cls(SteamLoginManager.from_system())

    @classmethod
    def for_paths(
        cls,
        steam_dir: str | Path,
        steam_exe: str | Path | None = None,
        *,
        registry: Any | None = None,
        process: Any | None = None,
    ) -> "SteamLoginSDK":
        steam_dir_path = Path(steam_dir)
        steam_exe_path = Path(steam_exe) if steam_exe is not None else steam_dir_path / "steam.exe"
        paths = SteamPaths(steam_dir=steam_dir_path, steam_exe=steam_exe_path)
        return cls(SteamLoginManager(paths, registry=registry, process=process))

    @property
    def paths(self) -> SteamPaths:
        return self._manager.paths

    def accounts(self) -> list[SteamAccount]:
        return self._manager.list_accounts()

    def current(self) -> SteamAccount | None:
        return self._manager.current_account()

    def switch(self, account_name: str) -> None:
        self._manager.switch_account(account_name)

    def login_new(self) -> None:
        self._manager.login_new()

    def start(self) -> None:
        self._manager.start()

    def stop(self) -> None:
        self._manager.stop()
