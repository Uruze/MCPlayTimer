import ctypes
import ctypes.wintypes as wt
import datetime
import json
import os
import sys
import threading
import time
import tkinter as tk
import winsound
from pathlib import Path
from PIL import Image, ImageDraw, ImageTk

__version__ = "1.2.1"

kernel32 = ctypes.windll.kernel32
user32 = ctypes.windll.user32
shell32 = ctypes.windll.shell32
gdi32 = ctypes.windll.gdi32
dwmapi = ctypes.windll.dwmapi
imm32 = ctypes.windll.imm32

LRESULT = ctypes.c_ssize_t
WPARAM = ctypes.c_size_t
LPARAM = ctypes.c_ssize_t
WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wt.HWND, wt.UINT, WPARAM, LPARAM)
WNDENUMPROC = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, LPARAM)
HOOKPROC = ctypes.WINFUNCTYPE(LRESULT, ctypes.c_int, WPARAM, LPARAM)

user32.DefWindowProcW.argtypes = [wt.HWND, wt.UINT, WPARAM, LPARAM]
user32.DefWindowProcW.restype = LRESULT
user32.CreateWindowExW.argtypes = [
    wt.DWORD, wt.LPCWSTR, wt.LPCWSTR, wt.DWORD,
    ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
    wt.HWND, wt.HMENU, wt.HINSTANCE, wt.LPVOID,
]
user32.CreateWindowExW.restype = wt.HWND
user32.FindWindowW.argtypes = [wt.LPCWSTR, wt.LPCWSTR]
user32.FindWindowW.restype = wt.HWND
user32.PostMessageW.argtypes = [wt.HWND, wt.UINT, WPARAM, LPARAM]
user32.PostMessageW.restype = wt.BOOL
user32.SendMessageTimeoutW.argtypes = [
    wt.HWND, wt.UINT, WPARAM, LPARAM, wt.UINT, wt.UINT, ctypes.POINTER(ctypes.c_size_t)
]
user32.SendMessageTimeoutW.restype = LRESULT
user32.DestroyIcon.argtypes = [wt.HICON]
user32.DestroyIcon.restype = wt.BOOL
user32.GetForegroundWindow.argtypes = []
user32.GetForegroundWindow.restype = wt.HWND
user32.GetWindowThreadProcessId.argtypes = [wt.HWND, ctypes.POINTER(wt.DWORD)]
user32.GetWindowThreadProcessId.restype = wt.DWORD
user32.LoadKeyboardLayoutW.argtypes = [wt.LPCWSTR, wt.UINT]
user32.LoadKeyboardLayoutW.restype = wt.HKL
user32.GetKeyboardLayout.argtypes = [wt.DWORD]
user32.GetKeyboardLayout.restype = wt.HKL
user32.SetWindowsHookExW.argtypes = [ctypes.c_int, HOOKPROC, wt.HINSTANCE, wt.DWORD]
user32.SetWindowsHookExW.restype = wt.HHOOK
user32.CallNextHookEx.argtypes = [wt.HHOOK, ctypes.c_int, WPARAM, LPARAM]
user32.CallNextHookEx.restype = LRESULT
user32.UnhookWindowsHookEx.argtypes = [wt.HHOOK]
user32.UnhookWindowsHookEx.restype = wt.BOOL
user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
user32.GetAsyncKeyState.restype = ctypes.c_short
user32.PostThreadMessageW.argtypes = [wt.DWORD, wt.UINT, WPARAM, LPARAM]
user32.PostThreadMessageW.restype = wt.BOOL
imm32.ImmGetDefaultIMEWnd.argtypes = [wt.HWND]
imm32.ImmGetDefaultIMEWnd.restype = wt.HWND
kernel32.GetCurrentThreadId.argtypes = []
kernel32.GetCurrentThreadId.restype = wt.DWORD
kernel32.GetModuleHandleW.argtypes = [wt.LPCWSTR]
kernel32.GetModuleHandleW.restype = wt.HMODULE
kernel32.CreateMutexW.argtypes = [wt.LPVOID, wt.BOOL, wt.LPCWSTR]
kernel32.CreateMutexW.restype = wt.HANDLE

WM_DESTROY = 0x0002
WM_CLOSE = 0x0010
WM_QUIT = 0x0012
WM_INPUTLANGCHANGEREQUEST = 0x0050
WM_KEYDOWN = 0x0100
WM_KEYUP = 0x0101
WM_SYSKEYDOWN = 0x0104
WM_SYSKEYUP = 0x0105
WM_IME_CONTROL = 0x0283
IMC_SETCONVERSIONMODE = 0x0002
IMC_SETOPENSTATUS = 0x0006
SMTO_ABORTIFHUNG = 0x0002
WH_KEYBOARD_LL = 13
VK_SHIFT = 0x10
VK_CONTROL = 0x11
VK_MENU = 0x12
VK_SPACE = 0x20
VK_LWIN = 0x5B
VK_RWIN = 0x5C
VK_LSHIFT = 0xA0
VK_RSHIFT = 0xA1
VK_LCONTROL = 0xA2
VK_RCONTROL = 0xA3
VK_LMENU = 0xA4
VK_RMENU = 0xA5
KLF_SUBSTITUTE_OK = 0x00000002
KLF_NOTELLSHELL = 0x00000080
WM_USER = 0x0400
WM_TRAY = WM_USER + 40
WM_SHOW_PANEL = WM_USER + 41
WM_NOTIFY_BALLOON = WM_USER + 42
WM_TRAY_UPDATE = WM_USER + 43
WM_LBUTTONUP = 0x0202
WM_RBUTTONUP = 0x0205
WM_CONTEXTMENU = 0x007B

NIM_ADD = 0x00000000
NIM_MODIFY = 0x00000001
NIM_DELETE = 0x00000002
NIF_MESSAGE = 0x00000001
NIF_ICON = 0x00000002
NIF_TIP = 0x00000004
NIF_INFO = 0x00000010
NIIF_INFO = 0x00000001
NIIF_WARNING = 0x00000002

MF_STRING = 0x00000000
MF_GRAYED = 0x00000001
MF_SEPARATOR = 0x00000800
TPM_RIGHTBUTTON = 0x0002
TPM_RETURNCMD = 0x0100

