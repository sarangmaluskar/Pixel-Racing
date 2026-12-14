"""
menu.py - Interactive arcade buttons with hover animations, Main Menu,
Instructions, Garage (car selection & unlocking), Pause, Level Complete,
Game Over screens, and the in-game HUD with speedometer.
"""

import math
import pygame

from levels import LEVELS, TOTAL_LEVELS
from settings import (
    CAR_CATALOG,
    DIFFICULTIES,
    DIFFICULTY_ORDER,
    GOLD,
    GRAY,
    NEON_CYAN,
    NEON_GREEN,
    NEON_ORANGE,
    NEON_PINK,
    NEON_RED,
    NEON_YELLOW,
    OFF_WHITE,
    ROAD_LEFT,
    ROAD_RIGHT,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    UI_BG,
    UI_BORDER,
    UI_PANEL,
    WHITE,
    draw_pixel_car_surface,
    load_sprite_safe,
)


class Button:
    """Retro arcade UI button with smooth hover scale, glow, and click action."""

    def __init__(
        self,
        rect: tuple[int, int, int, int],
        text: str,
        accent_color: tuple = NEON_CYAN,
        text_color: tuple = WHITE,
        font_size: int = 24,
        enabled: bool = True,
    ):
        self.base_rect = pygame.Rect(rect)
        self.text = text
        self.accent_color = accent_color
        self.text_color = text_color
        self.font = pygame.font.SysFont("consolas", font_size, bold=True)
        self.enabled = enabled
        self.hovered = False
        self.hover_anim = 0.0

    def update(self, mouse_pos: tuple[int, int], dt: float) -> None:
        self.hovered = self.enabled and self.base_rect.collidepoint(mouse_pos)
        target = 1.0 if self.hovered else 0.0
        self.hover_anim += (target - self.hover_anim) * min(1.0, dt * 16.0)

    def is_clicked(self, event: pygame.event.Event) -> bool:
        return (
            self.enabled
            and event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.base_rect.collidepoint(event.pos)
        )

    def draw(self, surface: pygame.Surface) -> None:
        grow_x = int(self.hover_anim * 10)
        grow_y = int(self.hover_anim * 4)
        r = self.base_rect.inflate(grow_x, grow_y)

        if not self.enabled:
            bg = (30, 34, 46)
            border = (65, 70, 88)
            txt_c = GRAY
        else:
            bg = (
                int(UI_PANEL[0] + self.hover_anim * 22),
                int(UI_PANEL[1] + self.hover_anim * 26),
                int(UI_PANEL[2] + self.hover_anim * 34),
            )
            border = self.accent_color if self.hovered else UI_BORDER
            txt_c = WHITE if self.hovered else self.text_color

        # Shadow
        shadow = r.move(0, 4)
        pygame.draw.rect(surface, (8, 10, 16), shadow, border_radius=8)
        # Body & Border
        pygame.draw.rect(surface, bg, r, border_radius=8)
        pygame.draw.rect(surface, border, r, 3 if self.hovered else 2, border_radius=8)

        # Left arcade accent pip
        pip_c = self.accent_color if self.enabled else GRAY
        pygame.draw.rect(surface, pip_c, (r.left + 8, r.top + 8, 5, r.height - 16), border_radius=2)

        label = self.font.render(self.text, True, txt_c)
        surface.blit(label, label.get_rect(center=r.center))


