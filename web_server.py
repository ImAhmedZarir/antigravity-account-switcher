#!/usr/bin/env python3
"""
Antigravity Account Switcher - Web Server & REST API
Zero-bloat local web controller built entirely with Python standard library (http.server).
Serves the Solid Glass Pitch Black OLED interface and provides REST API.
"""

import sys
import os
import json
import urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler
import webbrowser
import threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from switcher_engine import SwitcherEngine, normalize_email, GOOGLE_OAUTH_CLIENT_ID, GOOGLE_OAUTH_CLIENT_SECRET

ENGINE = SwitcherEngine()

def get_resource_path(relative_path: str) -> str:
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)

STATIC_DIR = get_resource_path("static")


class SwitcherApiHandler(BaseHTTPRequestHandler):
    server_version = "AntigravitySwitcherServer/1.0"

    def _send_json(self, data: dict, status_code: int = 200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.end_headers()
        self.wfile.write(body)

    def _serve_file(self, filepath: str, content_type: str):
        if not os.path.exists(filepath):
            self.send_error(404, "File Not Found")
            return
        with open(filepath, "rb") as f:
            content = f.read()
        self.send_response(200)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(content)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path in ("/", "/index.html"):
            self._serve_file(os.path.join(STATIC_DIR, "index.html"), "text/html")
        elif path == "/style.css":
            self._serve_file(os.path.join(STATIC_DIR, "style.css"), "text/css")
        elif path == "/app.js":
            self._serve_file(os.path.join(STATIC_DIR, "app.js"), "application/javascript")
        elif path in ("/favicon.ico", "/app_icon.ico"):
            self._serve_file(os.path.join(STATIC_DIR, "favicon.ico"), "image/x-icon")
        elif path.startswith("/icon-") and path.endswith(".png"):
            fname = os.path.basename(path)
            self._serve_file(os.path.join(STATIC_DIR, fname), "image/png")
        elif path == "/apple-touch-icon.png":
            self._serve_file(os.path.join(STATIC_DIR, "apple-touch-icon.png"), "image/png")
        elif path == "/manifest.json":
            self._serve_file(os.path.join(STATIC_DIR, "manifest.json"), "application/manifest+json")
        elif path == "/api/status":
            status = ENGINE.get_status()
            status["history"] = ENGINE.store.get_history(limit=30)
            self._send_json({"success": True, "data": status})
        elif path == "/api/logs":
            logs = ENGINE.store.get_history(limit=50)
            self._send_json({"success": True, "logs": logs})
        elif path == "/api/oauth-config":
            self._send_json({
                "success": True,
                "client_id": GOOGLE_OAUTH_CLIENT_ID,
                "client_secret": GOOGLE_OAUTH_CLIENT_SECRET,
                "scopes": "https://www.googleapis.com/auth/cloud-platform openid email profile"
            })
        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        content_length = int(self.headers.get("Content-Length", 0))
        post_data = {}
        if content_length > 0:
            try:
                raw_body = self.rfile.read(content_length).decode("utf-8")
                post_data = json.loads(raw_body)
            except Exception:
                post_data = {}

        try:
            if path == "/api/switch":
                target = post_data.get("target")
                mode = post_data.get("mode", "hot")
                if not target:
                    return self._send_json({"success": False, "error": "Target account required"}, 400)
                res = ENGINE.switch_account(target, mode=mode)
                self._send_json({"success": True, "data": res})

            elif path == "/api/capture":
                alias = post_data.get("alias") or None
                res = ENGINE.capture_current_session(alias=alias)
                self._send_json({"success": True, "data": res})

            elif path == "/api/add":
                email = post_data.get("email")
                refresh_token = post_data.get("refresh_token")
                access_token = post_data.get("access_token", "")
                alias = post_data.get("alias") or None
                if not email or not refresh_token:
                    return self._send_json({"success": False, "error": "Email and refresh_token are required"}, 400)
                res = ENGINE.add_account_from_tokens(email, refresh_token, access_token=access_token, alias=alias)
                self._send_json({"success": True, "data": res})

            elif path == "/api/delete":
                target = post_data.get("target")
                if not target:
                    return self._send_json({"success": False, "error": "Target account required"}, 400)
                deleted = ENGINE.store.delete_account(target)
                self._send_json({"success": deleted})

            elif path == "/api/cooldown":
                target = post_data.get("target")
                clear = post_data.get("clear", False)
                if not target:
                    return self._send_json({"success": False, "error": "Target account required"}, 400)
                if clear:
                    ENGINE.store.clear_cooldown(target)
                else:
                    duration = int(post_data.get("seconds", 5 * 3600))
                    ENGINE.store.set_cooldown(target, duration)
                self._send_json({"success": True})

            elif path == "/api/rotate":
                reason = post_data.get("reason", "Manual trigger via Web UI")
                res = ENGINE.auto_rotate_next(reason=reason)
                if res:
                    self._send_json({"success": True, "data": res})
                else:
                    self._send_json({"success": False, "error": "No alternative accounts available in pool."}, 400)

            elif path == "/api/auto/toggle":
                enable = post_data.get("enable")
                interval = int(post_data.get("interval", 15))
                if enable:
                    ENGINE.start_auto_rotator_daemon(poll_interval_seconds=interval)
                else:
                    ENGINE.stop_auto_rotator_daemon()
                self._send_json({"success": True, "rotator_active": ENGINE.rotator_running})

            else:
                self.send_error(404, "Unknown API Endpoint")

        except Exception as e:
            self._send_json({"success": False, "error": str(e)}, 500)

    def log_message(self, format, *args):
        # Clean logging: suppress noisy polling logs
        return


def start_gui_server(port: int = 52888, open_browser: bool = True):
    server = None
    actual_port = port
    for p in range(port, port + 10):
        try:
            server = HTTPServer(("127.0.0.1", p), SwitcherApiHandler)
            actual_port = p
            break
        except OSError:
            continue

    if not server:
        print(f"[ERROR] Could not bind to any port in range {port}-{port+10}", file=sys.stderr)
        sys.exit(1)

    url = f"http://127.0.0.1:{actual_port}"
    print(f"\n=======================================================")
    print(f"  ANTIGRAVITY ACCOUNT SWITCHER - SOLID GLASS GUI")
    print(f"  URL: {url}")
    print(f"=======================================================\n")

    if open_browser:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.server_close()


if __name__ == "__main__":
    start_gui_server(port=52888, open_browser=True)
