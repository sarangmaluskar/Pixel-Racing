"""
powerups.py - Collectibles (coins, fuel, nitro, repair), road obstacles
(cones, barriers, oil slicks), and particle / floating-text effects.
"""

import math
import os
import random
import pygame

from settings import (
    GOLD,
    IMAGES_DIR,
    LANE_CENTERS,
    NEON_CYAN,
    NEON_GREEN,
    NEON_ORANGE,
    NEON_RED,
    NEON_YELLOW,
    SCREEN_HEIGHT,
    WHITE,
)


class Particle:
    """Single particle used for sparks, smoke, nitro flames, and pickup bursts."""

    def __init__(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        color: tuple,
        size: int,
        lifetime: float,
        fade: bool = True,
    ):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.fade = fade

    def update(self, dt: float) -> bool:
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.lifetime -= dt
        return self.lifetime > 0

    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0) -> None:
        ratio = max(0.0, self.lifetime / self.max_lifetime)
        cur_size = max(2, int(self.size * (0.4 + 0.6 * ratio))) if self.fade else self.size
        alpha = int(255 * ratio) if self.fade else 255
        if alpha < 255:
            p_surf = pygame.Surface((cur_size, cur_size), pygame.SRCALPHA)
            p_surf.fill((*self.color[:3], alpha))
            surface.blit(p_surf, (int(self.x - cur_size / 2) + offset_x, int(self.y - cur_size / 2) + offset_y))
        else:
            pygame.draw.rect(
                surface,
                self.color,
                (int(self.x - cur_size / 2) + offset_x, int(self.y - cur_size / 2) + offset_y, cur_size, cur_size),
            )


class FloatingText:
    """Short-lived arcade score/pickup popup text."""

    def __init__(self, x: float, y: float, text: str, color: tuple):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.lifetime = 0.85
        self.max_lifetime = 0.85

    def update(self, dt: float) -> bool:
        self.y -= 52 * dt
        self.lifetime -= dt
        return self.lifetime > 0


class ParticleSystem:
    """Manages active particles and floating arcade popups."""

    def __init__(self):
        self.particles: list[Particle] = []
        self.popups: list[FloatingText] = []
        self._font = None

    def _get_font(self) -> pygame.font.Font:
        if self._font is None:
            self._font = pygame.font.SysFont("consolas", 18, bold=True)
        return self._font

    def emit_explosion(self, x: float, y: float, count: int = 26) -> None:
        colors = [NEON_ORANGE, NEON_YELLOW, NEON_RED, WHITE, (95, 95, 105)]
        for _ in range(count):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(70, 290)
            self.particles.append(
                Particle(
                    x,
                    y,
                    math.cos(ang) * spd,
                    math.sin(ang) * spd,
                    random.choice(colors),
                    random.randint(4, 9),
                    random.uniform(0.28, 0.65),
                )
            )

    def emit_nitro_flame(self, x: float, y: float) -> None:
        colors = [NEON_CYAN, (110, 245, 255), NEON_ORANGE, NEON_YELLOW]
        for _ in range(2):
            self.particles.append(
                Particle(
                    x + random.uniform(-4, 4),
                    y + random.uniform(-2, 4),
                    random.uniform(-22, 22),
                    random.uniform(160, 260),
                    random.choice(colors),
                    random.randint(5, 9),
                    random.uniform(0.14, 0.28),
                )
            )

    def emit_smoke(self, x: float, y: float) -> None:
        gray = random.randint(85, 145)
        self.particles.append(
            Particle(
                x + random.uniform(-6, 6),
                y,
                random.uniform(-18, 18),
                random.uniform(60, 120),
                (gray, gray, gray + 5),
                random.randint(6, 11),
                random.uniform(0.35, 0.60),
            )
        )

    def emit_sparkle(self, x: float, y: float, color: tuple, count: int = 12) -> None:
        for _ in range(count):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(55, 165)
            self.particles.append(
                Particle(
                    x,
                    y,
                    math.cos(ang) * spd,
                    math.sin(ang) * spd,
                    color,
                    random.randint(3, 6),
                    random.uniform(0.25, 0.45),
                )
            )

    def add_popup(self, x: float, y: float, text: str, color: tuple = WHITE) -> None:
        self.popups.append(FloatingText(x, y, text, color))

    def update(self, dt: float) -> None:
        self.particles = [p for p in self.particles if p.update(dt)]
        self.popups = [t for t in self.popups if t.update(dt)]

    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0) -> None:
        for p in self.particles:
            p.draw(surface, offset_x, offset_y)
        font = self._get_font()
        for pop in self.popups:
            alpha = max(0, min(255, int(255 * (pop.lifetime / pop.max_lifetime))))
            txt = font.render(pop.text, True, pop.color)
            txt.set_alpha(alpha)
            rect = txt.get_rect(center=(int(pop.x) + offset_x, int(pop.y) + offset_y))
            surface.blit(txt, rect)


