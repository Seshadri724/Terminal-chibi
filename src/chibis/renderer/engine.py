"""
Double-buffered ANSI rendering engine for Terminal Chibis.
Tracks dirty regions and outputs only changed character cells to minimize terminal redraws and CPU overhead.
"""

import sys
from typing import Dict, Tuple, Optional, List

class TerminalRenderer:
    def __init__(self):
        self.width: int = 0
        self.height: int = 0
        
        # Buffer mappings: (y, x) -> (char, fg_rgb, bg_rgb)
        # Coordinates are 1-indexed (matching ANSI escape sequences)
        self.current_buffer: Dict[Tuple[int, int], Tuple[str, Optional[Tuple[int, int, int]], Optional[Tuple[int, int, int]]]] = {}
        self.new_buffer: Dict[Tuple[int, int], Tuple[str, Optional[Tuple[int, int, int]], Optional[Tuple[int, int, int]]]] = {}

    def resize(self, width: int, height: int):
        """Handle terminal resizing. Clears buffers and the screen."""
        if width != self.width or height != self.height:
            self.width = width
            self.height = height
            self.current_buffer.clear()
            self.new_buffer.clear()
            # Clear screen completely
            sys.stdout.write("\033[2J")
            sys.stdout.flush()

    def clear(self):
        """Prepare new buffer for the next frame."""
        self.new_buffer.clear()

    def draw_cell(self, x: int, y: int, char: str, fg: Optional[Tuple[int, int, int]] = None, bg: Optional[Tuple[int, int, int]] = None):
        """Write a single formatted character cell to the new buffer."""
        if 1 <= x <= self.width and 1 <= y <= self.height:
            self.new_buffer[(y, x)] = (char, fg, bg)

    def draw_text(self, x: int, y: int, text: str, fg: Optional[Tuple[int, int, int]] = None, bg: Optional[Tuple[int, int, int]] = None):
        """Draw a string horizontally beginning at coordinates (x, y)."""
        for idx, char in enumerate(text):
            self.draw_cell(x + idx, y, char, fg, bg)

    def draw_sprite(self, x_start: int, y_start: int, pixel_grid: List[List[str]], palette: Dict[str, Optional[Tuple[int, int, int]]], flip_horizontal: bool = False):
        """
        Draw a pixel grid using unicode half-blocks (▄, ▀) for sub-pixel precision.
        Skips fully transparent cells to support layering/transparency.
        """
        height = len(pixel_grid)
        width = len(pixel_grid[0]) if height > 0 else 0

        # Sub-pixel vertical rendering: two pixel rows fit in one character cell row
        for y in range(0, height, 2):
            row_top = pixel_grid[y]
            row_bot = pixel_grid[y+1] if y+1 < height else ['.'] * width

            if flip_horizontal:
                row_top = row_top[::-1]
                row_bot = row_bot[::-1]

            cell_y = y_start + (y // 2)

            for x in range(width):
                t = row_top[x] if x < len(row_top) else '.'
                b = row_bot[x] if x < len(row_bot) else '.'

                col_top = palette.get(t)
                col_bot = palette.get(b)

                cell_x = x_start + x

                if col_top is None and col_bot is None:
                    # Transparent cell: skip writing to allow layering
                    continue
                elif col_top is None:
                    # Top transparent, bottom colored
                    self.draw_cell(cell_x, cell_y, "▄", fg=col_bot, bg=None)
                elif col_bot is None:
                    # Top colored, bottom transparent
                    self.draw_cell(cell_x, cell_y, "▀", fg=col_top, bg=None)
                else:
                    # Both pixels colored
                    self.draw_cell(cell_x, cell_y, "▀", fg=col_top, bg=col_bot)

    def present(self):
        """
        Diff the buffers and write only changed spans to stdout with minimal ANSI color codes.
        Restores clean screen states for deleted cells.
        """
        # Collect old coordinates to be cleared to space
        for coord in list(self.current_buffer.keys()):
            if coord not in self.new_buffer:
                self.new_buffer[coord] = (' ', None, None)

        output: List[str] = []
        last_fg: Optional[Tuple[int, int, int]] = None
        last_bg: Optional[Tuple[int, int, int]] = None

        # Reset rendering state initially
        output.append("\033[0m")

        for y in range(1, self.height + 1):
            x = 1
            while x <= self.width:
                coord = (y, x)
                new_cell = self.new_buffer.get(coord, (' ', None, None))
                old_cell = self.current_buffer.get(coord, (' ', None, None))

                if new_cell != old_cell:
                    # Found a changed cell, move cursor once for the contiguous span
                    output.append(f"\033[{y};{x}H")

                    while x <= self.width:
                        coord = (y, x)
                        new_cell = self.new_buffer.get(coord, (' ', None, None))
                        old_cell = self.current_buffer.get(coord, (' ', None, None))

                        if new_cell == old_cell:
                            break # End of contiguous changed span

                        char, fg, bg = new_cell

                        # Optimize FG transitions
                        if fg != last_fg:
                            if fg is None:
                                output.append("\033[39m")
                            else:
                                output.append(f"\033[38;2;{fg[0]};{fg[1]};{fg[2]}m")
                            last_fg = fg

                        # Optimize BG transitions
                        if bg != last_bg:
                            if bg is None:
                                output.append("\033[49m")
                            else:
                                output.append(f"\033[48;2;{bg[0]};{bg[1]};{bg[2]}m")
                            last_bg = bg

                        output.append(char)
                        self.current_buffer[coord] = new_cell
                        x += 1
                else:
                    x += 1

        # Reset terminal styles
        output.append("\033[0m")

        if output:
            sys.stdout.write("".join(output))
            sys.stdout.flush()
