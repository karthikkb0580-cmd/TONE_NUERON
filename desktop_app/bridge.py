"""Localhost bridge that launches the native NEMU desktop mascot outside the browser.

Binds strictly to 127.0.0.1:47821 and only accepts CORS requests from local origins.
Once the frontend grants screen capture, microphone, and camera permissions, it calls
POST /start to:
  1. Launch the transparent always-on-top PySide6 mascot window (movable across all screens).
  2. Minimize the foreground browser window on Windows.
"""

from __future__ import annotations

import ctypes
import json
import os
import subprocess
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from typing import Any
from urllib.parse import urlparse

from desktop_app.world.model import DesktopWorld

HOST = "127.0.0.1"
PORT = 47821
ROOT = Path(__file__).resolve().parents[1]
SW_MINIMIZE = 6

_ALLOWED_HOSTS = {"localhost", "127.0.0.1"}


def _is_allowed_origin(origin: str | None) -> bool:
    if not origin:
        return False
    parsed = urlparse(origin)
    return parsed.scheme in {"http", "https"} and (parsed.hostname or "") in _ALLOWED_HOSTS


def _minimize_foreground_window() -> bool:
    if sys.platform != "win32":
        return False
    try:
        user32 = ctypes.windll.user32
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return False
        # Do not minimize console window if the user launched the bridge directly
        console_hwnd = ctypes.windll.kernel32.GetConsoleWindow()
        if console_hwnd and hwnd == console_hwnd:
            return False
        return bool(user32.ShowWindow(hwnd, SW_MINIMIZE))
    except Exception:
        return False


def _desktop_python() -> str:
    candidate = ROOT / ".venv-desktop" / "Scripts" / "python.exe"
    if candidate.exists():
        return str(candidate)
    return sys.executable


class MascotManager:
    def __init__(self) -> None:
        self._lock = Lock()
        self._process: subprocess.Popen[Any] | None = None
        self._world: DesktopWorld | None = None

    def _get_world(self) -> DesktopWorld | None:
        if self._world is None:
            try:
                self._world = DesktopWorld()
            except Exception:
                return None
        return self._world

    def monitors(self) -> list[dict[str, Any]]:
        world = self._get_world()
        if world is None:
            return []
        try:
            snapshot = world.refresh(force=True)
            return [
                {
                    "id": str(monitor.identifier),
                    "bounds": list(monitor.bounds),
                    "primary": bool(monitor.primary),
                }
                for monitor in snapshot.monitors
            ]
        except Exception:
            return []

    def is_running(self) -> bool:
        with self._lock:
            return self._process is not None and self._process.poll() is None

    def start(self, minimize_browser: bool = True) -> dict[str, Any]:
        with self._lock:
            running = self._process is not None and self._process.poll() is None
            if not running:
                env = os.environ.copy()
                env.setdefault("PYTHONUNBUFFERED", "1")
                self._process = subprocess.Popen(
                    [_desktop_python(), "-m", "desktop_app.animated_diagnostic"],
                    cwd=str(ROOT),
                    env=env,
                )
            pid = self._process.pid if self._process is not None else None

        if minimize_browser:
            # Brief beat so NEMU starts emerging before the browser drops down
            time.sleep(0.25)
            minimized = _minimize_foreground_window()
        else:
            minimized = False

        return {
            "status": "running" if running else "started",
            "pid": pid,
            "minimized": minimized,
            "monitors": self.monitors(),
        }

    def stop(self) -> dict[str, Any]:
        with self._lock:
            proc = self._process
            self._process = None

        if proc is not None and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()

        return {"status": "stopped"}


MANAGER = MascotManager()


class BridgeHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        pass

    def _set_cors(self) -> None:
        origin = self.headers.get("Origin")
        if _is_allowed_origin(origin):
            self.send_header("Access-Control-Allow-Origin", origin or "")
            self.send_header("Vary", "Origin")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self._set_cors()
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self) -> None:
        origin = self.headers.get("Origin")
        if origin and not _is_allowed_origin(origin):
            self._send_json(403, {"error": "Origin not allowed"})
            return
        self.send_response(204)
        self._set_cors()
        self.end_headers()

    def do_GET(self) -> None:
        if self.path == "/health":
            self._send_json(
                200,
                {
                    "status": "ok",
                    "mascot_running": MANAGER.is_running(),
                    "monitors": MANAGER.monitors(),
                },
            )
            return

        if self.path == "/monitors":
            self._send_json(200, {"monitors": MANAGER.monitors()})
            return

        self._send_json(404, {"error": "Not found"})

    def do_POST(self) -> None:
        origin = self.headers.get("Origin")
        if origin and not _is_allowed_origin(origin):
            self._send_json(403, {"error": "Origin not allowed"})
            return

        content_length = int(self.headers.get("Content-Length") or "0")
        raw = self.rfile.read(content_length) if content_length > 0 else b"{}"
        try:
            data = json.loads(raw.decode("utf-8"))
        except Exception:
            self._send_json(400, {"error": "Invalid JSON body"})
            return

        if self.path == "/start":
            perms = data.get("permissions") or {}
            missing = [
                name
                for name in ("screen", "microphone", "camera")
                if not perms.get(name)
            ]
            if missing:
                self._send_json(
                    400,
                    {
                        "error": "All permissions are required before starting the desktop mascot.",
                        "missing": missing,
                    },
                )
                return

            minimize = bool(data.get("minimize_browser", True))
            result = MANAGER.start(minimize_browser=minimize)
            self._send_json(200, result)
            return

        if self.path == "/stop":
            self._send_json(200, MANAGER.stop())
            return

        self._send_json(404, {"error": "Not found"})


def main() -> int:
    if sys.platform == "win32":
        try:
            ctypes.windll.user32.SetProcessDpiAwarenessContext(
                ctypes.c_void_p(-4)
            )
        except Exception:
            pass

    server = ThreadingHTTPServer((HOST, PORT), BridgeHandler)
    print(f"NEMU Desktop Bridge listening on http://{HOST}:{PORT}")
    print("Keep this window open while launching NEMU from Meetings and Plugins.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping NEMU Desktop Bridge...")
    finally:
        MANAGER.stop()
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
