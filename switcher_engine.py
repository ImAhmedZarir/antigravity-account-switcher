"""
Antigravity Desktop App Account Switcher Engine
Cross-platform, defensive, zero-bloat Google account switcher for Antigravity Desktop App.
Interacts with Windows Credential Manager (gemini:antigravity), ~/.gemini/jetski-standalone-oauth-token,
AppData/Roaming/Antigravity/app_storage.json, and Google OAuth 2.0 endpoints.
Uses 100% native Win32 APIs for process management to eliminate ALL flashing console windows.
"""

import os
import sys
import json
import time
import ctypes
import hashlib
import urllib.request
import urllib.parse
import urllib.error
import subprocess
import threading
from typing import Dict, Any, List, Optional, Tuple

# Win32 Constants & Types
if sys.platform == "win32":
    from ctypes import wintypes

    class CREDENTIAL_ATTRIBUTE(ctypes.Structure):
        _fields_ = [
            ("Keyword", wintypes.LPWSTR),
            ("Flags", wintypes.DWORD),
            ("ValueSize", wintypes.DWORD),
            ("Value", ctypes.POINTER(ctypes.c_byte)),
        ]

    class CREDENTIAL(ctypes.Structure):
        _fields_ = [
            ("Flags", wintypes.DWORD),
            ("Type", wintypes.DWORD),
            ("TargetName", wintypes.LPWSTR),
            ("Comment", wintypes.LPWSTR),
            ("LastWritten", wintypes.FILETIME),
            ("CredentialBlobSize", wintypes.DWORD),
            ("CredentialBlob", ctypes.POINTER(ctypes.c_byte)),
            ("Persist", wintypes.DWORD),
            ("AttributeCount", wintypes.DWORD),
            ("Attributes", ctypes.POINTER(CREDENTIAL_ATTRIBUTE)),
            ("TargetAlias", wintypes.LPWSTR),
            ("UserName", wintypes.LPWSTR),
        ]

    PCREDENTIAL = ctypes.POINTER(CREDENTIAL)
    advapi32 = ctypes.windll.advapi32

    CredReadW = advapi32.CredReadW
    CredReadW.restype = wintypes.BOOL
    CredReadW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.POINTER(PCREDENTIAL)]

    CredWriteW = advapi32.CredWriteW
    CredWriteW.restype = wintypes.BOOL
    CredWriteW.argtypes = [ctypes.POINTER(CREDENTIAL), wintypes.DWORD]

    CredDeleteW = advapi32.CredDeleteW
    CredDeleteW.restype = wintypes.BOOL
    CredDeleteW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD]

    CredFree = advapi32.CredFree
    CredFree.restype = None
    CredFree.argtypes = [ctypes.c_void_p]

    # Native Toolhelp32 process snapshot (100% silent, no subprocess/cmd flashing)
    TH32CS_SNAPPROCESS = 0x00000002
    PROCESS_TERMINATE = 0x0001

    class PROCESSENTRY32(ctypes.Structure):
        _fields_ = [
            ("dwSize", wintypes.DWORD),
            ("cntUsage", wintypes.DWORD),
            ("th32ProcessID", wintypes.DWORD),
            ("th32DefaultHeapID", ctypes.POINTER(wintypes.ULONG)),
            ("th32ModuleID", wintypes.DWORD),
            ("cntThreads", wintypes.DWORD),
            ("th32ParentProcessID", wintypes.DWORD),
            ("pcPriClassBase", wintypes.LONG),
            ("dwFlags", wintypes.DWORD),
            ("szExeFile", ctypes.c_char * 260),
        ]

    kernel32 = ctypes.windll.kernel32
    CreateToolhelp32Snapshot = kernel32.CreateToolhelp32Snapshot
    CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]

    Process32First = kernel32.Process32First
    Process32First.argtypes = [wintypes.HANDLE, ctypes.POINTER(PROCESSENTRY32)]
    Process32First.restype = wintypes.BOOL

    Process32Next = kernel32.Process32Next
    Process32Next.argtypes = [wintypes.HANDLE, ctypes.POINTER(PROCESSENTRY32)]
    Process32Next.restype = wintypes.BOOL

    CloseHandle = kernel32.CloseHandle
    CloseHandle.argtypes = [wintypes.HANDLE]
    CloseHandle.restype = wintypes.BOOL

    OpenProcess = kernel32.OpenProcess
    OpenProcess.restype = wintypes.HANDLE
    OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]

    TerminateProcess = kernel32.TerminateProcess
    TerminateProcess.restype = wintypes.BOOL
    TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]

