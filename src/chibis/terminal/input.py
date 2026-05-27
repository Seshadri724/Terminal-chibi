"""
Non-blocking keyboard input polling.

Cross-platform: uses msvcrt on Windows, select+termios on Unix.
"""

import sys


def poll_key() -> str | None:
    """
    Non-blocking key read.
    Returns a key string ('a', 'left', 'space', 'q', etc.) or None if no key pressed.
    """
    if sys.platform == "win32":
        return _poll_key_windows()
    else:
        return _poll_key_unix()


def _poll_key_windows() -> str | None:
    """Windows non-blocking key poll using msvcrt."""
    import msvcrt
    if not msvcrt.kbhit():
        return None

    ch = msvcrt.getch()

    # Handle extended key codes (arrow keys, function keys)
    if ch in (b"\x00", b"\xe0"):
        if msvcrt.kbhit():
            ch2 = msvcrt.getch()
            _EXTENDED = {b"H": "up", b"P": "down", b"K": "left", b"M": "right"}
            return _EXTENDED.get(ch2)
        return None

    try:
        char = ch.decode("utf-8", errors="ignore")
    except Exception:
        return None

    # Normalize special characters
    if char == "\r":
        return "enter"
    if char == " ":
        return "space"
    if char == "\x03":
        return "ctrl-c"
    if char == "\x1b":
        return "escape"
    if char == "\t":
        return "tab"

    return char


def _poll_key_unix() -> str | None:
    """Unix non-blocking key poll using select."""
    import select

    if not select.select([sys.stdin], [], [], 0)[0]:
        return None

    ch = sys.stdin.read(1)

    if ch == "\033":
        # Potential escape sequence
        if select.select([sys.stdin], [], [], 0.05)[0]:
            ch2 = sys.stdin.read(1)
            if ch2 == "[":
                if select.select([sys.stdin], [], [], 0.05)[0]:
                    ch3 = sys.stdin.read(1)
                    _CSI = {"A": "up", "B": "down", "D": "left", "C": "right"}
                    return _CSI.get(ch3)
        return "escape"

    if ch == " ":
        return "space"
    if ch == "\r" or ch == "\n":
        return "enter"
    if ch == "\t":
        return "tab"
    if ch == "\x03":
        return "ctrl-c"

    return ch
