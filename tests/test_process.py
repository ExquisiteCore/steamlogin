from pathlib import Path

from steamlogin.paths import SteamPaths
from steamlogin.process import SteamProcess


def test_stop_on_windows_kills_steam_and_cs2(monkeypatch, tmp_path):
    calls = []

    def fake_run(args, **kwargs):
        calls.append(args)

    monkeypatch.setattr("steamlogin.process.sys.platform", "win32")
    monkeypatch.setattr("steamlogin.process.subprocess.run", fake_run)

    paths = SteamPaths(steam_dir=tmp_path, steam_exe=Path(tmp_path / "steam.exe"))

    SteamProcess(paths).stop()

    killed_images = [call[2] for call in calls]
    assert "steam.exe" in killed_images
    assert "steamservice.exe" in killed_images
    assert "steamwebhelper.exe" in killed_images
    assert "GameOverlayUI.exe" in killed_images
    assert "cs2.exe" in killed_images
