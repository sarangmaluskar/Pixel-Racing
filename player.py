"""
player.py - Player racing car physics, keyboard controls, nitro boost,
health/damage system, fuel consumption, and animated exhaust effects.
"""

import math
import pygame

from settings import (
    ROAD_LEFT,
    ROAD_RIGHT,
    SCREEN_HEIGHT,
    draw_pixel_car_surface,
    get_car_by_id,
    load_sprite_safe,
)


class PlayerCar:
    """Controllable top-down racing car with arcade physics and nitro boost."""

    def __init__(self, car_id: str = "street_blazer"):
        self.spec = get_car_by_id(car_id)
        self.car_id = self.spec["id"]

        # Load pixel-art sprite from assets/images or generate fallback
        filename = f"car_{self.car_id}.png"
        self.base_image = load_sprite_safe(
            filename,
            lambda: draw_pixel_car_surface(
                self.spec["primary_color"],
                self.spec["secondary_color"],
                self.spec["accent_color"],
                style="sport",
                facing_up=True,
            ),
        )
        self.image = self.base_image
        self.rect = self.image.get_rect(center=(ROAD_LEFT + 220, SCREEN_HEIGHT - 125))
        self.x = float(self.rect.centerx)
        self.y = float(self.rect.centery)

        # Performance specs
        self.min_speed = 150.0
        self.cruise_speed = 320.0
        self.max_speed = float(self.spec["max_speed"])
        self.accel_rate = float(self.spec["accel"])
        self.brake_rate = 580.0
        self.handling = float(self.spec["handling"])
        self.nitro_mult = float(self.spec["nitro_power"])

        # Dynamic state
        self.speed = 260.0
        self.vx = 0.0
        self.tilt_angle = 0.0
        self.max_health = int(self.spec["max_health"])
        self.health = float(self.max_health)
        self.fuel = 100.0
        self.nitro = 100.0
        self.nitro_active = False
        self.braking = False
        self.accelerating = False

        # Timers
        self.invuln_timer = 0.0
        self.slip_timer = 0.0
        self.slip_dir = 1.0
        self.smoke_timer = 0.0
        self.flame_timer = 0.0
        self.skid_marks: list[dict] = []

    def reset(self, car_id: str | None = None) -> None:
        if car_id and car_id != self.car_id:
            self.__init__(car_id)
            return
        self.x = float(ROAD_LEFT + 220)
        self.y = float(SCREEN_HEIGHT - 125)
        self.rect.center = (int(self.x), int(self.y))
        self.speed = 260.0
        self.vx = 0.0
        self.tilt_angle = 0.0
        self.health = float(self.max_health)
        self.fuel = 100.0
        self.nitro = 100.0
        self.nitro_active = False
        self.invuln_timer = 0.0
        self.slip_timer = 0.0
        self.skid_marks.clear()

    def update(self, dt: float, keys, fuel_drain_mult: float = 1.0, particles=None, sound=None) -> None:
        # Timers
        if self.invuln_timer > 0:
            self.invuln_timer = max(0.0, self.invuln_timer - dt)
        if self.slip_timer > 0:
            self.slip_timer = max(0.0, self.slip_timer - dt)

        # Vertical / Speed Controls (UP/W accelerate, DOWN/S brake)
        self.accelerating = bool(keys[pygame.K_UP] or keys[pygame.K_w])
        self.braking = bool(keys[pygame.K_DOWN] or keys[pygame.K_s])
        wants_nitro = bool(keys[pygame.K_SPACE] or keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT])

        if wants_nitro and self.nitro > 4.0 and not self.braking:
            if not self.nitro_active and sound is not None:
                sound.play("nitro")
            self.nitro_active = True
        else:
            self.nitro_active = False

        effective_max = self.max_speed * (self.nitro_mult if self.nitro_active else 1.0)

        if self.nitro_active:
            self.speed += self.accel_rate * 1.65 * dt
            self.nitro = max(0.0, self.nitro - 28.0 * dt)
            if particles is not None:
                self.flame_timer += dt
                if self.flame_timer >= 0.025:
                    self.flame_timer = 0.0
                    particles.emit_nitro_flame(self.x - 10, self.rect.bottom - 2)
                    particles.emit_nitro_flame(self.x + 10, self.rect.bottom - 2)
        elif self.braking:
            self.speed -= self.brake_rate * dt
            self.nitro = min(100.0, self.nitro + 6.0 * dt)
            if self.speed > self.min_speed + 40 and random_skid_tick(self, dt):
                self.skid_marks.append({"x1": self.x - 14, "x2": self.x + 14, "y": self.rect.bottom - 6, "alpha": 140})
        elif self.accelerating:
            self.speed += self.accel_rate * dt
            self.nitro = min(100.0, self.nitro + 4.5 * dt)
        else:
            # Gentle coast toward cruise speed
            if self.speed > self.cruise_speed:
                self.speed -= 130.0 * dt
            elif self.speed < self.cruise_speed:
                self.speed += 110.0 * dt
            self.nitro = min(100.0, self.nitro + 5.5 * dt)

        self.speed = max(self.min_speed, min(effective_max, self.speed))

        # Horizontal Steering (LEFT/A, RIGHT/D)
        steer = 0.0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            steer -= 1.0
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            steer += 1.0

        target_vx = steer * self.handling
        if self.slip_timer > 0:
            target_vx = target_vx * 0.45 + self.slip_dir * 210.0 * math.sin(self.slip_timer * 14.0)

        # Smooth lateral velocity interpolation
        blend = min(1.0, dt * 12.0)
        self.vx += (target_vx - self.vx) * blend
        self.x += self.vx * dt

        # Clamp within highway asphalt
        half_w = self.base_image.get_width() / 2.0
        min_x = ROAD_LEFT + half_w + 4
        max_x = ROAD_RIGHT - half_w - 4
        if self.x < min_x:
            self.x = min_x
            self.vx = 0.0
        elif self.x > max_x:
            self.x = max_x
            self.vx = 0.0

        # Subtle vertical position shift based on speed for dynamic camera feel
        speed_ratio = (self.speed - self.min_speed) / max(1.0, (self.max_speed - self.min_speed))
        target_y = (SCREEN_HEIGHT - 115) - speed_ratio * 42.0
        self.y += (target_y - self.y) * min(1.0, dt * 5.0)

        # Visual tilt proportional to lateral velocity
        target_tilt = -(self.vx / max(1.0, self.handling)) * 8.5
        self.tilt_angle += (target_tilt - self.tilt_angle) * min(1.0, dt * 14.0)
        self.image = pygame.transform.rotate(self.base_image, self.tilt_angle)
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))

        # Fuel consumption
        throttle_factor = 1.35 if self.accelerating else (0.75 if self.braking else 0.95)
        self.fuel = max(0.0, self.fuel - (2.35 * throttle_factor * fuel_drain_mult) * dt)

        # Low-health damage smoke
        if self.health <= self.max_health * 0.38 and particles is not None:
            self.smoke_timer += dt
            if self.smoke_timer >= 0.09:
                self.smoke_timer = 0.0
                particles.emit_smoke(self.x, self.rect.top + 14)

        # Scroll & fade tire skid marks
        for mark in self.skid_marks:
            mark["y"] += self.speed * dt
            mark["alpha"] -= 240 * dt
        self.skid_marks = [m for m in self.skid_marks if m["alpha"] > 8 and m["y"] < SCREEN_HEIGHT + 20]

    @property
    def hitbox(self) -> pygame.Rect:
        return self.rect.inflate(-14, -14)

    @property
    def speed_kmh(self) -> int:
        return int(self.speed * 0.34)

    def take_damage(self, amount: float) -> bool:
        """Apply damage if not invulnerable. Returns True if damage was applied."""
        if self.invuln_timer > 0:
            return False
        self.health = max(0.0, self.health - amount)
        self.invuln_timer = 1.05
        self.speed = max(self.min_speed, self.speed * 0.65)
        self.nitro_active = False
        return True

    def apply_oil_slip(self) -> None:
        if self.slip_timer <= 0:
            self.slip_timer = 0.95
            self.slip_dir = -1.0 if self.vx >= 0 else 1.0

    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0) -> None:
        # Draw skid marks behind the car
        for mark in self.skid_marks:
            a = max(0, min(255, int(mark["alpha"])))
            skid = pygame.Surface((6, 12), pygame.SRCALPHA)
            skid.fill((18, 18, 22, a))
            surface.blit(skid, (int(mark["x1"]) + offset_x, int(mark["y"]) + offset_y))
            surface.blit(skid, (int(mark["x2"]) + offset_x, int(mark["y"]) + offset_y))

        # Invulnerability blink after crash
        if self.invuln_timer > 0 and int(self.invuln_timer * 14) % 2 == 0:
            return

        # Braking red taillight glow
        if self.braking:
            glow = pygame.Surface((48, 16), pygame.SRCALPHA)
            pygame.draw.circle(glow, (255, 40, 40, 110), (12, 8), 8)
            pygame.draw.circle(glow, (255, 40, 40, 110), (36, 8), 8)
            surface.blit(glow, (self.rect.centerx - 24 + offset_x, self.rect.bottom - 10 + offset_y))

        surface.blit(self.image, (self.rect.x + offset_x, self.rect.y + offset_y))


def random_skid_tick(player: PlayerCar, dt: float) -> bool:
    return int((player.fuel + player.speed * 0.1) * 10) % 2 == 0
