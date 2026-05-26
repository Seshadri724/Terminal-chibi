import os
import sys
import json
import random
from datetime import datetime

# Resolve base folder (handles local package and zipapp execution)
current_path = os.path.abspath(__file__)
if ".pyz" in current_path or ".zip" in current_path:
    # Executing inside a compiled python zipapp archive
    parts = current_path.split(os.sep)
    pyz_idx = -1
    for i, part in enumerate(parts):
        if part.endswith(".pyz") or part.endswith(".zip"):
            pyz_idx = i
            break
    if pyz_idx != -1:
        base_dir = os.sep.join(parts[:pyz_idx])
    else:
        base_dir = os.getcwd()
else:
    # Executing as a standard python folder package
    base_dir = os.path.dirname(os.path.dirname(current_path))

MEMORY_FILE = os.path.join(base_dir, ".codex_companion.json")

EVOLUTION_THRESHOLDS = [
    (200, "ASCENDED"),
    (50, "MARK-II"),
    (10, "MARK-I"),
    (0, "PROTO")
]

class RoboMind:
    def __init__(self):
        # Default state
        self.state = "idle"
        self.state_timer = 0
        self.sleep_timer = 0
        self.next_idle_action = random.randint(60, 180) # Frames (5-15s at 12 FPS)

        # Loaded memory attributes
        self.visits = 0
        self.last_seen = None
        self.mood = 50.0        # 0.0 to 100.0
        self.friendship = 0
        self.name = "CODEX"
        self.evolution_stage = "PROTO"
        
        self.load_memory()
        self.visits += 1
        self.update_evolution()
        self.save_memory()

    def load_memory(self):
        try:
            if os.path.exists(MEMORY_FILE):
                with open(MEMORY_FILE, 'r') as f:
                    data = json.load(f)
                    self.visits = data.get("visits", 0)
                    self.last_seen = data.get("last_seen", None)
                    self.mood = data.get("mood", 50.0)
                    self.friendship = data.get("friendship", 0)
                    self.name = data.get("name", "CODEX")
            else:
                # Default values for first boot
                self.visits = 0
                self.last_seen = None
                self.mood = 50.0
                self.friendship = 0
                self.name = "CODEX"
        except Exception:
            # Silent fallback if file system permissions fail
            pass

    def save_memory(self):
        try:
            data = {
                "visits": self.visits,
                "last_seen": datetime.now().isoformat(),
                "mood": min(100.0, max(0.0, self.mood)),
                "friendship": self.friendship,
                "name": self.name
            }
            with open(MEMORY_FILE, 'w') as f:
                json.dump(data, f)
        except Exception:
            pass

    def update_evolution(self):
        for visits_req, stage_name in EVOLUTION_THRESHOLDS:
            if self.visits >= visits_req:
                self.evolution_stage = stage_name
                break

    def get_stage_color(self):
        # Returns RGB color matching stage glow
        colors = {
            "PROTO": (0, 212, 255),       # Cyan glow
            "MARK-I": (255, 100, 150),    # Pink/Rose glow
            "MARK-II": (180, 120, 255),   # Violet glow
            "ASCENDED": (255, 215, 0),    # Golden/Ascended glow
        }
        return colors.get(self.evolution_stage, (255, 255, 255))

    def get_mood_label(self):
        if self.mood > 75: return "ECSTATIC"
        if self.mood > 45: return "NOMINAL"
        if self.mood > 20: return "BORED"
        return "DEPRESSED"

    def get_greeting(self):
        if self.visits == 1:
            return (f"⚡ FIRST BOOT DETECTED ⚡\n"
                    f"Hello, Operator. I am {self.name}.\n"
                    f"My core runs at Grid Scale.\n"
                    f"Press [Space] to interact, or move me with Arrow Keys/AD!")
        
        if self.last_seen:
            try:
                last_dt = datetime.fromisoformat(self.last_seen)
                delta = datetime.now() - last_dt
                if delta.days > 7:
                    return f"YOU WERE GONE FOR {delta.days} DAYS... I THOUGHT THE FORGE WAS ABANDONED."
                elif delta.days >= 1:
                    return f"WELCOME BACK, OPERATOR. {delta.days} DAY(S) WITHOUT CONTACT. systems nominal."
                else:
                    return f"VISIT #{self.visits}. MOOD STABILITY: {self.get_mood_label()}."
            except Exception:
                pass
        return f"HELLO AGAIN, OPERATOR."

    def get_random_dialogue(self):
        dialogues = [
            f"Stage: {self.evolution_stage}. Visits: {self.visits}.",
            "Did you know terminal character cells have a 1:2 width-to-height ratio?",
            "Look at my custom drop shadows! Pure layered glassmorphism.",
            f"My current emotional status is {self.get_mood_label()}.",
            "The terminal is not a limitation. It is a canvas painted in light.",
            "Press [Space] to make me jump!",
            "I float in raw alternate screen buffer space.",
            "True color (24-bit RGB) is running smoothly in our pipeline.",
            "Keep coding, Operator! You are doing great.",
            "Want to see my other stages? Try visiting me more often!",
            "Type 'q' to safely save my memory and exit the alternate screen."
        ]
        return random.choice(dialogues)

    def interact(self):
        # When user interacts (presses space)
        self.friendship += 1
        self.mood = min(100.0, self.mood + 10.0)
        self.state = "react"
        self.state_timer = 0
        self.sleep_timer = 0
        self.save_memory()

    def update(self, key_pressed):
        # Slowly decay mood over time (approx 1 mood unit every 10 seconds at 12 FPS)
        self.mood = max(0.0, self.mood - 0.01)
        self.state_timer += 1
        self.sleep_timer += 1

        # Check sleep timer (3600 frames = 5 minutes at 12 FPS)
        if self.sleep_timer > 3600:
            if self.state != "sleep":
                self.state = "sleep"
                self.state_timer = 0
            return

        # If asleep and operator interacts, wake up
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
