from __future__ import annotations

import sys
from typing import Any


STEAM_REGISTRY_PATH = r"SOFTWARE\Valve\Steam"


class WindowsSteamRegistry:
    def __init__(self, path: str = STEAM_REGISTRY_PATH):
        self.path = path

    def read_value(self, name: str) -> Any:
        winreg = _winreg()
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, self.path) as key:
            value, _ = winreg.QueryValueEx(key, name)
            return value

    def set_current_user(self, account_name: str) -> None:
        winreg = _winreg()
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, self.path, 0, winreg.KEY_SET_VALUE) as key:
            winreg.SetValueEx(key, "AutoLoginUser", 0, winreg.REG_SZ, account_name)
            winreg.SetValueEx(key, "AutoLoginUser_steamchina", 0, winreg.REG_SZ, account_name)
            winreg.SetValueEx(key, "RememberPassword", 0, winreg.REG_DWORD, 1)


def _winreg():
    if sys.platform != "win32":
        raise RuntimeError("Windows Steam registry access is only available on Windows")
    import winreg

    return winreg
