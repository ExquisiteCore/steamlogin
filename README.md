# steamlogin

Standalone Python helper for switching remembered Steam accounts on Windows.

It mirrors the SteamTools account-switching path:

1. stop Steam and CS2 processes
2. update `HKCU\SOFTWARE\Valve\Steam`
3. update `<SteamDir>\config\loginusers.vdf`
4. disable `AlwaysShowUserChooser` in `<SteamDir>\config\config.vdf`
5. start Steam again

This project does not collect passwords and does not implement SteamGuard, 2FA, or token confirmation features. New-account login clears auto-login and launches the official Steam login UI.

## Usage

```powershell
uv run steamlogin list
uv run steamlogin current
uv run steamlogin switch <account_name>
uv run steamlogin login-new
uv run steamlogin stop
uv run steamlogin start
```

## SDK Usage

```python
from steamlogin import SteamLoginSDK

sdk = SteamLoginSDK.from_system()

for account in sdk.accounts():
    marker = "*" if account.most_recent else " "
    print(marker, account.account_name, account.persona_name)

sdk.switch("your_account_name")
```

For explicit paths:

```python
from steamlogin import SteamLoginSDK

sdk = SteamLoginSDK.for_paths(r"D:\Steam")
sdk.login_new()
```

Public API:

- `SteamLoginSDK.from_system()`
- `SteamLoginSDK.for_paths(steam_dir, steam_exe=None, registry=None, process=None)`
- `sdk.accounts()`
- `sdk.current()`
- `sdk.switch(account_name)`
- `sdk.login_new()`
- `sdk.start()`
- `sdk.stop()`

Install from a built wheel:

```powershell
uv pip install dist\steamlogin-0.1.0-py3-none-any.whl
```

## Development

```powershell
uv run pytest
```
