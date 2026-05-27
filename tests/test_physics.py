"""
Unit tests for Chibis PhysicsEngine.
"""

import unittest
from chibis.physics.engine import PhysicsEngine

class TestPhysics(unittest.TestCase):
    def test_physics_gravity(self):
        engine = PhysicsEngine(gravity=0.5, bounce_factor=-0.5, friction=0.8)
        engine.reset_position(10.0, 10.0)
        
        # Update physics with a terminal grid
        engine.update(term_width=100, term_height=50, sprite_width=8, sprite_height=4)
        
        # Position y should have increased due to gravity
        self.assertTrue(engine.y > 10.0)
        self.assertEqual(engine.vy, 0.5)

    def test_physics_floor_collision(self):
        engine = PhysicsEngine(gravity=0.5, bounce_factor=-0.5, friction=0.8)
        # Height = 20, sprite_height = 4 -> floor should be 20 - 4 - 2 = 14
        engine.reset_position(10.0, 13.9)
        engine.vy = 1.0
        
        engine.update(term_width=80, term_height=20, sprite_width=8, sprite_height=4)
        
        # Should hit floor and bounce upward
        self.assertEqual(engine.y, 14.0)
        self.assertTrue(engine.vy < 0.0) # Bounded velocity should reverse sign
