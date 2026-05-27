"""
Configuration management for Terminal Chibis.

Handles:
- XDG-compliant config/data/cache paths
- TOML configuration file loading and defaults
- Per-character save files
"""

import os
import sys
import json
import platform
from pathlib import Path
from typing import Any, Dict, Optional

# ---------------------------------------------------------------------------
# Platform-aware directory resolution
# ---------------------------------------------------------------------------

def _get_config_home() -> Path:
    """Returns XDG_CONFIG_HOME or platform equivalent."""
    env = os.environ.get("XDG_CONFIG_HOME")
    if env:
        return Path(env)
    if sys.platform == "win32":
        return Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    return Path.home() / ".config"


def _get_data_home() -> Path:
    """Returns XDG_DATA_HOME or platform equivalent."""
    env = os.environ.get("XDG_DATA_HOME")
    if env:
        return Path(env)
    if sys.platform == "win32":
        return Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    return Path.home() / ".local" / "share"


# App directory names
APP_DIR_NAME = "chibis"

CONFIG_DIR = _get_config_home() / APP_DIR_NAME
DATA_DIR = _get_data_home() / APP_DIR_NAME
CHARACTERS_DIR = DATA_DIR / "characters"
SAVES_DIR = DATA_DIR / "saves"

# Ensure directories exist on import
for _d in (CONFIG_DIR, DATA_DIR, CHARACTERS_DIR, SAVES_DIR):
    _d.mkdir(parents=True, exist_ok=True)

CONFIG_FILE = CONFIG_DIR / "config.toml"

# ---------------------------------------------------------------------------
# Default configuration
# ---------------------------------------------------------------------------

DEFAULT_CONFIG: Dict[str, Any] = {
    "general": {
        "character": "codex",       # Active character name
        "fps": 12,                  # Target frames per second
        "show_clock": True,         # Show clock widget
        "show_particles": True,     # Show particle effects
        "show_status_bar": True,    # Show bottom status bar
    },
    "physics": {
        "gravity": 0.4,
        "bounce_factor": -0.5,
        "friction": 0.8,
        "jump_velocity": -4.5,
    },
    "display": {
        "theme": "default",         # Background theme
        "particle_density": 1.0,    # Particle spawn multiplier
    },
    "integrations": {
        "git_hooks": False,         # Git commit/push reactions
        "streak_tracking": True,    # Daily visit streaks
    },
}


# ---------------------------------------------------------------------------
# TOML helpers (zero-dependency, Python 3.8+ compatible)
# ---------------------------------------------------------------------------

def _parse_toml(path: Path) -> Dict[str, Any]:
    """
    Parse a TOML config file.
    Uses tomllib (3.11+) or falls back to a minimal parser for simple configs.
    """
    try:
        # Python 3.11+
        import tomllib
        with open(path, "rb") as f:
            return tomllib.load(f)
    except ImportError:
        pass

    # Fallback: try tomli (third-party but common)
    try:
        import tomli
        with open(path, "rb") as f:
            return tomli.load(f)
    except ImportError:
        pass

    # Last resort: minimal TOML subset parser for our simple config format
    return _minimal_toml_parse(path)


def _minimal_toml_parse(path: Path) -> Dict[str, Any]:
    """
    Parses a very limited TOML subset sufficient for our config.
    Supports: [section], key = "str", key = 123, key = true/false, key = 1.5
    """
    result: Dict[str, Any] = {}
    current_section: Optional[str] = None

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("[") and line.endswith("]"):
                current_section = line[1:-1].strip()
                if current_section not in result:
                    result[current_section] = {}
                continue
            if "=" in line:
                key, _, value = line.partition("=")
                key = key.strip()
                value = value.strip()
                # Parse value type
                parsed = _parse_value(value)
                if current_section:
                    result[current_section][key] = parsed
                else:
                    result[key] = parsed
    return result


def _parse_value(value: str) -> Any:
    """Parse a single TOML value string into a Python type."""
    if value.lower() == "true":
        return True
    if value.lower() == "false":
        return False
    if value.startswith('"') and value.endswith('"'):
        return value[1:-1]
    if value.startswith("'") and value.endswith("'"):
        return value[1:-1]
    try:
        if "." in value:
            return float(value)
        return int(value)
    except ValueError:
        return value


def _write_toml(path: Path, data: Dict[str, Any]) -> None:
    """Write a simple TOML config file."""
    lines = ["# Terminal Chibis Configuration", "# https://chibis.dev", ""]
    for section, values in data.items():
        if isinstance(values, dict):
            lines.append(f"[{section}]")
            for key, val in values.items():
                if isinstance(val, bool):
                    lines.append(f"{key} = {'true' if val else 'false'}")
                elif isinstance(val, str):
                    lines.append(f'{key} = "{val}"')
                elif isinstance(val, float):
                    lines.append(f"{key} = {val}")
                elif isinstance(val, int):
                    lines.append(f"{key} = {val}")
                else:
                    lines.append(f'{key} = "{val}"')
            lines.append("")
        else:
            if isinstance(values, bool):
                lines.append(f"{section} = {'true' if values else 'false'}")
            elif isinstance(values, str):
                lines.append(f'{section} = "{values}"')
            else:
                lines.append(f"{section} = {values}")

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


# ---------------------------------------------------------------------------
# Config class
# ---------------------------------------------------------------------------

