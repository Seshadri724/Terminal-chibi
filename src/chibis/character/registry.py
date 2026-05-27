"""
Character Registry — discovers and manages available characters.

Searches for characters in:
1. Built-in characters (shipped with the package)
2. User characters (~/.local/share/chibis/characters/*.chibi)
3. Project-local characters (./characters/*.chibi)
"""

import os
from pathlib import Path
from typing import Dict, List, Optional

from chibis.config import CHARACTERS_DIR
from chibis.character.loader import ChibiCharacter, load_chibi_file


# ---------------------------------------------------------------------------
# Built-in character definitions (inline, no external files needed)
# ---------------------------------------------------------------------------

class CharacterRegistry:
    """
    Discovers, caches, and provides access to all available characters.
    """

    def __init__(self):
        self._characters: Dict[str, ChibiCharacter] = {}
        self._scanned = False

    def scan(self):
        """
        Scan all character sources and build the registry.
        Call this once at startup.
        """
        self._characters = {}

        # 1. Scan built-in characters using importlib.resources (zipapp safe)
        self._scan_builtins()

        # 2. Scan user characters directory
        if CHARACTERS_DIR.exists():
            self._scan_directory(CHARACTERS_DIR)

        # 3. Scan project-local characters (current working directory)
        local_chars = Path.cwd() / "characters"
        if local_chars.exists():
            self._scan_directory(local_chars)

        self._scanned = True

    def _scan_builtins(self):
        """Scan built-in characters package using importlib.resources."""
        try:
            import importlib.resources as pkg_resources
            import json
            # In Python 3.9+, use files()
            if hasattr(pkg_resources, "files"):
                builtin_package = pkg_resources.files("chibis.character.builtin")
                for resource in builtin_package.iterdir():
                    if resource.name.endswith(".chibi"):
                        try:
                            content = resource.read_text(encoding="utf-8")
                            data = json.loads(content)
                            character = ChibiCharacter(data, source_path=None)
                            self._characters[character.name] = character
                        except Exception:
                            pass
            else:
                # Python 3.8 fallback
                try:
                    resources = pkg_resources.contents("chibis.character.builtin")
                except Exception:
                    resources = []
                for resource in resources:
                    if resource.endswith(".chibi"):
                        try:
                            content = pkg_resources.read_text("chibis.character.builtin", resource, encoding="utf-8")
                            data = json.loads(content)
                            character = ChibiCharacter(data, source_path=None)
                            self._characters[character.name] = character
                        except Exception:
                            pass
        except Exception:
            # Absolute fallback: standard filesystem path
            try:
                builtin_dir = Path(__file__).parent / "builtin"
                if builtin_dir.exists():
                    self._scan_directory(builtin_dir)
            except Exception:
                pass

    def _scan_directory(self, directory: Path):
        """Scan a directory for .chibi files and load them."""
        for chibi_file in directory.glob("*.chibi"):
            try:
                character = load_chibi_file(chibi_file)
                # Later sources override earlier ones (user > builtin)
                self._characters[character.name] = character
            except (ValueError, FileNotFoundError) as e:
                # Skip invalid files silently
                pass

    def get(self, name: str) -> Optional[ChibiCharacter]:
        """Get a character by name."""
        if not self._scanned:
            self.scan()
        return self._characters.get(name)

    def list_all(self) -> List[ChibiCharacter]:
        """Return all available characters."""
        if not self._scanned:
            self.scan()
        return list(self._characters.values())

    def list_names(self) -> List[str]:
        """Return all available character names."""
        if not self._scanned:
            self.scan()
        return list(self._characters.keys())

    def has(self, name: str) -> bool:
        """Check if a character exists."""
        if not self._scanned:
            self.scan()
        return name in self._characters

    def register(self, character: ChibiCharacter):
        """Manually register a character (for built-in characters)."""
        self._characters[character.name] = character

    def count(self) -> int:
        """Return the number of available characters."""
        if not self._scanned:
            self.scan()
        return len(self._characters)
