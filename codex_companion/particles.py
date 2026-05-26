import random
from .terminal import fg_rgb, reset_seq

class Particle:
    def __init__(self, x, y, vx, vy, char, color, life):
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.char = char
        self.color = color  # (r, g, b)
        self.life = life
        self.max_life = life

    def update(self):
        self.x += self.vx
        self.y += self.vy
        # Apply slight upward float (draft) and drag
        self.vy -= 0.02
        self.vx *= 0.95
        self.vy *= 0.95
        self.life -= 1

class ParticleSystem:
    def __init__(self):
        self.particles = []
        self.chars = ['✦', '✧', '⋆', '·', '°', '*']

    def spawn(self, x, y, count=5, color=(0, 255, 255), speed=1.0):
        for _ in range(count):
            angle = random.uniform(0, 3.14159 * 2)
            mag = random.uniform(0.1, 0.8) * speed
            vx = mag * random.choice([-1, 1]) * random.uniform(0.5, 1.5)
            vy = -mag * random.uniform(0.3, 1.2) # Initial upward burst
            char = random.choice(self.chars)
            life = random.randint(8, 20)
            self.particles.append(Particle(x, y, vx, vy, char, color, life))

    def update(self):
        active = []
        for p in self.particles:
            p.update()
            if p.life > 0:
                active.append(p)
        self.particles = active

    def render_into(self, buf, term_width, term_height):
        reset = reset_seq()
        for p in self.particles:
            ix = int(p.x)
            iy = int(p.y)
            if 0 < ix <= term_width and 0 < iy <= term_height:
                # Fading color based on remaining life
                life_pct = p.life / p.max_life
                r = int(p.color[0] * life_pct)
                g = int(p.color[1] * life_pct)
                b = int(p.color[2] * life_pct)
                # Keep colors within bounds
                r = max(10, min(255, r))
                g = max(10, min(255, g))
                b = max(10, min(255, b))
                
                color_seq = fg_rgb(r, g, b)
                buf.append(f"\033[{iy};{ix}H{color_seq}{p.char}{reset}")
