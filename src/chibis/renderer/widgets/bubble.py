"""
Speech bubble widget for Terminal Chibis.
Renders text bubbles with typewriter animation, custom wrap width, and drop shadows.
"""

from typing import List, Tuple

def wrap_text(text: str, max_width: int) -> List[str]:
    """Wraps lines of text to fit within a given maximum width."""
    lines = []
    for paragraph in text.split('\n'):
        words = paragraph.split(' ')
        current_line = []
        current_len = 0
        for word in words:
            if not word and not current_line:
                continue
            word_len = len(word)
            space_len = 1 if current_line else 0
            if current_len + space_len + word_len <= max_width:
                current_line.append(word)
                current_len += space_len + word_len
            else:
                if current_line:
                    lines.append(" ".join(current_line))
                current_line = [word]
                current_len = word_len
        if current_line:
            lines.append(" ".join(current_line))
    return lines

class SpeechBubble:
    def __init__(self):
        self.message: str = ""
        self.active: bool = False
        self.typewriter_idx: float = 0.0
        self.speed: float = 1.5  # Characters per frame
        self.timer: int = 0      # Frame timer to auto-close
        self.max_duration: int = 60 # Auto-close timeout in frames

    def set_message(self, msg: str, speed: float = 1.5, duration: int = 60):
        """Set a message to display and start typewriter effect."""
        self.message = msg
        self.active = True
        self.typewriter_idx = 0.0
        self.speed = speed
        self.timer = 0
        self.max_duration = duration

    def update(self):
        """Tick typing animation and handles auto-close timing."""
        if not self.active:
            return
        if self.typewriter_idx < len(self.message):
            self.typewriter_idx += self.speed
            if self.typewriter_idx > len(self.message):
                self.typewriter_idx = float(len(self.message))
        else:
            self.timer += 1
            if self.timer >= self.max_duration:
                self.active = False

    def render_into(self, renderer, start_row: int, start_col: int, max_width: int, stage_color: Tuple[int, int, int]):
        """Render the speech bubble frame into the terminal renderer."""
        if not self.active or not self.message:
            return

        # 1. Wrap full text
        full_lines = wrap_text(self.message, max_width)
        if not full_lines:
            return

        inner_width = max(len(l) for l in full_lines)
        inner_width = max(inner_width, 10) # Minimum bubble size

        # 2. Slice text based on typewriter progress
        typed = int(self.typewriter_idx)
        visible_lines = []
        chars_remaining = typed

        for line in full_lines:
            if chars_remaining >= len(line):
                visible_lines.append(line)
                chars_remaining -= len(line)
            elif chars_remaining > 0:
                # Add typing indicator if typing is in progress
                cursor = "█" if (int(self.typewriter_idx) % 4 < 2) else " "
                chunk = line[:chars_remaining]
                padding = " " * (inner_width - len(chunk))
                visible_lines.append(chunk + cursor + padding[1:])
                chars_remaining = 0
            else:
                visible_lines.append(" " * inner_width)

        # If fully typed, draw a blinking arrow indicator in the bottom right corner
        if typed >= len(self.message) and (self.timer % 6 < 3):
            if visible_lines:
                last_line = visible_lines[-1]
                if len(last_line) == inner_width:
                    visible_lines[-1] = last_line[:-1] + "▾"

        shadow_color = (45, 48, 55)

        # Draw Header: ╭────────────────╮ ▒
        renderer.draw_text(start_col, start_row, f"╭{'─' * (inner_width + 2)}╮", fg=stage_color)
        renderer.draw_cell(start_col + inner_width + 4, start_row, "▒", fg=shadow_color)

        # Draw Lines: │ text             │ ▓
        for idx, line in enumerate(visible_lines):
            r = start_row + 1 + idx
            padded_line = line.ljust(inner_width)
            renderer.draw_text(start_col, r, f"│ {padded_line} │", fg=stage_color)
            renderer.draw_cell(start_col + inner_width + 4, r, "▓", fg=shadow_color)

        # Draw Footer: ╰────────────────╯ ▓
        f_row = start_row + len(visible_lines) + 1
        renderer.draw_text(start_col, f_row, f"╰{'─' * (inner_width + 2)}╯", fg=stage_color)
        renderer.draw_cell(start_col + inner_width + 4, f_row, "▓", fg=shadow_color)

        # Draw Tail pointer pointing down
        t_row = f_row + 1
        tail_col = start_col + (inner_width + 4) // 2
        renderer.draw_cell(tail_col, t_row, "▼", fg=stage_color)

        # Draw Bottom Drop Shadow:  ▓▓▓▓▓▓▓▓▓▓
        s_row = f_row + 1
        renderer.draw_text(start_col + 2, s_row, "▓" * (inner_width + 3), fg=shadow_color)
