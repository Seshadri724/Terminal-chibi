"""
ANSI escape sequence helpers and color utilities.

Provides helper functions for terminal output formatting:
- RGB foreground/background colors
- Cursor positioning
- Screen clearing
- Reset sequences
"""


def fg_rgb(r: int, g: int, b: int) -> str:
    """Set foreground color using 24-bit RGB."""
    return f"\033[38;2;{r};{g};{b}m"


def bg_rgb(r: int, g: int, b: int) -> str:
    """Set background color using 24-bit RGB."""
    return f"\033[48;2;{r};{g};{b}m"


def reset() -> str:
    """Reset all terminal formatting."""
    return "\033[0m"


def move_cursor(row: int, col: int) -> str:
    """Move cursor to row, col (1-indexed)."""
    return f"\033[{row};{col}H"


def hide_cursor() -> str:
    """Hide the terminal cursor."""
    return "\033[?25l"


def show_cursor() -> str:
    """Show the terminal cursor."""
    return "\033[?25h"


def clear_screen() -> str:
    """Clear the entire screen."""
    return "\033[2J"


def clear_line() -> str:
    """Clear the current line."""
    return "\033[2K"


def dim() -> str:
    """Apply dim/faint text attribute."""
    return "\033[2m"


def bold() -> str:
    """Apply bold text attribute."""
    return "\033[1m"


def italic() -> str:
    """Apply italic text attribute."""
    return "\033[3m"