# Constants
# OAuth client credentials come from the user's own Google Cloud Console
# client, supplied through the environment. Never hardcode or commit them.
GOOGLE_OAUTH_CLIENT_ID = os.environ.get("GOOGLE_OAUTH_CLIENT_ID", "")
GOOGLE_OAUTH_CLIENT_SECRET = os.environ.get("GOOGLE_OAUTH_CLIENT_SECRET", "")
GOOGLE_TOKEN_ENDPOINT = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_ENDPOINT = "https://www.googleapis.com/oauth2/v3/userinfo"
TARGET_CREDENTIAL_NAME = "gemini:antigravity"

DEFAULT_COOLDOWN_SECONDS = 5 * 3600  # 5 hours standard rolling limit cooldown


def normalize_email(email: Optional[str]) -> str:
    """Safely normalizes an email string."""
    if not email or not isinstance(email, str):
        return ""
    return email.strip().lower()


class WindowsCredentialManager:
    """Direct, high-speed Win32 Advapi32 Credential Store interface."""

    @staticmethod
    def read_credential(target: str = TARGET_CREDENTIAL_NAME) -> Optional[Dict[str, Any]]:
        if sys.platform != "win32":
            return None
        try:
            pcred = PCREDENTIAL()
            if not CredReadW(target, 1, 0, ctypes.byref(pcred)):
                return None
            cred = pcred.contents
            blob_size = cred.CredentialBlobSize
            raw_blob = ctypes.string_at(cred.CredentialBlob, blob_size)
            username = str(cred.UserName) if cred.UserName else "antigravity"
            CredFree(pcred)

            try:
                data = json.loads(raw_blob.decode("utf-8"))
                return {"username": username, "data": data}
            except Exception:
                return {"username": username, "raw": raw_blob}
        except Exception as e:
            print(f"[WinCred] Error reading credential {target}: {e}", file=sys.stderr)
            return None

    @staticmethod
    def write_credential(data: Any, target: str = TARGET_CREDENTIAL_NAME, username: str = "antigravity", persist: int = 2) -> bool:
        if sys.platform != "win32":
            return False
        try:
            if isinstance(data, dict):
                blob_bytes = json.dumps(data).encode("utf-8")
            elif isinstance(data, str):
                blob_bytes = data.encode("utf-8")
            elif isinstance(data, (bytes, bytearray)):
                blob_bytes = bytes(data)
            else:
                return False

            blob_len = len(blob_bytes)
            buf = (ctypes.c_byte * blob_len)(*blob_bytes)

            cred = CREDENTIAL()
            cred.Flags = 0
            cred.Type = 1  # CRED_TYPE_GENERIC
            cred.TargetName = target
            cred.Comment = "Managed by Antigravity Account Switcher"
            cred.CredentialBlobSize = blob_len
            cred.CredentialBlob = ctypes.cast(buf, ctypes.POINTER(ctypes.c_byte))
            cred.Persist = persist  # CRED_PERSIST_LOCAL_MACHINE
            cred.AttributeCount = 0
            cred.Attributes = None
            cred.TargetAlias = None
            cred.UserName = username

            res = CredWriteW(ctypes.byref(cred), 0)
            return bool(res)
        except Exception as e:
            print(f"[WinCred] Error writing credential {target}: {e}", file=sys.stderr)
            return False


