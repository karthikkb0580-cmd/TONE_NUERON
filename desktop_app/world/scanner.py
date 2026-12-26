import ctypes
import os

from ctypes import wintypes as W
from dataclasses import dataclass

from .geometry import Rect


user32 = ctypes.WinDLL("user32", use_last_error=True)
dwmapi = ctypes.WinDLL("dwmapi", use_last_error=True)

HWND = W.HWND

WINDOW_CALLBACK = ctypes.WINFUNCTYPE(
    W.BOOL, HWND, W.LPARAM
)

MONITOR_CALLBACK = ctypes.WINFUNCTYPE(
    W.BOOL,
    W.HANDLE,
    W.HDC,
    ctypes.POINTER(W.RECT),
    W.LPARAM
)


class MonitorInfo(ctypes.Structure):
    _fields_ = [
        ("cbSize", W.DWORD),
        ("rcMonitor", W.RECT),
        ("rcWork", W.RECT),
        ("dwFlags", W.DWORD),
        ("szDevice", W.WCHAR * 32)
    ]


user32.EnumWindows.argtypes = [
    WINDOW_CALLBACK, W.LPARAM
]

user32.EnumDisplayMonitors.argtypes = [
    W.HDC,
    ctypes.POINTER(W.RECT),
    MONITOR_CALLBACK,
    W.LPARAM
]

user32.GetMonitorInfoW.argtypes = [
    W.HANDLE,
    ctypes.POINTER(MonitorInfo)
]

user32.IsWindowVisible.argtypes = [HWND]
user32.IsIconic.argtypes = [HWND]
user32.IsZoomed.argtypes = [HWND]

user32.GetWindowRect.argtypes = [
    HWND, ctypes.POINTER(W.RECT)
]

user32.GetClassNameW.argtypes = [
    HWND, W.LPWSTR, ctypes.c_int
]

user32.GetWindowThreadProcessId.argtypes = [
    HWND, ctypes.POINTER(W.DWORD)
]

user32.GetCursorPos.argtypes = [
    ctypes.POINTER(W.POINT)
]

dwmapi.DwmGetWindowAttribute.argtypes = [
    HWND,
    W.DWORD,
    ctypes.c_void_p,
    W.DWORD
]

dwmapi.DwmGetWindowAttribute.restype = ctypes.c_long


def rect_from_native(value):
    return Rect(
        value.left,
        value.top,
        value.right,
        value.bottom
    )


@dataclass(frozen=True)
class Monitor:
    identifier: str
    bounds: Rect
    work_area: Rect
    primary: bool


@dataclass(frozen=True)
class Window:
    handle: int
    bounds: Rect
    class_name: str
    process_id: int
    maximized: bool
    taskbar: bool


class DesktopScanner:
    def __init__(self, config):
        self.config = config
        self.pid = os.getpid()

    def monitors(self):
        result = []

        @MONITOR_CALLBACK
        def callback(handle, dc, rect, data):
            info = MonitorInfo()
            info.cbSize = ctypes.sizeof(info)

            if user32.GetMonitorInfoW(
                handle, ctypes.byref(info)
            ):
                result.append(Monitor(
                    info.szDevice,
                    rect_from_native(info.rcMonitor),
                    rect_from_native(info.rcWork),
                    bool(info.dwFlags & 1)
                ))

            return True

        user32.EnumDisplayMonitors(
            None, None, callback, 0
        )

        return result

    def window_bounds(self, handle):
        rect = W.RECT()

        status = dwmapi.DwmGetWindowAttribute(
            handle,
            9,
            ctypes.byref(rect),
            ctypes.sizeof(rect)
        )

        if status != 0:
            if not user32.GetWindowRect(
                handle, ctypes.byref(rect)
            ):
                return None

        bounds = rect_from_native(rect)

        return bounds if bounds.area else None

    def windows(self):
        result = []

        @WINDOW_CALLBACK
        def callback(handle, data):
            if not user32.IsWindowVisible(handle):
                return True

            if (
                self.config["exclude_minimized"]
                and user32.IsIconic(handle)
            ):
                return True

            pid = W.DWORD()

            user32.GetWindowThreadProcessId(
                handle, ctypes.byref(pid)
            )

            if (
                self.config["exclude_own_process"]
                and pid.value == self.pid
            ):
                return True

            cloaked = W.DWORD()

            status = dwmapi.DwmGetWindowAttribute(
                handle,
                14,
                ctypes.byref(cloaked),
                ctypes.sizeof(cloaked)
            )

            if (
                self.config["exclude_cloaked"]
                and status == 0
                and cloaked.value
            ):
                return True

            name = ctypes.create_unicode_buffer(256)

            user32.GetClassNameW(
                handle, name, len(name)
            )

            taskbar = name.value in {
                "Shell_TrayWnd",
                "Shell_SecondaryTrayWnd"
            }

            if name.value in {
                "Progman",
                "WorkerW",
                "DV2ControlHost"
            }:
                return True

            bounds = self.window_bounds(handle)

            if not bounds:
                return True

            if not taskbar and (
                bounds.width <
                self.config["minimum_window_width"]
                or bounds.height <
                self.config["minimum_window_height"]
            ):
                return True

            result.append(Window(
                int(handle),
                bounds,
                name.value,
                pid.value,
                bool(user32.IsZoomed(handle)),
                taskbar
            ))

            return True

        user32.EnumWindows(callback, 0)

        return result

    def cursor(self):
        point = W.POINT()

        if not user32.GetCursorPos(ctypes.byref(point)):
            return None

        return point.x, point.y
