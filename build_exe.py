#!/usr/bin/env python3
"""
Build script to compile AntigravityAccountSwitcher into a single standalone Windows .exe.
Zero-console popups, native Chromium App mode, Solid Glass Pitch Black OLED interface.
"""

import sys
import os
import subprocess
import shutil

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
DIST_DIR = os.path.join(BASE_DIR, "dist")
BUILD_DIR = os.path.join(BASE_DIR, "build")


def build_exe():
    print("=== Building AntigravityAccountSwitcher Standalone Windows Executable ===")

    # Verify static directory exists
    if not os.path.exists(STATIC_DIR):
        print(f"[ERROR] Static assets directory not found at {STATIC_DIR}", file=sys.stderr)
        sys.exit(1)

    ico_path = os.path.join(STATIC_DIR, "app_icon.ico")

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--windowed",  # IMAGE_SUBSYSTEM_WINDOWS_GUI (no console window)
        "--name",
        "AntigravityAccountSwitcher",
        f"--icon={ico_path}",
        "--add-data",
        f"{STATIC_DIR};static",
        os.path.join(BASE_DIR, "desktop_app.py"),
    ]

    print("Running command:", " ".join(cmd))
    result = subprocess.run(cmd, cwd=BASE_DIR)

    if result.returncode != 0:
        print("[ERROR] PyInstaller compilation failed!", file=sys.stderr)
        sys.exit(result.returncode)

    exe_dist_path = os.path.join(DIST_DIR, "AntigravityAccountSwitcher.exe")
    exe_root_path = os.path.join(BASE_DIR, "AntigravityAccountSwitcher.exe")

    if os.path.exists(exe_dist_path):
        # Also copy to root folder for convenience
        try:
            shutil.copy2(exe_dist_path, exe_root_path)
            print(f"[COPY] Copied executable to root: {exe_root_path}")
        except Exception as e:
            print(f"[WARNING] Could not copy to root: {e}")

        size_mb = os.path.getsize(exe_dist_path) / (1024 * 1024)
        print(f"\n[SUCCESS] Standalone Executable created successfully!")
        print(f"          Dist Path: {exe_dist_path}")
        print(f"          Root Path: {exe_root_path}")
        print(f"          Size:      {size_mb:.2f} MB\n")
    else:
        print("[ERROR] Compiled .exe not found in dist!", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    build_exe()
