"""
.chibi Character Format Loader

The .chibi format is a JSON file containing a complete character definition:
- Metadata (name, author, version, description)
- Color palette
- Sprite grids for each evolution stage × animation state
- Dialogue trees
- Stage-specific glow colors

Format specification:
{
    "meta": {
        "name": "codex",
        "display_name": "Codex",
        "author": "Terminal Chibis",
        "version": "1.0.0",
        "description": "The original terminal companion",
        "tags": ["robot", "cyan", "starter"]
    },
    "stages": {
        "PROTO": {
            "grid_size": 8,
            "glow_color": [0, 212, 255],
            "palette": {
                ".": null,
                "k": [40, 44, 52],
                "b": [0, 212, 255],
                ...
            },
            "animations": {
                "idle": [["..bbbb..", ...], ["........", ...]],
                "blink": [...],
                "wave": [...],
                "think": [...],
                "sleep": [...],
                "react": [...]
            }
        },
        "MARK-I": { ... },
        "MARK-II": { ... },
        "ASCENDED": { ... }
    },
    "dialogue": {
        "greeting_first": "⚡ FIRST BOOT DETECTED ⚡\\nHello, Operator...",
        "greeting_return": "WELCOME BACK, OPERATOR.",
        "greeting_long_absence": "YOU WERE GONE FOR {days} DAYS...",
        "random": [
            "The terminal is not a limitation. It is a canvas.",
            "Keep coding, Operator!",
            ...
        ]
    }
}
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class ChibiCharacter:
    """
    A loaded character with all its stages, palettes, animations, and dialogue.
    """

    def __init__(self, data: Dict[str, Any], source_path: Optional[Path] = None):
        self.source_path = source_path
        self._data = data

        # Metadata
        meta = data.get("meta", {})
        self.name: str = meta.get("name", "unknown")
        self.display_name: str = meta.get("display_name", self.name.capitalize())
        self.author: str = meta.get("author", "Unknown")
        self.version: str = meta.get("version", "1.0.0")
        self.description: str = meta.get("description", "")
        self.tags: List[str] = meta.get("tags", [])

        # Stages
        self.stages: Dict[str, Dict] = data.get("stages", {})

        # Dialogue
        self.dialogue: Dict[str, Any] = data.get("dialogue", {})

    def get_stage_names(self) -> List[str]:
        """Return ordered list of stage names."""
        # Canonical order
        order = ["PROTO", "MARK-I", "MARK-II", "ASCENDED"]
        result = [s for s in order if s in self.stages]
        # Append any custom stages not in canonical order
        for s in self.stages:
            if s not in result:
                result.append(s)
        return result

    def get_palette(self, stage: str) -> Dict[str, Optional[Tuple[int, int, int]]]:
        """Get the color palette for a given stage."""
        stage_data = self.stages.get(stage, {})
        raw_palette = stage_data.get("palette", {})
        palette = {}
        for key, value in raw_palette.items():
            if value is None:
                palette[key] = None
            else:
                palette[key] = tuple(value)
        return palette

    def get_glow_color(self, stage: str) -> Tuple[int, int, int]:
        """Get the glow/accent color for a stage."""
        stage_data = self.stages.get(stage, {})
        color = stage_data.get("glow_color", [255, 255, 255])
        return tuple(color)

    def get_grid_size(self, stage: str) -> int:
        """Get the pixel grid size for a stage."""
        stage_data = self.stages.get(stage, {})
        return stage_data.get("grid_size", 8)

    def get_animation_frames(self, stage: str, state: str) -> List[List[str]]:
        """
        Get animation frames for a stage + state.
        Falls back to 'idle' if the requested state doesn't exist.
        """
        stage_data = self.stages.get(stage, {})
        animations = stage_data.get("animations", {})

        frames = animations.get(state)
        if not frames:
            frames = animations.get("idle", [])
        if not frames:
            # Absolute fallback: empty 4x4 grid
            frames = [["....", "....", "....", "...."]]
        return frames

    def get_random_dialogue(self) -> str:
        """Return a random dialogue line."""
        import random
        lines = self.dialogue.get("random", ["..."])
        return random.choice(lines)

    def get_greeting(self, visits: int, days_away: Optional[int] = None) -> str:
        """Generate a context-appropriate greeting."""
        if visits <= 1:
            template = self.dialogue.get(
                "greeting_first",
                f"⚡ FIRST BOOT ⚡\nHello! I am {self.display_name}."
            )
        elif days_away and days_away > 7:
            template = self.dialogue.get(
                "greeting_long_absence",
                f"YOU WERE GONE FOR {{days}} DAYS..."
            )
            template = template.replace("{days}", str(days_away))
        elif days_away and days_away >= 1:
            template = self.dialogue.get(
                "greeting_return",
                f"WELCOME BACK! {days_away} day(s) since last visit."
            )
            template = template.replace("{days}", str(days_away))
        else:
            template = self.dialogue.get(
                "greeting_return",
                f"HELLO AGAIN, OPERATOR."
            )
        return template

    def __repr__(self):
        stages = ", ".join(self.get_stage_names())
        return f"ChibiCharacter(name={self.name!r}, stages=[{stages}])"


def load_chibi_file(path: Path) -> ChibiCharacter:
    """
    Load a .chibi character file from disk.
    
    Args:
        path: Path to the .chibi JSON file.
        
    Returns:
        ChibiCharacter instance.
        
    Raises:
        FileNotFoundError: If the file doesn't exist.
        ValueError: If the file format is invalid.
    """
    if not path.exists():
        raise FileNotFoundError(f"Character file not found: {path}")

    with open(path, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid .chibi file format: {e}")

    if "stages" not in data:
        raise ValueError(f"Character file missing 'stages' key: {path}")

    return ChibiCharacter(data, source_path=path)


def convert_legacy_sprites(sprites_dict: Dict, character_name: str = "codex") -> Dict:
    """
    Convert the old v1 sprite format (Python dict with palette + state arrays)
    into the new .chibi JSON format.
    
    This is used to convert the existing built-in sprites to the new format.
    """
    # Extract palette and convert None to JSON null
    palette = sprites_dict.get("palette", {})
    json_palette = {}
    for key, value in palette.items():
        if value is None:
            json_palette[key] = None
        else:
            json_palette[key] = list(value)

    # Extract animations (everything except 'palette')
    animations = {}
    for key, frames in sprites_dict.items():
        if key == "palette":
            continue
        animations[key] = frames

    # Determine grid size from first frame
    grid_size = 8
    for state_frames in animations.values():
        if state_frames and state_frames[0]:
            grid_size = len(state_frames[0][0]) if state_frames[0] else 8
            break

    return {
        "palette": json_palette,
        "animations": animations,
        "grid_size": grid_size,
    }