class AntigravityPathResolver:
    """Resolves all Antigravity application paths, config files, and directories."""

    @staticmethod
    def get_user_home() -> str:
        return os.path.expanduser("~")

    @staticmethod
    def get_token_file_path() -> str:
        return os.path.join(AntigravityPathResolver.get_user_home(), ".gemini", "jetski-standalone-oauth-token")

    @staticmethod
    def get_storage_dir() -> str:
        dir_path = os.path.join(AntigravityPathResolver.get_user_home(), ".gemini", "antigravity", "switcher")
        os.makedirs(dir_path, exist_ok=True)
        return dir_path

    @staticmethod
    def get_accounts_db_path() -> str:
        return os.path.join(AntigravityPathResolver.get_storage_dir(), "accounts.json")

    @staticmethod
    def get_app_storage_path() -> str:
        appdata = os.environ.get("APPDATA") or os.path.join(AntigravityPathResolver.get_user_home(), "AppData", "Roaming")
        return os.path.join(appdata, "Antigravity", "app_storage.json")

    @staticmethod
    def get_logs_dir() -> str:
        appdata = os.environ.get("APPDATA") or os.path.join(AntigravityPathResolver.get_user_home(), "AppData", "Roaming")
        return os.path.join(appdata, "Antigravity", "logs")

    @staticmethod
    def get_desktop_executable_path() -> str:
        localappdata = os.environ.get("LOCALAPPDATA") or os.path.join(AntigravityPathResolver.get_user_home(), "AppData", "Local")
        candidates = [
            os.path.join(localappdata, "Programs", "antigravity", "Antigravity.exe"),
            os.path.join(localappdata, "Programs", "Antigravity IDE", "Antigravity IDE.exe"),
            r"C:\Program Files\Antigravity\Antigravity.exe",
        ]
        for c in candidates:
            if os.path.exists(c):
                return c
        return candidates[0]


