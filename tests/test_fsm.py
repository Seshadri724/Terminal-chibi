"""
Unit tests for ChibiMind emotional state machine.
"""

import unittest
from chibis.config import CharacterMemory
from chibis.mind.fsm import ChibiMind
from chibis.character.loader import ChibiCharacter

class TestFSM(unittest.TestCase):
    def test_mind_transitions(self):
        # Setup mock character definitions
        char_data = {
            "meta": {"name": "test_chibi", "display_name": "Test Chibi"},
            "stages": {},
            "dialogue": {"random": ["Mock dialog"]}
        }
        character = ChibiCharacter(char_data)
        
        # Load memory but mock disk write side-effects
        memory = CharacterMemory("test_chibi")
        memory.save = lambda: None
        memory.visits = 0
        memory.mood = 50.0
        memory.friendship = 0
        
        mind = ChibiMind(memory, character)
        
        # Should start as idle and increment visits
        self.assertEqual(mind.state, "idle")
        self.assertEqual(memory.visits, 1)
        
        # Idle update ticks decay the mood slightly
        mind.update()
        self.assertTrue(memory.mood < 50.0)
        
        # Interaction transitions to 'react' state, boosts mood, and adds friendship
        pre_interact_mood = memory.mood
        mind.interact()
        self.assertEqual(mind.state, "react")
        self.assertTrue(memory.mood > pre_interact_mood)
        self.assertEqual(memory.friendship, 1)
