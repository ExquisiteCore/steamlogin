from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from .paths import SteamPaths


STEAM_PROCESS_NAMES = ("steam", "steamservice", "steamwebhelper", "GameOverlayUI", "cs2")


class SteamProcess:
    def __init__(self, paths: SteamPaths):
        self.paths = paths

    def stop(self) -> None:
        if sys.platform == "win32":
            for process_name in STEAM_PROCESS_NAMES:
                image = process_name if process_name.lower().endswith(".exe") else f"{process_name}.exe"
                subprocess.run(
                    ["taskkill", "/IM", image, "/F", "/T"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    check=False,
                )
            return

        subprocess.run(["pkill", "-f", "steam"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)

    def start(self) -> None:
        steam_exe = Path(self.paths.steam_exe)
        if not steam_exe.exists():
            raise FileNotFoundError(f"Steam executable not found: {steam_exe}")
        subprocess.Popen(
            [str(steam_exe)],
            cwd=str(self.paths.steam_dir),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
