"""
Achievement tracking system for Terminal Chibis.
Defines criteria and handles unlocking of virtual trophies/rewards.
"""

from datetime import datetime
from typing import Dict, List, Tuple
from chibis.config import CharacterMemory

# Map of key -> (Display Name, Description, Reward Description)
ACHIEVEMENTS: Dict[str, Tuple[str, str, str]] = {
    "early_bird": ("🌅 Early Bird", "Use Terminal Chibis before 6:00 AM", "Sunrise palette"),
    "night_owl": ("🦉 Night Owl", "Use Terminal Chibis after midnight", "Dark neon palette"),
    "on_fire": ("🔥 On Fire", "Maintain a 7-day visit streak", "Fire particle effect"),
    "century": ("💯 Century", "Reach 100 total visits", "Golden halo accessory"),
    "committed": ("🎯 Committed", "Code while Terminal Chibis is running", "Special dialogue pack"),
    "speed_demon": ("⚡ Speed Demon", "Complete 10 pomodoro sessions", "Lightning bolt accessory"),
    "fashionista": ("🌈 Fashionista", "Adopt 5 different characters", "Rainbow trail effect"),
    "ascension": ("👑 Ascension", "Reach the ASCENDED evolution stage", "Crown accessory"),
}

class AchievementTracker:
    def __init__(self, memory: CharacterMemory):
        self.memory = memory

    def check_and_unlock(self, current_stage: str) -> List[Tuple[str, str]]:
        """
        Evaluate criteria and unlock new achievements.
        Returns a list of tuples (Display Name, Reward) for newly unlocked achievements.
        """
        newly_unlocked = []
        now = datetime.now()

        def unlock(key: str):
            if key not in self.memory.achievements:
                self.memory.achievements.append(key)
                name, _, reward = ACHIEVEMENTS[key]
                newly_unlocked.append((name, reward))

        # Check early bird (12 AM - 6 AM)
        if now.hour < 6:
            unlock("early_bird")

        # Check night owl (12 AM - 4 AM)
        if 0 <= now.hour < 4:
            unlock("night_owl")

        # Check century (>= 100 visits)
        if self.memory.visits >= 100:
            unlock("century")

        # Check streak (>= 7 days)
        if self.memory.streak_days >= 7:
            unlock("on_fire")

        # Check ascension (stage is ASCENDED)
        if current_stage == "ASCENDED":
            unlock("ascension")

        # Save memory if we unlocked anything
        if newly_unlocked:
            self.memory.save()

        return newly_unlocked

    def get_all_status(self) -> List[Dict[str, any]]:
        """Return a list of all achievements with their locked/unlocked status."""
        status_list = []
        for key, (name, desc, reward) in ACHIEVEMENTS.items():
            unlocked = key in self.memory.achievements
            status_list.append({
                "key": key,
                "name": name,
                "description": desc,
                "reward": reward,
                "unlocked": unlocked
            })
        return status_list
