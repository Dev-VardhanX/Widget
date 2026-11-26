import ctypes
import ctypes.wintypes

_MUTEX_HANDLES = []


def set_dpi_aware():
    """Enable sharp per-monitor DPI rendering on Windows."""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def enable_efficiency_mode():
    """Set Windows Efficiency Mode (EcoQoS) and below-normal priority to minimize power draw."""
    k32 = ctypes.windll.kernel32
    hproc = k32.GetCurrentProcess()

    # BELOW_NORMAL_PRIORITY_CLASS = 0x00004000
    try:
        k32.SetPriorityClass(hproc, 0x00004000)
    except Exception:
        pass

    # ProcessPowerThrottling = 4, EXECUTION_SPEED = 0x1
    class _PowerThrottlingState(ctypes.Structure):
        _fields_ = [
            ("Version", ctypes.wintypes.ULONG),
            ("ControlMask", ctypes.wintypes.ULONG),
            ("StateMask", ctypes.wintypes.ULONG),
        ]

    try:
        state = _PowerThrottlingState(1, 0x1, 0x1)
        k32.SetProcessInformation(hproc, 4, ctypes.byref(state), ctypes.sizeof(state))
    except Exception:
        pass


def ensure_single_instance(name):
    """Return True if this is the first running instance for `name`, False otherwise."""
    k32 = ctypes.windll.kernel32
    handle = k32.CreateMutexW(None, False, f"Local\\DesktopWidget_{name}")
    if k32.GetLastError() == 183:  # ERROR_ALREADY_EXISTS
        if handle:
            k32.CloseHandle(handle)
        return False
    _MUTEX_HANDLES.append(handle)
    return True


def pin_to_desktop(hwnd):
    """Pin widget behind regular app windows on the Windows desktop layer."""
    u32 = ctypes.windll.user32
    progman = u32.FindWindowW("Progman", None)
    u32.SendMessageTimeoutW(progman, 0x052C, 0, 0, 0, 1000, None)
    workerw = ctypes.c_int(0)
    proc_t = ctypes.WINFUNCTYPE(
        ctypes.c_bool, ctypes.wintypes.HWND, ctypes.wintypes.LPARAM
    )

    def _cb(h, _):
        if u32.FindWindowExW(h, None, "SHELLDLL_DefView", None):
            workerw.value = u32.FindWindowExW(None, h, "WorkerW", None)
        return True

    u32.EnumWindows(proc_t(_cb), 0)
    if workerw.value:
        u32.SetParent(hwnd, workerw.value)
