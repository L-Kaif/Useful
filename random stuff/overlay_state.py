import ctypes
from ctypes import wintypes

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



# Enumerate child windows


def enum_child_windows(hwnd):
    children = []

    WNDENUMPROC = ctypes.WINFUNCTYPE(
        wintypes.BOOL,
        wintypes.HWND,
        wintypes.LPARAM
    )

    def callback(child_hwnd, lparam):
        title = ctypes.create_unicode_buffer(256)
        classname = ctypes.create_unicode_buffer(256)

        user32.GetWindowTextW(
            child_hwnd, title, 256
        )

        user32.GetClassNameW(
            child_hwnd, classname, 256
        )

        children.append({
            "hwnd": child_hwnd,
            "title": title.value,
            "class": classname.value
        })

        return True

    cb = WNDENUMPROC(callback)

    user32.EnumChildWindows(
        hwnd,
        cb,
        0
    )

    return children


# Main

import ctypes
from ctypes import wintypes
import time

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

# Windows event range
EVENT_MIN = 0x00000001
EVENT_MAX = 0x7FFFFFFF

WINEVENT_OUTOFCONTEXT = 0x0000

EVENT_NAMES = {
    0x0001: "CREATE",
    0x0002: "DESTROY",
    0x0003: "SHOW",
    0x0004: "HIDE",
    0x0005: "REORDER",
    0x0006: "FOCUS",
    0x0007: "SELECTION",
    0x0008: "STATE_CHANGE",
    0x0009: "LOCATION_CHANGE",
    0x000A: "NAME_CHANGE",
    0x0010: "VALUE_CHANGE",
    0x0011: "DESCRIPTION_CHANGE",
    0x0012: "ACTION_CHANGE",
    0x0013: "HELP_CHANGE",
    0x0014: "DEFACTION_CHANGE",
    0x0015: "ACCELERATOR_CHANGE",
    0x0016: "INVOKED",
    0x0017: "TEXT_SELECTION_CHANGED",
    0x0018: "CONTENT_SCROLLED",
}

# Replace with your existing function
pid = get_minecraft_pid()

if not pid:
    print("Minecraft not found")
    raise SystemExit

print("Monitoring Minecraft PID:", pid)
print("Open and close a chest to compare events.")
print("Press Ctrl+C to stop.\n")

WinEventProc = ctypes.WINFUNCTYPE(
    None,
    wintypes.HANDLE,
    wintypes.DWORD,
    wintypes.HWND,
    ctypes.c_long,
    ctypes.c_long,
    wintypes.DWORD,
    wintypes.DWORD
)

def event_callback(
    hook, event, hwnd,
    idObject, idChild,
    eventThread, eventTime
):
    event_pid = wintypes.DWORD()

    user32.GetWindowThreadProcessId(
        hwnd,
        ctypes.byref(event_pid)
    )

    if event_pid.value != pid:
        return

    name = EVENT_NAMES.get(event, hex(event))

    print(
        f"[{eventTime}] "
        f"{name:<25} "
        f"HWND={hwnd} "
        f"Object={idObject} "
        f"Child={idChild}"
    )

callback = WinEventProc(event_callback)

user32.SetWinEventHook.restype = wintypes.HANDLE

hook = user32.SetWinEventHook(
    EVENT_MIN,
    EVENT_MAX,
    None,
    callback,
    pid,
    0,
    WINEVENT_OUTOFCONTEXT
)

if not hook:
    raise ctypes.WinError(ctypes.get_last_error())

try:
    msg = wintypes.MSG()

    while True:
        while user32.PeekMessageW(
            ctypes.byref(msg), None, 0, 0, 1
        ):
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))

        time.sleep(0.01)

except KeyboardInterrupt:
    print("\nStopping...")

finally:
    user32.UnhookWinEvent(hook)
    print("Hook removed.")