ID_OPEN = 4001
ID_EXIT = 4099

TRAY_CLASS_NAME = "MCPlayTimerTrayHost_Uruze"
MUTEX_NAME = "Global\\MCPlayTimer_SingleInstance_Uruze"

DATA_DIR = Path(os.environ.get("APPDATA", str(Path.home()))) / "MCPlayTimer"
DATA_FILE = DATA_DIR / "records.json"

BG = "#0F172A"
CARD = "#17233A"
BORDER = "#26344F"
TEXT = "#F8FAFC"
MUTED = "#94A3B8"
GREEN = "#10B981"
GREEN_BG = "#064E3B"
BLUE = "#38BDF8"
BLUE_BG = "#0C4A6E"
AMBER = "#F59E0B"
AMBER_BG = "#451A03"
RED = "#F87171"
RED_BG = "#450A0A"


def resource_path(rel: str) -> str:
    base = getattr(sys, "_MEIPASS", str(Path(__file__).resolve().parent))
    return os.path.join(base, rel)


def play_voice_async(name: str):
    wav = resource_path(os.path.join("assets", f"{name}.wav"))
    if not os.path.exists(wav):
        return
    def _play():
        try:
            winsound.PlaySound(wav, winsound.SND_FILENAME)
        except Exception:
            pass
    threading.Thread(target=_play, daemon=True).start()


LAUNCHER_EXCLUDE_TOKENS = (
    "hmcl",
    "launcher",
    "hello minecraft",
    "pcl",
    "bakaxl",
    "multimc",
    "prism",
    "curseforge",
    "modrinth",
    "计时",
    "启动器",
)

IN_WORLD_TITLE_TOKENS = (
    "单人游戏",
    "多人游戏",
    "局域网",
    "领域",
    "singleplayer",
    "multiplayer",
    "realms",
    "lan",
)


def is_in_world_title(title: str) -> bool:
    """Minecraft Java Edition appends ' - 单人游戏' / ' - Singleplayer' etc. to the window title only after entering a world."""
    low = (title or "").lower()
    if any(tok in low for tok in IN_WORLD_TITLE_TOKENS):
        return True
    # Also handle custom/localized dash suffixes like 'Minecraft 26.4 - ...'
    if " - " in title:
        suffix = title.split(" - ", 1)[1].strip()
        if suffix:
            return True
    return False


def find_minecraft_window() -> tuple[int | None, str, bool]:
    """Find a visible Minecraft Java Edition game window (strictly excluding HMCL 'Hello Minecraft! Launcher' and other launchers).
    Returns (hwnd, title, in_world)."""
    found: list[tuple[int, str, bool]] = []

    def enum_cb(hwnd, lparam):
        if not user32.IsWindowVisible(hwnd):
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        if length <= 0:
            return True
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value.strip()
        low = title.lower()
        # Must start with 'minecraft' (e.g. 'Minecraft 26.4', 'Minecraft* 26.4 - 单人游戏')
        # and strictly exclude launchers like 'Hello Minecraft! Launcher'
        if not low.startswith("minecraft"):
            return True
        if any(tok in low for tok in LAUNCHER_EXCLUDE_TOKENS):
            return True

        pid = wt.DWORD(0)
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if not pid.value:
            return True

        # Check process image name is java/javaw
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        hproc = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value)
        if hproc:
            try:
                pbuf = ctypes.create_unicode_buffer(512)
                plen = wt.DWORD(512)
                if kernel32.QueryFullProcessImageNameW(hproc, 0, pbuf, ctypes.byref(plen)):
                    exe_name = os.path.basename(pbuf.value).lower()
                    if exe_name in ("javaw.exe", "java.exe"):
                        found.append((hwnd, title, is_in_world_title(title)))
                        return False
            finally:
                kernel32.CloseHandle(hproc)
        return True

    cb = WNDENUMPROC(enum_cb)
    user32.EnumWindows(cb, 0)
    return found[0] if found else (None, "", False)


def graceful_pause_save_and_close(hwnd: int) -> bool:
    """Safely pause Minecraft (triggers integrated server auto-save on PauseScreen), wait 3s for chunks to flush, then send gentle WM_CLOSE (never taskkill /F)."""
    if not hwnd or not user32.IsWindow(hwnd):
        return True
    try:
        # Bring Minecraft to foreground so Esc triggers in-game pause menu (auto-saves world)
        user32.ShowWindow(hwnd, 9)  # SW_RESTORE
        user32.SetForegroundWindow(hwnd)
        time.sleep(0.35)
        # Press ESC once -> opens Pause Menu -> triggers IntegratedServer chunk save!
        VK_ESCAPE = 0x1B
        user32.keybd_event(VK_ESCAPE, 0, 0, 0)
        time.sleep(0.06)
        user32.keybd_event(VK_ESCAPE, 0, 0x0002, 0)
        # Wait 3 seconds for MC to finish saving chunks cleanly to SSD
        time.sleep(3.0)
        # Send standard WM_CLOSE (same as clicking window X -> triggers MinecraftClient.scheduleStop)
        if user32.IsWindow(hwnd):
            user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
        # If still open after 3.5s (e.g. an open GUI intercepted first signal), gently send WM_CLOSE once more
        time.sleep(3.5)
        if user32.IsWindow(hwnd):
            user32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
        return True
    except Exception:
        return False


class KBDLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [
        ("vkCode", wt.DWORD),
        ("scanCode", wt.DWORD),
        ("flags", wt.DWORD),
        ("time", wt.DWORD),
        ("dwExtraInfo", ctypes.c_size_t),
    ]


