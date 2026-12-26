import ctypes
import os

from ctypes import wintypes
from dataclasses import dataclass

user32 = ctypes.WinDLL("user32", use_last_error=True)
dwmapi = ctypes.WinDLL("dwmapi")

DWMWA_EXTENDED_FRAME_BOUNDS = 9
DWMWA_CLOAKED = 14

user32.IsWindow.argtypes = [wintypes.HWND]
user32.IsWindow.restype = wintypes.BOOL

user32.IsWindowVisible.argtypes = [wintypes.HWND]
user32.IsWindowVisible.restype = wintypes.BOOL

user32.IsIconic.argtypes = [wintypes.HWND]
user32.IsIconic.restype = wintypes.BOOL

user32.GetForegroundWindow.restype = wintypes.HWND

user32.GetWindowRect.argtypes = [
    wintypes.HWND,
    ctypes.POINTER(wintypes.RECT)
]

user32.GetWindowRect.restype = wintypes.BOOL

user32.GetWindowThreadProcessId.argtypes = [
    wintypes.HWND,
    ctypes.POINTER(wintypes.DWORD)
]

user32.GetWindowThreadProcessId.restype = wintypes.DWORD

dwmapi.DwmGetWindowAttribute.argtypes = [
    wintypes.HWND,
    wintypes.DWORD,
    ctypes.c_void_p,
    wintypes.DWORD
]

dwmapi.DwmGetWindowAttribute.restype = ctypes.c_long

EnumProc = ctypes.WINFUNCTYPE(
    wintypes.BOOL,
    wintypes.HWND,
    wintypes.LPARAM
)

user32.EnumWindows.argtypes = [
    EnumProc,
    wintypes.LPARAM
]

user32.EnumWindows.restype = wintypes.BOOL

@dataclass(frozen=True)
class WindowBounds:
    handle: int
    left: int
    top: int
    right: int
    bottom: int

def window_bounds(handle):
    if not handle:
        return None

    if not user32.IsWindow(handle):
        return None

    if not user32.IsWindowVisible(handle):
        return None

    if user32.IsIconic(handle):
        return None

    pid = wintypes.DWORD()

    user32.GetWindowThreadProcessId(
        handle,
        ctypes.byref(pid)
    )

    if pid.value == os.getpid():
        return None

    cloaked = wintypes.DWORD()

    dwmapi.DwmGetWindowAttribute(
        handle,
        DWMWA_CLOAKED,
        ctypes.byref(cloaked),
        ctypes.sizeof(cloaked)
    )

    if cloaked.value:
        return None

    rect = wintypes.RECT()

    result = dwmapi.DwmGetWindowAttribute(
        handle,
        DWMWA_EXTENDED_FRAME_BOUNDS,
        ctypes.byref(rect),
        ctypes.sizeof(rect)
    )

    if result != 0:
        if not user32.GetWindowRect(
            handle,
            ctypes.byref(rect)
        ):
            return None

    if rect.right - rect.left < 180:
        return None

    if rect.bottom - rect.top < 120:
        return None

    return WindowBounds(
        int(handle),
        rect.left,
        rect.top,
        rect.right,
        rect.bottom
    )

def visible_windows():
    windows = []

    @EnumProc
    def callback(handle, parameter):
        bounds = window_bounds(handle)

        if bounds is not None:
            windows.append(bounds)

        return True

    user32.EnumWindows(callback, 0)

    return windows

def foreground_bounds(excluded_handle):
    handle = user32.GetForegroundWindow()

    if handle == excluded_handle:
        return None

    bounds = window_bounds(handle)

    if bounds is None:
        return None

    return (
        bounds.left,
        bounds.top,
        bounds.right,
        bounds.bottom
    )


user32.FindWindowW.argtypes = [
    wintypes.LPCWSTR,
    wintypes.LPCWSTR
]

user32.FindWindowW.restype = wintypes.HWND

def taskbar_bounds():
    handle = user32.FindWindowW(
        "Shell_TrayWnd",
        None
    )

    if not handle:
        return None

    rect = wintypes.RECT()

    result = dwmapi.DwmGetWindowAttribute(
        handle,
        DWMWA_EXTENDED_FRAME_BOUNDS,
        ctypes.byref(rect),
        ctypes.sizeof(rect)
    )

    if result != 0:
        if not user32.GetWindowRect(
            handle,
            ctypes.byref(rect)
        ):
            return None

    if rect.right <= rect.left:
        return None

    if rect.bottom <= rect.top:
        return None

    return WindowBounds(
        int(handle),
        rect.left,
        rect.top,
        rect.right,
        rect.bottom
    )
