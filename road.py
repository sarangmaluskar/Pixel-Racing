"""
road.py - Scrolling highway, animated lane markings, curbs, finish line,
and environment-themed scenery (city, desert, forest) for Pixel Racing.
"""

import random
import pygame

from settings import (
    LANE_COUNT,
    LANE_WIDTH,
    ROAD_LEFT,
    ROAD_RIGHT,
    ROAD_WIDTH,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SHOULDER_WIDTH,
    WHITE,
)


class SceneryProp:
    """A single scrolling roadside pixel-art prop (building, cactus, tree, lamp)."""

    def __init__(self, x: float, y: float, side: str, environment: str, night_mode: bool):
        self.x = x
        self.y = y
        self.side = side
        self.environment = environment
        self.night_mode = night_mode
        self.kind = self._pick_kind()
        self.width, self.height, self.surface = self._build_surface()

    def _pick_kind(self) -> str:
        if self.environment == "city":
            return random.choices(["building", "lamp", "billboard"], weights=[60, 28, 12])[0]
        if self.environment == "desert":
            return random.choices(["cactus", "rock", "dune", "sign"], weights=[45, 25, 20, 10])[0]
        return random.choices(["pine", "oak", "bush", "cabin"], weights=[55, 22, 18, 5])[0]

    def _build_surface(self):
        if self.environment == "city":
            if self.kind == "lamp":
                w, h = 28, 36
                surf = pygame.Surface((w, h), pygame.SRCALPHA)
                pole_x = w - 6 if self.side == "left" else 4
                arm_dir = 1 if self.side == "left" else -1
                pygame.draw.rect(surf, (80, 88, 105), (pole_x, 12, 4, 22))
                pygame.draw.rect(surf, (110, 118, 138), (min(pole_x, pole_x + arm_dir * 12), 10, 14, 3))
                lamp_x = pole_x + arm_dir * 12 if self.side == "left" else 4
                if self.night_mode:
                    pygame.draw.circle(surf, (255, 235, 130, 85), (lamp_x + 2, 14), 13)
                pygame.draw.rect(surf, (255, 240, 160), (lamp_x, 12, 6, 4))
                return w, h, surf

            if self.kind == "billboard":
                w, h = 92, 54
                surf = pygame.Surface((w, h), pygame.SRCALPHA)
                pygame.draw.rect(surf, (70, 75, 90), (14, 34, 6, 18))
                pygame.draw.rect(surf, (70, 75, 90), (w - 20, 34, 6, 18))
                board_color = random.choice([(25, 35, 65), (65, 22, 52), (22, 55, 58)])
                border_color = random.choice([(0, 235, 255), (255, 65, 140), (255, 210, 50)])
                pygame.draw.rect(surf, board_color, (4, 6, w - 8, 30))
                pygame.draw.rect(surf, border_color, (4, 6, w - 8, 30), 3)
                pygame.draw.rect(surf, border_color, (14, 15, w - 28, 5))
                pygame.draw.rect(surf, WHITE, (22, 24, w - 44, 4))
                return w, h, surf

            # Building
            w = random.randint(96, 156)
            h = random.randint(100, 168)
            surf = pygame.Surface((w, h), pygame.SRCALPHA)
            base_c = random.choice([
                (54, 60, 78), (68, 62, 82), (48, 66, 80), (74, 58, 64)
            ])
            if self.night_mode:
                base_c = tuple(max(18, c - 24) for c in base_c)
            roof_c = tuple(min(255, c + 18) for c in base_c)
            shadow_c = tuple(max(10, c - 16) for c in base_c)
            pygame.draw.rect(surf, base_c, (0, 8, w, h - 8))
            pygame.draw.rect(surf, shadow_c, (w - 12, 8, 12, h - 8))
            pygame.draw.rect(surf, roof_c, (4, 4, w - 8, 10))
            pygame.draw.rect(surf, (35, 40, 52), (0, 8, w, h - 8), 2)
            # Pixel windows
            win_on = (255, 220, 110) if self.night_mode else (145, 205, 235)
            win_off = (28, 34, 48)
            cols = max(2, (w - 28) // 20)
            rows = max(3, (h - 32) // 22)
            for r in range(rows):
                for c in range(cols):
                    wx = 12 + c * 20
                    wy = 22 + r * 22
                    lit = random.random() < (0.62 if self.night_mode else 0.78)
                    pygame.draw.rect(surf, win_on if lit else win_off, (wx, wy, 10, 12))
            return w, h, surf

        if self.environment == "desert":
            if self.kind == "cactus":
                w, h = 44, 56
                surf = pygame.Surface((w, h), pygame.SRCALPHA)
                green = (58, 146, 72)
                dark_g = (38, 108, 52)
                pygame.draw.ellipse(surf, (150, 114, 62), (10, 44, 24, 10))
                pygame.draw.rect(surf, green, (17, 8, 10, 40))
                pygame.draw.rect(surf, dark_g, (23, 8, 4, 40))
                # Arms
                pygame.draw.rect(surf, green, (7, 18, 10, 7))
                pygame.draw.rect(surf, green, (7, 12, 7, 12))
                pygame.draw.rect(surf, green, (27, 22, 10, 7))
                pygame.draw.rect(surf, green, (30, 14, 7, 14))
                return w, h, surf

            if self.kind == "rock":
                w, h = 68, 52
                surf = pygame.Surface((w, h), pygame.SRCALPHA)
                c1 = random.choice([(158, 112, 74), (146, 88, 58)])
                c2 = tuple(max(20, c - 28) for c in c1)
                c3 = tuple(min(255, c + 24) for c in c1)
                pygame.draw.polygon(surf, c1, [(8, 44), (16, 16), (38, 10), (58, 22), (62, 44)])
                pygame.draw.polygon(surf, c2, [(38, 10), (58, 22), (62, 44), (36, 44)])
                pygame.draw.polygon(surf, c3, [(16, 16), (38, 10), (34, 22), (18, 24)])
                return w, h, surf

            if self.kind == "sign":
                w, h = 36, 46
                surf = pygame.Surface((w, h), pygame.SRCALPHA)
                pygame.draw.rect(surf, (120, 82, 46), (16, 20, 4, 24))
                pygame.draw.polygon(surf, (245, 205, 45), [(18, 2), (34, 16), (18, 30), (2, 16)])
                pygame.draw.polygon(surf, (35, 35, 40), [(18, 2), (34, 16), (18, 30), (2, 16)], 2)
                return w, h, surf

            # Dune
            w, h = 124, 62
            surf = pygame.Surface((w, h), pygame.SRCALPHA)
            pygame.draw.ellipse(surf, (226, 184, 112), (4, 16, 116, 42))
            pygame.draw.ellipse(surf, (198, 152, 84), (24, 28, 92, 28))
            return w, h, surf

        # Forest environment
        if self.kind == "pine":
            w, h = 68, 86
            surf = pygame.Surface((w, h), pygame.SRCALPHA)
            shade = (18, 44, 28) if self.night_mode else (28, 72, 38)
            mid = (28, 68, 42) if self.night_mode else (42, 112, 54)
            hi = (40, 92, 54) if self.night_mode else (62, 148, 72)
            pygame.draw.ellipse(surf, (16, 36, 22), (14, 70, 40, 12))
            pygame.draw.rect(surf, (92, 58, 34), (29, 56, 10, 22))
            pygame.draw.polygon(surf, shade, [(34, 24), (8, 62), (60, 62)])
            pygame.draw.polygon(surf, mid, [(34, 12), (12, 46), (56, 46)])
            pygame.draw.polygon(surf, hi, [(34, 2), (18, 30), (50, 30)])
            return w, h, surf

        if self.kind == "oak":
            w, h = 76, 80
            surf = pygame.Surface((w, h), pygame.SRCALPHA)
            c1 = (24, 64, 38) if self.night_mode else (36, 102, 48)
            c2 = (36, 88, 52) if self.night_mode else (58, 138, 68)
            pygame.draw.ellipse(surf, (18, 38, 22), (16, 64, 44, 12))
            pygame.draw.rect(surf, (96, 62, 36), (32, 46, 12, 26))
            pygame.draw.circle(surf, c1, (26, 34), 20)
            pygame.draw.circle(surf, c1, (50, 34), 20)
            pygame.draw.circle(surf, c2, (38, 24), 22)
            return w, h, surf

        if self.kind == "cabin":
            w, h = 84, 72
            surf = pygame.Surface((w, h), pygame.SRCALPHA)
            pygame.draw.rect(surf, (112, 72, 42), (10, 26, 64, 40))
            pygame.draw.polygon(surf, (150, 56, 42), [(4, 28), (42, 6), (80, 28)])
            win_c = (255, 215, 95) if self.night_mode else (175, 225, 245)
            pygame.draw.rect(surf, win_c, (20, 38, 14, 14))
            pygame.draw.rect(surf, (68, 42, 24), (46, 40, 14, 26))
            return w, h, surf

        # Bush
        w, h = 48, 38
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        c1 = (26, 74, 42) if self.night_mode else (44, 124, 56)
        c2 = (42, 104, 58) if self.night_mode else (72, 162, 82)
        pygame.draw.circle(surf, c1, (16, 22), 13)
        pygame.draw.circle(surf, c1, (32, 22), 13)
        pygame.draw.circle(surf, c2, (24, 15), 14)
        return w, h, surf


class Road:
    """Manages scrolling road surface, animated lane stripes, curbs, and scenery."""

    def __init__(self, level_config: dict):
        self.scroll_y = 0.0
        self.props: list[SceneryProp] = []
        self.speed_lines: list[dict] = []
        self.configure(level_config)

    def configure(self, level_config: dict) -> None:
        self.environment = level_config["environment"]
        self.night_mode = level_config.get("night_mode", False)
        self.theme = level_config["theme"]
        self.props.clear()
        self.speed_lines.clear()

        # Populate initial roadside props so screen starts full
        for side in ("left", "right"):
            y = -60.0
            while y < SCREEN_HEIGHT + 80:
                prop = self._spawn_prop(side, y)
                self.props.append(prop)
                y += random.randint(85, 145)

        for _ in range(18):
            self.speed_lines.append({
                "x": random.randint(ROAD_LEFT + 12, ROAD_RIGHT - 12),
                "y": random.randint(0, SCREEN_HEIGHT),
                "len": random.randint(24, 58),
            })

    def _spawn_prop(self, side: str, y: float) -> SceneryProp:
        prop = SceneryProp(0, y, side, self.environment, self.night_mode)
        if side == "left":
            max_x = max(8, ROAD_LEFT - SHOULDER_WIDTH - prop.width - 10)
            prop.x = random.randint(6, max_x)
        else:
            min_x = ROAD_RIGHT + SHOULDER_WIDTH + 10
            max_x = max(min_x + 4, SCREEN_WIDTH - prop.width - 6)
            prop.x = random.randint(min_x, max_x)
        if prop.kind == "lamp":
            prop.x = (ROAD_LEFT - SHOULDER_WIDTH - prop.width) if side == "left" else (ROAD_RIGHT + SHOULDER_WIDTH)
        return prop

    def update(self, scroll_speed: float, dt: float) -> None:
        dy = scroll_speed * dt
        self.scroll_y = (self.scroll_y + dy) % 80.0

        for prop in self.props:
            prop.y += dy

        # Recycle offscreen props at the top
        for i, prop in enumerate(self.props):
            if prop.y > SCREEN_HEIGHT + 30:
                new_prop = self._spawn_prop(prop.side, -random.randint(90, 170))
                self.props[i] = new_prop

        for line in self.speed_lines:
            line["y"] += dy * 1.45
            if line["y"] > SCREEN_HEIGHT:
                line["y"] = -line["len"]
                line["x"] = random.randint(ROAD_LEFT + 12, ROAD_RIGHT - 12)

    def draw(
        self,
        surface: pygame.Surface,
        nitro_active: bool = False,
        progress_ratio: float = 0.0,
        offset_x: int = 0,
        offset_y: int = 0,
    ) -> None:
        t = self.theme
        # 1. Outer environment background
        surface.fill(t["shoulder_bg"])

        # Sidewalk / shoulder strip along road
        pygame.draw.rect(
            surface,
            t["sidewalk"],
            (ROAD_LEFT - 42 + offset_x, 0, 42, SCREEN_HEIGHT),
        )
        pygame.draw.rect(
            surface,
            t["sidewalk"],
            (ROAD_RIGHT + offset_x, 0, 42, SCREEN_HEIGHT),
        )

        # Subtle environment ground texture stripes
        stripe_h = 80
        start_y = int(self.scroll_y) - stripe_h
        for y in range(start_y, SCREEN_HEIGHT + stripe_h, stripe_h):
            if self.environment == "desert":
                pygame.draw.rect(surface, (198, 152, 84), (24 + offset_x, y + 20 + offset_y, 70, 6))
                pygame.draw.rect(surface, (198, 152, 84), (SCREEN_WIDTH - 105 + offset_x, y + 48 + offset_y, 75, 6))
            elif self.environment == "city":
                pygame.draw.line(
                    surface,
                    (72, 78, 92),
                    (ROAD_LEFT - 42 + offset_x, y + offset_y),
                    (ROAD_LEFT - SHOULDER_WIDTH + offset_x, y + offset_y),
                    2,
                )
                pygame.draw.line(
                    surface,
                    (72, 78, 92),
                    (ROAD_RIGHT + SHOULDER_WIDTH + offset_x, y + offset_y),
                    (ROAD_RIGHT + 42 + offset_x, y + offset_y),
                    2,
                )

        # 2. Road asphalt + alternating subtle rumble bands
        pygame.draw.rect(surface, t["road"], (ROAD_LEFT + offset_x, 0, ROAD_WIDTH, SCREEN_HEIGHT))
        band_offset = int(self.scroll_y) % 80
        for y in range(band_offset - 80, SCREEN_HEIGHT + 80, 80):
            pygame.draw.rect(surface, t["road_alt"], (ROAD_LEFT + offset_x, y + offset_y, ROAD_WIDTH, 40))

        # 3. Animated red/white (or themed) curbs
        curb_seg = 40
        curb_start = (int(self.scroll_y) % (curb_seg * 2)) - curb_seg * 2
        idx = 0
        for y in range(curb_start, SCREEN_HEIGHT + curb_seg, curb_seg):
            c = t["curb_a"] if idx % 2 == 0 else t["curb_b"]
            pygame.draw.rect(
                surface, c, (ROAD_LEFT - SHOULDER_WIDTH + offset_x, y + offset_y, SHOULDER_WIDTH, curb_seg)
            )
            pygame.draw.rect(
                surface, c, (ROAD_RIGHT + offset_x, y + offset_y, SHOULDER_WIDTH, curb_seg)
            )
            idx += 1

        # Road edge crisp lines
        pygame.draw.line(
            surface, WHITE, (ROAD_LEFT + offset_x, 0), (ROAD_LEFT + offset_x, SCREEN_HEIGHT), 3
        )
        pygame.draw.line(
            surface, WHITE, (ROAD_RIGHT + offset_x, 0), (ROAD_RIGHT + offset_x, SCREEN_HEIGHT), 3
        )

        # 4. Lane markings (center double line + dashed lane dividers)
        center_x = ROAD_LEFT + ROAD_WIDTH // 2 + offset_x
        pygame.draw.rect(surface, t["center_line"], (center_x - 5, 0, 3, SCREEN_HEIGHT))
        pygame.draw.rect(surface, t["center_line"], (center_x + 2, 0, 3, SCREEN_HEIGHT))

        dash_start = int(self.scroll_y) % 80 - 80
        for lane_idx in (1, 3):
            lx = ROAD_LEFT + LANE_WIDTH * lane_idx + offset_x - 2
            for y in range(dash_start, SCREEN_HEIGHT + 80, 80):
                pygame.draw.rect(surface, t["lane_mark"], (lx, y + offset_y, 4, 42))

        # 5. Checkered Finish Line when nearing end of level (progress >= 0.96)
        if progress_ratio >= 0.96:
            # Map 0.96..1.00 -> top of screen down to player zone (~560)
            t_finish = min(1.0, (progress_ratio - 0.96) / 0.04)
            finish_y = int(-40 + t_finish * 600) + offset_y
            sq = 20
            for row in range(2):
                for col in range(ROAD_WIDTH // sq):
                    color = (245, 245, 250) if (row + col) % 2 == 0 else (20, 22, 28)
                    pygame.draw.rect(
                        surface,
                        color,
                        (ROAD_LEFT + col * sq + offset_x, finish_y + row * sq, sq, sq),
                    )

        # 6. Roadside scenery props
        for prop in self.props:
            surface.blit(prop.surface, (int(prop.x) + offset_x, int(prop.y) + offset_y))

        # 7. Nitro speed lines overlay
        if nitro_active:
            for line in self.speed_lines:
                lx = int(line["x"]) + offset_x
                ly = int(line["y"]) + offset_y
                pygame.draw.line(surface, (160, 245, 255), (lx, ly), (lx, ly + line["len"]), 2)
