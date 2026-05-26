import sys
import time
import math
import random

if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from .terminal import TerminalMode, get_terminal_size, poll_key, reset_seq
from .sprite import SpriteManager
from .mind import RoboMind, MEMORY_FILE
from .clock import ClockWidget
from .bubble import SpeechBubble
from .particles import ParticleSystem


class CodexCompanionApp:
    def __init__(self):
        self.running = True
        self.frame = 0
        self.FPS = 12

        # Modules
        self.sprite_manager = SpriteManager()
        self.mind = RoboMind()
        self.clock = ClockWidget()
        self.bubble = SpeechBubble()
        self.particles = ParticleSystem()

        # Physics variables
        self.x = 10.0
        self.y = 10.0
        self.vx = 0.0
        self.vy = 0.0
        self.gravity = 0.4
        self.bounce_factor = -0.5
        self.friction = 0.8
        self.floor = 18.0 # Will be updated dynamically based on terminal height
        self.was_in_air = True

        # Sprite state
        self.stage_cycle = ["PROTO", "MARK-I", "MARK-II", "ASCENDED"]
        self.stage_index = self.stage_cycle.index(self.mind.evolution_stage)

    def trigger_evolution_burst(self):
        # Spawns a beautiful circle of particles centered on the robot
        w, h = self.sprite_manager.get_dimensions(self.mind.evolution_stage, self.mind.state, self.frame)
        cx = self.x + w / 2
        cy = self.y + h / 2
        stage_color = self.mind.get_stage_color()
        self.particles.spawn(cx, cy, count=30, color=stage_color, speed=2.5)

    def trigger_jump_burst(self):
        w, h = self.sprite_manager.get_dimensions(self.mind.evolution_stage, self.mind.state, self.frame)
        bx = self.x + w / 2
        by = self.y + h
        stage_color = self.mind.get_stage_color()
        self.particles.spawn(bx, by, count=10, color=stage_color, speed=1.2)

    def trigger_land_burst(self):
        w, h = self.sprite_manager.get_dimensions(self.mind.evolution_stage, self.mind.state, self.frame)
        bx = self.x + w / 2
        by = self.y + h
        stage_color = self.mind.get_stage_color()
        self.particles.spawn(bx, by, count=15, color=stage_color, speed=1.5)

    def update_physics(self, term_width, term_height, sprite_width, sprite_height):
        # Update floor level dynamically
        # Status bar takes line term_height, floor line takes term_height - 1
        # So maximum y coordinate for sprite base is term_height - sprite_height - 2
        self.floor = float(max(5, term_height - sprite_height - 2))

        # Apply gravity
        self.vy += self.gravity
        self.x += self.vx
        self.y += self.vy

        # Apply friction/drag on ground
        if self.y >= self.floor:
            self.vx *= self.friction

        # Boundary checks: floor
        if self.y >= self.floor:
            self.y = self.floor
            if self.was_in_air:
                if self.vy > 1.0: # Only burst on notable impact
                    self.trigger_land_burst()
                self.was_in_air = False
            
            # Damped bounce
            if abs(self.vy) > 0.8:
                self.vy *= self.bounce_factor
            else:
                self.vy = 0.0
        else:
            self.was_in_air = True

        # Boundary checks: walls
        margin_right = term_width - sprite_width - 1
        if self.x < 1.0:
            self.x = 1.0
            self.vx = 0.0
        elif self.x > margin_right:
            self.x = float(margin_right)
            self.vx = 0.0

    def cycle_evolution(self):
        self.stage_index = (self.stage_index + 1) % len(self.stage_cycle)
        self.mind.evolution_stage = self.stage_cycle[self.stage_index]
        self.bubble.set_message(f"EVOLVED TO: {self.mind.evolution_stage}!", speed=2.0)
        self.trigger_evolution_burst()

    def handle_input(self, key):
        if not key:
            return

        if key == 'q' or key == '\x03': # q or Ctrl+C
            self.running = False
            return

        if key == 'e':
            self.cycle_evolution()
            return

        # Movement keys
        if key in ('a', 'left'):
            self.vx = -2.0
            self.mind.sleep_timer = 0
            if self.mind.state == "sleep":
                self.mind.state = "idle"
        elif key in ('d', 'right'):
            self.vx = 2.0
            self.mind.sleep_timer = 0
            if self.mind.state == "sleep":
                self.mind.state = "idle"
        elif key == ' ': # Space to jump / interact
            self.mind.interact()
            if self.y >= self.floor:
                self.vy = -4.5
                self.trigger_jump_burst()
            self.bubble.set_message(self.mind.get_random_dialogue())

    def render(self, term_width, term_height, sprite_width, sprite_height):
        buf = []
        # Return cursor home
        buf.append("\033[H")

        # Clear screen efficiently row by row
        # (This is fast, portable, and flicker-free because it is written in a single sys.stdout block)
        for row in range(1, term_height + 1):
            buf.append(f"\033[{row};1H" + " " * term_width)

        # Get stage colors
        stage_color = self.mind.get_stage_color()

        # 1. Render floor line
        floor_row = int(self.floor) + sprite_height
        if 0 < floor_row <= term_height:
            buf.append(f"\033[{floor_row};1H\033[90m" + "─" * term_width + reset_seq())

        # 2. Render clock widget
        # Width of clock card is 16 chars. We place it with a right margin of 4.
        clock_col = max(1, term_width - 20)
        self.clock.render_into(buf, row=2, col_start=clock_col, stage_color=stage_color)

        # 3. Render speech bubble
        if self.bubble.active:
            # Wrap length: bubble width max 30 chars
            b_width = 30
            # Position bubble above the sprite, centering it
            b_row = max(1, int(self.y) - 5) # Est bubble height around 4-5 lines
            b_col = max(1, min(term_width - b_width - 4, int(self.x) + (sprite_width - b_width) // 2))
            self.bubble.render_into(buf, start_row=b_row, start_col=b_col, max_width=b_width, stage_color=stage_color)

        # 4. Render sprite
        # We determine facing direction: if vx > 0, face right; if vx < 0, face left.
        # Let's keep face direction based on last non-zero velocity
        flip = False
        if self.vx < -0.1:
            flip = True # Flip to face left if moving left
        
        # In ASCENDED stage, we apply float bobbing using sine wave
        y_offset = 0
        if self.mind.evolution_stage == "ASCENDED":
            y_offset = int(math.sin(self.frame * 0.4) * 1.5)

        sprite_lines = self.sprite_manager.get_frame(
            self.mind.evolution_stage,
            self.mind.state,
            self.frame,
            flip_horizontal=flip
        )

        for i, line in enumerate(sprite_lines):
            r = int(self.y) + y_offset + i
            c = int(self.x)
            if 0 < r < term_height:
                buf.append(f"\033[{r};{c}H{line}")

        # 5. Spawn floating ambient particles for ASCENDED
        if self.mind.evolution_stage == "ASCENDED" and self.frame % 3 == 0:
            cx = self.x + sprite_width / 2 + random.uniform(-4, 4)
            cy = self.y + sprite_height / 2 + random.uniform(-2, 2)
            self.particles.spawn(cx, cy, count=1, color=stage_color, speed=0.5)

        # 6. Render particle system
        self.particles.render_into(buf, term_width, term_height)

        # 7. Render status bar at the bottom line
        status_seq = (f"\033[{term_height};1H\033[90m"
                      f"[q] quit  [space] jump/interact  [a/d/←→] move  [e] cycle stages | "
                      f"Stage: {self.mind.evolution_stage} | Mood: {self.mind.get_mood_label()}"
                      f"{reset_seq()}")
        buf.append(status_seq)

        # Flush buffer to stdout
        sys.stdout.write("".join(buf))
        sys.stdout.flush()

    def run(self):
        # Load greeting dialog on start
        self.bubble.set_message(self.mind.get_greeting(), speed=1.2, duration=100)

        with TerminalMode():
            frame_time = 1.0 / self.FPS
            while self.running:
                t0 = time.perf_counter()
                
                # Check terminal sizing
                w, h = get_terminal_size()

                # Get current sprite size for collision bounds
                sprite_w, sprite_h = self.sprite_manager.get_dimensions(
                    self.mind.evolution_stage,
                    self.mind.state,
                    self.frame
                )

                # Poll and handle inputs
                key = poll_key()
                self.handle_input(key)

                # Update systems
                self.mind.update(key)
                self.bubble.update()
                self.particles.update()

                self.update_physics(w, h, sprite_w, sprite_h)

                # Render frame
                self.render(w, h, sprite_w, sprite_h)

                # Frame ticks
                self.frame += 1

                # Frame rate limiter
                elapsed = time.perf_counter() - t0
                sleep_duration = frame_time - elapsed
                if sleep_duration > 0:
                    time.sleep(sleep_duration)

        # Clean exit greeting and message
        print(f"\n[CODEX COMPANION] Memory synchronized and saved at {MEMORY_FILE}.")
        print("Goodbye, Operator. Until the next compile session!\n")

def main():
    app = CodexCompanionApp()
    app.run()

if __name__ == '__main__':
    main()
