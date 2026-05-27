"""
Emotional state machine and mind engine for Terminal Chibis.
Controls mood decays, transitions between animations, and interacts with character memory.
"""

import random
from typing import Optional
from chibis.config import CharacterMemory
from chibis.character.loader import ChibiCharacter

class ChibiMind:
    def __init__(self, memory: CharacterMemory, character: ChibiCharacter):
        self.memory = memory
        self.character = character
        
        # Transient state trackers
        self.state: str = "idle"
        self.state_timer: int = 0
        self.sleep_timer: int = 0
        self.next_idle_action: int = random.randint(60, 180) # in frames (at 12 FPS: 5-15 seconds)

        # Increment visits and save on boot
        self.memory.visits += 1
        self.memory.save()

    @property
    def evolution_stage(self) -> str:
        """Derive evolution stage dynamically based on visits/achievements."""
        visits = self.memory.visits
        if visits >= 200:
            return "ASCENDED"
        elif visits >= 50:
            return "MARK-II"
        elif visits >= 10:
            return "MARK-I"
        return "PROTO"

    def get_mood_label(self) -> str:
        """Returns string representation of character's emotional state."""
        mood = self.memory.mood
        if mood > 75.0:
            return "ECSTATIC"
        if mood > 45.0:
            return "NOMINAL"
        if mood > 20.0:
            return "BORED"
        return "DEPRESSED"

    def interact(self):
        """Action when user explicitly interacts with the chibi."""
        self.memory.friendship += 1
        self.memory.total_interactions += 1
        self.memory.mood = min(100.0, self.memory.mood + 10.0)
        self.state = "react"
        self.state_timer = 0
        self.sleep_timer = 0
        self.memory.save()

    def update(self, key_pressed: Optional[str] = None):
        """Update emotional variables and handle state transitions."""
        # Slowly decay mood over time (approx 1 mood unit every 10 seconds at 12 FPS)
        self.memory.mood = max(0.0, self.memory.mood - 0.01)
        self.state_timer += 1
        self.sleep_timer += 1

        # Check sleep timer (3600 frames = 5 minutes at 12 FPS)
        if self.sleep_timer > 3600:
            if self.state != "sleep":
                self.state = "sleep"
                self.state_timer = 0
            return

        # If asleep and operator interacts/keys, wake up
        if self.state == "sleep":
            if key_pressed:
                self.state = "react"
                self.state_timer = 0
                self.sleep_timer = 0
            return

        # If key pressed, reset sleep timer
        if key_pressed:
            self.sleep_timer = 0

        # State transitions
        if self.state == "react":
            if self.state_timer > 20: # Keep react animation for 20 frames
                self.state = "idle"
                self.state_timer = 0
        elif self.state == "idle":
            if self.state_timer > self.next_idle_action:
                # Pick a random idle behavior
                self.state = random.choice(["blink", "wave", "think"])
                self.state_timer = 0
                self.next_idle_action = random.randint(60, 240)
        elif self.state in ("blink", "wave", "think"):
            # Hold transient states for a few frames, then go back to idle
            limit = 8 if self.state == "blink" else 24
            if self.state_timer > limit:
                self.state = "idle"
                self.state_timer = 0