def _create_powerup_sprite(kind: str) -> pygame.Surface:
    """Create pixel-art power-up sprite (and cache PNG to assets/images)."""
    surf = pygame.Surface((34, 34), pygame.SRCALPHA)
    if kind == "coin":
        pygame.draw.circle(surf, (195, 138, 15), (17, 17), 14)
        pygame.draw.circle(surf, GOLD, (17, 17), 12)
        pygame.draw.circle(surf, (255, 240, 145), (14, 13), 4)
        pygame.draw.rect(surf, (195, 138, 15), (15, 10, 4, 14))
    elif kind == "fuel":
        pygame.draw.rect(surf, (175, 28, 36), (5, 7, 24, 24), border_radius=4)
        pygame.draw.rect(surf, (235, 48, 56), (7, 9, 20, 20), border_radius=3)
        pygame.draw.rect(surf, NEON_YELLOW, (19, 3, 7, 5))
        pygame.draw.rect(surf, (245, 245, 250), (11, 14, 12, 10))
        pygame.draw.rect(surf, (235, 48, 56), (15, 16, 4, 6))
    elif kind == "nitro":
        pygame.draw.rect(surf, (18, 95, 185), (9, 8, 16, 23), border_radius=5)
        pygame.draw.rect(surf, NEON_CYAN, (11, 10, 12, 19), border_radius=4)
        pygame.draw.rect(surf, WHITE, (14, 3, 6, 6))
        pygame.draw.polygon(surf, NEON_YELLOW, [(18, 12), (13, 20), (17, 20), (15, 27), (22, 18), (18, 18)])
    else:  # repair
        pygame.draw.rect(surf, (28, 135, 70), (4, 5, 26, 24), border_radius=5)
        pygame.draw.rect(surf, NEON_GREEN, (6, 7, 22, 20), border_radius=4)
        pygame.draw.rect(surf, WHITE, (14, 10, 6, 14))
        pygame.draw.rect(surf, WHITE, (10, 14, 14, 6))

    fpath = os.path.join(IMAGES_DIR, f"powerup_{kind}.png")
    if not os.path.exists(fpath):
        try:
            pygame.image.save(surf, fpath)
        except Exception:
            pass
    return surf


def _create_obstacle_sprite(kind: str) -> pygame.Surface:
    """Create pixel-art road obstacle sprite (and cache PNG to assets/images)."""
    if kind == "barrier":
        surf = pygame.Surface((62, 26), pygame.SRCALPHA)
        pygame.draw.rect(surf, (45, 45, 52), (4, 16, 8, 9))
        pygame.draw.rect(surf, (45, 45, 52), (50, 16, 8, 9))
        pygame.draw.rect(surf, (220, 48, 52), (2, 4, 58, 14), border_radius=2)
        for sx in (10, 28, 46):
            pygame.draw.rect(surf, WHITE, (sx, 4, 10, 14))
        pygame.draw.rect(surf, (28, 30, 36), (2, 4, 58, 14), 2)
    elif kind == "oil":
        surf = pygame.Surface((52, 36), pygame.SRCALPHA)
        pygame.draw.ellipse(surf, (20, 22, 30, 220), (2, 4, 48, 28))
        pygame.draw.ellipse(surf, (48, 36, 72, 180), (8, 8, 30, 16))
        pygame.draw.ellipse(surf, (45, 115, 135, 140), (22, 14, 18, 10))
    else:  # cone
        surf = pygame.Surface((32, 32), pygame.SRCALPHA)
        pygame.draw.rect(surf, (195, 78, 20), (5, 22, 22, 7), border_radius=2)
        pygame.draw.polygon(surf, NEON_ORANGE, [(16, 3), (7, 23), (25, 23)])
        pygame.draw.polygon(surf, WHITE, [(16, 9), (11, 17), (21, 17)])

    fpath = os.path.join(IMAGES_DIR, f"obstacle_{kind}.png")
    if not os.path.exists(fpath):
        try:
            pygame.image.save(surf, fpath)
        except Exception:
            pass
    return surf


