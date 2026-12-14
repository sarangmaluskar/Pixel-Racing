"""
main.py - Entry point and main game controller for Pixel Racing.
Coordinates menus, gameplay loop, delta-time physics, spawning,
collisions, audio, screen transitions, and local score persistence.
"""

import random
import sys
import pygame

from enemy import EnemyCar, find_safe_spawn_lane, pick_enemy_kind
from levels import TOTAL_LEVELS, get_level_config
from menu import MenuSystem
from player import PlayerCar
from powerups import Obstacle, ParticleSystem, PowerUp
from road import Road
from settings import (
    CAR_CATALOG,
    DIFFICULTY_ORDER,
    FPS,
    GAME_TITLE,
    GOLD,
    LANE_COUNT,
    NEON_CYAN,
    NEON_GREEN,
    NEON_ORANGE,
    NEON_YELLOW,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SoundManager,
    UI_PANEL,
    WHITE,
    ensure_all_assets,
    ensure_directories,
    load_save_data,
    save_game_data,
)


class ScreenTransition:
    """Smooth fade-to-black screen transition between states and levels."""

    def __init__(self):
        self.active = False
        self.alpha = 0.0
        self.phase = "out"  # "out" -> execute callback -> "in"
        self.speed = 900.0
        self.callback = None
        self._overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self._overlay.fill((8, 10, 16))

    def start(self, callback) -> None:
        if self.active:
            return
        self.active = True
        self.alpha = 0.0
        self.phase = "out"
        self.callback = callback

    def update(self, dt: float) -> None:
        if not self.active:
            return
        if self.phase == "out":
            self.alpha += self.speed * dt
            if self.alpha >= 255.0:
                self.alpha = 255.0
                if self.callback is not None:
                    self.callback()
                    self.callback = None
                self.phase = "in"
        else:
            self.alpha -= self.speed * dt
            if self.alpha <= 0.0:
                self.alpha = 0.0
                self.active = False

    def draw(self, surface: pygame.Surface) -> None:
        if self.active and self.alpha > 1:
            self._overlay.set_alpha(int(self.alpha))
            surface.blit(self._overlay, (0, 0))