class MCIMEGuard:
    """Three-layer English input lock while Minecraft is in the foreground.
    Defeats Sogou/QQ/MS Pinyin single-Shift toggle and blocks Ctrl+Space / Win+Space / Alt+Shift."""

    def __init__(self):
        self.enabled = True
        self.running = True
        self.mc_hwnd: int = 0
        self.mc_foreground = False
        self.active_locked = False
        self._hkl_en = user32.LoadKeyboardLayoutW("00000409", KLF_SUBSTITUTE_OK | KLF_NOTELLSHELL)
        self._hook_handle = None
        self._hook_tid = 0
        self._hook_proc_ref = None
        self._relock_evt = threading.Event()
        self._hook_thread = threading.Thread(target=self._run_hook_loop, daemon=True)
        self._guard_thread = threading.Thread(target=self._run_guard_loop, daemon=True)

    def start(self):
        self._hook_thread.start()
        self._guard_thread.start()

    def stop(self):
        self.running = False
        self._relock_evt.set()
        if self._hook_tid:
            try:
                user32.PostThreadMessageW(self._hook_tid, WM_QUIT, 0, 0)
            except Exception:
                pass

    def set_mc_hwnd(self, hwnd: int | None):
        self.mc_hwnd = int(hwnd or 0)
        if not self.mc_hwnd:
            self.mc_foreground = False
            self.active_locked = False

    def _force_english(self, hwnd: int):
        if not hwnd or not user32.IsWindow(hwnd):
            return
        try:
            # Layer 1: Switch window keyboard layout to pure US English (0x0409) so Sogou/QQ IME is completely bypassed
            if self._hkl_en:
                tid = user32.GetWindowThreadProcessId(hwnd, None)
                cur_hkl = user32.GetKeyboardLayout(tid)
                if (int(cur_hkl or 0) & 0xFFFF) != 0x0409:
                    user32.PostMessageW(hwnd, WM_INPUTLANGCHANGEREQUEST, 0, int(self._hkl_en))
            # Layer 2: Fallback - explicitly force IME open status=0 & conversion mode=0 (English half-width)
            ime_hwnd = imm32.ImmGetDefaultIMEWnd(hwnd)
            if ime_hwnd:
                res = ctypes.c_size_t(0)
                user32.SendMessageTimeoutW(
                    ime_hwnd, WM_IME_CONTROL, IMC_SETOPENSTATUS, 0, SMTO_ABORTIFHUNG, 40, ctypes.byref(res)
                )
                user32.SendMessageTimeoutW(
                    ime_hwnd, WM_IME_CONTROL, IMC_SETCONVERSIONMODE, 0, SMTO_ABORTIFHUNG, 40, ctypes.byref(res)
                )
        except Exception:
            pass

    def _run_guard_loop(self):
        while self.running:
            self._relock_evt.wait(timeout=0.15)
            self._relock_evt.clear()
            if not self.running:
                break
            hwnd = self.mc_hwnd
            if not self.enabled or not hwnd:
                self.mc_foreground = False
                self.active_locked = False
                continue
            fg = int(user32.GetForegroundWindow() or 0)
            is_fg = (fg == hwnd)
            self.mc_foreground = is_fg
            if is_fg:
                self._force_english(hwnd)
                self.active_locked = True
            else:
                self.active_locked = False

    def _run_hook_loop(self):
        self._hook_tid = int(kernel32.GetCurrentThreadId())

        def ll_kbd_proc(nCode, wParam, lParam):
            if nCode == 0 and self.enabled and self.mc_foreground:
                try:
                    kb = ctypes.cast(lParam, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
                    vk = int(kb.vkCode)
                    is_down = wParam in (WM_KEYDOWN, WM_SYSKEYDOWN)
                    is_up = wParam in (WM_KEYUP, WM_SYSKEYUP)

                    ctrl_down = bool(
                        (user32.GetAsyncKeyState(VK_CONTROL) & 0x8000)
                        or (user32.GetAsyncKeyState(VK_LCONTROL) & 0x8000)
                        or (user32.GetAsyncKeyState(VK_RCONTROL) & 0x8000)
                    )
                    alt_down = bool(
                        (user32.GetAsyncKeyState(VK_MENU) & 0x8000)
                        or (user32.GetAsyncKeyState(VK_LMENU) & 0x8000)
                        or (user32.GetAsyncKeyState(VK_RMENU) & 0x8000)
                    )
                    win_down = bool(
                        (user32.GetAsyncKeyState(VK_LWIN) & 0x8000)
                        or (user32.GetAsyncKeyState(VK_RWIN) & 0x8000)
                    )

                    # Block Ctrl+Space and Win+Space completely (never block plain Space jump!)
                    if vk == VK_SPACE and (ctrl_down or win_down):
                        if is_down:
                            self._relock_evt.set()
                        return 1

                    # Block Alt+Shift language toggle
                    if vk in (VK_SHIFT, VK_LSHIFT, VK_RSHIFT) and alt_down:
                        if is_down:
                            self._relock_evt.set()
                        return 1

                    # Allow Shift (sneak/fly down) and Ctrl+Shift (sprint+sneak) to reach MC,
                    # but immediately re-assert English lock on release in case Sogou tried to switch
                    if is_up and vk in (VK_SHIFT, VK_LSHIFT, VK_RSHIFT, VK_CONTROL, VK_LCONTROL, VK_RCONTROL):
                        self._relock_evt.set()
                except Exception:
                    pass
            return user32.CallNextHookEx(self._hook_handle, nCode, wParam, lParam)

        self._hook_proc_ref = HOOKPROC(ll_kbd_proc)
        hinst = kernel32.GetModuleHandleW(None)
        self._hook_handle = user32.SetWindowsHookExW(WH_KEYBOARD_LL, self._hook_proc_ref, hinst, 0)
        if not self._hook_handle:
            return
        msg = wt.MSG()
        while self.running and user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))
        if self._hook_handle:
            user32.UnhookWindowsHookEx(self._hook_handle)
            self._hook_handle = None


def load_records() -> dict:
    today = datetime.date.today().isoformat()
    default = {
        "cfg_version": 3,
        "date": today,
        "today_seconds": 0,
        "limit_minutes": 15,
        "voice": True,
        "ime_lock": True,
    }
    try:
        if DATA_FILE.exists():
            data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            if data.get("date") != today:
                data["date"] = today
                data["today_seconds"] = 0
            # Upgrade older configs cleanly (max 30m default cap; mode is now always auto save & close)
            if int(data.get("cfg_version", 1)) < 3:
                data["cfg_version"] = 3
                if int(data.get("limit_minutes", 30)) > 30:
                    data["limit_minutes"] = 30
            data.pop("mode", None)
            default.update(data)
    except Exception:
        pass
    return default


def save_records(data: dict):
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass


