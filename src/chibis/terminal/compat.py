"""
Cross-platform terminal compatibility layer.

Handles:
- Alternate screen buffer management
- Raw mode (Unix) / Virtual Terminal Processing (Windows)
- Terminal size detection
- Graceful cleanup on crash/exit
"""

import os
import sys
import signal
import atexit

# Windows console API constants
_STD_OUTPUT_HANDLE = -11
_ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004
_ENABLE_PROCESSED_OUTPUT = 0x0001


class TerminalMode:
    """
    Context manager for terminal alternate screen + raw input mode.
    Ensures terminal is always restored, even on crash.
    """

    def __init__(self):
        self._old_settings = None
        self._is_windows = (sys.platform == "win32")
        self._old_out_mode = None
        self._entered = False

    def enter(self):
        """Enter alternate screen, hide cursor, clear screen."""
        if self._entered:
            return

        # Register cleanup handlers BEFORE entering alt screen
        atexit.register(self._emergency_exit)
        if hasattr(signal, "SIGINT"):
            self._old_sigint = signal.getsignal(signal.SIGINT)
            signal.signal(signal.SIGINT, self._signal_handler)
        if hasattr(signal, "SIGTERM"):
            self._old_sigterm = signal.getsignal(signal.SIGTERM)
            signal.signal(signal.SIGTERM, self._signal_handler)

        # Enter alternate screen buffer, hide cursor, clear
        sys.stdout.write("\033[?1049h\033[?25l\033[2J")
        sys.stdout.flush()
        self._entered = True

        if self._is_windows:
            self._setup_windows()
        else:
            self._setup_unix()

    def exit(self):
        """Restore terminal settings, show cursor, leave alternate screen."""
        if not self._entered:
            return
        self._entered = False

        if self._is_windows:
            self._teardown_windows()
        else:
            self._teardown_unix()

        # Show cursor, leave alternate screen
        sys.stdout.write("\033[?25h\033[?1049l")
        sys.stdout.flush()

        # Deregister cleanup
        atexit.unregister(self._emergency_exit)

    def _setup_windows(self):
        """Enable Virtual Terminal Processing on Windows."""
        try:
            import ctypes
            from ctypes import wintypes
            kernel32 = ctypes.windll.kernel32
            h_out = kernel32.GetStdHandle(_STD_OUTPUT_HANDLE)
            if h_out and h_out != -1:
                out_mode = wintypes.DWORD()
                if kernel32.GetConsoleMode(h_out, ctypes.byref(out_mode)):
                    self._old_out_mode = out_mode.value
                    new_mode = out_mode.value | _ENABLE_VIRTUAL_TERMINAL_PROCESSING
                    kernel32.SetConsoleMode(h_out, new_mode)
        except Exception:
            pass

    def _teardown_windows(self):
        """Restore Windows console mode."""
        if self._old_out_mode is not None:
            try:
                import ctypes
                kernel32 = ctypes.windll.kernel32
                h_out = kernel32.GetStdHandle(_STD_OUTPUT_HANDLE)
                if h_out and h_out != -1:
                    kernel32.SetConsoleMode(h_out, self._old_out_mode)
            except Exception:
                pass

    def _setup_unix(self):
        """Enter raw mode on Unix-like systems."""
        try:
            import tty
            import termios
            self._old_settings = termios.tcgetattr(sys.stdin)
            tty.setraw(sys.stdin.fileno())
        except Exception:
            pass

    def _teardown_unix(self):
        """Restore Unix terminal settings."""
        if self._old_settings is not None:
            try:
                import termios
                termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, self._old_settings)
            except Exception:
                pass

    def _signal_handler(self, signum, frame):
        """Handle SIGINT/SIGTERM gracefully."""
        self.exit()
        sys.exit(0)

    def _emergency_exit(self):
        """Last-resort cleanup registered with atexit."""
        if self._entered:
            try:
                self.exit()
            except Exception:
                # Absolute last resort: just try to show cursor and leave alt screen
                try:
                    sys.stdout.write("\033[?25h\033[?1049l")
                    sys.stdout.flush()
                except Exception:
                    pass

    def __enter__(self):
        self.enter()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.exit()


def get_terminal_size() -> tuple:
    """Returns (columns, lines) of the terminal, with fallback defaults."""
    try:
        size = os.get_terminal_size()
        return size.columns, size.lines
    except Exception:
        return 80, 24
