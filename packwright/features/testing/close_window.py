import ctypes
import sys
from ctypes import wintypes


def main() -> None:
    """Asks every open test game window to close, so the world is saved. Windows only."""
    if sys.platform != 'win32':
        sys.exit('this tool runs on Windows only')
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
    for h in found:
        u.PostMessageW(h, 0x0010, 0, 0)  # WM_CLOSE = graceful close, world saves
    print('closed', len(found))


if __name__ == '__main__':
    main()