class PixelRacingGame:
    """Main game application managing states, race simulation, and rendering."""

    def __init__(self):
        ensure_directories()
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(GAME_TITLE)
        self.clock = pygame.time.Clock()

        # Generate or verify pixel-art sprites and WAV audio files
        ensure_all_assets()
        self.save_data = load_save_data()
        self.sound = SoundManager(
            sound_enabled=self.save_data.get("sound_enabled", True),
            music_enabled=self.save_data.get("music_enabled", True),
        )

        self.state = "MENU"
        self.selected_level = 1
        self.running = True

        self.menu = MenuSystem()
        self.transition = ScreenTransition()

        # Gameplay objects (initialized on start_level)
        self.level_config = get_level_config(1, self.save_data.get("difficulty", "Normal"))
        self.road = Road(self.level_config)
        self.player = PlayerCar(self.save_data.get("selected_car", "street_blazer"))
        self.enemies: list[EnemyCar] = []
        self.powerups: list[PowerUp] = []
        self.obstacles: list[Obstacle] = []
        self.particles = ParticleSystem()

        # Run stats & timers
        self.score = 0.0
        self.distance = 0.0
        self.coins_run = 0
        self.speed_samples: list[int] = []
        self.spawn_timer = 0.0
        self.powerup_timer = 0.0
        self.obstacle_timer = 0.0
        self.banner_timer = 0.0
        self.shake_timer = 0.0
        self.shake_intensity = 0
        self.brake_sound_cooldown = 0.0
        self.end_stats: dict = {}

        # Sync garage index to current car
        for idx, c in enumerate(CAR_CATALOG):
            if c["id"] == self.save_data.get("selected_car"):
                self.menu.garage_index = idx
                break

    # ------------------------------------------------------------------
    # State & Race Initialization
    # ------------------------------------------------------------------
    def start_level(self, level_num: int, keep_score: bool = False) -> None:
        self.selected_level = max(1, min(TOTAL_LEVELS, level_num))
        difficulty = self.save_data.get("difficulty", "Normal")
        self.level_config = get_level_config(self.selected_level, difficulty)
        self.road.configure(self.level_config)
        self.player.reset(self.save_data.get("selected_car", "street_blazer"))

        self.enemies.clear()
        self.powerups.clear()
        self.obstacles.clear()
        self.particles = ParticleSystem()

        if not keep_score:
            self.score = 0.0
            self.coins_run = 0
        self.distance = 0.0
        self.speed_samples.clear()
        self.spawn_timer = 0.5
        self.powerup_timer = 1.4
        self.obstacle_timer = 2.6
        self.banner_timer = 2.4
        self.shake_timer = 0.0
        self.brake_sound_cooldown = 0.0

        self.state = "PLAYING"
        self.sound.start_music()

    def _trigger_shake(self, duration: float, intensity: int) -> None:
        self.shake_timer = max(self.shake_timer, duration)
        self.shake_intensity = max(self.shake_intensity, intensity)

    def _finish_run_save(self, final_score: int, won_level: bool = False, bonus_coins: int = 0) -> bool:
        """Persist coins, high score, unlocked levels, and leaderboard."""
        prev_high = self.save_data.get("high_score", 0)
        new_high = final_score > prev_high
        if new_high:
            self.save_data["high_score"] = final_score
        if int(self.distance) > self.save_data.get("best_distance", 0):
            self.save_data["best_distance"] = int(self.distance)

        self.save_data["coins"] = self.save_data.get("coins", 0) + self.coins_run + bonus_coins
        if won_level:
            next_unlock = min(TOTAL_LEVELS, self.selected_level + 1)
            if next_unlock > self.save_data.get("highest_level_unlocked", 1):
                self.save_data["highest_level_unlocked"] = next_unlock

        lb = self.save_data.get("leaderboard", [])
        lb.append({
            "score": final_score,
            "level": self.selected_level,
            "car": self.player.spec["name"],
            "difficulty": self.save_data.get("difficulty", "Normal"),
        })
        lb.sort(key=lambda e: e.get("score", 0), reverse=True)
        self.save_data["leaderboard"] = lb[:5]
        save_game_data(self.save_data)
        return new_high

    def _trigger_game_over(self, reason: str) -> None:
        self.sound.stop_engine()
        self.sound.stop_music()
        self.sound.play("gameover")
        final_score = int(self.score)
        new_high = self._finish_run_save(final_score, won_level=False)
        self.end_stats = {
            "reason": reason,
            "score": final_score,
            "high_score": self.save_data["high_score"],
            "new_high_score": new_high,
            "distance": self.distance,
            "coins_run": self.coins_run,
        }
        self.state = "GAME_OVER"

    def _trigger_level_complete(self) -> None:
        self.sound.stop_engine()
        self.sound.play("level_complete")
        bonus_coins = self.level_config["coin_reward"]
        self.score += 500 * self.level_config["score_mult"]
        final_score = int(self.score)
        self._finish_run_save(final_score, won_level=True, bonus_coins=bonus_coins)
        avg_kmh = int(sum(self.speed_samples) / len(self.speed_samples)) if self.speed_samples else self.player.speed_kmh
        self.end_stats = {
            "level_num": self.selected_level,
            "level_name": self.level_config["name"],
            "score": final_score,
            "bonus_coins": bonus_coins,
            "coins_run": self.coins_run,
            "avg_speed_kmh": avg_kmh,
        }
        self.state = "LEVEL_COMPLETE"

    # ------------------------------------------------------------------
    # Event Handling
    # ------------------------------------------------------------------
    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            if self.transition.active:
                continue

            if self.state == "MENU":
                self._handle_menu_events(event)
            elif self.state == "INSTRUCTIONS":
                self._handle_instructions_events(event)
            elif self.state == "GARAGE":
                self._handle_garage_events(event)
            elif self.state == "PLAYING":
                self._handle_playing_events(event)
            elif self.state == "PAUSED":
                self._handle_pause_events(event)
            elif self.state == "GAME_OVER":
                self._handle_game_over_events(event)
            elif self.state == "LEVEL_COMPLETE":
                self._handle_level_complete_events(event)

    def _handle_menu_events(self, event: pygame.event.Event) -> None:
        if self.menu.btn_play.is_clicked(event):
            self.sound.play("click")
            lvl = self.selected_level
            self.transition.start(lambda: self.start_level(lvl))
        elif self.menu.btn_garage.is_clicked(event):
            self.sound.play("click")
            self.transition.start(lambda: setattr(self, "state", "GARAGE"))
        elif self.menu.btn_instructions.is_clicked(event):
            self.sound.play("click")
            self.transition.start(lambda: setattr(self, "state", "INSTRUCTIONS"))
        elif self.menu.btn_exit.is_clicked(event):
            self.sound.play("click")
            self.running = False
        elif self.menu.btn_diff_prev.is_clicked(event) or self.menu.btn_diff_next.is_clicked(event):
            self.sound.play("click")
            cur = self.save_data.get("difficulty", "Normal")
            idx = DIFFICULTY_ORDER.index(cur) if cur in DIFFICULTY_ORDER else 1
            step = -1 if self.menu.btn_diff_prev.is_clicked(event) else 1
            self.save_data["difficulty"] = DIFFICULTY_ORDER[(idx + step) % len(DIFFICULTY_ORDER)]
            save_game_data(self.save_data)
        elif self.menu.btn_lvl_prev.is_clicked(event):
            self.sound.play("click")
            max_lvl = max(1, min(TOTAL_LEVELS, self.save_data.get("highest_level_unlocked", 1)))
            self.selected_level = max_lvl if self.selected_level <= 1 else self.selected_level - 1
        elif self.menu.btn_lvl_next.is_clicked(event):
            self.sound.play("click")
            max_lvl = max(1, min(TOTAL_LEVELS, self.save_data.get("highest_level_unlocked", 1)))
            self.selected_level = 1 if self.selected_level >= max_lvl else self.selected_level + 1
        elif self.menu.btn_sound.is_clicked(event):
            self.save_data["sound_enabled"] = not self.save_data.get("sound_enabled", True)
            self.sound.sound_enabled = self.save_data["sound_enabled"]
            self.sound.play("click")
            save_game_data(self.save_data)
        elif self.menu.btn_music.is_clicked(event):
            self.save_data["music_enabled"] = not self.save_data.get("music_enabled", True)
            self.sound.music_enabled = self.save_data["music_enabled"]
            if not self.sound.music_enabled:
                self.sound.stop_music()
            self.sound.play("click")
            save_game_data(self.save_data)

    def _handle_instructions_events(self, event: pygame.event.Event) -> None:
        if self.menu.btn_back.is_clicked(event) or (
            event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        ):
            self.sound.play("click")
            self.transition.start(lambda: setattr(self, "state", "MENU"))

    def _handle_garage_events(self, event: pygame.event.Event) -> None:
        if self.menu.btn_garage_back.is_clicked(event) or (
            event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        ):
            self.sound.play("click")
            self.transition.start(lambda: setattr(self, "state", "MENU"))
        elif self.menu.btn_car_prev.is_clicked(event):
            self.sound.play("click")
            self.menu.garage_index = (self.menu.garage_index - 1) % len(CAR_CATALOG)
        elif self.menu.btn_car_next.is_clicked(event):
            self.sound.play("click")
            self.menu.garage_index = (self.menu.garage_index + 1) % len(CAR_CATALOG)
        elif self.menu.btn_car_action.is_clicked(event):
            car = CAR_CATALOG[self.menu.garage_index]
            unlocked = self.save_data.get("unlocked_cars", ["street_blazer"])
            if car["id"] in unlocked:
                self.sound.play("pickup")
                self.save_data["selected_car"] = car["id"]
                save_game_data(self.save_data)
            elif self.save_data.get("coins", 0) >= car["cost"]:
                self.sound.play("level_complete")
                self.save_data["coins"] -= car["cost"]
                unlocked.append(car["id"])
                self.save_data["unlocked_cars"] = unlocked
                self.save_data["selected_car"] = car["id"]
                save_game_data(self.save_data)

    def _handle_playing_events(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.sound.play("click")
            self.sound.stop_engine()
            self.state = "PAUSED"

    def _handle_pause_events(self, event: pygame.event.Event) -> None:
        if (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE) or self.menu.btn_resume.is_clicked(event):
            self.sound.play("click")
            self.state = "PLAYING"
        elif self.menu.btn_pause_restart.is_clicked(event):
            self.sound.play("click")
            lvl = self.selected_level
            self.transition.start(lambda: self.start_level(lvl))
        elif self.menu.btn_pause_menu.is_clicked(event):
            self.sound.play("click")
            self.sound.stop_music()
            self.sound.stop_engine()
            self.transition.start(lambda: setattr(self, "state", "MENU"))

    def _handle_game_over_events(self, event: pygame.event.Event) -> None:
        if self.menu.btn_go_restart.is_clicked(event):
            self.sound.play("click")
            lvl = self.selected_level
            self.transition.start(lambda: self.start_level(lvl))
        elif self.menu.btn_go_garage.is_clicked(event):
            self.sound.play("click")
            self.transition.start(lambda: setattr(self, "state", "GARAGE"))
        elif self.menu.btn_go_menu.is_clicked(event):
            self.sound.play("click")
            self.transition.start(lambda: setattr(self, "state", "MENU"))

    def _handle_level_complete_events(self, event: pygame.event.Event) -> None:
        if self.menu.btn_lc_next.is_clicked(event):
            self.sound.play("click")
            if self.selected_level < TOTAL_LEVELS:
                next_lvl = self.selected_level + 1
                self.transition.start(lambda: self.start_level(next_lvl, keep_score=True))
            else:
                self.transition.start(lambda: self.start_level(1, keep_score=False))
        elif self.menu.btn_lc_garage.is_clicked(event):
            self.sound.play("click")
            self.sound.stop_music()
            self.transition.start(lambda: setattr(self, "state", "GARAGE"))
        elif self.menu.btn_lc_menu.is_clicked(event):
            self.sound.play("click")
            self.sound.stop_music()
            self.transition.start(lambda: setattr(self, "state", "MENU"))

    # ------------------------------------------------------------------
    # Gameplay Simulation Step
    # ------------------------------------------------------------------
    def update(self, dt: float) -> None:
        self.transition.update(dt)
        mouse_pos = pygame.mouse.get_pos()

        if self.state == "MENU":
            self.menu.update_main_menu(mouse_pos, dt, self.save_data)
            return
        if self.state == "INSTRUCTIONS":
            self.menu.update_instructions(mouse_pos, dt)
            return
        if self.state == "GARAGE":
            self.menu.update_garage(mouse_pos, dt, self.save_data)
            return
        if self.state == "PAUSED":
            self.menu.update_pause(mouse_pos, dt)
            return
        if self.state == "GAME_OVER":
            self.menu.update_game_over(mouse_pos, dt)
            return
        if self.state == "LEVEL_COMPLETE":
            self.menu.update_level_complete(mouse_pos, dt, self.selected_level)
            return

        # PLAYING State
        self._update_gameplay(dt)

    def _update_gameplay(self, dt: float) -> None:
        keys = pygame.key.get_pressed()
        self.player.update(
            dt,
            keys,
            fuel_drain_mult=self.level_config["fuel_drain_mult"],
            particles=self.particles,
            sound=self.sound,
        )

        # Engine & brake audio feedback
        self.sound.set_engine_active(True, boost=self.player.nitro_active)
        if self.brake_sound_cooldown > 0:
            self.brake_sound_cooldown -= dt
        if self.player.braking and self.player.speed > 230 and self.brake_sound_cooldown <= 0:
            self.sound.play("brake")
            self.brake_sound_cooldown = 0.45

        if self.banner_timer > 0:
            self.banner_timer = max(0.0, self.banner_timer - dt)
        if self.shake_timer > 0:
            self.shake_timer = max(0.0, self.shake_timer - dt)

        # Distance & Score progression
        meters_delta = (self.player.speed / 12.0) * dt
        self.distance += meters_delta
        self.score += meters_delta * 2.2 * self.level_config["score_mult"]
        self.speed_samples.append(self.player.speed_kmh)

        # Scroll road
        self.road.update(self.player.speed, dt)

        # Dynamic difficulty escalation within the level
        prog = min(1.0, self.distance / max(1.0, float(self.level_config["target_distance"])))
        cur_traffic_speed = self.level_config["base_traffic_speed"] * (1.0 + prog * 0.25)
        cur_spawn_interval = max(0.36, self.level_config["spawn_interval"] * (1.0 - prog * 0.22))

        # Spawn Enemies
        self.spawn_timer -= dt
        if self.spawn_timer <= 0 and len(self.enemies) < self.level_config["max_enemies"]:
            lane = find_safe_spawn_lane(self.enemies, self.obstacles, -120.0)
            if lane is not None:
                kind = pick_enemy_kind(self.level_config)
                self.enemies.append(
                    EnemyCar(
                        lane,
                        -120.0,
                        kind,
                        cur_traffic_speed,
                        ai_aggression=self.level_config["ai_aggression"],
                    )
                )
            self.spawn_timer = cur_spawn_interval * random.uniform(0.75, 1.2)

        # Spawn Obstacles
        self.obstacle_timer -= dt
        if self.obstacle_timer <= 0:
            if random.random() < self.level_config["obstacle_chance"]:
                lane = find_safe_spawn_lane(self.enemies, self.obstacles, -70.0)
                if lane is not None:
                    obs_kind = random.choices(["cone", "barrier", "oil"], weights=[45, 30, 25])[0]
                    self.obstacles.append(Obstacle(lane, -70.0, obs_kind))
            self.obstacle_timer = random.uniform(2.0, 3.6)

        # Spawn Power-ups (smart fuel weighting when fuel is getting low)
        self.powerup_timer -= dt
        if self.powerup_timer <= 0:
            lane = random.randint(0, LANE_COUNT - 1)
            if self.player.fuel < 52.0 and random.random() < 0.55:
                kind = "fuel"
            elif self.player.health < self.player.max_health * 0.65 and random.random() < 0.35:
                kind = "repair"
            else:
                kind = random.choices(["coin", "fuel", "nitro", "repair"], weights=[55, 20, 15, 10])[0]

            if kind == "coin" and random.random() < 0.45:
                for i in range(3):
                    self.powerups.append(PowerUp(lane, -60.0 - i * 52.0, "coin"))
            else:
                self.powerups.append(PowerUp(lane, -60.0, kind))
            self.powerup_timer = random.uniform(1.15, 2.15)

        # Update Enemies & check Overtake / Collision
        p_box = self.player.hitbox
        for enemy in self.enemies:
            enemy.update(self.player.speed, self.player.x, dt, self.enemies)

            if not enemy.overtaken and enemy.y > self.player.y + 70:
                enemy.overtaken = True
                bonus = int(35 * self.level_config["score_mult"])
                self.score += bonus
                self.particles.add_popup(self.player.x, self.player.y - 52, f"+{bonus} PASS!", NEON_CYAN)

            if p_box.colliderect(enemy.hitbox):
                dmg = enemy.damage * self.level_config["damage_mult"]
                if self.player.take_damage(dmg):
                    self.sound.play("crash")
                    self._trigger_shake(0.35, 10)
                    cx = (self.player.x + enemy.x) / 2
                    cy = (self.player.y + enemy.y) / 2
                    self.particles.emit_explosion(cx, cy, count=28)
                    self.particles.add_popup(self.player.x, self.player.y - 45, f"-{int(dmg)} HP", (255, 80, 80))
                    # Separate cars cleanly
                    push = -28 if self.player.x < enemy.x else 28
                    self.player.x += push
                    enemy.y -= 45

        self.enemies = [e for e in self.enemies if not e.is_offscreen]

        # Update Obstacles & Collisions
        for obs in self.obstacles:
            obs.update(self.player.speed, dt)
            if not obs.hit and p_box.colliderect(obs.hitbox):
                obs.hit = True
                if obs.kind == "oil":
                    self.player.apply_oil_slip()
                    self.player.speed = max(self.player.min_speed, self.player.speed * 0.85)
                    self.sound.play("brake")
                    self._trigger_shake(0.18, 5)
                    self.particles.add_popup(self.player.x, self.player.y - 45, "OIL SLIP!", NEON_YELLOW)
                else:
                    dmg = obs.damage * self.level_config["damage_mult"]
                    if self.player.take_damage(dmg):
                        self.sound.play("crash")
                        self._trigger_shake(0.28, 8)
                        self.particles.emit_explosion(obs.rect.centerx, obs.rect.centery, count=18)
                        self.particles.add_popup(self.player.x, self.player.y - 45, f"-{int(dmg)} HP", (255, 85, 85))
        self.obstacles = [o for o in self.obstacles if not o.is_offscreen and not (o.hit and o.kind != "oil")]

        # Update PowerUps & Pickups
        for pu in self.powerups:
            pu.update(self.player.speed, dt)
            if not pu.collected and p_box.colliderect(pu.rect):
                pu.collected = True
                if pu.kind == "coin":
                    self.coins_run += 1
                    pts = int(50 * self.level_config["score_mult"])
                    self.score += pts
                    self.player.nitro = min(100.0, self.player.nitro + 8.0)
                    self.sound.play("coin")
                    self.particles.emit_sparkle(pu.rect.centerx, pu.rect.centery, GOLD, 10)
                    self.particles.add_popup(pu.rect.centerx, pu.rect.centery - 10, f"+{pts}", GOLD)
                elif pu.kind == "fuel":
                    self.player.fuel = min(100.0, self.player.fuel + 38.0)
                    self.sound.play("pickup")
                    self.particles.emit_sparkle(pu.rect.centerx, pu.rect.centery, NEON_ORANGE, 14)
                    self.particles.add_popup(pu.rect.centerx, pu.rect.centery - 10, "FUEL +38%", NEON_ORANGE)
                elif pu.kind == "nitro":
                    self.player.nitro = min(100.0, self.player.nitro + 45.0)
                    self.sound.play("pickup")
                    self.particles.emit_sparkle(pu.rect.centerx, pu.rect.centery, NEON_CYAN, 14)
                    self.particles.add_popup(pu.rect.centerx, pu.rect.centery - 10, "NITRO +45%", NEON_CYAN)
                elif pu.kind == "repair":
                    self.player.health = min(float(self.player.max_health), self.player.health + 30.0)
                    self.sound.play("pickup")
                    self.particles.emit_sparkle(pu.rect.centerx, pu.rect.centery, NEON_GREEN, 14)
                    self.particles.add_popup(pu.rect.centerx, pu.rect.centery - 10, "REPAIR +30", NEON_GREEN)

        self.powerups = [p for p in self.powerups if not p.collected and not p.is_offscreen]

        self.particles.update(dt)

        # Check Win / Loss Conditions
        if self.player.health <= 0:
            self._trigger_game_over("VEHICLE WRECKED!")
        elif self.player.fuel <= 0:
            self._trigger_game_over("OUT OF FUEL!")
        elif self.distance >= self.level_config["target_distance"]:
            self._trigger_level_complete()

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------
    def draw(self, dt: float) -> None:
        if self.state == "MENU":
            self.menu.draw_main_menu(self.screen, dt, self.save_data, self.selected_level)
        elif self.state == "INSTRUCTIONS":
            self.menu.draw_instructions(self.screen, dt)
        elif self.state == "GARAGE":
            self.menu.draw_garage(self.screen, dt, self.save_data)
        else:
            # Gameplay world render (also shown behind Pause / Game Over / Level Complete)
            off_x, off_y = 0, 0
            if self.state == "PLAYING":
                if self.shake_timer > 0:
                    off_x = random.randint(-self.shake_intensity, self.shake_intensity)
                    off_y = random.randint(-self.shake_intensity, self.shake_intensity)
                elif self.player.nitro_active:
                    off_x = random.randint(-2, 2)
                    off_y = random.randint(-1, 1)

            prog = min(1.0, self.distance / max(1.0, float(self.level_config["target_distance"])))
            self.road.draw(self.screen, self.player.nitro_active, prog, off_x, off_y)

            for obs in self.obstacles:
                obs.draw(self.screen, off_x, off_y)
            for pu in self.powerups:
                pu.draw(self.screen, off_x, off_y)
            for enemy in self.enemies:
                enemy.draw(self.screen, off_x, off_y)

            self.player.draw(self.screen, off_x, off_y)
            self.particles.draw(self.screen, off_x, off_y)

            self.menu.draw_hud(
                self.screen,
                self.player,
                self.level_config,
                int(self.score),
                self.save_data.get("high_score", 0),
                self.distance,
                self.coins_run,
            )

            # Level intro banner
            if self.state == "PLAYING" and self.banner_timer > 0:
                self._draw_level_banner()

            if self.state == "PAUSED":
                self.menu.draw_pause(self.screen)
            elif self.state == "GAME_OVER":
                self.menu.draw_game_over(self.screen, self.end_stats)
            elif self.state == "LEVEL_COMPLETE":
                self.menu.draw_level_complete(self.screen, self.end_stats)

        self.transition.draw(self.screen)
        pygame.display.flip()

    def _draw_level_banner(self) -> None:
        alpha = int(255 * min(1.0, self.banner_timer / 0.6))
        box = pygame.Surface((420, 88), pygame.SRCALPHA)
        box.fill((*UI_PANEL, min(225, alpha)))
        pygame.draw.rect(box, (*NEON_CYAN, alpha), box.get_rect(), 3, border_radius=12)

        t1 = self.menu.f_med.render(
            f"LEVEL {self.selected_level}: {self.level_config['name'].upper()}",
            True,
            NEON_YELLOW,
        )
        t2 = self.menu.f_sm.render(
            f"{self.level_config['environment'].upper()} HIGHWAY - {self.level_config['target_distance']}m",
            True,
            WHITE,
        )
        t1.set_alpha(alpha)
        t2.set_alpha(alpha)
        box.blit(t1, t1.get_rect(center=(210, 30)))
        box.blit(t2, t2.get_rect(center=(210, 62)))
        self.screen.blit(box, box.get_rect(center=(SCREEN_WIDTH // 2, 145)))

    # ------------------------------------------------------------------
    # Main Loop
    # ------------------------------------------------------------------
    def run(self) -> None:
        while self.running:
            dt = min(0.05, self.clock.tick(FPS) / 1000.0)
            self.handle_events()
            self.update(dt)
            self.draw(dt)

        self.sound.stop_engine()
        self.sound.stop_music()
        pygame.quit()


def main() -> None:
    try:
        game = PixelRacingGame()
        game.run()
    except Exception as exc:
        print(f"Pixel Racing encountered an error: {exc}", file=sys.stderr)
        pygame.quit()
        sys.exit(1)


if __name__ == "__main__":
    main()
