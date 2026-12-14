"""
enemy.py - Traffic vehicles, heavy trucks, police interceptors, and
lane-changing AI opponent racers, plus safe non-overlapping wave spawning.
"""

import random
import pygame

from settings import (
    LANE_CENTERS,
    LANE_COUNT,
    SCREEN_HEIGHT,
    draw_pixel_car_surface,
    load_sprite_safe,
)

ENEMY_SPECS = {
    "sedan_blue": {
        "filename": "enemy_sedan_blue.png",
        "colors": ((65, 130, 210), (195, 215, 235), (255, 255, 255)),
        "style": "sedan",
        "speed_mult": 0.92,
        "damage": 22,
        "can_weave": False,
    },
    "sedan_green": {
        "filename": "enemy_sedan_green.png",
        "colors": ((70, 165, 110), (210, 230, 215), (255, 255, 255)),
        "style": "sedan",
        "speed_mult": 0.98,
        "damage": 22,
        "can_weave": False,
    },
    "taxi": {
        "filename": "enemy_taxi.png",
        "colors": ((240, 195, 35), (25, 25, 30), (255, 245, 150)),
        "style": "taxi",
        "speed_mult": 1.04,
        "damage": 24,
        "can_weave": True,
    },
    "truck": {
        "filename": "enemy_truck.png",
        "colors": ((185, 72, 62), (220, 224, 232), (255, 190, 50)),
        "style": "truck",
        "speed_mult": 0.72,
        "damage": 34,
        "can_weave": False,
    },
    "rival": {
        "filename": "enemy_rival.png",
        "colors": ((255, 50, 115), (250, 225, 65), (0, 235, 255)),
        "style": "rival",
        "speed_mult": 1.18,
        "damage": 26,
        "can_weave": True,
    },
    "police": {
        "filename": "enemy_police.png",
        "colors": ((26, 30, 40), (245, 245, 250), (0, 185, 255)),
        "style": "police",
        "speed_mult": 1.12,
        "damage": 28,
        "can_weave": True,
    },
}

_ENEMY_SPRITE_CACHE: dict[str, pygame.Surface] = {}


def _get_enemy_sprite(kind: str) -> pygame.Surface:
    if kind in _ENEMY_SPRITE_CACHE:
        return _ENEMY_SPRITE_CACHE[kind]
    spec = ENEMY_SPECS[kind]
    c1, c2, c3 = spec["colors"]
    surf = load_sprite_safe(
        spec["filename"],
        lambda: draw_pixel_car_surface(c1, c2, c3, style=spec["style"], facing_up=True),
    )
    _ENEMY_SPRITE_CACHE[kind] = surf
    return surf


