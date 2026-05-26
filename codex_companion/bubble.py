from .terminal import fg_rgb, reset_seq

def wrap_text(text, max_width):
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
        self.message = ""
        self.active = False
        self.typewriter_idx = 0.0
        self.speed = 1.5  # Characters per frame
        self.timer = 0    # Frame timer to auto-close
        self.max_duration = 60  # Auto-close after 5 seconds at 12 FPS

    def set_message(self, msg, speed=1.5, duration=60):
        self.message = msg
        self.active = True
        self.typewriter_idx = 0.0
        self.speed = speed
        self.timer = 0
        self.max_duration = duration

    def update(self):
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

    def render_into(self, buf, start_row, start_col, max_width, stage_color):
        """
        Renders the speech bubble with borders and shadow.
        """
        if not self.active or not self.message:
            return

        # 1. Wrap full text to define dimensions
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
            # We treat spaces as characters, but they don't count towards line wraps here
            # Since line is pre-wrapped, we just display the portion of characters
            if chars_remaining >= len(line):
                visible_lines.append(line)
                chars_remaining -= len(line)
            elif chars_remaining > 0:
                # Add cursor if still typing
                cursor = "█" if (int(self.typewriter_idx) % 4 < 2) else " "
                chunk = line[:chars_remaining]
                padding = " " * (inner_width - len(chunk))
                visible_lines.append(chunk + cursor + padding[1:])
                chars_remaining = 0
            else:
                visible_lines.append(" " * inner_width)

        # If fully typed, no cursor
        if typed >= len(self.message) and (self.timer % 6 < 3):
            # Blinking arrow indicator at bottom right of bubble to show it's done
            if visible_lines:
                last_line = visible_lines[-1]
                if len(last_line) == inner_width:
                    visible_lines[-1] = last_line[:-1] + "▾"

        glow = fg_rgb(*stage_color)
        reset = reset_seq()
        shadow_color = fg_rgb(45, 48, 55)

        # Header: ╭────────────────╮
        buf.append(f"\033[{start_row};{start_col}H{glow}╭{'─' * (inner_width + 2)}╮{shadow_color}▒{reset}")

        # Lines: │ text             │
        for idx, line in enumerate(visible_lines):
            r = start_row + 1 + idx
            padded_line = line.ljust(inner_width)
            buf.append(f"\033[{r};{start_col}H{glow}│ {padded_line} │{shadow_color}▓{reset}")

        # Footer: ╰────────────────╯
        f_row = start_row + len(visible_lines) + 1
        buf.append(f"\033[{f_row};{start_col}H{glow}╰{'─' * (inner_width + 2)}╯{shadow_color}▓{reset}")

        # Tail: Draw pointer pointing down. Position centered under bubble
        t_row = f_row + 1
        tail_col = start_col + (inner_width + 4) // 2
        buf.append(f"\033[{t_row};{tail_col}H{glow}▼{reset}")

        # Shadow bottom row:  ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒
        s_row = f_row + 1
        shadow_line = f"{shadow_color}  {'▓' * (inner_width + 3)}{reset}"
        # We start the shadow offset
        buf.append(f"\033[{s_row};{start_col+2}H{shadow_line}")
