#!/usr/bin/env python3
"""
Antigravity Account Switcher CLI
Command-line interface for managing and switching Google accounts in Antigravity Desktop App.
"""

import sys
import os
import argparse
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from switcher_engine import SwitcherEngine, normalize_email

def format_time_remaining(seconds: int) -> str:
    if seconds <= 0:
        return "0s"
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    if h > 0:
        return f"{h}h {m}m"
    if m > 0:
        return f"{m}m {s}s"
    return f"{s}s"

def cmd_status(args):
    engine = SwitcherEngine()
    status = engine.get_status()
    active_email = status.get("active_email", "None")

    print("\n" + "=" * 65)
    print("   ANTIGRAVITY DESKTOP - GOOGLE ACCOUNT SWITCHER")
    print("=" * 65)
    print(f" Active Account: {active_email}")
    print(f" Auto-Rotator:  {'ENABLED (running)' if status.get('rotator_active') else 'DISABLED'}")
    print(f" Antigravity:   {'Detected' if status.get('antigravity_installed') else 'Not Found'}")
    
    procs = status.get("processes", {})
    ag_pids = procs.get("antigravity", [])
    ls_pids = procs.get("language_server", [])
    print(f" Processes:     Antigravity.exe (PIDs: {ag_pids or 'none'}), language_server.exe (PIDs: {ls_pids or 'none'})")
    print("-" * 65)
    
    accounts = status.get("accounts", [])
    if not accounts:
        print(" [!] No account profiles saved yet.")
        print("     Run 'python cli.py capture <alias>' to save current Antigravity account.")
    else:
        print(f" {'':2} {'ALIAS':<16} {'EMAIL':<30} {'STATUS':<12}")
        print("-" * 65)
        for acc in accounts:
            marker = "*" if acc.get("is_active") else " "
            alias = acc.get("alias", "")[:15]
            email = acc.get("email", "")[:29]
            st = acc.get("status", "").upper()
            if acc.get("status") == "cooldown":
                rem = format_time_remaining(acc.get("cooldown_seconds_remaining", 0))
                st = f"COOLDOWN ({rem})"
            print(f" {marker} {alias:<16} {email:<30} {st:<12}")
    print("=" * 65 + "\n")

def cmd_capture(args):
    engine = SwitcherEngine()
    alias = args.alias or None
    try:
        res = engine.capture_current_session(alias=alias)
        print(f"\n[OK] Successfully captured active session:")
        print(f"     Email: {res['email']}")
        print(f"     Alias: {res['alias']}")
        print(f"     ID:    {res['id']}\n")
    except Exception as e:
        print(f"\n[ERROR] Capture failed: {e}\n", file=sys.stderr)
        sys.exit(1)

def cmd_switch(args):
    engine = SwitcherEngine()
    target = args.target
    mode = args.mode or "hot"
    try:
        res = engine.switch_account(target, mode=mode)
        print(f"\n[OK] Switched Antigravity account:")
        print(f"     Target: {res['email']} ({res.get('alias')})")
        print(f"     Mode:   {mode.upper()} ({'Language server restarted' if mode == 'hot' else 'Antigravity desktop relaunched'})")
        print(f"     Status: Ready for use in Antigravity Desktop App!\n")
    except Exception as e:
        print(f"\n[ERROR] Switch failed: {e}\n", file=sys.stderr)
        sys.exit(1)

def cmd_add(args):
    engine = SwitcherEngine()
    try:
        res = engine.add_account_from_tokens(
            email=args.email,
            refresh_token=args.refresh_token,
            access_token=args.access_token or "",
            alias=args.alias or None
        )
        print(f"\n[OK] Added account successfully:")
        print(f"     Email: {res['email']}")
        print(f"     Alias: {res['alias']}\n")
    except Exception as e:
        print(f"\n[ERROR] Add failed: {e}\n", file=sys.stderr)
        sys.exit(1)

def cmd_delete(args):
    engine = SwitcherEngine()
    if engine.store.delete_account(args.target):
        print(f"\n[OK] Deleted account '{args.target}' from switcher storage.\n")
    else:
        print(f"\n[ERROR] Account '{args.target}' not found.\n", file=sys.stderr)
        sys.exit(1)

def cmd_cooldown(args):
    engine = SwitcherEngine()
    if args.clear:
        engine.store.clear_cooldown(args.target)
        print(f"\n[OK] Cooldown cleared for '{args.target}'. Account is ready.\n")
    else:
        secs = args.seconds or 5 * 3600
        engine.store.set_cooldown(args.target, secs)
        print(f"\n[OK] Set cooldown for '{args.target}' for {format_time_remaining(secs)}.\n")