class GoogleOAuthService:
    """Handles Google OAuth token refreshes and UserInfo fetches with Antigravity credentials."""

    @staticmethod
    def refresh_access_token(refresh_token: str) -> Optional[Dict[str, Any]]:
        """Refreshes an access token using Antigravity's client ID and secret."""
        if not refresh_token:
            return None
        if not GOOGLE_OAUTH_CLIENT_ID or not GOOGLE_OAUTH_CLIENT_SECRET:
            print(
                "[OAuth] Set GOOGLE_OAUTH_CLIENT_ID and GOOGLE_OAUTH_CLIENT_SECRET "
                "from your own Google Cloud Console OAuth client to refresh tokens.",
                file=sys.stderr,
            )
            return None
        try:
            params = urllib.parse.urlencode({
                "client_id": GOOGLE_OAUTH_CLIENT_ID,
                "client_secret": GOOGLE_OAUTH_CLIENT_SECRET,
                "grant_type": "refresh_token",
                "refresh_token": refresh_token.strip(),
            }).encode("utf-8")

            req = urllib.request.Request(
                GOOGLE_TOKEN_ENDPOINT,
                data=params,
                headers={
                    "Content-Type": "application/x-www-form-urlencoded",
                    "User-Agent": "Antigravity-Account-Switcher/1.0",
                },
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data
        except Exception as e:
            print(f"[OAuth] Refresh failed: {e}", file=sys.stderr)
            return None

    @staticmethod
    def fetch_user_info(access_token: str) -> Optional[Dict[str, Any]]:
        """Fetches Google profile (email, name, picture) using an active access token."""
        if not access_token:
            return None
        try:
            req = urllib.request.Request(
                GOOGLE_USERINFO_ENDPOINT,
                headers={
                    "Authorization": f"Bearer {access_token.strip()}",
                    "User-Agent": "Antigravity-Account-Switcher/1.0",
                },
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            print(f"[OAuth] UserInfo fetch failed: {e}", file=sys.stderr)
            return None


class ProcessManager:
    """Manages Antigravity Desktop App and Language Server processes using 100% native Win32 APIs (no cmd flashing)."""

    @staticmethod
    def get_running_processes() -> Dict[str, List[int]]:
        """Returns PIDs of running Antigravity.exe and language_server.exe silently via Toolhelp32 snapshot."""
        result = {"antigravity": [], "language_server": []}
        if sys.platform != "win32":
            return result

        try:
            hSnapshot = CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
            if hSnapshot == wintypes.HANDLE(-1).value or not hSnapshot:
                return result

            pe32 = PROCESSENTRY32()
            pe32.dwSize = ctypes.sizeof(PROCESSENTRY32)

            if Process32First(hSnapshot, ctypes.byref(pe32)):
                while True:
                    exe_name = pe32.szExeFile.decode("latin1", errors="ignore").lower()
                    pid = pe32.th32ProcessID
                    if exe_name == "antigravity.exe":
                        result["antigravity"].append(pid)
                    elif exe_name == "language_server.exe":
                        result["language_server"].append(pid)

                    if not Process32Next(hSnapshot, ctypes.byref(pe32)):
                        break

            CloseHandle(hSnapshot)
        except Exception as e:
            print(f"[Process] Native scan error: {e}", file=sys.stderr)
        return result

    @staticmethod
    def restart_language_server() -> bool:
        """Kills language_server.exe silently so Antigravity's supervisor loop auto-restarts it with new tokens."""
        pids = ProcessManager.get_running_processes().get("language_server", [])
        if not pids:
            return True
        for pid in pids:
            try:
                h = OpenProcess(PROCESS_TERMINATE, False, pid)
                if h:
                    TerminateProcess(h, 0)
                    CloseHandle(h)
            except Exception as e:
                print(f"[Process] Native terminate failed for PID {pid}: {e}", file=sys.stderr)
        return True

    @staticmethod
    def restart_desktop_app() -> bool:
        """Gracefully restarts the Antigravity desktop application without any flashing console windows."""
        exe_path = AntigravityPathResolver.get_desktop_executable_path()
        if not os.path.exists(exe_path):
            return False

        # Terminate running instances natively
        procs = ProcessManager.get_running_processes()
        all_pids = procs.get("antigravity", []) + procs.get("language_server", [])
        for pid in all_pids:
            try:
                h = OpenProcess(PROCESS_TERMINATE, False, pid)
                if h:
                    TerminateProcess(h, 0)
                    CloseHandle(h)
            except Exception:
                pass

        time.sleep(0.6)

        # Launch detached Antigravity desktop executable without any command window
        try:
            CREATE_NO_WINDOW = 0x08000000
            DETACHED_PROCESS = 0x00000008
            subprocess.Popen(
                [exe_path],
                creationflags=CREATE_NO_WINDOW | DETACHED_PROCESS,
                close_fds=True,
            )
            return True
        except Exception as e:
            print(f"[Process] Failed launching Antigravity: {e}", file=sys.stderr)
            return False


class AccountStore:
    """Manages profile storage, persistence, cooldowns, and metadata."""

    def __init__(self):
        self.db_path = AntigravityPathResolver.get_accounts_db_path()
        self.lock = threading.Lock()
        self._ensure_storage()

    def _ensure_storage(self):
        with self.lock:
            if not os.path.exists(self.db_path):
                initial_data = {
                    "version": 1,
                    "active_email": "",
                    "accounts": {},
                    "history": [],
                }
                with open(self.db_path, "w", encoding="utf-8") as f:
                    json.dump(initial_data, f, indent=2)

    def _read_data(self) -> Dict[str, Any]:
        try:
            with open(self.db_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {"version": 1, "active_email": "", "accounts": {}, "history": []}

    def _write_data(self, data: Dict[str, Any]):
        temp_path = f"{self.db_path}.tmp"
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        os.replace(temp_path, self.db_path)

    def get_all_accounts(self) -> List[Dict[str, Any]]:
        """Returns list of all accounts with computed live cooldown status."""
        with self.lock:
            data = self._read_data()
            now = time.time()
            accounts = []
            active_email = normalize_email(data.get("active_email", ""))

            for acc_id, acc in data.get("accounts", {}).items():
                acc_copy = dict(acc)
                acc_email = normalize_email(acc_copy.get("email", ""))
                cooldown_until = acc_copy.get("cooldown_until", 0)

                # Check cooldown remaining
                if cooldown_until > now:
                    acc_copy["status"] = "cooldown"
                    acc_copy["cooldown_seconds_remaining"] = int(cooldown_until - now)
                else:
                    acc_copy["status"] = "active" if acc_email == active_email else "ready"
                    acc_copy["cooldown_seconds_remaining"] = 0

                acc_copy["is_active"] = (acc_email == active_email)
                accounts.append(acc_copy)

            # Sort: active first, then ready, then cooldown
            accounts.sort(key=lambda x: (not x["is_active"], x["status"] == "cooldown", -x.get("last_used_at", 0)))
            return accounts

    def get_account_by_email_or_alias(self, query: str) -> Optional[Dict[str, Any]]:
        clean_q = query.strip().lower()
        with self.lock:
            data = self._read_data()
            for acc in data.get("accounts", {}).values():
                if normalize_email(acc.get("email")) == clean_q or acc.get("alias", "").strip().lower() == clean_q or acc.get("id") == clean_q:
                    return acc
        return None

    def save_account(self, account_data: Dict[str, Any]) -> str:
        """Saves or updates an account profile."""
        with self.lock:
            data = self._read_data()
            email = normalize_email(account_data.get("email"))
            if not email:
                raise ValueError("Account must contain a valid email address.")

            acc_id = hashlib.sha256(email.encode("utf-8")).hexdigest()[:12]
            existing = data.get("accounts", {}).get(acc_id, {})

            record = {
                "id": acc_id,
                "email": email,
                "alias": account_data.get("alias") or existing.get("alias") or email.split("@")[0],
                "name": account_data.get("name") or existing.get("name") or "",
                "picture": account_data.get("picture") or existing.get("picture") or "",
                "token_data": account_data.get("token_data") or existing.get("token_data") or {},
                "auth_method": account_data.get("auth_method", "consumer"),
                "writer_id": account_data.get("writer_id", existing.get("writer_id", "")),
                "created_at": existing.get("created_at") or int(time.time()),
                "last_used_at": int(time.time()),
                "cooldown_until": account_data.get("cooldown_until", existing.get("cooldown_until", 0)),
                "rate_limit_count": existing.get("rate_limit_count", 0),
            }

            data.setdefault("accounts", {})[acc_id] = record
            self._write_data(data)
            return acc_id

    def set_active_email(self, email: str):
        with self.lock:
            data = self._read_data()
            data["active_email"] = normalize_email(email)
            for acc in data.get("accounts", {}).values():
                if normalize_email(acc.get("email")) == normalize_email(email):
                    acc["last_used_at"] = int(time.time())
            self._write_data(data)

    def set_cooldown(self, email_or_id: str, duration_seconds: int = DEFAULT_COOLDOWN_SECONDS):
        """Places an account in cooldown (rate limited)."""
        clean = email_or_id.strip().lower()
        with self.lock:
            data = self._read_data()
            now = time.time()
            for acc in data.get("accounts", {}).values():
                if normalize_email(acc.get("email")) == clean or acc.get("id") == clean or acc.get("alias", "").lower() == clean:
                    acc["cooldown_until"] = int(now + duration_seconds)
                    acc["rate_limit_count"] = acc.get("rate_limit_count", 0) + 1
                    break
            self._write_data(data)

    def clear_cooldown(self, email_or_id: str):
        """Clears cooldown status manually."""
        clean = email_or_id.strip().lower()
        with self.lock:
            data = self._read_data()
            for acc in data.get("accounts", {}).values():
                if normalize_email(acc.get("email")) == clean or acc.get("id") == clean or acc.get("alias", "").lower() == clean:
                    acc["cooldown_until"] = 0
                    break
            self._write_data(data)

    def delete_account(self, email_or_id: str) -> bool:
        clean = email_or_id.strip().lower()
        with self.lock:
            data = self._read_data()
            target_key = None
            for key, acc in data.get("accounts", {}).items():
                if key == clean or normalize_email(acc.get("email")) == clean or acc.get("alias", "").lower() == clean:
                    target_key = key
                    break
            if target_key:
                del data["accounts"][target_key]
                self._write_data(data)
                return True
            return False

    def log_event(self, action: str, details: str):
        with self.lock:
            data = self._read_data()
            history = data.setdefault("history", [])
            history.append({
                "timestamp": int(time.time()),
                "action": action,
                "details": details,
            })
            if len(history) > 200:
                data["history"] = history[-200:]
            self._write_data(data)

    def get_history(self, limit: int = 50) -> List[Dict[str, Any]]:
        with self.lock:
            data = self._read_data()
            return list(reversed(data.get("history", [])))[:limit]


class SwitcherEngine:
    """Core orchestration engine for Antigravity Google account management and switching."""

    def __init__(self):
        self.store = AccountStore()
        self.rotator_running = False
        self.rotator_thread: Optional[threading.Thread] = None

    def get_current_system_account(self) -> Optional[Dict[str, Any]]:
        """Reads the currently loaded account from disk and Windows Credential Manager."""
        token_path = AntigravityPathResolver.get_token_file_path()
        cred_blob = WindowsCredentialManager.read_credential()

        token_data = None
        if os.path.exists(token_path):
            try:
                with open(token_path, "r", encoding="utf-8") as f:
                    token_data = json.load(f)
            except Exception:
                pass

        if not token_data and cred_blob and "data" in cred_blob:
            token_data = cred_blob["data"]

        if not token_data:
            return None

        email = normalize_email(token_data.get("id_token_email") or token_data.get("email"))
        return {
            "email": email,
            "auth_method": token_data.get("auth_method", "consumer"),
            "writer_id": token_data.get("writer_id", ""),
            "token": token_data.get("token", {}),
            "raw": token_data,
        }

    def capture_current_session(self, alias: Optional[str] = None) -> Dict[str, Any]:
        """Captures the currently active session in Antigravity into the accounts store."""
        current = self.get_current_system_account()
        if not current or not current.get("email"):
            raise RuntimeError("No active Antigravity session found to capture. Please sign in via Antigravity first.")

        email = current["email"]
        token_sub = current.get("token", {})
        access_token = token_sub.get("access_token", "")
        refresh_token = token_sub.get("refresh_token", "")

        user_info = None
        if access_token:
            user_info = GoogleOAuthService.fetch_user_info(access_token)

        if not user_info and refresh_token:
            new_tokens = GoogleOAuthService.refresh_access_token(refresh_token)
            if new_tokens and "access_token" in new_tokens:
                token_sub["access_token"] = new_tokens["access_token"]
                user_info = GoogleOAuthService.fetch_user_info(new_tokens["access_token"])

        name = user_info.get("name", "") if user_info else ""
        picture = user_info.get("picture", "") if user_info else ""

        account_record = {
            "email": email,
            "alias": alias or email.split("@")[0],
            "name": name,
            "picture": picture,
            "token_data": current["raw"],
            "auth_method": current.get("auth_method", "consumer"),
            "writer_id": current.get("writer_id", ""),
        }

        acc_id = self.store.save_account(account_record)
        self.store.set_active_email(email)
        self.store.log_event("CAPTURE", f"Captured active profile {email} as '{account_record['alias']}'")
        return {"id": acc_id, "email": email, "alias": account_record["alias"]}

    def add_account_from_tokens(
        self,
        email: str,
        refresh_token: str,
        access_token: str = "",
        alias: Optional[str] = None,
        writer_id: str = "",
    ) -> Dict[str, Any]:
        """Adds or updates an account directly from OAuth tokens."""
        clean_email = normalize_email(email)
        if not clean_email or not refresh_token:
            raise ValueError("Email and refresh_token are required.")

        refreshed = GoogleOAuthService.refresh_access_token(refresh_token)
        final_access = refreshed.get("access_token") if refreshed else access_token
        expiry_seconds = refreshed.get("expires_in", 3599) if refreshed else 3599

        user_info = GoogleOAuthService.fetch_user_info(final_access) if final_access else None
        name = user_info.get("name", "") if user_info else ""
        picture = user_info.get("picture", "") if user_info else ""

        token_payload = {
            "token": {
                "access_token": final_access,
                "token_type": "Bearer",
                "refresh_token": refresh_token.strip(),
                "expiry": time.strftime("%Y-%m-%dT%H:%M:%S.0000000+00:00", time.gmtime(time.time() + expiry_seconds)),
                "expires_in": expiry_seconds,
            },
            "auth_method": "consumer",
            "id_token_email": clean_email,
            "writer_id": writer_id or "Mgi5JEa0KJAJgF6P2LtBaQ",
        }

        account_record = {
            "email": clean_email,
            "alias": alias or clean_email.split("@")[0],
            "name": name,
            "picture": picture,
            "token_data": token_payload,
            "auth_method": "consumer",
            "writer_id": token_payload["writer_id"],
        }

        acc_id = self.store.save_account(account_record)
        self.store.log_event("ADD", f"Added profile {clean_email} ({account_record['alias']})")
        return {"id": acc_id, "email": clean_email, "alias": account_record["alias"]}

    def switch_account(self, target_query: str, mode: str = "restart") -> Dict[str, Any]:
        """
        Switches the active Antigravity Google account.
        mode='restart' (Default): Updates credentials and restarts Antigravity.exe desktop app.
        mode='hot': Updates credentials and restarts language_server.exe silently.
        """
        target = self.store.get_account_by_email_or_alias(target_query)
        if not target:
            raise ValueError(f"Account '{target_query}' not found in switcher storage.")

        target_email = normalize_email(target.get("email"))
        raw_token_data = target.get("token_data", {})

        token_sub = raw_token_data.setdefault("token", {})
        refresh_token = token_sub.get("refresh_token")
        if refresh_token:
            refreshed = GoogleOAuthService.refresh_access_token(refresh_token)
            if refreshed and "access_token" in refreshed:
                token_sub["access_token"] = refreshed["access_token"]
                token_sub["expires_in"] = refreshed.get("expires_in", 3599)
                raw_token_data["id_token_email"] = target_email

        # 1. Update ~/.gemini/jetski-standalone-oauth-token
        token_path = AntigravityPathResolver.get_token_file_path()
        os.makedirs(os.path.dirname(token_path), exist_ok=True)
        with open(token_path, "w", encoding="utf-8") as f:
            json.dump(raw_token_data, f, indent=2)

        # 2. Update Windows Credential Manager: gemini:antigravity
        WindowsCredentialManager.write_credential(raw_token_data, target=TARGET_CREDENTIAL_NAME)

        # 3. Update AppData/Roaming/Antigravity/app_storage.json
        app_storage_path = AntigravityPathResolver.get_app_storage_path()
        if os.path.exists(app_storage_path):
            try:
                with open(app_storage_path, "r", encoding="utf-8") as f:
                    storage_data = json.load(f)
                storage_data["agy.onboarding.lastLoginUsername"] = target_email
                with open(app_storage_path, "w", encoding="utf-8") as f:
                    json.dump(storage_data, f, indent=2)
            except Exception as e:
                print(f"[Switch] Notice updating app_storage.json: {e}", file=sys.stderr)

        # 4. Update store state
        self.store.set_active_email(target_email)
        self.store.log_event("SWITCH", f"Switched active account to {target_email} (mode: {mode})")

        # 5. Process handoff
        if mode == "restart":
            ProcessManager.restart_desktop_app()
        else:
            ProcessManager.restart_language_server()

        return {
            "success": True,
            "email": target_email,
            "alias": target.get("alias"),
            "mode": mode,
            "switched_at": int(time.time()),
        }

    def get_status(self) -> Dict[str, Any]:
        """Returns comprehensive real-time status."""
        current_sys = self.get_current_system_account()
        active_email = current_sys.get("email") if current_sys else ""
        accounts = self.store.get_all_accounts()
        procs = ProcessManager.get_running_processes()

        return {
            "active_email": active_email,
            "accounts_count": len(accounts),
            "accounts": accounts,
            "processes": procs,
            "rotator_active": self.rotator_running,
            "antigravity_installed": os.path.exists(AntigravityPathResolver.get_desktop_executable_path()),
        }

    def auto_rotate_next(self, reason: str = "Rate limit detected") -> Optional[Dict[str, Any]]:
        """Automatically picks and switches to the next available account that is not in cooldown."""
        current_sys = self.get_current_system_account()
        current_email = current_sys.get("email") if current_sys else ""

        if current_email:
            self.store.set_cooldown(current_email, DEFAULT_COOLDOWN_SECONDS)
            self.store.log_event("COOLDOWN", f"Account {current_email} put on 5h cooldown ({reason})")

        accounts = self.store.get_all_accounts()
        available = [a for a in accounts if a["status"] == "ready" and normalize_email(a["email"]) != normalize_email(current_email)]

        if not available:
            in_cooldown = [a for a in accounts if normalize_email(a["email"]) != normalize_email(current_email)]
            if not in_cooldown:
                self.store.log_event("WARN", "Auto-rotate failed: No other accounts saved in pool.")
                return None
            in_cooldown.sort(key=lambda a: a.get("cooldown_seconds_remaining", float("inf")))
            target = in_cooldown[0]
            self.store.clear_cooldown(target["email"])
        else:
            target = available[0]

        res = self.switch_account(target["email"], mode="restart")
        self.store.log_event("AUTO_SWITCH", f"Auto-rotated to {target['email']} & restarted Antigravity ({reason})")
        return res

    def start_auto_rotator_daemon(self, poll_interval_seconds: int = 15):
        """Starts background rate limit monitor and auto-rotator."""
        if self.rotator_running:
            return

        self.rotator_running = True

        def monitor_loop():
            logs_dir = AntigravityPathResolver.get_logs_dir()
            ls_log = os.path.join(logs_dir, "language_server.log")
            main_log = os.path.join(logs_dir, "main.log")
            last_pos_ls = 0
            last_pos_main = 0

            if os.path.exists(ls_log):
                last_pos_ls = os.path.getsize(ls_log)
            if os.path.exists(main_log):
                last_pos_main = os.path.getsize(main_log)

            rate_limit_patterns = [
                "429",
                "RESOURCE_EXHAUSTED",
                "rate limit",
                "rate_limit",
                "quota exceeded",
                "exhausted your usage limit",
                "overloaded with other requests",
            ]

            while self.rotator_running:
                try:
                    if os.path.exists(ls_log):
                        size = os.path.getsize(ls_log)
                        if size > last_pos_ls:
                            with open(ls_log, "r", encoding="utf-8", errors="ignore") as f:
                                f.seek(last_pos_ls)
                                new_content = f.read()
                                last_pos_ls = f.tell()
                                for pat in rate_limit_patterns:
                                    if pat.lower() in new_content.lower():
                                        self.auto_rotate_next(reason=f"Rate limit detected in LS log ({pat})")
                                        break
                        elif size < last_pos_ls:
                            last_pos_ls = size

                    if os.path.exists(main_log):
                        size = os.path.getsize(main_log)
                        if size > last_pos_main:
                            with open(main_log, "r", encoding="utf-8", errors="ignore") as f:
                                f.seek(last_pos_main)
                                new_content = f.read()
                                last_pos_main = f.tell()
                                for pat in rate_limit_patterns:
                                    if pat.lower() in new_content.lower():
                                        self.auto_rotate_next(reason=f"Rate limit detected in Main log ({pat})")
                                        break
                        elif size < last_pos_main:
                            last_pos_main = size

                except Exception as e:
                    print(f"[AutoRotator] Loop error: {e}", file=sys.stderr)

                time.sleep(poll_interval_seconds)

        self.rotator_thread = threading.Thread(target=monitor_loop, daemon=True)
        self.rotator_thread.start()
        self.store.log_event("DAEMON", "Auto-rotator background daemon started.")

    def stop_auto_rotator_daemon(self):
        self.rotator_running = False
        self.store.log_event("DAEMON", "Auto-rotator background daemon stopped.")
