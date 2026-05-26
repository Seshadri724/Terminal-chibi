# Sprite rendering and management
from .sprites import SPRITES_BY_STAGE

def pixels_to_halfblock(pixel_grid, palette, flip_horizontal=False):
    """
    Converts a 2D grid of palette characters into ANSI half-block terminal lines.
    pixel_grid: list of lists or list of strings
    palette: dict of char -> (r,g,b) color tuple, or None for transparent
    """
    lines = []
    height = len(pixel_grid)
    width = len(pixel_grid[0]) if height > 0 else 0

    for y in range(0, height, 2):
        row_top = pixel_grid[y]
        row_bot = pixel_grid[y+1] if y+1 < height else ['.'] * width

        if flip_horizontal:
            row_top = row_top[::-1]
            row_bot = row_bot[::-1]

        line_parts = []
        for x in range(width):
            t = row_top[x]
            b = row_bot[x]

            col_top = palette.get(t)
            col_bot = palette.get(b)

            if col_top is None and col_bot is None:
                # Both transparent
                line_parts.append(" ")
            elif col_top is None:
                # Top transparent, bottom colored
                r, g, bl = col_bot
                line_parts.append(f"\033[49m\033[38;2;{r};{g};{bl}m▄")
            elif col_bot is None:
                # Top colored, bottom transparent
                r, g, bl = col_top
                line_parts.append(f"\033[49m\033[38;2;{r};{g};{bl}m▀")
            else:
                # Both colored
                tr, tg, tb = col_top
                br, bg, bb = col_bot
                line_parts.append(f"\033[38;2;{tr};{tg};{tb}m\033[48;2;{br};{bg};{bb}m▀")
        
        # Reset colors at the end of the line
        line_parts.append("\033[0m")
        lines.append("".join(line_parts))
    return lines

class SpriteManager:
    def __init__(self):
        # Cache rendered frames for high performance: (stage, state, frame_idx, flip) -> list of ANSI strings
        self._cache = {}

    def get_frame(self, stage, state, frame_idx, flip_horizontal=False):
        """
        Retrieves a rendered frame of ANSI half-blocks.
        stage: 'PROTO', 'MARK-I', 'MARK-II', 'ASCENDED'
        state: 'idle', 'blink', 'wave', 'think', 'sleep', 'react' (matches SPRITES keys)
        frame_idx: frame index
        """
        # Fallback to PROTO if stage not found
        stage_data = SPRITES_BY_STAGE.get(stage, SPRITES_BY_STAGE['PROTO'])
        palette = stage_data['palette']
        
        # Get state animation list, fallback to idle if state not found
        frames = stage_data.get(state, stage_data['idle'])
        if not frames:
            frames = stage_data['idle']

        frame_idx = frame_idx % len(frames)
        cache_key = (stage, state, frame_idx, flip_horizontal)

        if cache_key not in self._cache:
            pixel_grid = frames[frame_idx]
            rendered = pixels_to_halfblock(pixel_grid, palette, flip_horizontal)
            self._cache[cache_key] = rendered

            # Cache details: width in terminal columns, height in lines
            height = len(rendered)
            width = len(pixel_grid[0]) if len(pixel_grid) > 0 else 0
            self._cache[cache_key + ('dims',)] = (width, height)

        return self._cache[cache_key]

    def get_dimensions(self, stage, state, frame_idx):
        stage_data = SPRITES_BY_STAGE.get(stage, SPRITES_BY_STAGE['PROTO'])
        frames = stage_data.get(state, stage_data['idle'])
        if not frames:
            frames = stage_data['idle']
        frame_idx = frame_idx % len(frames)
        pixel_grid = frames[frame_idx]
        height = len(pixel_grid) // 2
        width = len(pixel_grid[0]) if len(pixel_grid) > 0 else 0
        return width, height
