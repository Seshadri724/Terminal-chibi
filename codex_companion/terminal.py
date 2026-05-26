import os
import sys
import time

# Windows console API constants
STD_OUTPUT_HANDLE = -11
ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004
ENABLE_PROCESSED_OUTPUT = 0x0001
ENABLE_WRAP_AT_EOL_OUTPUT = 0x0002

class TerminalMode:
    def __init__(self):
        self.old_settings = None
        self.is_windows = (sys.platform == 'win32')
        self.old_out_mode = None

    def enter(self):
        # Enters alternate screen, hides cursor, and clears screen
        sys.stdout.write("\033[?1049h\033[?25l\033[2J")
        sys.stdout.flush()

        if self.is_windows:
            import ctypes
            from ctypes import wintypes
            kernel32 = ctypes.windll.kernel32
            hOut = kernel32.GetStdHandle(STD_OUTPUT_HANDLE)
            if hOut != -1:
                out_mode = wintypes.DWORD()
                if kernel32.GetConsoleMode(hOut, ctypes.byref(out_mode)):
                    self.old_out_mode = out_mode.value
                    new_mode = out_mode.value | ENABLE_VIRTUAL_TERMINAL_PROCESSING
                    kernel32.SetConsoleMode(hOut, new_mode)
        else:
            # Unix-like raw mode
            import tty
            import termios
            try:
                self.old_settings = termios.tcgetattr(sys.stdin)
                tty.setraw(sys.stdin.fileno())
            except Exception:
                pass

    def exit(self):
        # Restores settings, shows cursor, exits alternate screen
        if self.is_windows:
            if self.old_out_mode is not None:
                import ctypes
                kernel32 = ctypes.windll.kernel32
                hOut = kernel32.GetStdHandle(STD_OUTPUT_HANDLE)
                if hOut != -1:
                    kernel32.SetConsoleMode(hOut, self.old_out_mode)
        else:
            import termios
            if self.old_settings is not None:
                try:
                    termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, self.old_settings)
                except Exception:
                    pass

        sys.stdout.write("\033[?25h\033[?1049l")
        sys.stdout.flush()

    def __enter__(self):
        self.enter()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.exit()

def get_terminal_size():
    try:
        size = os.get_terminal_size()
        return size.columns, size.lines
    except Exception:
        return 80, 24

def poll_key():
    """Non-blocking key read. Returns key string or None."""
    if sys.platform == 'win32':
        import msvcrt
        if msvcrt.kbhit():
            ch = msvcrt.getch()
            # Handle special keys
            if ch in (b'\x00', b'\xe0'):
                if msvcrt.kbhit():
                    ch2 = msvcrt.getch()
                    if ch2 == b'H': return 'up'
                    if ch2 == b'P': return 'down'
                    if ch2 == b'K': return 'left'
                    if ch2 == b'M': return 'right'
            try:
                # Ctrl+C is usually \x03
                char = ch.decode('utf-8', errors='ignore')
                if char == '\r':
                    return '\n'
                return char
            except Exception:
                return None
        return None
    else:
        import select
        if select.select([sys.stdin], [], [], 0)[0]:
            ch = sys.stdin.read(1)
            if ch == '\033':
                # Parse escape sequence
                if select.select([sys.stdin], [], [], 0.05)[0]:
                    ch2 = sys.stdin.read(1)
                    if ch2 == '[':
                        if select.select([sys.stdin], [], [], 0.05)[0]:
                            ch3 = sys.stdin.read(1)
                            if ch3 == 'A': return 'up'
                            if ch3 == 'B': return 'down'
                            if ch3 == 'D': return 'left'
                            if ch3 == 'C': return 'right'
            return ch
        return None

def fg_rgb(r, g, b):
    return f"\033[38;2;{r};{g};{b}m"

def bg_rgb(r, g, b):
    return f"\033[48;2;{r};{g};{b}m"

def reset_seq():
    return "\033[0m"
