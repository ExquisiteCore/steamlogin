from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SteamPaths:
    steam_dir: Path
    steam_exe: Path

    @property
    def loginusers_vdf(self) -> Path:
        return self.steam_dir / "config" / "loginusers.vdf"

    @property
    def config_vdf(self) -> Path:
        return self.steam_dir / "config" / "config.vdf"

    @classmethod
    def discover(cls) -> "SteamPaths":
        from .registry import WindowsSteamRegistry

        registry = WindowsSteamRegistry()
        steam_dir = Path(registry.read_value("SteamPath"))
        steam_exe_value = registry.read_value("SteamExe")
        steam_exe = Path(steam_exe_value) if steam_exe_value else steam_dir / "steam.exe"
        return cls(steam_dir=steam_dir, steam_exe=steam_exe)