class ICONINFO(ctypes.Structure):
    _fields_ = [
        ("fIcon", wt.BOOL),
        ("xHotspot", wt.DWORD),
        ("yHotspot", wt.DWORD),
        ("hbmMask", wt.HBITMAP),
        ("hbmColor", wt.HBITMAP),
    ]


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wt.DWORD),
        ("biWidth", wt.LONG),
        ("biHeight", wt.LONG),
        ("biPlanes", wt.WORD),
        ("biBitCount", wt.WORD),
        ("biCompression", wt.DWORD),
        ("biSizeImage", wt.DWORD),
        ("biXPelsPerMeter", wt.LONG),
        ("biYPelsPerMeter", wt.LONG),
        ("biClrUsed", wt.DWORD),
        ("biClrImportant", wt.DWORD),
    ]


class WNDCLASSW(ctypes.Structure):
    _fields_ = [
        ("style", wt.UINT),
        ("lpfnWndProc", WNDPROC),
        ("cbClsExtra", ctypes.c_int),
        ("cbWndExtra", ctypes.c_int),
        ("hInstance", wt.HINSTANCE),
        ("hIcon", wt.HICON),
        ("hCursor", wt.HANDLE),
        ("hbrBackground", wt.HBRUSH),
        ("lpszMenuName", wt.LPCWSTR),
        ("lpszClassName", wt.LPCWSTR),
    ]


class NOTIFYICONDATAW(ctypes.Structure):
    _fields_ = [
        ("cbSize", wt.DWORD),
        ("hWnd", wt.HWND),
        ("uID", wt.UINT),
        ("uFlags", wt.UINT),
        ("uCallbackMessage", wt.UINT),
        ("hIcon", wt.HICON),
        ("szTip", wt.WCHAR * 128),
        ("dwState", wt.DWORD),
        ("dwStateMask", wt.DWORD),
        ("szInfo", wt.WCHAR * 256),
        ("uTimeoutOrVersion", wt.UINT),
        ("szInfoTitle", wt.WCHAR * 64),
        ("dwInfoFlags", wt.DWORD),
        ("guidItem", ctypes.c_byte * 16),
        ("hBalloonIcon", wt.HICON),
    ]


def create_tray_hicon(state: str = "idle") -> int:
    size = 32
    ss = size * 4
    img = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if state == "playing":
        bg, ring = (6, 52, 42, 255), (16, 185, 129, 255)
    elif state == "warn":
        bg, ring = (64, 34, 8, 255), (251, 191, 36, 255)
    elif state == "done":
        bg, ring = (69, 10, 10, 255), (248, 113, 113, 255)
    else:
        bg, ring = (15, 23, 42, 255), (56, 189, 248, 255)
    d.rounded_rectangle([8, 8, ss - 8, ss - 8], radius=30, fill=bg, outline=ring, width=8)
    cx, cy = ss // 2, ss // 2
    d.ellipse([26, 26, ss - 26, ss - 26], outline=ring, width=8)
    d.line([(cx, cy), (cx, cy - 26)], fill=(248, 250, 252, 255), width=8)
    d.line([(cx, cy), (cx + 20, cy + 12)], fill=ring, width=7)
    rgba = img.resize((size, size), Image.Resampling.LANCZOS).convert("RGBA")

    w, h = rgba.size
    bgra = bytearray(w * h * 4)
    px = rgba.tobytes()
    stride = w * 4
    for y in range(h):
        sr = (h - 1 - y) * stride
        dr = y * stride
        for x in range(0, stride, 4):
            bgra[dr + x] = px[sr + x + 2]
            bgra[dr + x + 1] = px[sr + x + 1]
            bgra[dr + x + 2] = px[sr + x]
            bgra[dr + x + 3] = px[sr + x + 3]

    bmi = BITMAPINFOHEADER()
    bmi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bmi.biWidth = w
    bmi.biHeight = h
    bmi.biPlanes = 1
    bmi.biBitCount = 32
    bits = ctypes.c_void_p()
    hdc = user32.GetDC(0)
    hbm_c = gdi32.CreateDIBSection(hdc, ctypes.byref(bmi), 0, ctypes.byref(bits), None, 0)
    user32.ReleaseDC(0, hdc)
    ctypes.memmove(bits, bytes(bgra), len(bgra))
    hbm_m = gdi32.CreateBitmap(w, h, 1, 1, None)
    ii = ICONINFO(True, 0, 0, hbm_m, hbm_c)
    hicon = user32.CreateIconIndirect(ctypes.byref(ii))
    gdi32.DeleteObject(hbm_c)
    gdi32.DeleteObject(hbm_m)
    return hicon


def apply_win11_round_dark(hwnd: int):
    try:
        dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(ctypes.c_int(1)), 4)
        dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(ctypes.c_int(2)), 4)
        dwmapi.DwmSetWindowAttribute(hwnd, 34, ctypes.byref(ctypes.c_int(0x00554133)), 4)
    except Exception:
        pass


def fmt_mmss(seconds: int) -> str:
    s = max(0, int(seconds))
    m, sec = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{sec:02d}" if h else f"{m:02d}:{sec:02d}"


