"""
Clock widget for Terminal Chibis.
Renders a glowing digital clock panel with shadows.
"""

from datetime import datetime
from typing import Tuple

class ClockWidget:
    def __init__(self):
        pass

    def render_into(self, renderer, row: int, col_start: int, stage_color: Tuple[int, int, int]):
        """Render the clock widget card at target coordinates."""
        now = datetime.now()
        time_str = now.strftime("%H:%M:%S")
        date_str = now.strftime("%a %b %d").upper()

        shadow_color = (60, 64, 72)
        date_padded = f" {date_str} ".center(12)

        # Row 1: ╔══ 14:37:22 ══╗ ▒
        renderer.draw_text(col_start, row, f"╔══ {time_str} ══╗", fg=stage_color)
        renderer.draw_cell(col_start + 16, row, "▒", fg=shadow_color)

        # Row 2: ║  MON MAY 17  ║ ▓
        renderer.draw_text(col_start, row + 1, f"║ {date_padded} ║", fg=stage_color)
        renderer.draw_cell(col_start + 16, row + 1, "▓", fg=shadow_color)

        # Row 3: ╚══════════════╝ ▓
        renderer.draw_text(col_start, row + 2, "╚══════════════╝", fg=stage_color)
        renderer.draw_cell(col_start + 16, row + 2, "▓", fg=shadow_color)

        # Row 4:  ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ (Bottom drop shadow)
        renderer.draw_text(col_start + 1, row + 3, "▓" * 16, fg=shadow_color)
