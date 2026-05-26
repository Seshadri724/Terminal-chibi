from datetime import datetime
from .terminal import fg_rgb, reset_seq

class ClockWidget:
    def __init__(self):
        self.last_time = ""

    def render_into(self, buf, row, col_start, stage_color):
        """
        Renders the clock widget into a list of buffer positioning sequences.
        col_start: starting column for the clock card
        stage_color: RGB tuple for the border glow
        """
        now = datetime.now()
        time_str = now.strftime("%H:%M:%S")
        date_str = now.strftime("%a %b %d").upper()

        r, g, b = stage_color
        glow = fg_rgb(r, g, b)
        reset = reset_seq()
        shadow_color = fg_rgb(60, 64, 72)

        # Card width is determined by content
        # Time card: "══ 14:37:22 ══" is 14 chars. Plus borders = 16 chars.
        # Date line: "  MON MAY 17  " (centered to match time length)
        # Pad date_str to 12 chars:
        date_padded = f" {date_str} ".center(12)

        # Let's render the lines
        # Line 1: ╔══ 14:37:22 ══╗
        # Line 2: ║  MON MAY 17  ║
        # Line 3: ╚══════════════╝
        
        # Shadow chars: we can append a shadow to the right and bottom
        # Line 1: [glow]╔══ 14:37:22 ══╗[shadow]▒
        # Line 2: [glow]║  MON MAY 17  ║[shadow]▓
        # Line 3: [glow]╚══════════════╝[shadow]▓
        # Line 4:  [shadow] ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓
        
        l1 = f"{glow}╔══ {time_str} ══╗{shadow_color}▒{reset}"
        l2 = f"{glow}║ {date_padded} ║{shadow_color}▓{reset}"
        l3 = f"{glow}╚══════════════╝{shadow_color}▓{reset}"
        l4 = f"{shadow_color} ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓{reset}"

        # Write lines into buffer
        buf.append(f"\033[{row};{col_start}H{l1}")
        buf.append(f"\033[{row+1};{col_start}H{l2}")
        buf.append(f"\033[{row+2};{col_start}H{l3}")
        buf.append(f"\033[{row+3};{col_start}H{l4}")
