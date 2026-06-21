"""Python SDK and CLI for switching remembered Steam accounts."""

from .manager import SteamAccount, SteamLoginManager
from .paths import SteamPaths
from .sdk import SteamLoginSDK
from .vdf import VdfParseError, parse_vdf, write_vdf

__version__ = "0.1.0"

__all__ = [
    "SteamAccount",
    "SteamLoginManager",
    "SteamLoginSDK",
    "SteamPaths",
    "VdfParseError",
    "__version__",
    "parse_vdf",
    "write_vdf",
]
