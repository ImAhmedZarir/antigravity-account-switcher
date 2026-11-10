# Antigravity Account Switcher

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Platform: Windows](https://img.shields.io/badge/Platform-Windows%2010%20%7C%2011-0078D6.svg)](https://microsoft.com/windows)
[![Python: 3.8+](https://img.shields.io/badge/Python-3.8%2B-3776AB.svg)](https://python.org)
[![Subsystem: GUI](https://img.shields.io/badge/Subsystem-Windows%20GUI-brightgreen.svg)]()
[![Aesthetic: Pitch Black OLED](https://img.shields.io/badge/UI-Pitch%20Black%20OLED-000000.svg)]()

> A standalone desktop application and automated quota rotator engineered specifically for the **Google Antigravity Desktop App (`Antigravity.exe` / Antigravity 2.0)**.
> Seamlessly switch between multiple Google accounts, manage OAuth tokens, and automatically bypass HTTP 429 model rate limits without manual browser re-login.

---

## Overview

When developing with Google Antigravity, hitting model quota ceilings and hourly rate limits (HTTP 429) disrupts development flow. Changing accounts manually requires signing out, opening a web browser, undergoing OAuth authorization, and restarting the IDE.

**Antigravity Account Switcher** solves this by maintaining a local pool of authenticated Google accounts and interfacing directly with Windows OS credential layers:
* Seamlessly swaps tokens across `%USERPROFILE%\.gemini\jetski-standalone-oauth-token` and Windows Credential Manager (`gemini:antigravity`).
* Restarts or hot-reloads Antigravity with zero command prompt popups via in-memory Win32 APIs.
* Includes an intelligent background **Auto-Rotator Daemon** that monitors quota depletion and rotates to standby accounts automatically.
* Ships as both a standalone, single-file Windows executable (`AntigravityAccountSwitcher.exe`) and an accessible local web controller.

---

## Key Capabilities

* **Direct OS & Credential Synchronization:** Interfaces natively with Windows Credential Manager (`Advapi32.dll`), local session storage, and `%APPDATA%\Antigravity\app_storage.json`.
* **Zero Console Flashing:** Employs native `kernel32.dll` Toolhelp32 process snapshots (`CreateToolhelp32Snapshot`, `Process32First`, `OpenProcess`, `TerminateProcess`) instead of `tasklist` or shell subprocesses.
* **Intelligent Auto-Rotator Daemon:** Automatically detects quota depletion, applies rolling 5-hour cooldown timers, and swaps to the next standby account.
* **Integrated Token Manual:** In-app guide with 1-click session capture, pre-filled OAuth 2.0 Playground client credentials, and Google Cloud CLI instructions.
* **Pitch Black OLED & Solid Glass UI:** High-contrast `#000000` aesthetic with tactile smoky glass panels, specular edge highlights, and hardware-accelerated Chromium window mode.
* **100% Offline & Private:** Zero external telemetry, zero third-party cloud servers. All credentials remain encrypted on your local machine.

---

## Architectural Workflow

```
+-------------------------------------------------------------------------+
|                       Antigravity Account Switcher                      |
|                                                                         |
|  [Desktop App Mode]              [Web Dashboard]          [CLI Tool]   |
|  chrome.exe --app                http://127.0.0.1:52888    cli.py       |
+------------------------------------+---------------------+--------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                          Switcher Engine (Core)                         |
|                                                                         |
|  - In-Memory REST API Server (Python standard library http.server)      |
|  - Win32 Toolhelp32 Process Supervisor (Kernel32.dll ctypes)            |
|  - Token Refresh & Validation Engine (Google OAuth2 API)                |
|  - Rate-Limit Daemon & Cooldown Scheduler                               |
+--------------------+--------------------+-------------------------------+
                     |                    |
         +-----------+                    +-----------+
         v                                            v
+--------------------------------+   +------------------------------------+
|   Windows Credential Manager   |   |          Local Filesystem          |
|   Advapi32.dll CredRead/Write  |   |  - %USERPROFILE%\.gemini\          |
|   Target: "gemini:antigravity" |   |    jetski-standalone-oauth-token   |
+--------------------------------+   |  - %APPDATA%\Antigravity\          |
                                     |    app_storage.json                |
                                     |  - Local accounts database         |
                                     +------------------------------------+
```

---

## Quick Start

### 1. Standalone Windows Desktop App (.exe)

No installation or Python environment required:

1. Download or locate `AntigravityAccountSwitcher.exe` in the project root or release package.
2. Double-click `AntigravityAccountSwitcher.exe` (or run `run_desktop.bat`).
3. The application opens in a dedicated native borderless window with hardware-accelerated rendering and custom app icons.

### 2. Local Web Dashboard

If you prefer operating from your standard browser:
```bash
python web_server.py --port 52888
```
Navigate to: `http://127.0.0.1:52888`

### 3. Command Line Interface (CLI)

Ideal for developer terminal workflows and scripts:
```bash
# List all configured accounts and their cooldown statuses
python cli.py list

# Switch to a target account and restart Antigravity
python cli.py switch developer@gmail.com --mode restart

# Check active Antigravity session and running PID
python cli.py status

# Trigger an immediate rotation to the next available account
python cli.py rotate
```

---

## How to Obtain Google OAuth Refresh Tokens

The application features an interactive in-app guide accessible via the **Token Guide** button. Three distinct workflows are supported:

### Method 1: 1-Click Active Session Capture (Recommended)

1. Open the **Antigravity Desktop App** (`Antigravity.exe`) and log in with your Google account.
2. Open **Antigravity Account Switcher** and click **Capture Active**.
3. Provide an optional alias (e.g., *Personal*, *Work Secondary*, *Quota Backup*).
4. Click **Save Profile**. The switcher captures the active session, OAuth token, email, and avatar for 1-click switching anytime without browser re-authentications.

### Method 2: Google OAuth 2.0 Playground

1. Navigate to the [Google OAuth 2.0 Playground](https://developers.google.com/oauthplayground).
2. Click the **Configuration Gear** in the top-right corner.
3. Check the box **Use your own OAuth credentials**.
4. Copy Antigravity's OAuth Client ID and Secret directly from the in-app **Token Guide** modal (where they are dynamically populated with 1-click copy buttons), or display them in your terminal via:
   ```bash
   python cli.py show-client
   ```
5. Enter the Client ID and Secret into the Playground configuration.
6. In **Step 1 Select & authorize APIs**, scroll to *Input your own scopes* and enter:
   ```
   https://www.googleapis.com/auth/cloud-platform openid email profile
   ```
7. Click **Authorize APIs** and complete Google sign-in.
8. In **Step 2**, click **Exchange authorization code for tokens**.
9. Copy the generated `refresh_token` (begins with `1//...`) and paste it into the **Add Account** modal.

### Method 3: Google Cloud CLI (`gcloud`)

For developers with the Google Cloud SDK configured:
```bash
gcloud auth application-default login --scopes=https://www.googleapis.com/auth/cloud-platform,openid,email,profile
```
Extract the generated `refresh_token` from:
```
%APPDATA%\gcloud\application_default_credentials.json
```

---

## REST API Specification

The local HTTP server exposes a JSON REST API on port `52888`:

| Endpoint | Method | Parameters | Description |
|---|---|---|---|
| `/api/status` | `GET` | None | Returns active account, process PIDs, accounts pool, and rotator state |
| `/api/switch` | `POST` | `{"target": "...", "mode": "restart"}` | Switches active token and relaunches Antigravity |
| `/api/rotate` | `POST` | `{"reason": "..."}` | Automatically rotates to the next available account not in cooldown |
| `/api/capture` | `POST` | `{"alias": "..."}` | Captures the currently authenticated Antigravity desktop session |
| `/api/add` | `POST` | `{"email": "...", "refresh_token": "...", "alias": "..."}` | Adds a new account profile with offline refresh token |
| `/api/delete` | `POST` | `{"target": "..."}` | Removes an account profile from the local switcher pool |
| `/api/cooldown` | `POST` | `{"target": "...", "clear": true}` | Resets the cooldown clock for an account back to Standby Ready |
| `/api/auto/toggle` | `POST` | `{"enable": true, "interval": 15}` | Starts or stops the background rate-limit watcher daemon |

---

## Building from Source

To compile the standalone Windows executable with embedded custom icons:

1. Clone the repository:
   ```bash
   git clone https://github.com/ImAhmedZarir/antigravity-account-switcher.git
   cd antigravity-account-switcher
   ```

2. Install build requirements:
   ```bash
   pip install pyinstaller pillow
   ```

3. Generate high-resolution icon mipmaps:
   ```bash
   python generate_assets.py
   ```

4. Compile the single-file executable:
   ```bash
   python build_exe.py
   ```
   The binary is generated at `dist/AntigravityAccountSwitcher.exe` with GUI Subsystem 2 (zero console popups).

---

## Frequently Asked Questions (FAQ)

#### Where does Antigravity store its authentication tokens?
On Windows, Antigravity (`Antigravity 2.0` / internal `jetski`) maintains credentials in two locations:
1. Windows Credential Manager under the target name `gemini:antigravity`.
2. A JSON token store located at `%USERPROFILE%\.gemini\jetski-standalone-oauth-token`.

Antigravity Account Switcher updates both targets atomically before triggering a detached process restart.

#### How does the Auto-Rotator Daemon detect rate limits?
The daemon monitors Antigravity's active language server supervisor logs and API responses. When an HTTP 429 quota exhaustion or rolling limit block is encountered, the exhausted account is flagged with a 5-hour cooldown timer and Antigravity is immediately restarted with the next eligible standby profile.

#### Does this tool require internet access to operate?
Only to exchange OAuth tokens with `https://oauth2.googleapis.com/token`. All account lists, metadata, and process controllers run strictly offline on `127.0.0.1`.

---

## Security & Privacy

* **Local Token Storage:** All tokens remain exclusively on your device in `%USERPROFILE%\.gemini` and Windows Credential Manager.
* **No Telemetry:** No user analytics, account addresses, or telemetry data are collected or transmitted.
* **Safe Repository Standard:** The `.gitignore` file strictly prohibits staging or committing `accounts.json`, session files, cache directories, or environment configurations.

---

## Author & Credits

* **Lead Developer:** [Ahmed Ishtiaque Zarir](https://ahmedishtiaquezarir.pro.bd/)
* **Portfolio / Contact:** [https://ahmedishtiaquezarir.pro.bd/](https://ahmedishtiaquezarir.pro.bd/)
* **Project Repository:** [https://github.com/ImAhmedZarir/antigravity-account-switcher](https://github.com/ImAhmedZarir/antigravity-account-switcher)

---

## License

This project is licensed under the [MIT License](LICENSE) - Copyright (c) 2026 Ahmed Ishtiaque Zarir.
