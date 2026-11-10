#!/usr/bin/env python3
"""
Antigravity Desktop App - Native Account Switcher Window
Runs as a standalone desktop application window in native Chromium App Mode.
Bundles the Pitch Black OLED + Solid Glass user interface with direct OS switching.
100% silent Win32 process execution (ZERO flashing console windows).
"""

import sys
import os
import threading
import time
import socket
import shutil
import subprocess
import webbrowser
from http.server import HTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from web_server import SwitcherApiHandler, get_resource_path
from switcher_engine import SwitcherEngine


def find_free_port() -> int:
    """Gets an available ephemeral port from the OS kernel."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(("127.0.0.1", 0))
            return s.getsockname()[1]
    except Exception:
        return 52888


def find_chromium_browser() -> str:
    """Finds installed Google Chrome, Edge, or Brave executable."""
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Edge\Application\msedge.exe"),
        r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\BraveSoftware\Brave-Browser\Application\brave.exe"),
    ]
    for c in candidates:
        if os.path.exists(c):
            return c

    for name in ["chrome.exe", "msedge.exe", "brave.exe"]:
        p = shutil.which(name)
        if p and os.path.exists(p):
            return p

    return ""


def main():
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Antigravity.AccountSwitcher.Desktop.2.0")
        except Exception:
            pass

    port = find_free_port()
    server = HTTPServer(("127.0.0.1", port), SwitcherApiHandler)

    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()

    time.sleep(0.3)
    app_url = f"http://127.0.0.1:{port}"

    browser_bin = find_chromium_browser()

    if browser_bin:
        # Launch dedicated Chromium App Window (borderless, no address bar, no tabs, native taskbar entry)
        profile_dir = os.path.join(os.path.expanduser("~"), ".gemini", "antigravity", "switcher", "desktop_profile")
        os.makedirs(profile_dir, exist_ok=True)

        # Clear stale favicon cache so new logo takes effect immediately
        for stale in ["Favicons", "Favicons-journal"]:
            stale_path = os.path.join(profile_dir, "Default", stale)
            if os.path.exists(stale_path):
                try:
                    os.remove(stale_path)
                except Exception:
                    pass

        cmd = [
            browser_bin,
            f"--app={app_url}",
            "--window-size=1160,820",
            f"--user-data-dir={profile_dir}",
            "--force-dark-mode",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-extensions",
            "--app-auto-launched",
        ]

        CREATE_NO_WINDOW = 0x08000000
        proc = subprocess.Popen(
            cmd,
            creationflags=CREATE_NO_WINDOW,
            close_fds=True,
        )

        try:
            # Wait for browser window to close
            proc.wait()
        except KeyboardInterrupt:
            pass
        finally:
            server.shutdown()
            server.server_close()
    else:
        # Fallback to system default modern browser (never IE11 / MSHTML)
        webbrowser.open(app_url)
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    main()