class MenuSystem:
    """Renders and handles events for all menus, Garage, and Gameplay HUD."""

    def __init__(self):
        self.f_title = pygame.font.SysFont("consolas", 60, bold=True)
        self.f_sub = pygame.font.SysFont("consolas", 20, bold=True)
        self.f_head = pygame.font.SysFont("consolas", 36, bold=True)
        self.f_med = pygame.font.SysFont("consolas", 22, bold=True)
        self.f_sm = pygame.font.SysFont("consolas", 16, bold=True)
        self.f_xs = pygame.font.SysFont("consolas", 14)

        self.anim_time = 0.0
        self.garage_index = 0
        self.car_previews: dict[str, pygame.Surface] = {}

        # Main Menu primary buttons
        cx = SCREEN_WIDTH // 2 - 140
        self.btn_play = Button((cx, 255, 280, 54), "PLAY RACE", NEON_GREEN, font_size=26)
        self.btn_garage = Button((cx, 325, 280, 52), "GARAGE", NEON_CYAN, font_size=24)
        self.btn_instructions = Button((cx, 395, 280, 52), "INSTRUCTIONS", NEON_YELLOW, font_size=24)
        self.btn_exit = Button((cx, 465, 280, 52), "EXIT GAME", NEON_PINK, font_size=24)

        # Difficulty & Level selector pills on Main Menu
        self.btn_diff_prev = Button((cx - 10, 545, 44, 38), "<", NEON_ORANGE, font_size=22)
        self.btn_diff_next = Button((cx + 246, 545, 44, 38), ">", NEON_ORANGE, font_size=22)
        self.btn_lvl_prev = Button((cx - 10, 595, 44, 38), "<", NEON_CYAN, font_size=22)
        self.btn_lvl_next = Button((cx + 246, 595, 44, 38), ">", NEON_CYAN, font_size=22)
        self.btn_sound = Button((SCREEN_WIDTH - 195, 18, 82, 34), "SFX:ON", NEON_GREEN, font_size=15)
        self.btn_music = Button((SCREEN_WIDTH - 103, 18, 85, 34), "BGM:ON", NEON_CYAN, font_size=15)

        # Instructions screen
        self.btn_back = Button((SCREEN_WIDTH // 2 - 110, SCREEN_HEIGHT - 78, 220, 48), "BACK TO MENU", NEON_CYAN)

        # Garage screen
        self.btn_car_prev = Button((140, 290, 64, 58), "<", NEON_CYAN, font_size=30)
        self.btn_car_next = Button((SCREEN_WIDTH - 204, 290, 64, 58), ">", NEON_CYAN, font_size=30)
        self.btn_car_action = Button((SCREEN_WIDTH // 2 - 135, 555, 270, 52), "SELECT CAR", NEON_GREEN, font_size=22)
        self.btn_garage_back = Button((34, 26, 140, 42), "BACK", NEON_PINK, font_size=18)

        # Pause menu
        px = SCREEN_WIDTH // 2 - 130
        self.btn_resume = Button((px, 275, 260, 52), "RESUME", NEON_GREEN)
        self.btn_pause_restart = Button((px, 345, 260, 52), "RESTART", NEON_YELLOW)
        self.btn_pause_menu = Button((px, 415, 260, 52), "MAIN MENU", NEON_PINK)

        # Game Over & Level Complete buttons
        self.btn_go_restart = Button((px, 430, 260, 52), "RACE AGAIN", NEON_GREEN)
        self.btn_go_garage = Button((px, 498, 260, 48), "GARAGE", NEON_CYAN)
        self.btn_go_menu = Button((px, 562, 260, 48), "MAIN MENU", NEON_PINK)

        self.btn_lc_next = Button((px, 430, 260, 52), "NEXT LEVEL", NEON_GREEN)
        self.btn_lc_garage = Button((px, 498, 260, 48), "GARAGE", NEON_CYAN)
        self.btn_lc_menu = Button((px, 562, 260, 48), "MAIN MENU", NEON_PINK)

    def _get_car_preview(self, car: dict) -> pygame.Surface:
        cid = car["id"]
        if cid not in self.car_previews:
            surf = load_sprite_safe(
                f"car_{cid}.png",
                lambda: draw_pixel_car_surface(
                    car["primary_color"], car["secondary_color"], car["accent_color"], "sport", True
                ),
            )
            self.car_previews[cid] = pygame.transform.scale(
                surf, (surf.get_width() * 2, surf.get_height() * 2)
            )
        return self.car_previews[cid]

    def draw_retro_bg(self, surface: pygame.Surface, dt: float) -> None:
        self.anim_time += dt
        surface.fill(UI_BG)
        # Scrolling retro grid
        spacing = 48
        offset = int((self.anim_time * 45) % spacing)
        for x in range(0, SCREEN_WIDTH, spacing):
            pygame.draw.line(surface, (28, 36, 56), (x, 0), (x, SCREEN_HEIGHT), 1)
        for y in range(offset - spacing, SCREEN_HEIGHT, spacing):
            pygame.draw.line(surface, (28, 36, 56), (0, y), (SCREEN_WIDTH, y), 1)

        # Racing stripe centerpiece behind menu
        pygame.draw.rect(surface, (24, 28, 42), (SCREEN_WIDTH // 2 - 205, 0, 410, SCREEN_HEIGHT))
        pygame.draw.line(surface, NEON_CYAN, (SCREEN_WIDTH // 2 - 205, 0), (SCREEN_WIDTH // 2 - 205, SCREEN_HEIGHT), 2)
        pygame.draw.line(surface, NEON_PINK, (SCREEN_WIDTH // 2 + 205, 0), (SCREEN_WIDTH // 2 + 205, SCREEN_HEIGHT), 2)

    # ------------------------------------------------------------------
    # MAIN MENU
    # ------------------------------------------------------------------
    def update_main_menu(self, mouse_pos, dt: float, save_data: dict) -> None:
        self.btn_sound.text = f"SFX:{'ON' if save_data.get('sound_enabled', True) else 'OFF'}"
        self.btn_sound.accent_color = NEON_GREEN if save_data.get("sound_enabled", True) else NEON_RED
        self.btn_music.text = f"BGM:{'ON' if save_data.get('music_enabled', True) else 'OFF'}"
        self.btn_music.accent_color = NEON_CYAN if save_data.get("music_enabled", True) else NEON_RED

        for b in (
            self.btn_play, self.btn_garage, self.btn_instructions, self.btn_exit,
            self.btn_diff_prev, self.btn_diff_next, self.btn_lvl_prev, self.btn_lvl_next,
            self.btn_sound, self.btn_music,
        ):
            b.update(mouse_pos, dt)

    def draw_main_menu(
        self,
        surface: pygame.Surface,
        dt: float,
        save_data: dict,
        selected_level: int,
    ) -> None:
        self.draw_retro_bg(surface, dt)

        # Top-left stats badge
        badge = pygame.Rect(18, 16, 250, 62)
        pygame.draw.rect(surface, UI_PANEL, badge, border_radius=8)
        pygame.draw.rect(surface, UI_BORDER, badge, 2, border_radius=8)
        hs_txt = self.f_sm.render(f"HIGH SCORE: {save_data.get('high_score', 0):,}", True, NEON_YELLOW)
        coin_txt = self.f_sm.render(f"COINS: {save_data.get('coins', 0)}", True, GOLD)
        surface.blit(hs_txt, (32, 24))
        surface.blit(coin_txt, (32, 48))

        self.btn_sound.draw(surface)
        self.btn_music.draw(surface)

        # Title with pulsing neon shadow
        pulse = math.sin(self.anim_time * 3.5) * 3
        title_shadow = self.f_title.render("PIXEL RACING", True, NEON_PINK)
        title_main = self.f_title.render("PIXEL RACING", True, WHITE)
        tx = SCREEN_WIDTH // 2
        ty = 112 + int(pulse)
        surface.blit(title_shadow, title_shadow.get_rect(center=(tx + 4, ty + 4)))
        surface.blit(title_main, title_main.get_rect(center=(tx, ty)))

        sub = self.f_sub.render("RETRO ARCADE HIGHWAY EDITION", True, NEON_CYAN)
        surface.blit(sub, sub.get_rect(center=(tx, 164)))

        # Selected car summary pill
        sel_car = next((c for c in CAR_CATALOG if c["id"] == save_data.get("selected_car")), CAR_CATALOG[0])
        car_pill = self.f_sm.render(f"CAR: {sel_car['name'].upper()}", True, OFF_WHITE)
        surface.blit(car_pill, car_pill.get_rect(center=(tx, 204)))

        # Primary Buttons
        for b in (self.btn_play, self.btn_garage, self.btn_instructions, self.btn_exit):
            b.draw(surface)

        # Difficulty & Level Selector Bars
        diff_name = save_data.get("difficulty", "Normal")
        diff_col = DIFFICULTIES[diff_name]["color"]
        diff_box = pygame.Rect(SCREEN_WIDTH // 2 - 96, 545, 192, 38)
        pygame.draw.rect(surface, UI_PANEL, diff_box, border_radius=6)
        pygame.draw.rect(surface, UI_BORDER, diff_box, 2, border_radius=6)
        d_lbl = self.f_sm.render(f"MODE: {diff_name.upper()}", True, diff_col)
        surface.blit(d_lbl, d_lbl.get_rect(center=diff_box.center))

        lvl = LEVELS[selected_level - 1]
        lvl_box = pygame.Rect(SCREEN_WIDTH // 2 - 96, 595, 192, 38)
        pygame.draw.rect(surface, UI_PANEL, lvl_box, border_radius=6)
        pygame.draw.rect(surface, UI_BORDER, lvl_box, 2, border_radius=6)
        l_lbl = self.f_sm.render(f"LVL {lvl['level_num']}: {lvl['environment'].upper()}", True, NEON_CYAN)
        surface.blit(l_lbl, l_lbl.get_rect(center=lvl_box.center))

        for b in (self.btn_diff_prev, self.btn_diff_next, self.btn_lvl_prev, self.btn_lvl_next):
            b.draw(surface)

        hint = self.f_xs.render("Controls: WASD/Arrows to Drive | SPACE/SHIFT for Nitro | ESC to Pause", True, GRAY)
        surface.blit(hint, hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 28)))

    # ------------------------------------------------------------------
    # INSTRUCTIONS SCREEN
    # ------------------------------------------------------------------
    def update_instructions(self, mouse_pos, dt: float) -> None:
        self.btn_back.update(mouse_pos, dt)

    def draw_instructions(self, surface: pygame.Surface, dt: float) -> None:
        self.draw_retro_bg(surface, dt)
        head = self.f_head.render("HOW TO PLAY", True, NEON_YELLOW)
        surface.blit(head, head.get_rect(center=(SCREEN_WIDTH // 2, 56)))

        panel = pygame.Rect(90, 96, SCREEN_WIDTH - 180, 520)
        pygame.draw.rect(surface, UI_PANEL, panel, border_radius=12)
        pygame.draw.rect(surface, NEON_CYAN, panel, 2, border_radius=12)

        sections = [
            ("DRIVING CONTROLS", NEON_CYAN, [
                "UP / W       : Accelerate",
                "DOWN / S     : Brake (lights & tire skids)",
                "LEFT / A     : Steer Left",
                "RIGHT / D    : Steer Right",
                "SPACE / SHIFT: Activate Nitro Boost",
                "ESC          : Pause Race",
            ]),
            ("TRACK PICKUPS & HAZARDS", NEON_GREEN, [
                "GOLD COINS   : +50 Score, +8% Nitro & Garage Currency",
                "FUEL CANS    : Refills Fuel (+38%) - Don't run dry!",
                "NITRO TANKS  : Boosts Nitro (+45%) for top speed bursts",
                "REPAIR KITS  : Restores Vehicle Health (+30 HP)",
                "HAZARDS      : Dodge Traffic, AI Rivals, Barriers & Oil Slicks",
            ]),
            ("ENVIRONMENTS & GARAGE", NEON_PINK, [
                "Race across 6 levels in City, Desert, and Forest highways.",
                "Spend earned coins in the Garage to unlock faster cars!",
            ]),
        ]

        y = 122
        for title, color, lines in sections:
            t_surf = self.f_med.render(title, True, color)
            surface.blit(t_surf, (124, y))
            y += 32
            for line in lines:
                l_surf = self.f_sm.render(line, True, OFF_WHITE)
                surface.blit(l_surf, (140, y))
                y += 24
            y += 16

        self.btn_back.draw(surface)

    # ------------------------------------------------------------------
    # GARAGE SCREEN
    # ------------------------------------------------------------------
    def update_garage(self, mouse_pos, dt: float, save_data: dict) -> None:
        car = CAR_CATALOG[self.garage_index]
        unlocked = car["id"] in save_data.get("unlocked_cars", [])
        selected = car["id"] == save_data.get("selected_car")
        coins = save_data.get("coins", 0)

        if selected:
            self.btn_car_action.text = "SELECTED"
            self.btn_car_action.enabled = False
            self.btn_car_action.accent_color = NEON_GREEN
        elif unlocked:
            self.btn_car_action.text = "SELECT CAR"
            self.btn_car_action.enabled = True
            self.btn_car_action.accent_color = NEON_GREEN
        else:
            self.btn_car_action.text = f"UNLOCK ({car['cost']} COINS)"
            self.btn_car_action.enabled = coins >= car["cost"]
            self.btn_car_action.accent_color = GOLD if coins >= car["cost"] else NEON_RED

        for b in (self.btn_car_prev, self.btn_car_next, self.btn_car_action, self.btn_garage_back):
            b.update(mouse_pos, dt)

    def draw_garage(self, surface: pygame.Surface, dt: float, save_data: dict) -> None:
        self.draw_retro_bg(surface, dt)
        self.btn_garage_back.draw(surface)

        head = self.f_head.render("PIXEL GARAGE", True, NEON_CYAN)
        surface.blit(head, head.get_rect(center=(SCREEN_WIDTH // 2, 48)))

        coin_badge = self.f_med.render(f"COINS: {save_data.get('coins', 0)}", True, GOLD)
        surface.blit(coin_badge, (SCREEN_WIDTH - 210, 32))

        car = CAR_CATALOG[self.garage_index]
        unlocked = car["id"] in save_data.get("unlocked_cars", [])
        selected = car["id"] == save_data.get("selected_car")

        card = pygame.Rect(225, 100, SCREEN_WIDTH - 450, 430)
        pygame.draw.rect(surface, UI_PANEL, card, border_radius=14)
        border_c = NEON_GREEN if selected else (NEON_CYAN if unlocked else NEON_ORANGE)
        pygame.draw.rect(surface, border_c, card, 3, border_radius=14)

        name_s = self.f_head.render(car["name"].upper(), True, WHITE)
        surface.blit(name_s, name_s.get_rect(center=(SCREEN_WIDTH // 2, 138)))

        # Car preview sprite on miniature asphalt pad
        pad = pygame.Rect(SCREEN_WIDTH // 2 - 75, 168, 150, 195)
        pygame.draw.rect(surface, (42, 46, 56), pad, border_radius=10)
        pygame.draw.rect(surface, UI_BORDER, pad, 2, border_radius=10)
        sprite = self._get_car_preview(car)
        surface.blit(sprite, sprite.get_rect(center=pad.center))

        desc_s = self.f_sm.render(car["description"], True, OFF_WHITE)
        surface.blit(desc_s, desc_s.get_rect(center=(SCREEN_WIDTH // 2, 386)))

        # Stat bars
        stats = [
            ("TOP SPEED", (car["max_speed"] - 500) / 360.0, NEON_CYAN),
            ("ACCEL", (car["accel"] - 340) / 280.0, NEON_GREEN),
            ("HANDLING", (car["handling"] - 300) / 200.0, NEON_YELLOW),
            ("ARMOR", (car["max_health"] - 70) / 70.0, NEON_PINK),
        ]
        sy = 415
        for label, ratio, col in stats:
            ratio = max(0.15, min(1.0, ratio))
            lbl = self.f_xs.render(label, True, OFF_WHITE)
            surface.blit(lbl, (268, sy))
            bar_bg = pygame.Rect(375, sy + 2, 290, 14)
            pygame.draw.rect(surface, (18, 22, 32), bar_bg, border_radius=4)
            bar_fg = pygame.Rect(375, sy + 2, int(290 * ratio), 14)
            pygame.draw.rect(surface, col, bar_fg, border_radius=4)
            sy += 26

        for b in (self.btn_car_prev, self.btn_car_next, self.btn_car_action):
            b.draw(surface)

        idx_txt = self.f_xs.render(f"CAR {self.garage_index + 1} / {len(CAR_CATALOG)}", True, GRAY)
        surface.blit(idx_txt, idx_txt.get_rect(center=(SCREEN_WIDTH // 2, 635)))

    # ------------------------------------------------------------------
    # PAUSE / GAME OVER / LEVEL COMPLETE OVERLAYS
    # ------------------------------------------------------------------
    def update_pause(self, mouse_pos, dt: float) -> None:
        for b in (self.btn_resume, self.btn_pause_restart, self.btn_pause_menu):
            b.update(mouse_pos, dt)

    def draw_pause(self, surface: pygame.Surface) -> None:
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 12, 20, 175))
        surface.blit(overlay, (0, 0))

        box = pygame.Rect(SCREEN_WIDTH // 2 - 190, 165, 380, 345)
        pygame.draw.rect(surface, UI_PANEL, box, border_radius=14)
        pygame.draw.rect(surface, NEON_CYAN, box, 3, border_radius=14)

        title = self.f_head.render("RACE PAUSED", True, WHITE)
        surface.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 222)))

        for b in (self.btn_resume, self.btn_pause_restart, self.btn_pause_menu):
            b.draw(surface)

    def update_game_over(self, mouse_pos, dt: float) -> None:
        for b in (self.btn_go_restart, self.btn_go_garage, self.btn_go_menu):
            b.update(mouse_pos, dt)

    def draw_game_over(self, surface: pygame.Surface, stats: dict) -> None:
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((14, 10, 16, 195))
        surface.blit(overlay, (0, 0))

        box = pygame.Rect(SCREEN_WIDTH // 2 - 220, 95, 440, 540)
        pygame.draw.rect(surface, UI_PANEL, box, border_radius=14)
        pygame.draw.rect(surface, NEON_RED, box, 3, border_radius=14)

        title = self.f_head.render("GAME OVER", True, NEON_RED)
        surface.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 145)))

        reason = self.f_med.render(stats.get("reason", "RACE ENDED"), True, NEON_ORANGE)
        surface.blit(reason, reason.get_rect(center=(SCREEN_WIDTH // 2, 188)))

        if stats.get("new_high_score"):
            badge = self.f_med.render("★ NEW HIGH SCORE! ★", True, NEON_YELLOW)
            surface.blit(badge, badge.get_rect(center=(SCREEN_WIDTH // 2, 226)))

        rows = [
            ("FINAL SCORE", f"{stats.get('score', 0):,}", WHITE),
            ("HIGH SCORE", f"{stats.get('high_score', 0):,}", NEON_YELLOW),
            ("DISTANCE", f"{int(stats.get('distance', 0))} m", NEON_CYAN),
            ("COINS EARNED", f"+{stats.get('coins_run', 0)}", GOLD),
        ]
        y = 268
        for lbl, val, col in rows:
            s_lbl = self.f_sm.render(lbl, True, GRAY)
            s_val = self.f_med.render(val, True, col)
            surface.blit(s_lbl, (SCREEN_WIDTH // 2 - 165, y))
            surface.blit(s_val, s_val.get_rect(right=SCREEN_WIDTH // 2 + 165, top=y - 3))
            y += 38

        for b in (self.btn_go_restart, self.btn_go_garage, self.btn_go_menu):
            b.draw(surface)

    def update_level_complete(self, mouse_pos, dt: float, level_num: int) -> None:
        self.btn_lc_next.text = "NEXT LEVEL" if level_num < TOTAL_LEVELS else "REPLAY CHAMPION"
        for b in (self.btn_lc_next, self.btn_lc_garage, self.btn_lc_menu):
            b.update(mouse_pos, dt)

    def draw_level_complete(self, surface: pygame.Surface, stats: dict) -> None:
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 16, 20, 188))
        surface.blit(overlay, (0, 0))

        box = pygame.Rect(SCREEN_WIDTH // 2 - 225, 95, 450, 540)
        pygame.draw.rect(surface, UI_PANEL, box, border_radius=14)
        pygame.draw.rect(surface, NEON_GREEN, box, 3, border_radius=14)

        lvl_num = stats.get("level_num", 1)
        head_str = "CHAMPIONSHIP WON!" if lvl_num >= TOTAL_LEVELS else f"LEVEL {lvl_num} COMPLETE!"
        title = self.f_head.render(head_str, True, NEON_GREEN)
        surface.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 148)))

        sub = self.f_sm.render(stats.get("level_name", "").upper(), True, NEON_CYAN)
        surface.blit(sub, sub.get_rect(center=(SCREEN_WIDTH // 2, 190)))

        rows = [
            ("TOTAL SCORE", f"{stats.get('score', 0):,}", WHITE),
            ("LEVEL BONUS", f"+{stats.get('bonus_coins', 0)} COINS", GOLD),
            ("RUN COINS", f"+{stats.get('coins_run', 0)} COINS", GOLD),
            ("AVG SPEED", f"{stats.get('avg_speed_kmh', 0)} KM/H", NEON_CYAN),
        ]
        y = 248
        for lbl, val, col in rows:
            s_lbl = self.f_sm.render(lbl, True, GRAY)
            s_val = self.f_med.render(val, True, col)
            surface.blit(s_lbl, (SCREEN_WIDTH // 2 - 170, y))
            surface.blit(s_val, s_val.get_rect(right=SCREEN_WIDTH // 2 + 170, top=y - 3))
            y += 40

        for b in (self.btn_lc_next, self.btn_lc_garage, self.btn_lc_menu):
            b.draw(surface)

    # ------------------------------------------------------------------
    # IN-GAME HUD (LEFT & RIGHT PANELS + SPEEDOMETER)
    # ------------------------------------------------------------------
    def draw_hud(
        self,
        surface: pygame.Surface,
        player,
        level_config: dict,
        score: int,
        high_score: int,
        distance: float,
        coins_run: int,
    ) -> None:
        # Left Panel: Level, Score, Progress, Coins
        left_panel = pygame.Rect(14, 16, ROAD_LEFT - 46, 260)
        panel_surf = pygame.Surface(left_panel.size, pygame.SRCALPHA)
        panel_surf.fill((16, 20, 32, 215))
        pygame.draw.rect(panel_surf, UI_BORDER, panel_surf.get_rect(), 2, border_radius=10)
        surface.blit(panel_surf, left_panel.topleft)

        lx = left_panel.left + 14
        ly = left_panel.top + 14

        lvl_t = self.f_sm.render(
            f"LVL {level_config['level_num']} - {level_config['environment'].upper()}",
            True,
            NEON_CYAN,
        )
        surface.blit(lvl_t, (lx, ly))
        name_t = self.f_xs.render(level_config["name"], True, OFF_WHITE)
        surface.blit(name_t, (lx, ly + 20))

        diff_name = level_config.get("difficulty_name", "Normal")
        diff_c = DIFFICULTIES[diff_name]["color"]
        diff_t = self.f_xs.render(f"MODE: {diff_name.upper()}", True, diff_c)
        surface.blit(diff_t, (lx, ly + 38))

        # Score & High Score
        sc_lbl = self.f_xs.render("SCORE", True, GRAY)
        sc_val = self.f_med.render(f"{score:,}", True, WHITE)
        surface.blit(sc_lbl, (lx, ly + 66))
        surface.blit(sc_val, (lx, ly + 82))

        hs_lbl = self.f_xs.render(f"BEST: {max(high_score, score):,}", True, NEON_YELLOW)
        surface.blit(hs_lbl, (lx, ly + 110))

        c_lbl = self.f_sm.render(f"COINS: {coins_run}", True, GOLD)
        surface.blit(c_lbl, (lx, ly + 136))

        # Distance Progress Bar
        target = max(1.0, float(level_config["target_distance"]))
        prog = max(0.0, min(1.0, distance / target))
        dist_t = self.f_xs.render(f"DIST: {int(distance)}/{int(target)}m", True, OFF_WHITE)
        surface.blit(dist_t, (lx, ly + 172))

        p_bg = pygame.Rect(lx, ly + 194, left_panel.width - 28, 16)
        pygame.draw.rect(surface, (28, 34, 48), p_bg, border_radius=4)
        p_fg = pygame.Rect(lx, ly + 194, max(4, int(p_bg.width * prog)), 16)
        pygame.draw.rect(surface, NEON_GREEN, p_fg, border_radius=4)
        pygame.draw.rect(surface, UI_BORDER, p_bg, 1, border_radius=4)

        # Right Panel: Speedometer + Health + Fuel + Nitro
        rx_panel = ROAD_RIGHT + 32
        rw_panel = SCREEN_WIDTH - rx_panel - 14
        right_panel = pygame.Rect(rx_panel, 16, rw_panel, 315)
        r_surf = pygame.Surface(right_panel.size, pygame.SRCALPHA)
        r_surf.fill((16, 20, 32, 215))
        pygame.draw.rect(r_surf, UI_BORDER, r_surf.get_rect(), 2, border_radius=10)
        surface.blit(r_surf, right_panel.topleft)

        # Speedometer Gauge
        cx = right_panel.centerx
        cy = right_panel.top + 88
        radius = 58
        pygame.draw.circle(surface, (24, 28, 42), (cx, cy), radius)
        pygame.draw.circle(surface, UI_BORDER, (cx, cy), radius, 2)

        # Speed arc & needle (angles from 215 deg down to -35 deg)
        max_kmh = 300.0
        kmh = player.speed_kmh
        ratio = max(0.0, min(1.0, kmh / max_kmh))
        for step in range(0, 11):
            ang = math.radians(215 - step * 25.0)
            tx1 = cx + math.cos(ang) * (radius - 10)
            ty1 = cy - math.sin(ang) * (radius - 10)
            tx2 = cx + math.cos(ang) * (radius - 3)
            ty2 = cy - math.sin(ang) * (radius - 3)
            tick_c = NEON_RED if step >= 8 else (NEON_CYAN if step >= 5 else OFF_WHITE)
            pygame.draw.line(surface, tick_c, (tx1, ty1), (tx2, ty2), 2)

        needle_ang = math.radians(215 - ratio * 250.0)
        nx = cx + math.cos(needle_ang) * (radius - 14)
        ny = cy - math.sin(needle_ang) * (radius - 14)
        pygame.draw.line(surface, NEON_PINK if player.nitro_active else NEON_ORANGE, (cx, cy), (nx, ny), 3)
        pygame.draw.circle(surface, WHITE, (cx, cy), 5)

        spd_val = self.f_med.render(f"{kmh}", True, NEON_CYAN if player.nitro_active else WHITE)
        spd_unit = self.f_xs.render("KM/H", True, GRAY)
        surface.blit(spd_val, spd_val.get_rect(center=(cx, cy + 24)))
        surface.blit(spd_unit, spd_unit.get_rect(center=(cx, cy + 42)))

        # Status Bars: Health, Fuel, Nitro
        bx = right_panel.left + 14
        bw = right_panel.width - 28
        by = right_panel.top + 162

        hp_ratio = max(0.0, player.health / player.max_health)
        hp_col = NEON_GREEN if hp_ratio > 0.55 else (NEON_YELLOW if hp_ratio > 0.28 else NEON_RED)
        self._draw_bar(surface, bx, by, bw, "HEALTH", hp_ratio, hp_col, f"{int(player.health)}")

        fuel_ratio = max(0.0, player.fuel / 100.0)
        fuel_col = NEON_ORANGE if fuel_ratio > 0.25 else NEON_RED
        fuel_warn = "LOW!" if fuel_ratio <= 0.25 else f"{int(player.fuel)}%"
        self._draw_bar(surface, bx, by + 48, bw, "FUEL", fuel_ratio, fuel_col, fuel_warn)

        nitro_ratio = max(0.0, player.nitro / 100.0)
        nitro_lbl = "ACTIVE!" if player.nitro_active else f"{int(player.nitro)}%"
        self._draw_bar(surface, bx, by + 96, bw, "NITRO [SPACE]", nitro_ratio, NEON_CYAN, nitro_lbl)

    def _draw_bar(
        self,
        surface: pygame.Surface,
        x: int,
        y: int,
        w: int,
        title: str,
        ratio: float,
        color: tuple,
        value_text: str,
    ) -> None:
        t_lbl = self.f_xs.render(title, True, OFF_WHITE)
        v_lbl = self.f_xs.render(value_text, True, color)
        surface.blit(t_lbl, (x, y))
        surface.blit(v_lbl, v_lbl.get_rect(right=x + w, top=y))

        bg = pygame.Rect(x, y + 18, w, 14)
        pygame.draw.rect(surface, (28, 34, 48), bg, border_radius=4)
        if ratio > 0:
            fg = pygame.Rect(x, y + 18, max(3, int(w * min(1.0, ratio))), 14)
            pygame.draw.rect(surface, color, fg, border_radius=4)
        pygame.draw.rect(surface, UI_BORDER, bg, 1, border_radius=4)
