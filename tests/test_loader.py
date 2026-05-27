"""
Unit tests for .chibi loader and CharacterRegistry.
"""

import unittest
from chibis.character.loader import ChibiCharacter
from chibis.character.registry import CharacterRegistry

class TestLoader(unittest.TestCase):
    def test_character_loader_and_registry(self):
        registry = CharacterRegistry()
        registry.scan()
        
        # Registry should find built-ins: codex, neko, and turtle
        self.assertTrue(registry.count() >= 3)
        self.assertTrue(registry.has("codex"))
        self.assertTrue(registry.has("neko"))
        self.assertTrue(registry.has("turtle"))
        
        codex = registry.get("codex")
        self.assertEqual(codex.name, "codex")
        self.assertEqual(codex.display_name, "Codex")
        self.assertTrue("robot" in codex.tags)
        
        # Check stages loading canonical ordering
        stages = codex.get_stage_names()
        self.assertTrue("PROTO" in stages)
        self.assertTrue("ASCENDED" in stages)
        
        # Check animation loading falls back gracefully on undefined keys
        frames = codex.get_animation_frames("PROTO", "non_existent_animation")
        self.assertIsNotNone(frames)
        self.assertTrue(len(frames) > 0)