def cmd_rotate(args):
    engine = SwitcherEngine()
    reason = args.reason or "Manual CLI trigger"
    res = engine.auto_rotate_next(reason=reason)
    if res:
        print(f"\n[OK] Auto-rotated to: {res['email']} ({res.get('alias')})\n")
    else:
        print(f"\n[ERROR] Auto-rotation failed. No alternative accounts ready in pool.\n", file=sys.stderr)
        sys.exit(1)

def cmd_auto(args):
    engine = SwitcherEngine()
    interval = args.interval or 15
    print(f"\n[*] Starting Antigravity Auto-Rotator Daemon (interval: {interval}s)...")
    print("    Monitoring language server logs and app storage for rate limits (429/RESOURCE_EXHAUSTED).")
    print("    Press Ctrl+C to stop.\n")
    engine.start_auto_rotator_daemon(poll_interval_seconds=interval)
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[*] Stopping Auto-Rotator Daemon...")
        engine.stop_auto_rotator_daemon()
        print("[OK] Stopped cleanly.\n")

def cmd_gui(args):
    from web_server import start_gui_server
    start_gui_server(port=args.port or 52888, open_browser=not args.no_browser)

def cmd_show_client(args):
    from switcher_engine import GOOGLE_OAUTH_CLIENT_ID, GOOGLE_OAUTH_CLIENT_SECRET
    print("\n=== Antigravity Google OAuth Client Credentials ===")
    print(f"Client ID:     {GOOGLE_OAUTH_CLIENT_ID}")
    print(f"Client Secret: {GOOGLE_OAUTH_CLIENT_SECRET}")
    print(f"Scopes:        https://www.googleapis.com/auth/cloud-platform openid email profile\n")

def main():
    parser = argparse.ArgumentParser(description="Antigravity Desktop App Google Account Switcher")
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")

    # status
    p_status = subparsers.add_parser("status", help="Show active account and profiles list")
    p_status.set_defaults(func=cmd_status)

    # list
    p_list = subparsers.add_parser("list", help="List all accounts")
    p_list.set_defaults(func=cmd_status)

    # capture
    p_cap = subparsers.add_parser("capture", help="Capture current Antigravity session into profile")
    p_cap.add_argument("alias", nargs="?", help="Friendly alias (e.g. Work, Personal)")
    p_cap.set_defaults(func=cmd_capture)

    # switch
    p_sw = subparsers.add_parser("switch", help="Switch active Antigravity account")
    p_sw.add_argument("target", help="Account email, alias, or ID")
    p_sw.add_argument("--mode", choices=["hot", "restart"], default="hot", help="hot: restart language server (keep window); restart: full desktop app restart")
    p_sw.set_defaults(func=cmd_switch)

    # add
    p_add = subparsers.add_parser("add", help="Add account from OAuth tokens")
    p_add.add_argument("--email", required=True, help="Google account email")
    p_add.add_argument("--refresh-token", required=True, help="Google OAuth refresh token")
    p_add.add_argument("--access-token", default="", help="Optional access token")
    p_add.add_argument("--alias", default=None, help="Friendly alias")
    p_add.set_defaults(func=cmd_add)

    # delete
    p_del = subparsers.add_parser("delete", help="Delete saved account profile")
    p_del.add_argument("target", help="Account email, alias, or ID")
    p_del.set_defaults(func=cmd_delete)

    # cooldown
    p_cd = subparsers.add_parser("cooldown", help="Manage account cooldown (rate limit state)")
    p_cd.add_argument("target", help="Account email or alias")
    p_cd.add_argument("--clear", action="store_true", help="Clear cooldown early")
    p_cd.add_argument("--seconds", type=int, default=18000, help="Cooldown duration in seconds (default: 18000 = 5h)")
    p_cd.set_defaults(func=cmd_cooldown)

    # rotate
    p_rot = subparsers.add_parser("rotate", help="Trigger rate limit auto-rotation to next available account")
    p_rot.add_argument("--reason", default="Manual trigger", help="Reason for rotation")
    p_rot.set_defaults(func=cmd_rotate)

    # auto
    p_auto = subparsers.add_parser("auto", help="Run background rate-limit auto-switcher daemon")
    p_auto.add_argument("--interval", type=int, default=15, help="Check interval in seconds")
    p_auto.set_defaults(func=cmd_auto)

    # gui
    p_gui = subparsers.add_parser("gui", help="Launch the Solid Glass Web GUI")
    p_gui.add_argument("--port", type=int, default=52888, help="Port to run GUI server on")
    p_gui.add_argument("--no-browser", action="store_true", help="Don't open browser automatically")
    p_gui.set_defaults(func=cmd_gui)

    # show-client
    p_client = subparsers.add_parser("show-client", help="Display Antigravity Google OAuth Client ID and Secret")
    p_client.set_defaults(func=cmd_show_client)

    args = parser.parse_args()
    if not args.command:
        cmd_status(args)
    else:
        args.func(args)

if __name__ == "__main__":
    main()
