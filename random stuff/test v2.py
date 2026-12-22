
import ctypes
from ctypes import wintypes

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

TH32CS_SNAPPROCESS = 0x00000002

class PROCESSENTRY32W(ctypes.Structure):
    _fields_ = [
        ("dwSize", wintypes.DWORD),
        ("cntUsage", wintypes.DWORD),
        ("th32ProcessID", wintypes.DWORD),
        ("th32DefaultHeapID", ctypes.c_size_t),
        ("th32ModuleID", wintypes.DWORD),
        ("cntThreads", wintypes.DWORD),
        ("th32ParentProcessID", wintypes.DWORD),
        ("pcPriClassBase", wintypes.LONG),
        ("dwFlags", wintypes.DWORD),
        ("szExeFile", wintypes.WCHAR * 260)
    ]


class GUITHREADINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("flags", wintypes.DWORD),
        ("hwndActive", wintypes.HWND),
        ("hwndFocus", wintypes.HWND),
        ("hwndCapture", wintypes.HWND),
        ("hwndMenuOwner", wintypes.HWND),
        ("hwndMoveSize", wintypes.HWND),
        ("hwndCaret", wintypes.HWND),
        ("rcCaret", wintypes.RECT)
    ]

def get_gui_info(hwnd):
    tid = user32.GetWindowThreadProcessId(
        hwnd, None
    )

    info = GUITHREADINFO()
    info.cbSize = ctypes.sizeof(info)

    success = user32.GetGUIThreadInfo(
        tid,
        ctypes.byref(info)
    )

    if not success:
        raise ctypes.WinError(ctypes.get_last_error())

    return {
        "flags": hex(info.flags),
        "active": info.hwndActive,
        "focus": info.hwndFocus,
        "capture": info.hwndCapture,
        "menu_owner": info.hwndMenuOwner,
        "move_size": info.hwndMoveSize,
        "caret": info.hwndCaret
    }

def get_minecraft_pid():
    snapshot = kernel32.CreateToolhelp32Snapshot(
        TH32CS_SNAPPROCESS, 0
    )

    if snapshot == wintypes.HANDLE(-1).value:
        return None

    entry = PROCESSENTRY32W()
    entry.dwSize = ctypes.sizeof(entry)

    try:
        success = kernel32.Process32FirstW(
            snapshot, ctypes.byref(entry)
        )

        while success:
            if entry.szExeFile.lower() == "minecraft.windows.exe":
                return entry.th32ProcessID

            success = kernel32.Process32NextW(
                snapshot, ctypes.byref(entry)
            )

    finally:
        kernel32.CloseHandle(snapshot)



import ctypes
from ctypes import wintypes

user32 = ctypes.WinDLL("user32", use_last_error=True)

# Find Minecraft HWND using PID

def get_hwnd_from_pid(pid):
    found = []

    WNDENUMPROC = ctypes.WINFUNCTYPE(
        wintypes.BOOL,
        wintypes.HWND,
        wintypes.LPARAM
    )

    def callback(hwnd, lparam):
        window_pid = wintypes.DWORD()

        user32.GetWindowThreadProcessId(
            hwnd,
            ctypes.byref(window_pid)
        )

        if window_pid.value == pid:
            found.append(hwnd)

        return True

    cb = WNDENUMPROC(callback)
    user32.EnumWindows(cb, 0)

    return found




import time

pid = get_minecraft_pid()
hwnds = get_hwnd_from_pid(pid)

hwnd = hwnds[0]

previous_state = None

while True:
    info = get_gui_info(hwnd)

    focused = info["focus"] == hwnd

    if focused != previous_state:
        if focused:
            print("Minecraft GUI FOCUS ACTIVE")
        else:
            print("Minecraft GUI FOCUS LOST")

        previous_state = focused

    time.sleep(0.05)
