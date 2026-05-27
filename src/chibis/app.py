"""
Main application class for Terminal Chibis.
Coordinates initialization, configuration, character loading, state tracking, and the main run loop.
"""

import math
import sys
import time
import random
from datetime import date, datetime
from typing import Optional, Tuple

from chibis.config import ChibisConfig, CharacterMemory
from chibis.character.loader import ChibiCharacter
from chibis.character.registry import CharacterRegistry
from chibis.terminal.compat import TerminalMode, get_terminal_size
from chibis.terminal.input import poll_key
from chibis.physics.engine import PhysicsEngine
from chibis.renderer.engine import TerminalRenderer
from chibis.renderer.widgets import ClockWidget, SpeechBubble, ParticleSystem
from chibis.mind.fsm import ChibiMind
from chibis.mind.achievements import AchievementTracker

class ChibisApp:
    def __init__(self, character_name: Optional[str] = None):
        self.running: bool = True
        self.frame: int = 0
        
        # Load main configuration
        self.config = ChibisConfig()
        self.fps: int = self.config.fps

        # Discover characters and load active selection
        self.registry = CharacterRegistry()
        self.registry.scan()
        
        active_char_name = character_name or self.config.character
        if not self.registry.has(active_char_name):
            # Fallback if character not found
            available = self.registry.list_names()
            active_char_name = available[0] if available else "codex"
            
        self.character: ChibiCharacter = self.registry.get(active_char_name)

        # Load character-specific persistent memory
        self.memory = CharacterMemory(self.character.name)
        
        # Import legacy memory if present
        from chibis.config import CONFIG_DIR
        legacy_path = CONFIG_DIR.parent / ".codex_companion.json"
        if legacy_path.exists() and self.character.name == "codex" and self.memory.visits == 0:
            self.memory.migrate_from_legacy(str(legacy_path))

        # Check and update visit streak
        self._update_streak()

        # Initialize mind, physics, widgets, and renderer
        self.mind = ChibiMind(self.memory, self.character)
        self.achievement_tracker = AchievementTracker(self.memory)

        self.physics = PhysicsEngine(
            gravity=self.config.gravity,
            bounce_factor=self.config.bounce_factor,
            friction=self.config.friction
        )
        self.physics.on_land_callback = self._on_land

        self.renderer = TerminalRenderer()
        self.clock = ClockWidget()
        self.bubble = SpeechBubble()
        self.particles = ParticleSystem()

        # Phase cycle stages for manual toggle (development/demonstration)
        self.stage_cycle = ["PROTO", "MARK-I", "MARK-II", "ASCENDED"]
        try:
            self.stage_index = self.stage_cycle.index(self.mind.evolution_stage)
        except ValueError:
            self.stage_index = 0

    def _update_streak(self):
        """Calculate and update daily login streak."""
        today_str = date.today().isoformat()
        if self.memory.last_streak_date:
            try:
                last_date = date.fromisoformat(self.memory.last_streak_date)
                delta = (date.today() - last_date).days
                if delta == 1:
                    self.memory.streak_days += 1
                    self.memory.last_streak_date = today_str
                elif delta > 1:
                    self.memory.streak_days = 1
                    self.memory.last_streak_date = today_str
            except Exception:
                self.memory.streak_days = 1
                self.memory.last_streak_date = today_str
        else:
            self.memory.streak_days = 1
            self.memory.last_streak_date = today_str
        self.memory.save()

    def _get_stage_color(self) -> Tuple[int, int, int]:
        """Fetch the current stage's glow color."""
        return self.character.get_glow_color(self.mind.evolution_stage)

    def _spawn_burst(self, count: int, speed: float):
        """Helper to spawn radial burst particles at chibi center."""
        frames = self.character.get_animation_frames(self.mind.evolution_stage, self.mind.state)
        frame_idx = self.frame % len(frames)
        grid_height = len(frames[frame_idx])
        grid_width = len(frames[frame_idx][0]) if grid_height > 0 else 8
        
        sprite_w = grid_width
        sprite_h = grid_height // 2
        
        cx = self.physics.x + sprite_w / 2
        cy = self.physics.y + sprite_h / 2
        self.particles.spawn(cx, cy, count=count, color=self._get_stage_color(), speed=speed)

    def _on_land(self, vy: float):
        """Physics callback when hitting floor."""
        if vy > 1.0:
            self._spawn_burst(count=12, speed=1.5)

    def trigger_evolution_burst(self):
        """Spawn beautiful circular blast when evolving."""
        self._spawn_burst(count=30, speed=2.5)

    def trigger_jump_burst(self):
        """Spawn puff of dust when jumping."""
        self._spawn_burst(count=8, speed=1.2)

    def cycle_evolution(self):
        """Manually transition forward in evolution stages (for test/demo)."""
        self.stage_index = (self.stage_index + 1) % len(self.stage_cycle)
        # Temporarily override evolution stage by adjusting visits in memory
        target_stage = self.stage_cycle[self.stage_index]
        
        # Adjust visits to match the selected stage to make it persistent
        thresholds = {"PROTO": 0, "MARK-I": 10, "MARK-II": 50, "ASCENDED": 200}
        self.memory.visits = thresholds[target_stage]
        self.memory.save()
        
        self.bubble.set_message(f"EVOLVED TO: {target_stage}!", speed=2.0)
        self.trigger_evolution_burst()

    def handle_input(self, key: Optional[str]):
        """Interpret character movements, interactions, and CLI exit signals."""
        if not key:
            return

        if key == 'q' or key == 'ctrl-c':
            self.running = False
            return

        if key == 'e':
            self.cycle_evolution()
            return

        # Handle movement keys
        if key in ('a', 'left'):
            self.physics.vx = -2.0
            self.mind.sleep_timer = 0
            if self.mind.state == "sleep":
                self.mind.state = "idle"
        elif key in ('d', 'right'):
            self.physics.vx = 2.0
            self.mind.sleep_timer = 0
            if self.mind.state == "sleep":
                self.mind.state = "idle"
        elif key in (' ', 'space'):
            # Interact with pet
            self.mind.interact()
            if self.physics.y >= self.physics.floor:
                # Trigger jump physics
                self.physics.vy = self.config.get("physics", "jump_velocity", -4.5)
                self.trigger_jump_burst()
            self.bubble.set_message(self.character.get_random_dialogue())

    def run(self):
        """Execute the primary alternate screen execution loop."""
        # Initial greeting bubble
        greeting = self.character.get_greeting(self.memory.visits, self.memory.streak_days)
        self.bubble.set_message(greeting, speed=1.2, duration=100)

        # Force console configured for UTF-8 on Windows
        if sys.platform == 'win32':
            try:
                sys.stdout.reconfigure(encoding='utf-8')
            except Exception:
                pass

        # Enter alternate screen buffer & raw input mode
        with TerminalMode():
            frame_time = 1.0 / self.fps
            
            while self.running:
                t0 = time.perf_counter()
                
                # Check for window size adjustments
                w, h = get_terminal_size()
                self.renderer.resize(w, h)
                self.renderer.clear()

                # Get dimensions of current frame sprite
                frames = self.character.get_animation_frames(self.mind.evolution_stage, self.mind.state)
                frame_idx = self.frame % len(frames)
                grid_height = len(frames[frame_idx])
                grid_width = len(frames[frame_idx][0]) if grid_height > 0 else 8
                
                sprite_w = grid_width
                sprite_h = grid_height // 2

                # Input polling
                key = poll_key()
                self.handle_input(key)

                # Updates
                self.mind.update(key)
                
                # Verify achievements
                new_achievements = self.achievement_tracker.check_and_unlock(self.mind.evolution_stage)
                if new_achievements:
                    names = ", ".join(name for name, _ in new_achievements)
                    self.bubble.set_message(f"🏆 UNLOCKED:\n{names}!", duration=120)

                # Check IPC file for external notifications (every 12 frames / ~1 second)
                if self.frame % 12 == 0:
                    ipc_path = self.memory.save_path.parent / "ipc_msg.txt"
                    if ipc_path.exists():
                        try:
                            msg = ipc_path.read_text(encoding="utf-8").strip()
                            if msg:
                                self.bubble.set_message(msg, duration=180)
                            ipc_path.unlink()
                        except Exception:
                            pass

                self.bubble.update()
                self.particles.update()
                
                self.physics.update(w, h, sprite_w, sprite_h)

                # -----------------------------------------------------------
                # Render Scene Elements
                # -----------------------------------------------------------
                stage_color = self._get_stage_color()

                # 1. Draw floor line
                floor_row = int(self.physics.floor) + sprite_h
                if 1 <= floor_row <= h:
                    self.renderer.draw_text(1, floor_row, "─" * w, fg=(90, 90, 90))

                # 2. Draw clock widget (if configured)
                if self.config.show_clock:
                    clock_col = max(1, w - 20)
                    self.clock.render_into(self.renderer, row=2, col_start=clock_col, stage_color=stage_color)

                # 3. Draw speech bubble
                if self.bubble.active:
                    b_width = 30
                    b_row = max(1, int(self.physics.y) - 5)
                    b_col = max(1, min(w - b_width - 4, int(self.physics.x) + (sprite_w - b_width) // 2))
                    self.bubble.render_into(self.renderer, b_row, b_col, b_width, stage_color)

                # 4. Draw character sprite
                flip = self.physics.vx < -0.1
                y_bobbing = 0
                if self.mind.evolution_stage == "ASCENDED":
                    # Gentle floating bobbing effect
                    y_bobbing = int(math.sin(self.frame * 0.4) * 1.5)
                    if self.frame % 3 == 0:
                        cx = self.physics.x + sprite_w / 2 + random.uniform(-4, 4)
                        cy = self.physics.y + sprite_h / 2 + random.uniform(-2, 2)
                        self.particles.spawn(cx, cy, count=1, color=stage_color, speed=0.5)

                self.renderer.draw_sprite(
                    int(self.physics.x),
                    int(self.physics.y) + y_bobbing,
                    frames[frame_idx],
                    self.character.get_palette(self.mind.evolution_stage),
                    flip_horizontal=flip
                )

                # 5. Draw particles
                if self.config.show_particles:
                    self.particles.render_into(self.renderer)

                # 6. Draw status bar
                if self.config.show_status_bar:
                    status_seq = (
                        f"[q] quit  [space] jump/interact  [a/d/←→] move  [e] cycle stages | "
                        f"Pet: {self.character.display_name} | "
                        f"Stage: {self.mind.evolution_stage} | Mood: {self.mind.get_mood_label()}"
                    )
                    # Clip or pad status text to fit screen width
                    self.renderer.draw_text(1, h, status_seq[:w].ljust(w), fg=(120, 120, 120))

                # Present buffers to terminal stdout
                self.renderer.present()

                # Tick frame
                self.frame += 1

                # Restrict loop rate to match target FPS
                elapsed = time.perf_counter() - t0
                sleep_dur = frame_time - elapsed
                if sleep_dur > 0:
                    time.sleep(sleep_dur)

        # Output exit messages in standard scroll buffer
        print(f"\n[{self.character.display_name.upper()} COMPANION] Save state synchronized to disk.")
        print("Goodbye, Operator. Until the next compile session!\n")
