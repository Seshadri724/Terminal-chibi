"""
Physics engine for Terminal Chibis.
Handles coordinates, gravity, friction, wall/floor collisions, and bouncing.
"""

class PhysicsEngine:
    def __init__(self, gravity: float = 0.4, bounce_factor: float = -0.5, friction: float = 0.8):
        self.x: float = 10.0
        self.y: float = 10.0
        self.vx: float = 0.0
        self.vy: float = 0.0
        self.gravity: float = gravity
        self.bounce_factor: float = bounce_factor
        self.friction: float = friction
        self.floor: float = 18.0
        self.was_in_air: bool = True
        
        self.on_land_callback = None

    def reset_position(self, x: float, y: float):
        """Set position and reset velocities."""
        self.x = x
        self.y = y
        self.vx = 0.0
        self.vy = 0.0
        self.was_in_air = True

    def update(self, term_width: int, term_height: int, sprite_width: int, sprite_height: int):
        """Update sprite coordinates based on velocity, gravity, and boundaries."""
        # Floor level is dynamically adjusted to leave room for the floor line and status bar
        self.floor = float(max(5, term_height - sprite_height - 2))

        # Apply gravity
        self.vy += self.gravity
        self.x += self.vx
        self.y += self.vy

        # Apply friction/drag on the floor
        if self.y >= self.floor:
            self.vx *= self.friction

        # Floor collision check
        if self.y >= self.floor:
            self.y = self.floor
            if self.was_in_air:
                if self.vy > 1.0 and self.on_land_callback:
                    self.on_land_callback(self.vy)
                self.was_in_air = False

            # Damped bounce
            if abs(self.vy) > 0.8:
                self.vy *= self.bounce_factor
            else:
                self.vy = 0.0
        else:
            self.was_in_air = True

        # Wall collision check (leave margin of 1 column on left and right)
        margin_right = term_width - sprite_width - 1
        if self.x < 1.0:
            self.x = 1.0
            self.vx = 0.0
        elif self.x > margin_right:
            self.x = float(margin_right)
            self.vx = 0.0