class ChibisConfig:
    """
    Central configuration manager.
    Loads from config.toml, merges with defaults, provides typed access.
    """

    def __init__(self):
        self._data: Dict[str, Any] = {}
        self.reload()

    def reload(self):
        """Load config from file, merging with defaults."""
        self._data = _deep_copy(DEFAULT_CONFIG)
        if CONFIG_FILE.exists():
            try:
                user_data = _parse_toml(CONFIG_FILE)
                _deep_merge(self._data, user_data)
            except Exception:
                pass  # Use defaults on parse failure

    def save(self):
        """Write current config to TOML file."""
        _write_toml(CONFIG_FILE, self._data)

    def create_default_config(self):
        """Write default config file if none exists."""
        if not CONFIG_FILE.exists():
            _write_toml(CONFIG_FILE, DEFAULT_CONFIG)

    def get(self, section: str, key: str, default: Any = None) -> Any:
        """Get a config value by section and key."""
        return self._data.get(section, {}).get(key, default)

    def set(self, section: str, key: str, value: Any):
        """Set a config value."""
        if section not in self._data:
            self._data[section] = {}
        self._data[section][key] = value

    @property
    def character(self) -> str:
        return self.get("general", "character", "codex")

    @property
    def fps(self) -> int:
        return self.get("general", "fps", 12)

    @property
    def show_clock(self) -> bool:
        return self.get("general", "show_clock", True)

    @property
    def show_particles(self) -> bool:
        return self.get("general", "show_particles", True)

    @property
    def show_status_bar(self) -> bool:
        return self.get("general", "show_status_bar", True)

    @property
    def gravity(self) -> float:
        return self.get("physics", "gravity", 0.4)

    @property
    def bounce_factor(self) -> float:
        return self.get("physics", "bounce_factor", -0.5)

    @property
    def friction(self) -> float:
        return self.get("physics", "friction", 0.8)

    @property
    def jump_velocity(self) -> float:
        return self.get("physics", "jump_velocity", -4.5)

    @property
    def theme(self) -> str:
        return self.get("display", "theme", "default")

    def __repr__(self):
        return f"ChibisConfig({self._data})"


# ---------------------------------------------------------------------------
# Memory / Save system (per-character persistent state)
# ---------------------------------------------------------------------------

class CharacterMemory:
    """
    Persistent save file for a specific character.
    Stored in SAVES_DIR/<character_name>.json
    """

    def __init__(self, character_name: str):
        self.character_name = character_name
        self.save_path = SAVES_DIR / f"{character_name}.json"

        # Defaults
        self.visits: int = 0
        self.last_seen: Optional[str] = None
        self.mood: float = 50.0
        self.friendship: int = 0
        self.custom_name: str = character_name.upper()
        self.achievements: list = []
        self.streak_days: int = 0
        self.last_streak_date: Optional[str] = None
        self.accessories: list = []
        self.total_interactions: int = 0
        self.total_time_seconds: float = 0.0

        self.load()

    def load(self):
        """Load character save from disk."""
        if self.save_path.exists():
            try:
                with open(self.save_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.visits = data.get("visits", 0)
                self.last_seen = data.get("last_seen")
                self.mood = data.get("mood", 50.0)
                self.friendship = data.get("friendship", 0)
                self.custom_name = data.get("custom_name", self.character_name.upper())
                self.achievements = data.get("achievements", [])
                self.streak_days = data.get("streak_days", 0)
                self.last_streak_date = data.get("last_streak_date")
                self.accessories = data.get("accessories", [])
                self.total_interactions = data.get("total_interactions", 0)
                self.total_time_seconds = data.get("total_time_seconds", 0.0)
            except Exception:
                pass

    def save(self):
        """Persist character save to disk."""
        try:
            from datetime import datetime
            data = {
                "visits": self.visits,
                "last_seen": datetime.now().isoformat(),
                "mood": round(min(100.0, max(0.0, self.mood)), 2),
                "friendship": self.friendship,
                "custom_name": self.custom_name,
                "achievements": self.achievements,
                "streak_days": self.streak_days,
                "last_streak_date": self.last_streak_date,
                "accessories": self.accessories,
                "total_interactions": self.total_interactions,
                "total_time_seconds": round(self.total_time_seconds, 1),
            }
            with open(self.save_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    def migrate_from_legacy(self, legacy_path: str):
        """Import data from the old .codex_companion.json format."""
        try:
            with open(legacy_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.visits = data.get("visits", 0)
            self.last_seen = data.get("last_seen")
            self.mood = data.get("mood", 50.0)
            self.friendship = data.get("friendship", 0)
            self.custom_name = data.get("name", self.character_name.upper())
            self.save()
        except Exception:
            pass


# ---------------------------------------------------------------------------
# Utility helpers
# ---------------------------------------------------------------------------

def _deep_copy(d: Dict) -> Dict:
    """Simple deep copy for nested dicts (no external deps)."""
    result = {}
    for k, v in d.items():
        if isinstance(v, dict):
            result[k] = _deep_copy(v)
        elif isinstance(v, list):
            result[k] = v[:]
        else:
            result[k] = v
    return result


def _deep_merge(base: Dict, override: Dict):
    """Merge override into base, in place."""
    for k, v in override.items():
        if k in base and isinstance(base[k], dict) and isinstance(v, dict):
            _deep_merge(base[k], v)
        else:
            base[k] = v