class EnemyCar:
    """AI traffic vehicle or rival racer driving on the highway."""

    def __init__(
        self,
        lane_idx: int,
        y: float,
        kind: str,
        base_traffic_speed: float,
        ai_aggression: float = 0.5,
    ):
        self.lane_idx = lane_idx
        self.target_lane = lane_idx
        self.kind = kind
        spec = ENEMY_SPECS[kind]
        self.base_image = _get_enemy_sprite(kind)
        self.image = self.base_image
        self.x = float(LANE_CENTERS[lane_idx])
        self.y = float(y)
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))

        jitter = random.uniform(-16.0, 16.0)
        self.forward_speed = base_traffic_speed * spec["speed_mult"] + jitter
        self.damage = spec["damage"]
        self.can_weave = spec["can_weave"]
        self.ai_aggression = ai_aggression
        self.lane_cooldown = random.uniform(0.9, 2.2)
        self.siren_timer = 0.0
        self.overtaken = False

    def update(
        self,
        player_speed: float,
        player_x: float,
        dt: float,
        all_enemies: list["EnemyCar"],
    ) -> None:
        self.siren_timer += dt

        # Check traffic spacing directly ahead in same lane
        for other in all_enemies:
            if other is self:
                continue
            if abs(other.x - self.x) < 48 and 0 < (self.y - other.y) < 135:
                # Match slower car ahead to avoid piling up
                self.forward_speed = min(self.forward_speed, other.forward_speed - 5)

        # AI lane changing for rivals, police, and taxis
        if self.can_weave and 40 < self.y < SCREEN_HEIGHT - 220:
            self.lane_cooldown -= dt
            if self.lane_cooldown <= 0:
                self.lane_cooldown = random.uniform(1.1, 2.4)
                if random.random() < (0.35 + self.ai_aggression * 0.45):
                    # Choose adjacent lane safely
                    candidates = []
                    for d in (-1, 1):
                        nl = self.lane_idx + d
                        if 0 <= nl < LANE_COUNT and self._is_lane_clear(nl, all_enemies):
                            candidates.append(nl)
                    if candidates:
                        if self.kind in ("police", "rival") and random.random() < self.ai_aggression:
                            # Steer toward player's horizontal position
                            candidates.sort(key=lambda l: abs(LANE_CENTERS[l] - player_x))
                            self.target_lane = candidates[0]
                        else:
                            self.target_lane = random.choice(candidates)

        # Smooth lateral lane transition
        target_x = float(LANE_CENTERS[self.target_lane])
        dx = target_x - self.x
        if abs(dx) > 2.0:
            step = max(-185.0 * dt, min(185.0 * dt, dx * 5.0 * dt))
            self.x += step
            tilt = -max(-7.0, min(7.0, dx * 0.08))
            self.image = pygame.transform.rotate(self.base_image, tilt)
        else:
            self.x = target_x
            self.lane_idx = self.target_lane
            self.image = self.base_image

        # Scroll vertically relative to player's speed
        rel_speed = player_speed - self.forward_speed
        # Ensure traffic still clears off the screen gradually even if player coasts slowly
        effective_rel = max(65.0, rel_speed) if self.y < 80 else rel_speed
        self.y += effective_rel * dt
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))

    def _is_lane_clear(self, lane: int, all_enemies: list["EnemyCar"]) -> bool:
        lx = LANE_CENTERS[lane]
        for other in all_enemies:
            if other is self:
                continue
            if abs(other.x - lx) < 52 and abs(other.y - self.y) < 140:
                return False
        return True

    @property
    def hitbox(self) -> pygame.Rect:
        return self.rect.inflate(-12, -12)

    @property
    def is_offscreen(self) -> bool:
        return self.rect.top > SCREEN_HEIGHT + 140 or self.rect.bottom < -280

    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0) -> None:
        surface.blit(self.image, (self.rect.x + offset_x, self.rect.y + offset_y))
        # Flashing siren glow on police cars
        if self.kind == "police":
            flash_red = int(self.siren_timer * 10) % 2 == 0
            glow_c = (255, 45, 55, 110) if flash_red else (45, 150, 255, 110)
            glow = pygame.Surface((28, 28), pygame.SRCALPHA)
            pygame.draw.circle(glow, glow_c, (14, 14), 13)
            gx = self.rect.centerx - (18 if flash_red else 10) + offset_x
            gy = self.rect.centery - 14 + offset_y
            surface.blit(glow, (gx, gy))


def pick_enemy_kind(level_config: dict) -> str:
    """Choose a traffic/AI enemy type weighted by the current level."""
    rival_p = level_config.get("rival_chance", 0.25)
    roll = random.random()
    if roll < rival_p * 0.65:
        return "rival"
    if roll < rival_p:
        return "police"
    return random.choices(
        ["sedan_blue", "sedan_green", "taxi", "truck"],
        weights=[30, 28, 22, 20],
    )[0]


def find_safe_spawn_lane(
    enemies: list[EnemyCar],
    obstacles: list,
    spawn_y: float = -120.0,
) -> int | None:
    """
    Pick a random lane at spawn_y that won't overlap existing cars/obstacles
    and never walls off all 4 lanes simultaneously.
    """
    lanes = list(range(LANE_COUNT))
    random.shuffle(lanes)

    # Count how many lanes are occupied near the top zone
    blocked_top_lanes = set()
    for e in enemies:
        if e.y < 140:
            blocked_top_lanes.add(e.lane_idx)
    for obs in obstacles:
        if obs.y < 140:
            blocked_top_lanes.add(obs.lane_idx)

    # Always keep at least one open escape lane across the top wave
    if len(blocked_top_lanes) >= LANE_COUNT - 1:
        return None

    for lane in lanes:
        lx = LANE_CENTERS[lane]
        conflict = False
        for e in enemies:
            if abs(e.x - lx) < 55 and abs(e.y - spawn_y) < 185:
                conflict = True
                break
        if conflict:
            continue
        for obs in obstacles:
            if obs.lane_idx == lane and abs(obs.y - spawn_y) < 140:
                conflict = True
                break
        if not conflict:
            return lane
    return None
