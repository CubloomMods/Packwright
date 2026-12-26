import ctypes
import sys
import time
from ctypes import wintypes

from PIL import ImageGrab


def main() -> None:
    """Saves a screenshot of the test game window to the given path. Windows only."""
    if sys.platform != 'win32':
        sys.exit('this tool runs on Windows only')
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
    u = ctypes.windll.user32
    found: list[int] = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def cb(h: int, _lparam: int) -> bool:
        """Called by Windows for each window; remembers the Minecraft ones."""
        n = u.GetWindowTextLengthW(h)
        if n and u.IsWindowVisible(h):
            b = ctypes.create_unicode_buffer(n + 1)
            u.GetWindowTextW(h, b, n + 1)
            if b.value.startswith('Minecraft NeoForge'):
                found.append(h)
        return True

    u.EnumWindows(cb, 0)
    if not found:
        print('no window')
        sys.exit(1)
    h = found[0]
    u.ShowWindow(h, 9)
    u.SetForegroundWindow(h)

    time.sleep(2.5)
    r = wintypes.RECT()
    u.GetWindowRect(h, ctypes.byref(r))
    ImageGrab.grab(bbox=(r.left, r.top, r.right, r.bottom), all_screens=True).save(sys.argv[1])
    print('saved', r.left, r.top, r.right, r.bottom)


if __name__ == '__main__':
    main()
