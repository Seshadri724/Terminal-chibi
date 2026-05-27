"""
Particle effects system for Terminal Chibis.
Spawns and animates ambient and action-triggered particles (jumps, lands, evolutions) with fade-out coloring.
"""

import random
from typing import List, Tuple

class Particle:
    def __init__(self, x: float, y: float, vx: float, vy: float, char: str, color: Tuple[int, int, int], life: int):
        self.x: float = float(x)
        self.y: float = float(y)
        self.vx: float = float(vx)
        self.vy: float = float(vy)
        self.char: str = char
        self.color: Tuple[int, int, int] = color
        self.life: int = life
        self.max_life: int = life

    def update(self):
        """Update particle position, applying gravity/float and drag."""
        self.x += self.vx
        self.y += self.vy
        
        # Apply slight upward float (draft) and drag friction
        self.vy -= 0.02
        self.vx *= 0.95
        self.vy *= 0.95
        
        self.life -= 1

class ParticleSystem:
    def __init__(self):
        self.particles: List[Particle] = []
        self.chars: List[str] = ['✦', '✧', '⋆', '·', '°', '*']

    def spawn(self, x: float, y: float, count: int = 5, color: Tuple[int, int, int] = (0, 255, 255), speed: float = 1.0):
        """Spawn multiple particles moving in random radial directions."""
        for _ in range(count):
            angle = random.uniform(0, 3.14159 * 2)
            mag = random.uniform(0.1, 0.8) * speed
            vx = mag * random.choice([-1, 1]) * random.uniform(0.5, 1.5)
            vy = -mag * random.uniform(0.3, 1.2) # Initial upward velocity
            char = random.choice(self.chars)
            life = random.randint(8, 20)
            self.particles.append(Particle(x, y, vx, vy, char, color, life))

    def update(self):
        """Tick all active particles and clean up expired ones."""
        active = []
        for p in self.particles:
            p.update()
            if p.life > 0:
                active.append(p)
        self.particles = active

    def render_into(self, renderer):
        """Render all active particles with fading color profiles into the double-buffer."""
        for p in self.particles:
            ix = int(p.x)
            iy = int(p.y)
            if 1 <= ix <= renderer.width and 1 <= iy <= renderer.height:
                # Fading color based on remaining life
                life_pct = p.life / p.max_life
                r = int(p.color[0] * life_pct)
                g = int(p.color[1] * life_pct)
                b = int(p.color[2] * life_pct)
                
                # Keep RGB channels within valid terminal ranges
                r = max(10, min(255, r))
                g = max(10, min(255, g))
                b = max(10, min(255, b))
                
                renderer.draw_cell(ix, iy, p.char, fg=(r, g, b))