class MCPlayTimerApp:
    def __init__(self):
        self.cfg = load_records()
        self.running = True
        self.panel_visible = False

        # Live session state
        self.mc_hwnd: int | None = None
        self.mc_title: str = ""
        self.mc_in_world: bool = False
        self.world_entered_once: bool = False
        self.session_seconds: int = 0
        self.warn3_fired = False
        self.warn1_fired = False
        self.end_fired = False
        self.closing_now = False

        self.tray_hwnd = None
        self.current_hicon = None
        self.last_tray_state = ""
        self.balloon_queue: list[tuple[str, str, int]] = []
        self._tray_lock = threading.Lock()
        self._drag_x = 0
        self._drag_y = 0

        self.root = tk.Tk()
        self.root.title("MC 游玩计时管家")
        self.root.configure(bg=BG)
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.withdraw()

        self._build_ui()
        self.root.bind("<Escape>", lambda e: self.hide_panel())

        self._tray_ready = threading.Event()
        threading.Thread(target=self._run_tray_loop, daemon=True).start()
        self._tray_ready.wait(timeout=3.0)

        self.ime_guard = MCIMEGuard()
        self.ime_guard.enabled = bool(self.cfg.get("ime_lock", True))
        self.ime_guard.start()

        threading.Thread(target=self._monitor_loop, daemon=True).start()
        self.root.after(80, self.show_panel)

    def _build_ui(self):
        outer = tk.Frame(self.root, bg=BG, padx=20, pady=16)
        outer.pack(fill="both", expand=True)

        # Header
        hdr = tk.Frame(outer, bg=BG)
        hdr.pack(fill="x")
        hdr.bind("<ButtonPress-1>", self._start_drag)
        hdr.bind("<B1-Motion>", self._on_drag)

        t_lbl = tk.Label(hdr, text="MC 游玩计时管家", bg=BG, fg=TEXT, font=("Microsoft YaHei UI", 12, "bold"), cursor="fleur")
        t_lbl.pack(side="left")
        t_lbl.bind("<ButtonPress-1>", self._start_drag)
        t_lbl.bind("<B1-Motion>", self._on_drag)

        tk.Label(hdr, text=f"v{__version__}", bg=BG, fg="#64748B", font=("Segoe UI", 8)).pack(side="left", padx=(6, 0), pady=(3, 0))

        hide_btn = tk.Label(hdr, text="—", bg=BG, fg=MUTED, font=("Segoe UI", 11, "bold"), cursor="hand2", padx=7)
        hide_btn.pack(side="right")
        hide_btn.bind("<Button-1>", lambda e: self.hide_panel())
        hide_btn.bind("<Enter>", lambda e: hide_btn.config(fg=TEXT, bg="#1E293B"))
        hide_btn.bind("<Leave>", lambda e: hide_btn.config(fg=MUTED, bg=BG))

        # Status & live timer hero card
        hero = tk.Frame(outer, bg=CARD, padx=16, pady=14)
        hero.pack(fill="x", pady=(12, 12))

        self.status_badge = tk.Label(hero, text="⚪ 等待 HMCL 启动 Minecraft...", bg="#1E293B", fg="#CBD5E1", font=("Microsoft YaHei UI", 9, "bold"), padx=10, pady=3)
        self.status_badge.pack(anchor="w")

        self.clock_lbl = tk.Label(hero, text="30:00", bg=CARD, fg=TEXT, font=("Segoe UI", 34, "bold"))
        self.clock_lbl.pack(pady=(8, 2))

        self.sub_stat_lbl = tk.Label(hero, text="本次已玩 00:00  |  今日累计 00:00", bg=CARD, fg=MUTED, font=("Microsoft YaHei UI", 8))
        self.sub_stat_lbl.pack()

        # Countdown preset selector (5-minute steps up to 30 minutes)
        tk.Label(outer, text="单次游玩限时（进入世界才开始计时，主菜单/捏世界不扣时）", bg=BG, fg=MUTED, font=("Microsoft YaHei UI", 8), anchor="w").pack(fill="x", pady=(0, 6))

        presets_box = tk.Frame(outer, bg=BG)
        presets_box.pack(fill="x", pady=(0, 10))
        self.preset_btns: dict[int, tk.Label] = {}
        for row_vals in ((5, 10, 15), (20, 25, 30)):
            row = tk.Frame(presets_box, bg=BG)
            row.pack(fill="x", pady=2)
            for mins in row_vals:
                b = tk.Label(row, text=f"{mins} 分钟", bg=CARD, fg=TEXT, font=("Microsoft YaHei UI", 9, "bold"), cursor="hand2", padx=10, pady=6)
                b.pack(side="left", expand=True, fill="x", padx=3)
                b.bind("<Button-1>", lambda e, m=mins: self.set_limit_minutes(m))
                self.preset_btns[mins] = b

        # Enlarged custom minute input row
        cust = tk.Frame(outer, bg=CARD, padx=12, pady=8)
        cust.pack(fill="x", pady=(0, 12))
        tk.Label(cust, text="自定义时长（分钟）：", bg=CARD, fg="#E2E8F0", font=("Microsoft YaHei UI", 9, "bold")).pack(side="left")
        self.custom_var = tk.StringVar(value=str(self.cfg["limit_minutes"]))
        ent = tk.Entry(cust, textvariable=self.custom_var, width=6, bg=BG, fg=TEXT, insertbackground=TEXT, relief="flat", font=("Segoe UI", 13, "bold"), justify="center")
        ent.pack(side="left", padx=(6, 8), ipady=4)
        ent.bind("<Return>", lambda e: self.apply_custom_minutes())
        apply_btn = tk.Label(cust, text="确认应用", bg=BLUE, fg="#082F49", font=("Microsoft YaHei UI", 9, "bold"), cursor="hand2", padx=12, pady=6)
        apply_btn.pack(side="left")
        apply_btn.bind("<Button-1>", lambda e: self.apply_custom_minutes())

        reset_btn = tk.Label(cust, text="清零今日", bg=CARD, fg="#94A3B8", font=("Microsoft YaHei UI", 8), cursor="hand2", padx=6, pady=4)
        reset_btn.pack(side="right")
        reset_btn.bind("<Button-1>", lambda e: self.reset_today())

        # IME lock toggle card (anti-Sogou Shift switch)
        ime_row = tk.Frame(outer, bg=CARD, padx=10, pady=7)
        ime_row.pack(fill="x", pady=(0, 10))
        self.ime_var = tk.BooleanVar(value=bool(self.cfg.get("ime_lock", True)))
        tk.Checkbutton(
            ime_row,
            text="🔒 游戏时死锁纯英文输入法（防搜狗按 Shift 误切中文）",
            variable=self.ime_var,
            command=self.on_toggle_ime_lock,
            bg=CARD,
            fg="#E2E8F0",
            activebackground=CARD,
            activeforeground=TEXT,
            selectcolor=BG,
            font=("Microsoft YaHei UI", 8, "bold"),
            bd=0,
            highlightthickness=0,
            cursor="hand2",
        ).pack(anchor="w")

        # Footer: voice toggle + minimize to tray + quit
        footer = tk.Frame(outer, bg=BG)
        footer.pack(fill="x")

        self.voice_var = tk.BooleanVar(value=bool(self.cfg.get("voice", True)))
        tk.Checkbutton(
            footer, text="提前 3 分 / 1 分温柔语音提醒", variable=self.voice_var,
            command=self.on_toggle_voice, bg=BG, fg=MUTED, activebackground=BG,
            activeforeground=TEXT, selectcolor=CARD, font=("Microsoft YaHei UI", 8),
            bd=0, highlightthickness=0, cursor="hand2",
        ).pack(side="left")

        quit_lbl = tk.Label(footer, text="退出", bg=BG, fg="#64748B", font=("Microsoft YaHei UI", 8), cursor="hand2", padx=6, pady=2)
        quit_lbl.pack(side="right")
        quit_lbl.bind("<Button-1>", lambda e: self.quit_app())
        quit_lbl.bind("<Enter>", lambda e: quit_lbl.config(fg=RED))
        quit_lbl.bind("<Leave>", lambda e: quit_lbl.config(fg="#64748B"))

        self._render_ui()

    def _start_drag(self, event):
        self._drag_x = event.x_root - self.root.winfo_x()
        self._drag_y = event.y_root - self.root.winfo_y()

    def _on_drag(self, event):
        self.root.geometry(f"+{event.x_root - self._drag_x}+{event.y_root - self._drag_y}")

    def _position_bottom_right(self):
        self.root.update_idletasks()
        w = max(412, self.root.winfo_reqwidth())
        h = max(436, self.root.winfo_reqheight())
        rect = wt.RECT()
        user32.SystemParametersInfoW(48, 0, ctypes.byref(rect), 0)
        self.root.geometry(f"{w}x{h}+{rect.right - w - 18}+{rect.bottom - h - 16}")

    def show_panel(self):
        self._render_ui()
        self._position_bottom_right()
        self.root.deiconify()
        self.root.update_idletasks()
        hwnd = user32.GetParent(self.root.winfo_id()) or self.root.winfo_id()
        apply_win11_round_dark(hwnd)
        self.root.lift()
        self.panel_visible = True

    def hide_panel(self):
        self.root.withdraw()
        self.panel_visible = False

    def toggle_panel(self):
        if self.panel_visible:
            self.hide_panel()
        else:
            self.show_panel()

    def set_limit_minutes(self, mins: int):
        mins = max(1, min(300, int(mins)))
        self.cfg["limit_minutes"] = mins
        self.custom_var.set(str(mins))
        # Reset alerts if limit extended past current session
        rem = mins * 60 - self.session_seconds
        if rem > 180:
            self.warn3_fired = False
        if rem > 60:
            self.warn1_fired = False
        if rem > 0:
            self.end_fired = False
        save_records(self.cfg)
        self._render_ui()

    def apply_custom_minutes(self):
        try:
            m = int(self.custom_var.get().strip())
            self.set_limit_minutes(m)
        except ValueError:
            self.custom_var.set(str(self.cfg["limit_minutes"]))

    def reset_today(self):
        self.cfg["today_seconds"] = 0
        self.session_seconds = 0
        self.warn3_fired = False
        self.warn1_fired = False
        self.end_fired = False
        save_records(self.cfg)
        self._render_ui()

    def on_toggle_voice(self):
        self.cfg["voice"] = bool(self.voice_var.get())
        save_records(self.cfg)

    def on_toggle_ime_lock(self):
        val = bool(self.ime_var.get())
        self.cfg["ime_lock"] = val
        if hasattr(self, "ime_guard"):
            self.ime_guard.enabled = val
            if val:
                self.ime_guard._relock_evt.set()
        save_records(self.cfg)
        self._render_ui()

    def _tray_state(self) -> str:
        if not self.mc_hwnd or not self.mc_in_world:
            return "idle"
        rem = self.cfg["limit_minutes"] * 60 - self.session_seconds
        if rem <= 0:
            return "done"
        if rem <= 180:
            return "warn"
        return "playing"

    def _render_ui(self):
        limit_sec = self.cfg["limit_minutes"] * 60
        rem = max(0, limit_sec - self.session_seconds)

        if self.closing_now:
            self.status_badge.config(text="🛡 正在按 Esc 存盘并在 3 秒后安全退出...", bg=AMBER_BG, fg="#FCD34D")
            self.clock_lbl.config(text="保存中", fg="#FCD34D")
        elif self.mc_hwnd and not self.mc_in_world:
            ime_tag = " · 🔒英文" if self.cfg.get("ime_lock", True) else ""
            self.status_badge.config(text=f"🟡 主菜单 / 创建世界中（暂不计时）{ime_tag}", bg=AMBER_BG, fg="#FCD34D")
            self.clock_lbl.config(text=fmt_mmss(rem), fg="#FCD34D")
        elif self.mc_hwnd and self.mc_in_world:
            ime_tag = " · 🔒英文" if self.cfg.get("ime_lock", True) else ""
            if rem <= 0:
                self.status_badge.config(text=f"⏰ 时间已到 · 已进世界{ime_tag}", bg=RED_BG, fg="#FCA5A5")
                self.clock_lbl.config(text="00:00", fg=RED)
            elif rem <= 180:
                self.status_badge.config(text=f"⏳ 即将到点 · 计时中{ime_tag}", bg=AMBER_BG, fg="#FCD34D")
                self.clock_lbl.config(text=fmt_mmss(rem), fg="#FBBF24")
            else:
                self.status_badge.config(text=f"🟢 已进入世界 · 计时中{ime_tag}", bg=GREEN_BG, fg="#6EE7B7")
                self.clock_lbl.config(text=fmt_mmss(rem), fg="#6EE7B7")
        else:
            self.status_badge.config(text="⚪ 等待启动 Minecraft 游戏（HMCL 不计时）", bg="#1E293B", fg="#CBD5E1")
            self.clock_lbl.config(text=fmt_mmss(limit_sec), fg=TEXT)

        self.sub_stat_lbl.config(
            text=f"本次已玩 {fmt_mmss(self.session_seconds)}   |   今日累计 {fmt_mmss(self.cfg['today_seconds'])}"
        )

        # Highlight selected preset
        cur_m = self.cfg["limit_minutes"]
        for m, btn in self.preset_btns.items():
            if m == cur_m:
                btn.config(bg=BLUE, fg="#082F49")
            else:
                btn.config(bg=CARD, fg=TEXT)

    def _show_big_alert_popup(self, title: str, msg: str, color: str):
        win = tk.Toplevel(self.root)
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        win.configure(bg=BG)
        frm = tk.Frame(win, bg=BG, padx=24, pady=18, highlightbackground=color, highlightthickness=2)
        frm.pack()
        tk.Label(frm, text=title, bg=BG, fg=color, font=("Microsoft YaHei UI", 14, "bold")).pack(pady=(0, 6))
        tk.Label(frm, text=msg, bg=BG, fg=TEXT, font=("Microsoft YaHei UI", 10), justify="center").pack(pady=(0, 14))
        ok_b = tk.Label(frm, text="我知道啦", bg=color, fg="#082F49", font=("Microsoft YaHei UI", 9, "bold"), cursor="hand2", padx=20, pady=6)
        ok_b.pack()
        ok_b.bind("<Button-1>", lambda e: win.destroy())
        win.update_idletasks()
        sw, sh = win.winfo_screenwidth(), win.winfo_screenheight()
        ww, wh = win.winfo_reqwidth(), win.winfo_reqheight()
        win.geometry(f"+{(sw - ww)//2}+{(sh - wh)//3}")
        apply_win11_round_dark(user32.GetParent(win.winfo_id()) or win.winfo_id())
        win.after(15000, lambda: win.destroy() if win.winfo_exists() else None)

    def _queue_balloon(self, title: str, msg: str, flags: int = NIIF_INFO):
        self.balloon_queue.append((title, msg, flags))
        if self.tray_hwnd:
            user32.PostMessageW(self.tray_hwnd, WM_NOTIFY_BALLOON, 0, 0)

    def _monitor_loop(self):
        last_save = time.time()
        while self.running:
            time.sleep(1.0)
            if not self.running:
                break

            # Day rollover check
            today = datetime.date.today().isoformat()
            if self.cfg.get("date") != today:
                self.cfg["date"] = today
                self.cfg["today_seconds"] = 0
                save_records(self.cfg)

            hwnd, title, in_world = find_minecraft_window()
            if hasattr(self, "ime_guard"):
                self.ime_guard.set_mc_hwnd(hwnd)

            if hwnd:
                if not self.mc_hwnd:
                    # Minecraft client just started (in main menu / loading)
                    self.mc_hwnd = hwnd
                    self.mc_title = title
                    self.mc_in_world = in_world
                    self.world_entered_once = False
                    self.session_seconds = 0
                    self.warn3_fired = False
                    self.warn1_fired = False
                    self.end_fired = False
                    self.closing_now = False
                    if in_world:
                        self.world_entered_once = True
                        self._queue_balloon("已进入世界，开始计时", f"本次限时 {self.cfg['limit_minutes']} 分钟。", NIIF_INFO)
                else:
                    self.mc_hwnd = hwnd
                    self.mc_title = title
                    was_in_world = self.mc_in_world
                    self.mc_in_world = in_world
                    if in_world and not was_in_world and not self.world_entered_once:
                        self.world_entered_once = True
                        self._queue_balloon("已进入世界，开始计时", f"本次限时 {self.cfg['limit_minutes']} 分钟（主菜单与建世界不扣时）。", NIIF_INFO)
                    if in_world:
                        self.session_seconds += 1
                        self.cfg["today_seconds"] += 1

                limit_sec = self.cfg["limit_minutes"] * 60
                rem = limit_sec - self.session_seconds

                # Only fire countdown alerts while actually in a world
                if in_world:
                    # 3-minute heads-up (only if total limit >= 5 min)
                    if limit_sec >= 300 and rem <= 180 and rem > 60 and not self.warn3_fired:
                        self.warn3_fired = True
                        self._queue_balloon("还有 3 分钟哦！", "准备收尾、回家放好东西吧。", NIIF_INFO)
                        if self.cfg.get("voice"):
                            play_voice_async("warn3")

                    # 1-minute heads-up (only if total limit >= 2 min)
                    if limit_sec >= 120 and rem <= 60 and rem > 0 and not self.warn1_fired:
                        self.warn1_fired = True
                        self._queue_balloon("最后 1 分钟！", "快找个安全地方站好准备保存啦。", NIIF_WARNING)
                        if self.cfg.get("voice"):
                            play_voice_async("warn1")

                    # Time's up! Always auto pause, save (Esc + 3s) and safely close
                    if rem <= 0 and not self.end_fired:
                        self.end_fired = True
                        save_records(self.cfg)
                        self.closing_now = True
                        self._queue_balloon("时间到，正在安全保存世界", "已自动按 Esc 暂停存盘，3 秒后安全退出游戏。", NIIF_WARNING)
                        if self.cfg.get("voice"):
                            play_voice_async("end_auto")
                        target_hwnd = self.mc_hwnd
                        def _do_close():
                            graceful_pause_save_and_close(target_hwnd)
                            time.sleep(1.0)
                            self.closing_now = False
                            self.root.after(0, lambda: self._show_big_alert_popup(
                                "🛡 已安全保存并结束游戏",
                                f"本次游玩 {self.cfg['limit_minutes']} 分钟结束，\n世界已自动存盘关闭，起来活动一下吧！",
                                GREEN,
                            ))
                        threading.Thread(target=_do_close, daemon=True).start()

                if time.time() - last_save >= 15.0:
                    last_save = time.time()
                    save_records(self.cfg)
            else:
                if self.mc_hwnd:
                    # Minecraft closed!
                    played = self.session_seconds
                    entered = self.world_entered_once
                    self.mc_hwnd = None
                    self.mc_title = ""
                    self.mc_in_world = False
                    self.world_entered_once = False
                    self.closing_now = False
                    save_records(self.cfg)
                    if entered and played > 0:
                        self._queue_balloon("Minecraft 已关闭，计时结束", f"本次游玩 {fmt_mmss(played)}，今日累计 {fmt_mmss(self.cfg['today_seconds'])}。", NIIF_INFO)

            if self.tray_hwnd:
                user32.PostMessageW(self.tray_hwnd, WM_TRAY_UPDATE, 0, 0)
            if self.panel_visible:
                self.root.after(0, self._render_ui)

    def _make_tip(self) -> str:
        if self.mc_hwnd and self.mc_in_world:
            rem = max(0, self.cfg["limit_minutes"] * 60 - self.session_seconds)
            return f"MC 世界计时中 · 剩余 {fmt_mmss(rem)} | 今日 {fmt_mmss(self.cfg['today_seconds'])}"[:126]
        if self.mc_hwnd and not self.mc_in_world:
            return f"MC 主菜单/建世界中（暂不计时）| 今日 {fmt_mmss(self.cfg['today_seconds'])}"[:126]
        return f"MC 游玩计时管家 · 等待进游戏 | 今日 {fmt_mmss(self.cfg['today_seconds'])}"[:126]

    def _update_tray(self):
        if not self.tray_hwnd:
            return
        with self._tray_lock:
            st = self._tray_state()
            nid = NOTIFYICONDATAW()
            nid.cbSize = ctypes.sizeof(NOTIFYICONDATAW)
            nid.hWnd = self.tray_hwnd
            nid.uID = 1
            nid.uFlags = NIF_TIP
            nid.szTip = self._make_tip()
            if st != self.last_tray_state:
                self.last_tray_state = st
                new_ic = create_tray_hicon(st)
                nid.uFlags |= NIF_ICON
                nid.hIcon = new_ic
                shell32.Shell_NotifyIconW(NIM_MODIFY, ctypes.byref(nid))
                if self.current_hicon:
                    user32.DestroyIcon(self.current_hicon)
                self.current_hicon = new_ic
            else:
                shell32.Shell_NotifyIconW(NIM_MODIFY, ctypes.byref(nid))

    def _show_balloon_now(self):
        if not self.tray_hwnd or not self.balloon_queue:
            return
        title, msg, flags = self.balloon_queue.pop(0)
        nid = NOTIFYICONDATAW()
        nid.cbSize = ctypes.sizeof(NOTIFYICONDATAW)
        nid.hWnd = self.tray_hwnd
        nid.uID = 1
        nid.uFlags = NIF_INFO
        nid.szInfoTitle = title[:62]
        nid.szInfo = msg[:254]
        nid.dwInfoFlags = flags
        shell32.Shell_NotifyIconW(NIM_MODIFY, ctypes.byref(nid))

    def _show_menu(self):
        menu = user32.CreatePopupMenu()
        user32.AppendMenuW(menu, MF_STRING | MF_GRAYED, 0, self._make_tip()[:60])
        user32.AppendMenuW(menu, MF_SEPARATOR, 0, None)
        user32.AppendMenuW(menu, MF_STRING, ID_OPEN, "打开计时面板")
        user32.AppendMenuW(menu, MF_STRING, ID_EXIT, "退出 MC 游玩计时管家")
        pt = wt.POINT()
        user32.GetCursorPos(ctypes.byref(pt))
        user32.SetForegroundWindow(self.tray_hwnd)
        cmd = user32.TrackPopupMenu(menu, TPM_RIGHTBUTTON | TPM_RETURNCMD, pt.x, pt.y, 0, self.tray_hwnd, None)
        user32.DestroyMenu(menu)
        if cmd == ID_OPEN:
            self.root.after(0, self.show_panel)
        elif cmd == ID_EXIT:
            self.root.after(0, self.quit_app)

    def _run_tray_loop(self):
        hinst = kernel32.GetModuleHandleW(None)

        def wnd_proc(hwnd, msg, wp, lp):
            if msg == WM_TRAY:
                if lp == WM_LBUTTONUP:
                    self.root.after(0, self.toggle_panel)
                elif lp in (WM_RBUTTONUP, WM_CONTEXTMENU):
                    self._show_menu()
                return 0
            if msg == WM_SHOW_PANEL:
                self.root.after(0, self.show_panel)
                return 0
            if msg == WM_TRAY_UPDATE:
                self._update_tray()
                return 0
            if msg == WM_NOTIFY_BALLOON:
                self._show_balloon_now()
                return 0
            if msg == WM_DESTROY:
                user32.PostQuitMessage(0)
                return 0
            return user32.DefWindowProcW(hwnd, msg, wp, lp)

        self._wndproc_ref = WNDPROC(wnd_proc)
        wc = WNDCLASSW()
        wc.lpfnWndProc = self._wndproc_ref
        wc.hInstance = hinst
        wc.lpszClassName = TRAY_CLASS_NAME
        user32.RegisterClassW(ctypes.byref(wc))

        hwnd = user32.CreateWindowExW(0, TRAY_CLASS_NAME, "MCPlayTimer", 0, 0, 0, 0, 0, None, None, hinst, None)
        self.tray_hwnd = hwnd
        self.current_hicon = create_tray_hicon("idle")
        self.last_tray_state = "idle"
        nid = NOTIFYICONDATAW()
        nid.cbSize = ctypes.sizeof(NOTIFYICONDATAW)
        nid.hWnd = hwnd
        nid.uID = 1
        nid.uFlags = NIF_MESSAGE | NIF_ICON | NIF_TIP
        nid.uCallbackMessage = WM_TRAY
        nid.hIcon = self.current_hicon
        nid.szTip = self._make_tip()
        shell32.Shell_NotifyIconW(NIM_ADD, ctypes.byref(nid))
        self._tray_ready.set()

        msg = wt.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))

        shell32.Shell_NotifyIconW(NIM_DELETE, ctypes.byref(nid))
        if self.current_hicon:
            user32.DestroyIcon(self.current_hicon)

    def quit_app(self):
        self.running = False
        if hasattr(self, "ime_guard"):
            self.ime_guard.stop()
        save_records(self.cfg)
        if self.tray_hwnd:
            user32.PostMessageW(self.tray_hwnd, WM_DESTROY, 0, 0)
        try:
            self.root.quit()
            self.root.destroy()
        except Exception:
            pass

    def run(self):
        self.root.mainloop()


def main():
    try:
        user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
    except Exception:
        pass
    mutex = kernel32.CreateMutexW(None, False, MUTEX_NAME)
    if kernel32.GetLastError() == 183:
        existing = user32.FindWindowW(TRAY_CLASS_NAME, None)
        if existing:
            user32.PostMessageW(existing, WM_SHOW_PANEL, 0, 0)
        return
    MCPlayTimerApp().run()


if __name__ == "__main__":
    main()