_SPRITE_CACHE: dict[str, pygame.Surface] = {}


def _get_cached_sprite(key: str, filename: str, builder) -> pygame.Surface:
    if key in _SPRITE_CACHE:
        return _SPRITE_CACHE[key]
    fpath = os.path.join(IMAGES_DIR, filename)
    if os.path.exists(fpath):
        try:
            surf = pygame.image.load(fpath).convert_alpha()
            _SPRITE_CACHE[key] = surf
            return surf
        except Exception:
            pass
    surf = builder()
    _SPRITE_CACHE[key] = surf
    return surf


class PowerUp:
    """Collectible pickup scrolling down the highway."""

    def __init__(self, lane_idx: int, y: float, kind: str):
        self.lane_idx = lane_idx
        self.kind = kind
        self.base_image = _get_cached_sprite(
            f"pu_{kind}", f"powerup_{kind}.png", lambda: _create_powerup_sprite(kind)
        )
        self.image = self.base_image
        self.rect = self.image.get_rect(center=(LANE_CENTERS[lane_idx], int(y)))
        self.x = float(self.rect.centerx)
        self.y = float(self.rect.centery)
        self.anim_time = random.uniform(0.0, 3.14)
        self.collected = False

    def update(self, scroll_speed: float, dt: float) -> None:
        self.y += scroll_speed * dt
        self.anim_time += dt * 5.0
        if self.kind == "coin":
            scale_x = max(0.25, abs(math.cos(self.anim_time)))
            w = max(8, int(self.base_image.get_width() * scale_x))
            h = self.base_image.get_height()
            self.image = pygame.transform.scale(self.base_image, (w, h))
            self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))
        else:
            bob = math.sin(self.anim_time * 1.2) * 2.5
            self.rect = self.image.get_rect(center=(int(self.x), int(self.y + bob)))

    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0) -> None:
        surface.blit(self.image, (self.rect.x + offset_x, self.rect.y + offset_y))

    @property
    def is_offscreen(self) -> bool:
        return self.rect.top > SCREEN_HEIGHT + 40


class Obstacle:
    """Static highway hazard (cone, road barrier, or oil slick)."""

    def __init__(self, lane_idx: int, y: float, kind: str):
        self.lane_idx = lane_idx
        self.kind = kind
        self.image = _get_cached_sprite(
            f"obs_{kind}", f"obstacle_{kind}.png", lambda: _create_obstacle_sprite(kind)
        )
        self.rect = self.image.get_rect(center=(LANE_CENTERS[lane_idx], int(y)))
        self.y = float(self.rect.centery)
        self.hit = False
        self.damage = {"cone": 12, "barrier": 26, "oil": 0}.get(kind, 15)

    def update(self, scroll_speed: float, dt: float) -> None:
        self.y += scroll_speed * dt
        self.rect.centery = int(self.y)

    @property
    def hitbox(self) -> pygame.Rect:
        return self.rect.inflate(-8, -6)

    def draw(self, surface: pygame.Surface, offset_x: int = 0, offset_y: int = 0) -> None:
        surface.blit(self.image, (self.rect.x + offset_x, self.rect.y + offset_y))

    @property
    def is_offscreen(self) -> bool:
        return self.rect.top > SCREEN_HEIGHT + 50
